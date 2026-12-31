import json
import unittest
import urllib.error
from unittest import mock

from inspect_dictalm_openai_runtime import EXPECTED_MODEL, endpoint, inspect_runtime, safe_base


class FakeResponse:
    def __init__(self, body, status=200):
        self.body = json.dumps(body).encode()
        self.status = status
        self.headers = {"Server": "mock"}

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self, _limit=-1):
        return self.body


class ReadOnlyRuntimeTests(unittest.TestCase):
    def test_no_endpoint_performs_no_network_request(self):
        with mock.patch("urllib.request.urlopen") as call:
            result = inspect_runtime(None)
        call.assert_not_called()
        self.assertEqual(result["status"], "pending_endpoint_not_provided")
        self.assertEqual(result["requests"], [])

    def test_invalid_urls_are_rejected(self):
        for value in ("file:///tmp", "https://u:p@example.test", "http://example.test?token=x"):
            with self.assertRaises(ValueError):
                safe_base(value)

    def test_v1_base_path_is_not_duplicated(self):
        self.assertEqual(endpoint("http://127.0.0.1:8080", "/v1/models"), "http://127.0.0.1:8080/v1/models")
        self.assertEqual(endpoint("http://127.0.0.1:8080/v1", "/v1/models"), "http://127.0.0.1:8080/v1/models")

    def test_only_get_routes_are_used_and_model_revision_is_captured(self):
        routes = {
            "/version": FakeResponse({"version": "0.8.5", "engine": "mock"}),
            "/v1/models": FakeResponse({"data": [{"id": EXPECTED_MODEL, "revision": "5add44d6941d6ffb9eb6cc6b516f9fb4fd472494"}]}),
            "/openapi.json": FakeResponse({"info": {"title": "mock", "version": "1"}, "paths": {}}),
        }
        seen = []
        def fake(request, timeout):
            seen.append(request)
            self.assertEqual(request.get_method(), "GET")
            self.assertIsNone(request.data)
            return routes[request.full_url.rsplit("8080", 1)[1]]
        with mock.patch("urllib.request.urlopen", side_effect=fake):
            result = inspect_runtime("http://127.0.0.1:8080", api_key="never-record-this")
        self.assertEqual(len(seen), 3)
        self.assertEqual(result["status"], "runtime_reachable_expected_model_listed")
        self.assertEqual(result["reported_model_revision"], "5add44d6941d6ffb9eb6cc6b516f9fb4fd472494")
        self.assertNotIn("never-record-this", json.dumps(result))
        self.assertFalse(result["generation_request_sent"])

    def test_404s_do_not_trigger_generation_fallback(self):
        def fake(request, timeout):
            raise urllib.error.HTTPError(request.full_url, 404, "missing", {}, None)
        with mock.patch("urllib.request.urlopen", side_effect=fake):
            result = inspect_runtime("http://localhost:8080")
        self.assertEqual(result["status"], "runtime_endpoint_unverified")
        self.assertEqual(len(result["requests"]), 3)
        self.assertTrue(all(x["method"] == "GET" for x in result["requests"]))
        self.assertFalse(result["generation_request_sent"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
