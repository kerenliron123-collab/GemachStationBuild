#!/usr/bin/env python3
"""Read-only OpenAI-compatible runtime inspection. No generation calls are made."""
from __future__ import annotations
import argparse, json, os, re, sys, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

EXPECTED_MODEL = "dicta-il/DictaLM-3.0-1.7B-Instruct"
MAX_BYTES = 2 * 1024 * 1024


def safe_base(value):
    parsed = urllib.parse.urlsplit(str(value).strip())
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("base URL must be an absolute http(s) URL with a hostname")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("base URL must not include credentials, query or fragment")
    try:
        port = parsed.port
    except ValueError as exc:
        raise ValueError("invalid base URL port") from exc
    host = parsed.hostname
    if ":" in host and not host.startswith("["):
        host = "[" + host + "]"
    authority = host if port is None else f"{host}:{port}"
    return f"{parsed.scheme}://{authority}{parsed.path.rstrip('/')}"


def endpoint(base_url, path):
    base = safe_base(base_url)
    parsed = urllib.parse.urlsplit(base)
    if parsed.path.rstrip("/").endswith("/v1") and path.startswith("/v1/"):
        path = path[3:]
    return base.rstrip("/") + path


def get_json(url, timeout, api_key=None):
    headers = {"Accept": "application/json", "User-Agent": "TorahEditor-ReadOnly-Preflight/1.0"}
    if api_key:
        headers["Authorization"] = "Bearer " + api_key
    request = urllib.request.Request(url, headers=headers, method="GET", data=None)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        raw = response.read(MAX_BYTES + 1)
        status = getattr(response, "status", 200)
        server = response.headers.get("Server") if getattr(response, "headers", None) else None
    if len(raw) > MAX_BYTES:
        raise ValueError("response exceeds the 2 MiB limit")
    body = json.loads(raw.decode("utf-8-sig"))
    if not isinstance(body, dict):
        raise ValueError("endpoint JSON must be an object")
    return {"status": status, "server": server, "body": body}


def inspect_runtime(base_url, timeout=5, api_key=None):
    result = {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "pending_endpoint_not_provided",
        "expected_model": EXPECTED_MODEL,
        "runtime_base_url": None,
        "requests": [],
        "server_version": None,
        "model_ids": [],
        "expected_model_listed": False,
        "reported_model_revision": None,
        "openapi": None,
        "effective_generation_parameters": None,
        "generation_config_precedence": "unverified",
        "all_requests_read_only_get": True,
        "generation_request_sent": False,
        "model_inference_started": False,
        "training_started": False,
        "model_weights_changed": False,
        "api_key_value_recorded": False,
    }
    if not base_url:
        result["note"] = "No endpoint supplied; no network requests were made."
        return result
    base = safe_base(base_url)
    result["runtime_base_url"] = base
    bodies = {}
    for path in ("/version", "/v1/models", "/openapi.json"):
        url = endpoint(base, path)
        row = {"method": "GET", "path": path, "status": "not_checked"}
        try:
            response = get_json(url, timeout, api_key)
            bodies[path] = response["body"]
            row.update({"status": "ok", "http_status": response["status"], "server_header": response["server"]})
        except urllib.error.HTTPError as exc:
            row.update({"status": "http_error", "http_status": int(exc.code)})
        except Exception as exc:
            row.update({"status": "error", "error_type": type(exc).__name__, "error": str(exc)[:200]})
        result["requests"].append(row)
    version = bodies.get("/version", {})
    if isinstance(version, dict):
        result["server_version"] = {
            k: version[k] for k in ("version", "server_version", "engine", "engine_version", "name")
            if k in version and isinstance(version[k], (str, int, float))
        }
    models = bodies.get("/v1/models", {})
    if isinstance(models, dict) and isinstance(models.get("data"), list):
        for item in models["data"]:
            if not isinstance(item, dict) or not isinstance(item.get("id"), str):
                continue
            result["model_ids"].append(item["id"])
            if item["id"] == EXPECTED_MODEL:
                result["expected_model_listed"] = True
                for key in ("revision", "model_revision", "commit_sha"):
                    value = item.get(key)
                    if isinstance(value, str) and re.fullmatch(r"[0-9a-fA-F]{40}", value):
                        result["reported_model_revision"] = value.lower()
                        break
    api = bodies.get("/openapi.json", {})
    if isinstance(api, dict):
        encoded = json.dumps(api, ensure_ascii=False)
        info = api.get("info") if isinstance(api.get("info"), dict) else {}
        result["openapi"] = {
            "title": info.get("title"), "version": info.get("version"),
            "parameter_names_mentioned": {
                k: bool(re.search('"' + re.escape(k) + r'"\s*:', encoded))
                for k in ("temperature", "top_p", "top_k", "seed", "max_tokens", "response_format")
            },
            "note": "Schema support is not proof of effective values or generation_config precedence.",
        }
    if "/v1/models" in bodies and result["expected_model_listed"]:
        result["status"] = "runtime_reachable_expected_model_listed" if result["server_version"] else "runtime_reachable_model_listed_engine_version_unreported"
    elif "/v1/models" in bodies:
        result["status"] = "runtime_reachable_expected_model_not_listed"
    else:
        result["status"] = "runtime_endpoint_unverified"
    result["note"] = "Only GET /version, GET /v1/models and GET /openapi.json were queried. No completion endpoint was called."
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default=os.environ.get("TORAH_EDITOR_INFERENCE_BASE_URL"))
    parser.add_argument("--timeout", type=float, default=5)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--api-key-env", default="OPENAI_API_KEY")
    args = parser.parse_args()
    try:
        result = inspect_runtime(args.base_url, args.timeout, os.environ.get(args.api_key_env) if args.api_key_env else None)
    except ValueError as exc:
        result = {"status": "invalid_endpoint_configuration", "error": str(exc), "requests": [], "generation_request_sent": False, "model_weights_changed": False}
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0 if result["status"] != "runtime_endpoint_unverified" else 2


if __name__ == "__main__":
    sys.exit(main())
