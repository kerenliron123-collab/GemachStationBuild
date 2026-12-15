import json
import base64
import zlib
import os
import glob
import sys
import hashlib
import hmac
import secrets
import shutil
import time
import tkinter as tk
from tkinter import filedialog, ttk
import mimetypes
import smtplib
import ssl
import tempfile
import threading
import subprocess
import ctypes
import queue
import uuid
from email.message import EmailMessage
from email.utils import formataddr


def start_emergency_exit_hotkey(on_exit=None):
    """Register Ctrl+Alt+Shift+F12 on Windows, independent of the Tk event loop."""
    if os.name != "nt":
        return

    def listener():
        hotkey_id = 0x6E41
        user32 = None
        try:
            user32 = ctypes.WinDLL("user32", use_last_error=True)
            register = user32.RegisterHotKey
            register.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_uint, ctypes.c_uint]
            register.restype = ctypes.c_bool
            get_message = user32.GetMessageW
            get_message.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint, ctypes.c_uint]
            get_message.restype = ctypes.c_int
            unregister = user32.UnregisterHotKey
            unregister.argtypes = [ctypes.c_void_p, ctypes.c_int]
            unregister.restype = ctypes.c_bool

            # MOD_ALT | MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT; VK_F12
            modifiers = 0x0001 | 0x0002 | 0x0004 | 0x4000
            if not register(None, hotkey_id, modifiers, 0x7B):
                return

            from ctypes import wintypes
            message = wintypes.MSG()
            while True:
                result = get_message(ctypes.byref(message), None, 0, 0)
                if result <= 0:
                    break
                if message.message == 0x0312 and int(message.wParam) == hotkey_id:
                    # Last-resort escape when the GUI event loop is not responding.
                    try:
                        if callable(on_exit):
                            on_exit()
                    except Exception:
                        pass
                    os._exit(130)
        except Exception:
            return
        finally:
            if user32 is not None:
                try:
                    user32.UnregisterHotKey(None, hotkey_id)
                except Exception:
                    pass

    threading.Thread(target=listener, name="GemachEmergencyExit", daemon=True).start()


# ============================================================
# הגדרות
# ============================================================

APP_DIR = os.path.join(
    os.path.expanduser("~"),
    ".gemach_launcher"
)

CONFIG_FILE = os.path.join(
    APP_DIR,
    "config.json"
)


DEFAULT_CONFIG = {
    # Admin passwords are stored only as salted PBKDF2 hashes.
    "password_hash": "",
    "password_salt": "",
    "must_change_password": True,
    "always_on_top": False,
    "session_timeout_minutes": 5,
    "cleanup_on_exit": True,

    "shared_folder": "",
    "usb_serial": "",
    "usb_label": "",
    "usb_drive": "",

    "show_usb": True,

    # SMTP settings only. The account password is requested on each send and
    # is deliberately never written to the settings file.
    "email_settings": {
        "smtp_server": "",
        "smtp_port": "587",
        "smtp_user": "",
        "sender_email": "",
        "sender_name": "עמדת השירות"
    },

    "buttons": {

        "scan": {
            "enabled": True,
            "title": "סריקת מסמך",
            "description": "הפיכת דף נייר לקובץ במחשב.",
            "guide": (
                "הניחו דף בסורק, בחרו סורק ואיכות, ולחצו על 'סריקת דף'. "
                "אפשר להוסיף דפים ולשמור את כולם בקובץ PDF אחד."
            ),
            "program": "",
            "show_price": False,
            "price": ""
        },

        "print": {
            "enabled": True,
            "title": "הדפסת מסמך",
            "description": "הדפסת מסמך מהמחשב על נייר.",
            "guide": (
                "בחרו קובץ PDF או תמונה, בחרו מדפסת ומספר עותקים, "
                "סמנו את העמודים הרצויים ולחצו על 'הדפסת המסמך'."
            ),
            "program": "",
            "show_price": False,
            "price": ""
        },

        "email": {
            "enabled": True,
            "title": "שליחת אימייל",
            "description": "שליחת הודעה וקובץ לאדם אחר.",
            "guide": (
                "כתבו כתובת נמען, נושא ותוכן, הוסיפו קבצים לפי הצורך "
                "והקלידו סיסמה אם היא נדרשת. לחצו על 'שליחת ההודעה'."
            ),
            "program": "",
            "show_price": False,
            "price": ""
        },

        "web": {
            "enabled": True,
            "title": "גלישה באינטרנט",
            "description": "פתיחת האינטרנט לצורך חיפוש מידע.",
            "guide": (
                "הקלידו כתובת אתר או מילת חיפוש בשורת הכתובת ולחצו על 'חיפוש'. "
                "אפשר לחזור לעמוד הקודם או לרענן את העמוד."
            ),
            "program": "",
            "show_price": False,
            "price": ""
        },

        "share": {
            "enabled": True,
            "title": "תיקיית שיתוף",
            "description": "פתיחת תיקייה להעברת קבצים בין משתמשי העמדה.",
            "guide": (
                "ניתן להשתמש בתיקייה להעברת קבצים. "
                "הגישה מוגבלת לתיקיית השיתוף בלבד."
            ),
            "program": "",
            "show_price": False,
            "price": ""
        }
    }
}


# ============================================================
# הגדרות
# ============================================================

PASSWORD_HASH_ITERATIONS = 310_000
DEFAULT_ADMIN_PASSWORD = "12344444"
SESSION_BASE_DIR = os.path.join(tempfile.gettempdir(), "GemachStationSessions")


def set_admin_password(config, password):
    """Store a salted PBKDF2-SHA256 hash, never the plaintext password."""
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", str(password).encode("utf-8"), salt, PASSWORD_HASH_ITERATIONS
    )
    config["password_salt"] = salt.hex()
    config["password_hash"] = digest.hex()
    config.pop("password", None)


def verify_admin_password(password, config=None):
    config = config or CONFIG
    salt_hex = str(config.get("password_salt", ""))
    digest_hex = str(config.get("password_hash", ""))
    if not salt_hex or not digest_hex:
        return False
    try:
        salt = bytes.fromhex(salt_hex)
        calculated = hashlib.pbkdf2_hmac(
            "sha256", str(password).encode("utf-8"), salt, PASSWORD_HASH_ITERATIONS
        ).hex()
        return hmac.compare_digest(calculated, digest_hex)
    except (TypeError, ValueError):
        return False


def _is_process_running(pid):
    """Return whether a PID still belongs to a running process."""
    try:
        pid = int(pid)
        if pid <= 0:
            return False
        if os.name == "nt":
            from ctypes import wintypes
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
            kernel32.OpenProcess.restype = wintypes.HANDLE
            kernel32.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
            kernel32.GetExitCodeProcess.restype = wintypes.BOOL
            kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
            kernel32.CloseHandle.restype = wintypes.BOOL
            handle = kernel32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
            if not handle:
                return False
            try:
                exit_code = wintypes.DWORD()
                if not kernel32.GetExitCodeProcess(handle, ctypes.byref(exit_code)):
                    return False
                return exit_code.value == 259  # STILL_ACTIVE
            finally:
                kernel32.CloseHandle(handle)
        else:
            try:
                os.kill(pid, 0)
                return True
            except ProcessLookupError:
                return False
            except PermissionError:
                return True
    except Exception:
        return False


def _cleanup_orphaned_session_workspaces():
    """Remove only temporary sessions whose owner process is no longer running."""
    try:
        if not os.path.isdir(SESSION_BASE_DIR):
            return
        for entry in os.scandir(SESSION_BASE_DIR):
            if not entry.is_dir(follow_symlinks=False) or not entry.name.startswith("session_"):
                continue
            owner_file = os.path.join(entry.path, "owner.pid")
            try:
                with open(owner_file, "r", encoding="ascii") as handle:
                    owner_pid = int(handle.read().strip())
            except Exception:
                # Legacy folders have no PID marker. Keep them rather than
                # risking deletion of another still-active user's documents.
                continue
            if owner_pid != os.getpid() and not _is_process_running(owner_pid):
                safe_remove_session_workspace(entry.path)
    except Exception:
        pass


def create_session_workspace():
    """Create a private, per-run workspace for temporary user documents."""
    os.makedirs(SESSION_BASE_DIR, exist_ok=True)
    _cleanup_orphaned_session_workspaces()
    path = tempfile.mkdtemp(prefix="session_", dir=SESSION_BASE_DIR)
    with open(os.path.join(path, "owner.pid"), "w", encoding="ascii") as handle:
        handle.write(str(os.getpid()))
    os.makedirs(os.path.join(path, "documents"), exist_ok=True)
    os.makedirs(os.path.join(path, "scans"), exist_ok=True)
    return path


def safe_remove_session_workspace(path):
    """Delete only a session folder created under SESSION_BASE_DIR."""
    if not path:
        return False
    base = os.path.realpath(SESSION_BASE_DIR)
    target = os.path.realpath(path)
    try:
        if os.path.commonpath([base, target]) != base or target == base:
            return False
    except (ValueError, OSError):
        return False
    if not os.path.basename(target).startswith("session_"):
        return False
    try:
        shutil.rmtree(target, ignore_errors=False)
        return True
    except FileNotFoundError:
        return True


def deep_copy_default():
    return json.loads(
        json.dumps(
            DEFAULT_CONFIG,
            ensure_ascii=False
        )
    )


def save_config(config):
    os.makedirs(
        APP_DIR,
        exist_ok=True
    )

    temp_file = CONFIG_FILE + ".tmp"
    payload = dict(config)
    payload.pop("password", None)  # Never persist a legacy plaintext password.

    with open(
        temp_file,
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(
            payload,
            f,
            ensure_ascii=False,
            indent=2
        )

    os.replace(
        temp_file,
        CONFIG_FILE
    )
    try:
        os.chmod(CONFIG_FILE, 0o600)
    except OSError:
        pass  # Windows ACLs are managed by the current user profile.


def load_config():
    os.makedirs(APP_DIR, exist_ok=True)

    if not os.path.exists(CONFIG_FILE):
        config = deep_copy_default()
        set_admin_password(config, DEFAULT_ADMIN_PASSWORD)
        config["must_change_password"] = True
        save_config(config)
        return config

    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError("קובץ ההגדרות אינו תקין")

        config = deep_copy_default()
        for key in (
            "must_change_password", "always_on_top", "session_timeout_minutes", "cleanup_on_exit",
            "shared_folder", "usb_serial", "usb_label", "usb_drive", "show_usb"
        ):
            if key in data:
                config[key] = data[key]

        # Backward-compatible migration: hash old plaintext passwords once,
        # then save only the salted hash. Newer files already contain both fields.
        if data.get("password_hash") and data.get("password_salt"):
            config["password_hash"] = str(data["password_hash"])
            config["password_salt"] = str(data["password_salt"])
            config["must_change_password"] = bool(data.get("must_change_password", True))

            # Upgrade installations that still use the original unchanged
            # default password. Never overwrite a password the admin changed.
            if config["must_change_password"] and verify_admin_password("1234", config):
                set_admin_password(config, DEFAULT_ADMIN_PASSWORD)
                config["must_change_password"] = True
        else:
            legacy_password = str(data.get("password", DEFAULT_ADMIN_PASSWORD))
            if legacy_password == "1234" and bool(data.get("must_change_password", True)):
                legacy_password = DEFAULT_ADMIN_PASSWORD
            set_admin_password(config, legacy_password)
            config["must_change_password"] = True

        mail_data = data.get("email_settings", {})
        if isinstance(mail_data, dict):
            for mail_key in config["email_settings"]:
                if mail_key in mail_data:
                    config["email_settings"][mail_key] = mail_data[mail_key]

        buttons = data.get("buttons", {})
        if isinstance(buttons, dict):
            for key in config["buttons"]:
                source = buttons.get(key)
                if not isinstance(source, dict):
                    continue
                for field in ("enabled", "title", "description", "guide", "program", "show_price", "price"):
                    if field in source:
                        config["buttons"][key][field] = source[field]

        old_descriptions = {
            "scan": "סריקת מסמך מתוך עמדת השירות.",
            "print": "הדפסת מסמך מתוך עמדת השירות.",
            "email": "שליחת הודעה מתוך עמדת השירות.",
            "web": "גלישה בדפדפן הפנימי של העמדה.",
            "share": "גישה לתיקייה שהוגדרה לשיתוף קבצים."
        }
        for key, old_text in old_descriptions.items():
            if config["buttons"][key].get("description") == old_text:
                config["buttons"][key]["description"] = DEFAULT_CONFIG["buttons"][key]["description"]

        old_guides = {
            "scan": "בחרו את אפשרות הסריקה הרצויה ופעלו לפי ההוראות שמופיעות בתוכנה.",
            "print": "בחרו את הקובץ שברצונכם להדפיס, הגדירו את אפשרויות ההדפסה ואשרו.",
            "email": "פתחו את תוכנת הדואר, כתבו את ההודעה, הוסיפו קבצים במידת הצורך ושלחו.",
            "web": "הדפדפן ייפתח בהתאם להגדרה שנקבעה על ידי המנהל."
        }
        for key, old_text in old_guides.items():
            if config["buttons"][key].get("guide") == old_text:
                config["buttons"][key]["guide"] = DEFAULT_CONFIG["buttons"][key]["guide"]

        # Persist migration and newly introduced defaults.
        save_config(config)
        return config
    except Exception:
        config = deep_copy_default()
        set_admin_password(config, DEFAULT_ADMIN_PASSWORD)
        try:
            save_config(config)
        except Exception:
            pass
        return config


CONFIG = load_config()


# ============================================================
# מדריכים מצולמים (סריקה+הדפסה / סריקה+מייל)
# התמונות נמצאות בתיקייה guide_images שליד הקובץ הזה
# ============================================================

GUIDES = {
    "print": {
        "title": "סריקה והדפסה",
        "steps": [
            [
                "הניחו את הדף על זכוכית הסורק, כשהכתב כלפי מטה, וסגרו את המכסה.",
                "scanner_open"
            ],
            [
                "במסך הראשי בחרו 'סריקת מסמך'. כל פעולת הסריקה מתבצעת בתוך עמדת השירות.",
                "launcher_scan"
            ],
            [
                "בחרו את הסורק, האיכות והצבע, ולחצו על 'סריקת דף'.",
                "scan_prog"
            ],
            [
                "אם יש עוד דפים, החליפו דף ולחצו שוב על 'סריקת דף'. לאחר מכן בחרו 'שמירת כל הדפים ל-PDF'.",
                "save_dlg"
            ],
            [
                "חזרו למסך הראשי ובחרו 'הדפסת מסמך'.",
                "launcher_print"
            ],
            [
                "בחרו את קובץ ה-PDF ששמרתם, בחרו מדפסת ומספר עותקים, ולחצו על 'הדפסת המסמך'.",
                "print_dlg"
            ],
            [
                "בסיום, קחו את הדפים המודפסים מהמדפסת.",
                "printer"
            ]
        ]
    },
    "email": {
        "title": "סריקה ושליחה במייל",
        "steps": [
            [
                "סרקו את המסמך ושמרו אותו כקובץ PDF בעזרת הכלי הפנימי של עמדת השירות.",
                "recap"
            ],
            [
                "במסך הראשי בחרו 'שליחת אימייל'.",
                "launcher_email"
            ],
            [
                "כתבו את כתובת הנמען ואת נושא ההודעה, והקלידו את תוכן ההודעה.",
                "compose_fields"
            ],
            [
                "לחצו על 'צירוף קבצים' ובחרו את קובץ ה-PDF ששמרתם.",
                "compose_clip"
            ],
            [
                "בחרו את הקובץ בחלון בחירת הקבצים של Windows ואשרו.",
                "attach_dlg"
            ],
            [
                "אם נדרשת סיסמת דואר, הקלידו אותה בחלון. לחצו על 'שליחת ההודעה' והמתינו לאישור.",
                "compose_send"
            ]
        ]
    }
}


_EMBEDDED_GUIDE_IMAGES = {
    'attach_dlg': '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',
    'compose_clip': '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',
    'compose_fields': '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',
    'compose_send': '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',
    'inbox_new': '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',
    'launcher_email': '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',
    'launcher_print': 'eNq8e2VQnN+z5uAOwS0EJwQNHobg7u7u7q4DIUBwC+7uzuCW4O7u7oO7Lb+7+9+7de9W7d2qrf3SH86ct6u7T/fpp7vPhCrIiaMhEyEDAAA0SQkRJQAA+isAABWACP2+cnf60RUA+ACQFBFU8Ug/WUUwwDZ9Qzj/zKN7uBaeWHsnVsiajojeE4ActtXT3thx9OR+fLy2ZUQ7gGUyvObdGCR0tzb66U3f6RBzqj7fVolp98mT8ix+eNeruXX/YZUNImdVo6FxlcI4YsI63YlHv9yJCgAwiVF4aWq+4YanqDAUukgnTpcrGLFr0qKmyCDyAwATtGHiWKESFHjS1KOIshB4qrzBcq5kzBAAoMsXJ2qHFVnaqNGMz14gVyt27RcQEwCo/wDeGCyIu5pLHMOOqfc6ohNigAb4z+X658dIpibnlPjnTy73Mb7r6vFDg+EynosoXgeBKrVwknhSBgEAyKTGYynQOXIiyAz3N2nQYAdiwwAA59DIYlJB+ZsLDviUpC5eIpTvS3jSlAF93GSWNwQ977zWRAPEzB2iJPdhqdonIxxgAQDbLotaggiz/i/mMHGLJ8+EAID/nQLjQA2WCyfZ4YdIACDb9pCECHICFap15DD4j9wsYXw+6rG8ZBwnOu9HYQHjQy05ZAN19FcPxvorgSt8oF4RV+oHfCjAUpQKRSz9DjJhbC1Kz+N3yjpRCjzN+S6LFsDmgAknPk7CLm7iDh7esYsXPACAH6VEHh0dKvUrMiISGT98tYW7EUGRoFaPVjqBEjy30If55coFEmCcovNxiqhHFOxHFKhi/fsowrYd9/1gzJBLNL9wPA5GTAYQFYwA62VzYu5O10qMnb5bC1P0PScoxQ6azNVvVhAO0Ze5n/BrKWrKHm73/iEsKJ3GFfznZOvRczgyKEtbRVQVgQxUFhKdn3L+0M2pPeMoxY4ZWNUNR8vt49ms+kqY//5Ij76YhK9WlsTy7n5xAs05+j6a0QdSKT3ffRSqdu415mh2lGok8tgaRlcJ0T+OfovLVNUp0vFjqBELUYAFkOkIInfPrjrlQtfz8hTdQjL72saXQkRIJMzOomuW3b+9aOwdKpsK0k9vR5q54EABEDNUbDpynfWsPGTv5Egebw9G2iK2Yhf+tn2KLC6IylU0Kzk62w79JQYA8AWEWdPVs0kFRpmljw0NmuuJ/ZE4OfVQ0VETfBErAIfNEtoCzd5dRMteVkxIssJpObObeld1pIxB5mTWw6RGg5ZIEX827Bo2T/PdTbqKFCbbWSkzwy5OvdE9wd79W5dQvp9cLmUytfJ4Y0jVShTfI/FcENeqNzZ3IhXoqib36YqGGZ6q9BMJn6NURdLJQKgJALBR52YiXoo2Fdgv53Uj5qyHKgEnaqrCC9T6aPVVkgAAuGeIFPSqp/0Zdp075bTHsYYqQV1wfVbCuvILCtC1n1GCaNKQCn9FxLy2Bs5ualP7zFh6Y/zOdRvZ+rdWXlN1TzgHFTN8/lHqklQF/7tm6+YNv6SPf0tZclwR2XMsWrIDH9UrOg0wFt7dfnwrzKVi/hPBToV//qw2jBIJNBZAwFvRHEMCuEeyhkywQmnJAQ9LBfB3+0E/5QpPeYVuD4cae5oognUB58sOfI9BdPX88Da3L1hWXzeIM5uYVCga1nytbpdKkxUOcV9gaHU1DJ9N28HhNy05ARlbO78XnGTqbpLNVDA6yXXLu3mmr27CG+dpxKWKIur5zW0Ox5a2m+fwzg1AFyP0wk2hZ4z16B/DUOLl2mf40gZtvpSw7iYSNWZNWFzvD/phsVToESS9eonu+rPv5ucE1D+3OVFW2Ip1BDxZmGB05jSAhwbmmZf0jveyWl+UVG0WFn201IzpaLlevSVGxzk7qkDrKgXTdLuJhNH7B1Emxzdi6Tg/xgUEoNcdli0SdKzQJHAU/wZSueuYMQ6F08nqCKR+pXVwMLfOGYFLQwqEqaoXLc+a07JH8Czskdi0ssA/RsXBKmyLN2etIwOxNH5QI42hCKR+xtETrXjo1ZfiJJ1lr7HD+fLA/FrbUeoeZiRjf3w/BRWhO9Vr/9gPx10wRxP1SpKwYnOMXvqFrPlhv5KIYIJ+8WFM+7qb/77sOavd9fenlcWzvdjKqlv6Ck5erlYT85ZEqHvo76jQPuOHRt4ZgUMuQSNEBcVjPbLcqbandrJRtfxQlxpRvt8+JFyqzCnnKqefTIbmRElvp5HOAK9y2IAQ0YBRi1N405yArWhI6BEWs7kdWypDETIaTZ0vmrke5pZTw94rd5iVytnmHCdQ5DJrmVIpt4KfrXNFQrp4biHrSca+xKiHkVGI+uEoJ3lsVNPTHwURCslH3i20vamIsw1dsRYSepkvYS2Qu1ceHwTP30zL2KcHe8ZvWvVRIXBhGbRQ9bVzu9agVO5L/u3y+PzhCWbo0lxhh35X+7slQTfH3Crg3EOcKxoM+z40cb631suWxsvMl5Jkb2/PN0BsGc9q68P+vYdkBUi9M1Faes8qgJ14Xu5+O5VO6++kjfeBbhN4b+7usr89XVYwVjOrpq/yAL8L4AMFjXX/KUysV5WG6WUk0nCdH2u4gIukpsEl8gDyuW42iRYRVyX53t72e/kYXW3i5Mzu1VIFJu/x8h85fEKd14S/yNOXq2CdFm+lOnpCa4xiMLz11xxACoHja8NF36uO5AszGlr9Gnac39+3RDUH5RZqzha1XY69DMJbg5MFODgyE0SJjXhk+hMYeQRXJXjaijy/hqwJv5YRLaXoI8tO/oE+Siu/V4ECi9vtGh1ifMlfMR0uzt+SXp1ERY1B1K0dtgq76yfEsMoz5WrLaZNbKyhITG8f17OuJzjIG6Nq59LRMxv04bBwGRQfOFKDyo5OYhkGMBY/+sDIZXRxJdsyqs9oKukZM5qjDEW+KFWoptv2czhzzZrsHTcHwMyYOzdXBIVtQYFNL/RBPkoa87DWvkbbmKMDEL+ZYDFZPWDgbrfork77ELXfr9T8QYoMszxRx3bNV+TU2Z1rxsqA2MfEg3WtCtP1LxVPILs/c6nnZBcHenO02mZPp3Sgp/5rcet6M/gJPTKyAHuNlrzbaEYOnTsk52JyxbOXx8Db1A9BP7nso7NpWM2sWYaZuL0f1rLHbgMm15+VU9StmlzrXT20E5bapjgVKm6Q6SJIbCi/HOhXXtEs6H/EMqg6yN/XVE9bgl/XVJDz/b5PIg7ZSUtQvd5a19PSh8snHbj7Knl8rIJzTuBvL/Qe5edZnvsr13ydK59sir33WJcJrI/as/iYkonJZUkY7UcYXdOzSIPV9awfHRx7Y5j8SlhYrS69LvZ+fe5kNqsQQ7PWEfCyMbIA9+lo2Xo9Pn6tzHUmk1Y3tW598naX/rHuH4Ws6msQriL5WEBX9dGANL/apQg8XhJYQcIK9vsoLhjUWJmLcM4JS3Uu2Wx6a5QUti0PiXR6thBvuZ1dl3p4JY6ScXLLJga7tF9bD45H9ytWGPnovxGHwCnWEVhnkKqpTzoVO4kdX3VTskSR+jbnxoH/Ys+HcLShhy5ufXRPmF3d/lFFTDQgm6/fTq/bDfDBfvf5/BMs7zd+Ljd/OmrT2cLt5paMwyVXhNn9l8dNtkd7dVU+h4Qb5JzPVRjLKZWbLdlaEaUid75695ejmBlbJlHY/JpKNTfJnylFRCua84eabNRXmY/LPhYpT1NzoPrdyFOnnnS5h1pxwO/B9RbsWnOercWSNLN9joPSYc8VprrYVGpWEYkMw9lh+IU+EYUqx0AYp8Jq19NV/OvrHlwxOZSHkmJBqB4qIBUDn/Yda5GRkUH9F6nH3d8Fcsm5Ya/PEYRYxLhj73maCxcniVG7MdCT0EoCACBDRPz/SJXgN7g/143hJP0GyqrAwblJSScMm0T6Wi+P8fq0iDcysfMn8WVmaipq9oLYTQz4a+5Pvsy8BoqzazEmyUmffiDEHCu4+/StfPrwfvH55flvt3AeJaVprVj0bdzU5Yiyphx2ArKpxS+6iFdluBozp2aBIKHJAmUr/06Q8TrQiaG9pTBY+jNND3VPrxLF1cxh3BTr3u344CD9QusZWdLt1VWrzwkt02n9xxQVIiIiLEw8oo/lTs3peDZi/mp/a+Ayr19OuDvH9WccWiSopCTlPrIWv/FO258mx51cH1ZMk25Ng54vb7KhfJtcTFXB2+LyvE7r3XfrvZ2+t7uN8ibpO1NnnS+XO8eVm1Py3+8eD9m40eZzlLWGTrnWv9oeyaLxL9Xa7huPd/QRYZLiX3Xxuq/5DaON2MoyfKUB1rqP2ynbdxhe/8qRI325exnntF8eLMjyOwkIMZPL62nkf+W0/zMVPJxTxX91D4PTmVGozO51naLezG7rzEfG0fDx0XW6aM2lvyI+QSpo+/rfVBKKJ6mHC+91OnK5TefHi2zf2yP1y9zfawxGPwLNk3Bd2fM/Prf6IkRVJw4NjHjdVGCsPd1Lz8l4PgQxt19Ant6eUj2FDBUHS8HERaM+J6/iWeYV1YZXt8R2ac1Gs15zwOvjNa+z6TRIU1Vp6VLGg3YbIdQYCgfVeeJCcrGKtmlxbu7lQqhMmOTKNQb/y+NSWb+42M/mupj9TA+H4Qbdw5QiWlvWlE8gCNgUNIaO6mB342QzdLzcipBxc2UfHibNKp+5t+73OnpC36cr5YrTXyUu8hOt0yRmmjVD7amuyq/tdYmeWO1sbHh9vUo/K/P3hEX9DG1/Y+BLndfLY6Q2MzFH+WFVkYuEk07j0BBdKT5RJI3UdO4nv8uCMz7QWRuKZdPHDDnQs4iYbUaqt/fBwMW+/lMnM59XWlYOXBpmdsKHmC7t4t8+T+D9Jhc3uTVbd970NH0BSzpY9YrVrzd7x6uaiDetPtdjZfF2HWn0P0owQ+noSTuviOp6P/s1dPkD+EZ9jw5k3CDKzK/m85kwK8u9w2rAhHxKJkKZqmDQuw5jKdEXjOrXvZ/NRk1GcfCxX5bvspwsH08xeF+hVe2aGsMTK77bMzSD+kiundKFSFSi+Z+I5pvEiQOO6ClD0GKlqEd10W2n1Nd8ou2NdDucdOdSPlrtbq81GLBB12OlnmQzUlH36XNdSL3a9g0y3HVKr1JF8/twojJoPY7/paYv3orT1+iRl5ELszdCGpREwq7qSAd5b5zX0JiplXEA2zNnqzhnw+6ji/26tUKO3O5kOiNBaYZlDxz4qkz8nmeufg6woqOy2u7Ve3kEt0co8j+Dgs+VX1ebwKEPaWBCKC0AFNKShJHPxyw7NYHccwOWNJKitse9p87Rp3AKhDtOsLBSkhxJmp6Ejg17FhMDgxs3xk1U2+1tiHC/DANz1c7nPhHxi8PnH0JzVqEXNT6pqRQkx54QFAwUEtZi0je3uzWYclEcpwd/v/aHRs0i59TM9YxRxAkji9pAzq2zqp1yUwOnf/UCpps94ez8hg2+jvncE3ZEhisra4ujuT8vh0DS/NZ2JQrMMW6A4KXD6aOj1CdSb7/j21W0zoFowUZfxW4txq4cmAii0UuUMCzsLY2rDGziMCkNaVHR4KvDo6WlQnM7r3+MbSXhAJW8Wonnc/My7sN+NEddsYka/d3hLjK+0mzUkJ0oo1BldqYlQkzu+kbW89NMLRFWnav4hWUR5vIoRdLwQ/3gQkSCZdO70ZA4qD7Axkqwm12fLxfqzHfay/cfXpEwZTzcr853Pr7OdyaWbxT5vHS6VxJwpYLx8cxIJufLxNWX0OeB13NNv/VAaHh1uqLDAB9SaCwdj7vxpsCwjXyR/QAkbk84bvRIbxJlYNvFlDKP+9nwcOPdrs/bVfpwf1SuQd9S0LAYmvdzjjf87ZnzGndSlY77tQf8223cHxgC/zPheBIdj3HeB4VuCxEp6eEHFwUDfxW6HND6y3j4c09G6x2IyxvdmhmS4nbsmae4VzJt3353WF6kt1eE+mmhUb4Kgtp1lxMMu3b59CzKZE+5w5ehN++wdS4Nv+q7v7jM2/Y2OP8eFicL7S6HqlzNbftoVYUNlcJ3OSRx2G+6FwhXfMjk1/sa0rxPl9pM9g/doWERDhETn6jqRxHxYWZiBJruW6m+ed5eIEwr8ThYZsjdLbBVHaHBu10QsmePp2fxnSmAvtD7Vwm/Ax/jVt9ua6zQlzXYz6xyHXcX6idb71lHjONvirv8y3ZS1eHsD21CKMTEYrXtBOXhralLjrTTbYv/mFzNO8kHmjBh8lZa8U2d3xUDAH74+/8/pvhVJ225GJ2vLxp9lvAAaH/x5O5e6YrJzKGxshJltnfXnokBAAQ+KAj/2CupUK5arw0BERMckOJiLjEyijLgOSrXA1+O0HiABTSusnV8ut7jf4ypdxPU9byQCjBI+D2BPCCJt8xrXLu9H7lTqwhRaCQTbKzfrz32UiKUF9kVKRJ+hsB/7hPtFxX/9mqppeJn+CUpUYraMOdPiaTjdS/N3FxG1QmPT25x04ijlJKQTBYkgzbWE2g+/2qsHkmIl4s8MjTG7/O8c/7H96+QynO6+HSdXOYYCZdVdZbS5vX+8zMOpiE5L7BoyGQK7w126Vt96H0jRQ0t+zdaIGu5sdMPCZP1Dbxw095HW6XQnctJ4XvuYfqyxpPvE43m5ksRTEltTt235zEbAb4til6HpbIrPV2AzoFfE2NfJJ2aI7KuXOT+5BinPCP/LP6xZUypjLV9T9hwAlTQUxwtj05Mmm5xPUwuVxkgFLgiJxO8OrgOjij/+Grraapq6sqY0FYHyRRS7AEGyskHkVA3+defOQCDCJnIFDfvp9sKQuTTfSCbljqeWhpKYmzuJzECQU6aotSdJoGTyfH6v+fIN/9Yxj/8rckuHnGEpyuRNbviMA7R91ykjqywnda/uFMupOmdn7W89zyaSc2duhwOxtiBVtITREpoyAu+zfPvEZkT0ilRiSDlSNZ/vRiZPm44KaTthaN6rEGINnWR+MWWIttbgEtUEdUwGKH9maa3v/7k8w5+wkduR7qq6p8N1XRf/QsJZMWOHnMZrxbaG52uJhJ/S1KHq9vlD7gvVkOt9AyVEmlphzFFwlEBy7I1BuCo+kmk+NcNvsq1b4ZBtbc6Ksvt403kYhnl7bCmLBox0X0pWp/Nkz4aKZmXppqjSVz5YbSksDJS31xqZWXfuUlnNwgY/eEPOypMfYJ9t7r3LUiub/3B5jbMVdu+86K0sFPa9Eh2PurJ9U+YqTWnPo8fFb8uU+OnkG6Emxx8fse32OszP/02i93gL/NR24UyBPx/HS3N6jwHS2WH520JZxp58FGIrR7pJS8m5TpNx3JVVSj0WbPVu0UVM8gm1s80xBKNBbbOE3BzVWjvTZV27l3/XNr7vRwnfIbkTLXB8Rtu7eZ5uR9fv6p3RpGwWOzEdKz0cKS5MT2aw/TeZOoCnZT7Ij8Kgcd732wO1r4EHdE+z39RYOH6ZgdbuuF3u/2sj1cucRxDIGPYtEbCpYdLStxbgPFpOJ8UbLicyUIJP7mc9jnK/Vl0/bnloLHz9XCWUXZTYRTaAeExJht8sNIuPh8lzla7kuJp8ZbZ3uKm83DmZgWV16jK4Xptb1Fdupnu6+1S6O+4YSFmHI4V3qvizpLGOGPXtzJ9rX7t1T3mK15M5mZFt+N6lh7nCUyi+/CMU7o70Tmj09deoPaNLvZB3vKlaNUFbZasEQJc+HFjiRpkG+YfFQhzeHr9BbsH64Kr88WUPcVCqkKru7yVJpkDG9yg6Dpnwa7409omc211yqKIZ67MY4U5V9Zla4cQfkIGUWLCJs3tpChp+/dGdlfqErC/tglJ2b6N7msX6JYUpAxYAN2LWDn5GN+k/Vw4KD3SCu99TVy622PU1DWnt+KeyRJ8U1NR5bptTL1JqGjFUPJvdtF460ucy5MWf4yMykkiqkoGn/Xo4f6KjMom6gu29S7hHzGptUMrVVWQJgI3gw18iYRHA1Uwykp4eb7FvB60jLZGiFGCixi1Lphlc9Ck6y5kg0b/+pYdqirBwSmMLuyKr6wx0FeZAEZ/vrsgJ+gw9aRNqP+Limh2taKyOaN58y390ZT9yfHMOcdNML30ML2+35n1Ea2TzbkjRSMaQrYeNuQ0E6b/y4epQR7+QA0ZkOyOBjuP5Zw6J2QB/yNO182nZhGSz9eu/UuocP7ZXYBK7qiIjytcTDSX0abWJbPSebOXdSUcS3jl8tgH9FGbb2ccaVxn38+vYdxdjmc21229+d8OxzOeopWcSef7p3V0ijL+GFITY4X3zKQNEGk2XvmRdFFfkwfsLxyxuhi9HvA2ukhJ2hiJWYGJpzr3o9pDzjpMjXxkqHjGjTSJJfhTdHW0BIOajENisK3GpGTD+FP9wrylWRKgrd70dB8In19+M4+kQu5xw9hn/HBxMfu0hoyeXp7JxJJon1Eh84GpRCVB56PRoOyoypCz1L9odJbc0mUNrQW2bsT1zMXkASGKKKrTk7/YdpccyUu7gobnOdxyV/s4bdbp46UeAmAic6SURFXRwG2Kju0mszSPQ7hJ6LZGr6BGSA7ivtPvn2n1WrwvxCbERvtK1K49JRw1ipsjQLtlUKmtxSAERpzQv0oQDWlJzk0Pc91DNBjtqM7nNPFBWm2d5cHKTVBRfjZnO0X48WZHzJ4rR72xvpeeq3KtOq+4Pn3p+FM652JNcJK+hpKttQ9bigy7cF/JiXC/vJ6XJOi1pcwsR6/4WnnRmuss18Vpu11Qq53DKLTnNl661BeddMZ8uBJm5lbCerht3LJRTXV+orPANKGo9qpYaBCwEuwPa7s//n6UMU6pTcbrsbHCj64SEab46DfHyaOJ71ezjRfnUd96x/7Xugrn9U8ZZ+2nwP6ASZOHloqn6HxnS6t1FBS0jtNH+mC0k1Gtn145fG+HGFIKcMOHGNy1yRnE/TT6bHs9g2ydTM/773cS0rkyK7Nzs3bjKbfI5PVNkRkroDHUikPP8usXJkb9Ok+upMyvZojzmYCN1uKsvX3+10QpKl8vl088RgpKPuwwTRY4/72wl44mZqnmWM2VFUBD6mL0Q34Yxe7HOFomueuFOseCpQI01suCULt6UfNO/gEIH2L+76hDEXzTVwaiyNcDR2XLkpL6ERU1MyZ6Lmt2CEg3MRXL562diV+pSk+aea9h4wkS6yrj+qB4yMZcHW6QIOKU8u2rxEccWnS1QSXggLcLfsjPr/6cIe9mHlJSL1ps0G31LHM74zP7ysr8FRf3EIPEDeSnVdDHZzXnpMGjRe3okbw+QR7ApcccajsoPAGlBf9eQ0SRX5kMlvcTIn5S1Th+1RNk3q2W/mHX2lxzRORvnoOBtISeYD0F+71mNMmi0S7P+VdpVQfYAozaNfwhJhstVCRgXt5oQ5shsaVXOtycz2JgwASw9vMfgUDP3xQNADD6xiwE1JMeNOQe+NBY9Ywp7OdL1gT3eLG0JwX7vaVk8BuyBDMAW8aNJSQO5z1loZ2zM/5bVkubCI0CLIQykUuz76GqOBMWHMOgZw3RM70R29oZMe8TyjXPcF3YMpPKCrb0Qc69PUJn50jPB7T++5LCdfKzyUgoD0JoLI/M1wFFz2hIpC8dOpriKq8sFuGh+yHtHtxM7U5JH7Wnc64E9s9OqSFD4Yd6u7vMI30/rnxzB3tcmEcEuZQRQBsGFNJ3mVZf84dje3iZFk6PPVQat1Wajx7Tkag/pVgcBHa6oJZIWq38HkZVNAlvV6ZRs2XJyAI+p5SV0vHd/8JyDU8iGjcJaX/+Dh5mORccIg88MK0s7iLDsWDjI4yxmlk60or8Y8GaKiOWt/iXAbVNoEdEqUSDLnYgP25DoFMAtOvZqXQBQUjU8sb4afcWsBVCGn1/RmzXoEYouxd2BIyUs6+HaNYN2phtkGDVuDZOjd0oDwirQilJ5gWm9eTklM/GGC6LobCWT9wrCUwdosEVqO6qglW0WCy0PXtxlUqoZHA/EGOWxwzrjOUtN+o3undu4ygLCl50Rwd1Xua2qY/T4OkpKSprKQr34gVyJiWoY+1URSCihaHaDpIBnWUjvw3c4McaMpO5s5YDHsQEpggjmkV3TRPAUdi9RpgZi5LUSrG/Arg0GFSsc47CFm0aMqeUSpvaUvUwyQWRJnOcUq7+KD/NG+GjlFRMF5mz48VI0VtfhQ257q/NRLHG/bwtJ5in8giftOFMGakXbm50oROoeo4L+3lQfb4hcIdnqFKlpXzVD91pmFQMaV8+FDZZQMltJlTz9zHALSH8zFa0YFSjfqUKNVdqEdP5I4wR3vavAevs3KHVbOoR0Jq6sL42WM57Oi5X+MfYLUYKcrhL6y37c2W5dVIXcaX1twwn2b4UCqvc7bUhUyzVbFB2FkWX/J/sCgUUywotddWywlt2K3reFGUZ1Vk5SRac70RPYaJF6sz6inUbzM6a3O2qVbpVqSyrjtfIrCdw+3LBuDQ5CPk/pobS/zoxVfwe3soTSkDOKvFrIGYNpVLZlWc+2sgpBNA1j+BJP6b8zU8+T/5lYPfphmg+Wh3R1wbP2kGqnItAPp1p4gB1xGu0gJaV/SuFSBD2fgO+AQ/ML2SU2oZUtTmFDyWlsx+5U5apqeUgdH4zTDoqPGcYzq5o/L06qgXLrfIsDoC723TUsphecYpuPYBP8OwRajM1LjAjx/BdQMHGsB081XMELtv+qFDFb03MDEcw8tIRUejKjvZ1KMO0fI6Wp5m+aPvqeqwiqek77LG5k5vxnjrsuSRSKBGTZRK//tULQBVlb4k5SCejk5llYUk9tsnWdaZiUz872iR7FBb/mIcp3m5GkuQwVo00UI2fzAGiFmkeqf5LteIv4ipjNWPWgCn45QITwmkbeKeI4OFk87NnTkq4n+v0i7RuxuZ9aLAz/Kpb+DQOUJnHr8X/uB0R/Vo+Mjq/DwgPnR0jqYxNoRrg97sQ7zswh1M7PaT7IZp0+jw8tWKZkUjW0zWDt1sqxjAoiNUmpAnRjqGAsXuOJQfLQiC38DS+uXfEDSKG0NiJ9YL8F+ug6uADKXnDrLWFvOrH71MOnyx90hkq8qZ7Rk4oKirsRCZ/AbVEiwmRkE4neg6qDbTlA7XKijJ22QOdzsnwk6gJUWcRotNHvmwlTpAzYRGqWRQbcnIzxR0TfU/Rzp8lTiZDYiFTdLcQc8N0d0rEwd4TNsZjppspSCLA7rMx9h4bgGFEEwpva71aHS/ubqsVk0UCFaS3wBAiYrk+KywzUFuYJ2TyKEVJFoRBmOyQVWNie001wsyluJka8SmWmJEUb1HTHAsnjDC3Zg2EUCVmOofA+iGl0D4XS5XhCKcZCsuL9YI5Khifjq5L2Mn/XDCSvHGLzqHDh+mo2ORYUWnMkeBgD51mreSyFv2QxiKZPadPdDrOBJstAEw0NpGRq801jmgYGCqM/lI2+Ztwpjnb9uLNvjx0fPtQXuyAO3+i5vqginfIXdS3NfGhv1HUVBVee15RROKDGAAlXYYODaNGD1LKpVFl6vg8YCoQp6Kq6PyBtfxcMXhXawnlPaGsKCjm7VUeRyErS1I1sSsd5GNJ/j5FBtVJFRzOdV9QSg5wQ4XSz1tkif3cqgHykVGwxwz7y0FJHh2JKcSVDhUrmGiQChAmtlIjZJCozVoldyFCAKWlNfZ5Crh2Q4fEQoGn7SstchkkReE45ln2Ip+XdPjpwAS/JrX2UaiMHCXI5tvy9s8OBXT4CuXLJ5W8SWD0P6jxA2qH5nLoaX+gSCRwzJGHzhTR9WUY+8Am6OiQNjVY540LlJaCSR+hCEC7PPetZipzmUU7ubctNHYQwA8hbylDYg+ntdWl258cn4KJjptugQXQMK4+SKfMwGjOoGCppzts4hNKKRJS9dK5gxNnOhazKfPzJHAphxfe1Ez6L7GOoDGUkrWyWUIGPJpieBTDhKfgx0QoqwOTDR6Tm25ClaqOfBcOmXWDv5k3vLWPNZ/hQ2h4khx4U+w3vZ+KOdTI89Mqkcs0I+xLEyUVhS+p4x5vZ/ukmOyAbmXjm3JkH2KWCPk+E+mskh1BY2kIlILswkR+bC8nSRTcwgxauLzsEMfbjhs1Pn4MtR0nkt1HkUD1QcrCDrotpsvJqNlSjOtA967WtSSwLLaOAbXg4poTVWRiheVTwfNJWNxZC2AjA9gDy42telrtnQ/Djlpsll8gTWkSUPVYwWow/2HMko2B9F2yzjCvfuhVQurtwpi6EuIND9jAes/icWbdNG47X5PUriFB/rAAiHA8CQCACA2N9Q9NPQFkE8qIih7NWjfXK5orqGpmOdodxvRUtqRD1aO/72EPLClu2mtsftZ+YjNqdRMV+DH3HxmcXKJIJ1Yu9SzNgZOiI8JDTQD+/rBd01Y3RbXOmstTS5BENACqrBsAQPahmByq6QMp9mGRCuvZhAXYM4gaFTD2LtXG3x3rPjcpWZO12NiEq0F3Z0JAOgpUieIshytx49koM90XBqYyZevkLtj7p16RoP5eEV1gvb7BOzwCnDsiSlSSDA+kNnokiJUZC4myXO4c6nidcjtczx1XHaSnjgAAPoTwHE3Vtmc5WXuMuE7sTvlzFp1vvhfvFQwhwJ9ZGG1QU1N0tzaBOKVKs9ZJWEtKyMMCsTVbxX3t04iMjlZi6hDgHyy+c3IXRB9JYx1rVaMhQqGoImIxX48+Y9gNG9zSxCpnip+k6nAsefzdfvII4awlVFdhCn3QCRdYvyFUWlrJksIoY0BlpFhN90sw/kPMWKy2gggzk2xBmw5N+0twmVL8dgqZqdmuD8uTfPufgXbeeHUFBRUiYpI/ACYj/TE9BUXVUVgado2blfJD1NSf/i5RYaVE/Y0qc6Dr07NtMfTMr3b5IhTZr5zxg20uN4XgNHetMV7M8vJSQQHomCGTL19IUgxMTDNMNuBh850VeAjyKPRc3JAT7su4IN8THR8rtSsjoxCNoRVUlF632wqa4Xrlpi1V6UutCfy5FOcNenjsHQ9TgbZ2jtzUFNvGyTG0CUOTSVHmPxRjsvq70BAl9quTR6Mmf4kXvL35Ap8ey5hIOOpJW7M57dbv5sNAaGLG3dEiFGacKe/sQqFhdtq9HS0dXTOYBpZ6GMMwe5qJ7oGwVPMMc3ISNSlbyrxhUFdJldwu36/GBtURdH+hKFpbHfulNzK8qDRMuxwxcKQyUry79rIDSZy1Ssew6ZS3XVq+ygBJkfLyKojvddPCC89a+xr/8AwoSqnFpSWcIhNsAQs4BUArKT/eHjxP5bkXUfVyy6lY1+uPvDpDtlSZlke/y9l/HdGsD3uleNHtP6xXq7erD0YFZOsKxK96/oRF4GW5alAldn9uNws3Rlnby0CQS//ufMeIjb2dmzK/s4Pve/e0VRtG1x9qVOPxtwlzWxwNLxRWnYMOtM04ivnES1l8nHZm8yG17YdRxtgGO0tn9c/ZaK0V92/tm9WY8l8Yy3beFDrKlv2eHr581cJiEno3qPjuK25eiNvZ7y0cYqkhuvWny3nrPrROn5kP0f3w4b21Vt1RnfOZ2HCSHhZfOaY9OZAbjMHgI1XiBtJvqZWzHJcabY+rTY79enuqNyCLQ6L5RriLO+Xbo1S33mRDKL81L2R4/wkysuZwo67w6LWb/VpXbXfSnc9K9RotVtOb25/NV1hjj5RGhIfoS/3SOxnoedYtH88Ffe3a9libZfqyHw5MtkDro5bsOEio4AnIgvv9xMUIwlkqFqFbwBniLja71uogWzOcaAFRhhxdPFtADlirzlFcxkVESum7HCtRoP8MKg6SXetrmJ4uz+vzvlO/dpXSjsdVPKld5jc/hXVI+awbhB8IGrQqcoofSyqST5lod0YOxMsh2n/uLfOlJrqgZWDUabhdW7b/EM7iVKDoSnTaIsvTCOEzqOw0Vsg+h45TK9Nud0So42wOfy/lefxmPhRBKXd9iNHKfq/dk0jTLl5WqD/L719il+SnvfSvvxfL637bqn5ScNaYyE6dTBqOGxbB09djJZLuq9/JETF4rYJOnv9ONz+MIGQMjQ1/oZWJijb9m83vUXy9iP/QiNQAYtRtrW1862aCretl9V5TKiViIRVUdL6K8vWEE2Wr2CckUHNDh81PVICD++42XnHcCNGrdcqb3NRSCaMuckYpfqiEa+wcHhnKMWspPdLqD1UKNZlKyGMm5vQXPN7BT2DNEqVnTvenYtd2g9gTRM64gp1Bb6FIwVq6x+xBqaoNJ8CvTgNwHRN6Fu8qSlAZGQdjnKx92V1ex8dN+H01/SWX/e7WPXI1mQnIerK2XBkeimw+YQUGW+3V+Xjttp9uYO7jwZnVzAlZWWfY54FLtqHmaMQyT7aNjprvqIwbOMQFnH74z9DhMGZmcbxU4b7ZLbi5KeC5P7VSfpZbdV52VcTMkWXOaarfal3H5/gO6nRZ8D+u/CjLQQUPiMy+bXnegt/eC1pcnTOoQA6Ttnzp/dvqsQ0tJGDFGEbIJUuw3Kq9FH2VODuXwRtfQHC1Lg+yerx1Z7KXwSfYkOcV0wVuxe4A9gULmicPyu7s8yOiLXZgda0yBS+2d/shkLmSwG0RyK171tu1uKxtxvQz+y5ofTxPPiMXkzEgMfA98vHJZ2K+03Stn+Ucctku1YA2L2+iDINbXzK2s0/zDjX5R/X3XOjJUmSAD6ks3Qg3hoANuIwwbEJEYui4kMiPU43SWpfunRnTjD2rr3Y9G3zzenxWg0OR2m7c7pU0PWLv+ucj6rwhbnCwcHiIBU+Qk3nqqXgcoESvgE1m+1SJ3b7JrbddAdqJxkC9BznvH8dBAXRWPsS0mW7t5rW4Sz34QeJS+/pP4Mugtd0msQACT4GCaHq/E+PuL43ZiLyFRN70dPW8ru1EKA1r6h9QAEc5wTu6r35SRx+XGvYnSIfnjm5u90locS+/zEcRr1QhWLvnDw5ePsZ/VPSvWj0ecCJnMqxBvGkh/KfLMYPHRDhRpiy1heGcZLaPS9Pbv+J83FM9YTD3qaRw9VPpX947QDb1O6iRENEYYMNYqzk7D/Xjbf0KAFgAoEpkyYkewoirOhjI57TlBUcYGfTO74DwgH0hAWiHgFzFIpUqXfHD4QyxGQ7as9l4aWJZs8i5x19fRJWwYCw4YKkAFvCa/TO/3Nf3pnBnXRcXRX9LRPzhKNqAIrhF+x9jJT4G1hV1+6bdVmsIL6IEYKPbKC8v2f5ylePu0zV5wGdLTpvfaqoOlv/Am8k1ouI5HUlHlhHzh+sh7+UBcl8MEtm7Zm29X71bNJm/3SbfxZKfslnoifq4NxW21v4TO2YrlzJ5/PIw4a4h/z65Ji+4fLEp8OG3dR+6fAS2FOQDOixVEy0sHBzq4bxzf0f3yPyE1fQQm8XKvaLwlBKWWsW6oo6e3vJ9e0QQ2dcJfjqGk1RHSqytCb19aOgp7h/QLw/170kkbVSlzgzajD3VxYv3jZP2A7V6Ho2up6Wi5MPhis/eP8OuKSu2b1m/e+6fIG0BAdHCAkBxm5HFabzwXqctk4Zp5cGgfxpyeCF7V00a6W4cUhSY/F99L2uuy40JNXFnZ8UCFy3hI9XUFXT+LqnZuORnKW2yK9Jhh5SqrAILXMpAQ9UOyWFhM2XzTpZ5Y9mlpQU/C4SxWo+c4CeA71nlFzJGghS1yunG2muDQ++Nuu4cWDkEwE+NnVya2hKhvBj++pCURREvRXkxsniVQ9FRo/Q6c9hWBdLtWprrGRYvcDsvEI9552/tlzbcqer4Ng+mh8aq/wQdV6co/FS13BYura42//rN/ssVZl4ImgEAwIcyT85NzGUloSNDdcUR6jhpLI5u9s8y1GCKCEOm3xV4rXW6jkuBveWq0LqH4vsBGsCHADoO5Y9gAMaq6/SBtE82XITRREE3PN+3FxpVBbJ3vGd6IOwky4Cnz+t2n4wZeBkeFh42bD1LRPMV6tWPRXHTcTJWKig9oMj38kUHHmD7jiK/qMwV0VBPhL/j5KScQXQAABaKgwrQGhOT7ZgXXN0gCvoN5Y8GjeWvq/HLyicNgQqw8T93nVPNZjQisD1FJpmUlKACumwRJTYk/w3XQb6hAxgDaHje63bYd+d+p+yLUAJsCv8JLREIlJGTvf/y638BPsUDQBaaCKh6otT/1AEtCP2x869ewEQIbKbKa592KmVIM7ur71XGe6DsBxFh/Tv6/u/0MeYdxF8jYCTwPVG8JXqn1hZYq9/egggEjrP/C6PfiU/QU4HRfPPGXRZepyvt0VCciIB7mpn/IZMOPT09v8uORobWaJd7+ggw3vOyfs3AoMKMNSXqE09smroBZxohYqC5cwFCNN75bzfXouBWiPeI5VCuJ7+blPRqm+u+b11mYWNSdOt1nrteUU+9N+li+x2A+vX5tNVOl2f0wXgy7e0Os739ZW4wmv/7VeSbX5PHIv8K1qeON8jTWbMyFZaiVtH0DakbN7WQsDBnlaYMEjDVPu11o2b78LffVuyTmUxrJNaMQl/F4IK0+PNZYKNO5VHG3chS3Vn29u+JmA0m3Skvt2OvcV3lQGiY+8P4ojXnEw/4N04gHSsfk9tKcmzjikuGENM+DfAlvZBLQkTk/lcN9peM5A9341vcc+v39yjHXHY5Pfb8fmuN7uPaRbwO5+eKXq0eryf1USQLcJcvJ+v8z+vzv2MG8ydjMWNjY3m9XVJuuiIAIJBdcJG+h/HDEPj3/cEqV4vL0f0l8ZlDmkoBstfTzT4zMUe6/owr13pCrGcYiBgPjwgbd7ZTv8pS2T4sHMznrV02K5vKGvn3HTxrNj5HG39mXffZp/SSJp28uPrz1j7HQr24K3UZ8jPvfoFgCSUQ/jrDazhyJVZYSnpYTN8Rhh9DtkhXEvRSq9hdKJOJQ2Dwpvjm+zatv/88OI5NjP2uoHTIbvIkZTqntLBwCOr9azhGBt5fmxA1GRmX/fqZFDbIQczvrp+GbzmUykX8AwWUlBQUlH95qD6vcG3LvcY4s6nHcb2dbXODnnuZUzhpXvSAVHatu8Ed7V4O2Kv8Wun138qAzRctZeseD5pzZI1KME/Bo8tNnrkUlPHY2083p57TaPNO4jT7bQgOrZNj1hIB6CHS2IUrDrbRdrq0NbZPlY1rL7/4IYPm+i/nd2Gzkb6KTPHtd7f0r69+v1+vh8/k87NMGFUVNcG+/Zlnfo+2R6sYeDh4HJzaio6Day8I6y/nV+/yCc/51AvS8jj26svZdchVFYlYanLfWe7XR6mQD3xP6LVpBnJQh3LEs3NrrpV9vsOCawJfjA8bfN3bw4fwOBwkrb/5HD3MPxzK83l1KpVk9+xVLJP6XGt2zBRXVno+p6gf0EcyVre1bR1cYKuYrHss8+7iJrAHJV7t5GF81e61WPtBjcF/8R0/EhEXVv77k1XdkaQnXJD1nH1u8flAPPPkUGt6v1ENDh7udOXzBkh/lf84pW9vkJl2pcZ6vfyzns/ZNrOm9GSO6L6Mi8p405tjpNjwz6L8+t+3iHCoS9GqqrMrPXj7Q0tA173B8s43TWEo+/6x9vc1Uka05hTVjPuHhyz3zK24OF3vO9BVd5ULXYmaNVFaxSbUil19iP917+c3d5Nx+Neb6+3b6UpDYYQppEIe6eyrrVZIW8qi1YV0UpXcr+iClr9cWe3jvo/D6XCyPlzU3Beh4hDzBqeroPm1QmD8oglzGw6yqPH640Or/J2dbm/BF6EJqyotziQ6hznXb56Pdw8gjuehoYIrdIjO3fY8qfO+CIjxoahGx2UNLS7994Ds4OBg0azceHXf5Bpvq7LJ6NjovpPQO6eeLTPST6WWjeJtT5x3ca4yphUCs7J2L3c2mjcP4m8F8RapTY5Xbh2/QkOjWl6Xyr7U2DykTi82J6ESNjkNroRAWsMXb3vPnHVPwBjrnhmcZKqUjzc1fMWhyHn2oPuEp4PLmrwSVpHQM9DjqgW7bBrQdDWMv9kLKcHuPeBdm+Pqwy3ROl+vef3IrxPRM5kyeKaWXYmLr5d3r3FL+SeBE+FqwWO/LJF7l2aPuYCjt3tl47Yazef8Vd/FQxDaXw6Tmlcw9rlQ7o4W2+m53uL4QXul4jsPRWbcY3Ubd2fTwMIJF+SA49fVnp8BR0wrR5OKvOa3SSoc5g0ar9YvUdaClW1vmZYrDRk+L7B2Q09ZPr3UWg71DivjpSrbjisnK/J5S6h3h8lidIY+drxtT/pL6KstboWhLnz1FodhwWxcjoBGjNOKYJHPCVevOiMF9pk+GU/6H79nkyZl5znvrbor3RL4DWZ7aE/K7w/IZpGte027wjzeFPZcYKe8PW3x0E03H4aGXozYXtTU3C1oPQ/E5vXrjglrupx3+eWJoZo26KfGer4ipwyjYZGaV+3ZL9W+5Ml37h1JUgajFYLuIDw9vjNgZyJseGBNu8tMddpn+Z01yJq7/5vFhj/fNXPjKzP/3bcETXV97qinA5O5w+Dwo+kyHlsBqyWvl4Ki5i+fPzaQc9Q6Suftfr/qEZ7JFwPNd9QrF6UsH2yksG9KMfk2/anMzxI+Fqii79P1emt3d8KePj6eyyGnYxIM+chRufb1sJTwRry3M62hdo+WvirbjEXK5TTObd9WuSn0CYPEFFpYnCMDlfdxgndlmfdpvCGag0u9kOqzw/ItGD9r6wfvLNW9lJVzdGIfe4ZqiT5dVZde+1qDMcasGW3sB3w2D4XOQnxpxph6kk8t9sA7t9PgUbR9y0eAHcKStkAuJRnP5+hFoERfxCfIK36J9i/5aCK+ZOn7xaWtA0SmL4zWW60qvXvaAL9nT8h45+j2VFI04Wjq+/0aIf07MZGLRduhun1kyD0v488u/CZ91BnocvdkfU/5RwtecdBPrDe7evNAaXF0Y6E4nfUHRQ2Xhlgq9p6O+WL4rtEPG0U7hTtci4lxyQT91JdHaXs20ih7WO+HsonldyNN79JqGoytCNLTWdqJjSew10ezSt3GWm1128TSB92xqVMTTXRyce26uKE7Y2Todz73vUV2mg0t3dw+Ksi4UCUVFxcb/RBhRNPJze4yfGtgV1fazNQBAQcaS8H3FpYDpmqrDcZ3qxjf5TJiuRdvladUrd92sXAe7j9VFbpKHQ9Qh4VLpSaP7kKtoNc39ss/X8wrMbHsBof6hGNnIaIjb2Gt/BHcL135M2ozWqvzI2xvYACxf/HXH4vajgp9OQtfCTLrt9Xnwf111mVFOVue3wPAeOFTmBleafPCcm6qm2GuVBnZERq+VrW+Pj/08V34nI0eaq+bA06vHWoSZZ6JTuTm9LGTOdvqKLtsDlLWJn7suK7HTyXAm0W9mEtkb0cB8yidH+umNNuLtgTltWfurr4YYTl+NgnGLIp6dvZRZ6t12i9Ft9ERNPO6gpGY0idpSyYNVWIGBmQvjKXVc9zXaOw6aKWvcu27fet7TNl9ZZdSxyyLP4KnK5bdmXV85AIxQBaHN8A54AyHBMlPnSULVuv6OeQQipLF1Ug5iycHpCOorc8t8fQprgY/XlqJThf15x2WWzzrm7pN1TLY3pg7eBcboPtmj08Ya7ArgTyXBaErUs/HxvlravHbTZ6ARphTOrLJRVp3KQmep+Djys2i4V1Wq6t3aSR9yKXBrlY5LYZTHIY3RQaEDRpCQK41FeqkweJDt6HIeT2WV1a/rSGON6dQLj2/vf5F56Yx/3dsY8E5R6Xsqx7f5letE87xzJ3exykhI4OT9CsqzGNjzfL5+o7/MU5KRmplKn1urOFP0jBeSHDqSLx5k8g/L2fvKyvmR5cmklyBPOBA8MFOy6iEj8/JYkHGUKm+1tUY1X0Dped2e3A9ypZR7peRCU/emzBncM31423ifVNd2cXf6eiJcFCre2c7ZsIYcTJAYZ7M9YPTP33wExvrVYp3/AyO0rBh1iC5q+JpjuO24V3q1BEqms4AGssqe5Otf9rYm5xSGK496mNcLokOwZoZn2e5OaEd7XOyxl757r8c4IYbs8esY1WbUS3T9nj5IURqpOvV92D32+cbAh7fJNKqRfBg4M08KZ9zapz6ujEOLuHrJYr8CY9Hfn25zdVcBgrei2+eMKoFLdf4q+hRmUHF9Pm+A9EyGdINYbKXe1lpqfQwffHN2d0DCpfd2phNXkhV6y3dHkpUVvUZeCwjbcmaMgRD8/JOyswaIS/xI91i59OFOyRvkpJpEwtHpWnzSUX5ZKXEs5vl8vJ0lAZzUzZhmFIcNeOpn2KJ8uwdcGFHr8iTu73+KLgpY6nffO6lpl52h7zc9q8nVxgUZAwwsdrtDUkHo75DUhXKnHaZ0QphhLs3W4gQE0EEIYcOXYJDXbNnPftMbXmL1Sk8k+NNgjFJEVeidtrGGNQKX32Wvwgcci+AifcmcbA8JWo+y9HlMF2tSA3j06FdaDnbgvWcijs6BorvO4Y153vGafc9yxsPQT+Uf8li6tz1GBTq5ONNwWevEcQ6amUqjnRcSHa2cnrPLa/nnVWKt2YdG12G3vi+43a6XDZLtxvGlXWPCdvMT89lpLSPn7jdjKZ+Hz67HOVmJ8owZbgCQ6wZcvekkHFJn8/KSM3GDfeV9RS5nVaoXm3fOtpTkx8qeexfut3Cqi0O+a+3ipRTptrT2o8HDrEo1nzfAezKyNWjW9eojiTur9B5nQ6DSadSr7Wnifgo0tF0R54stysLx6na8tLZo7k369OoAiNDoZeJUDznfYAd6dJ4djD4zY6Oga4QFjwM3nAaM/481SzizOOXjtpp8oELmF3YALlp5LPw2js/r9a2a4EILi8oR1sbBSro867TDyMho2bXVeNneV4X2fMhuRVLI2kqOkoGnVKgHuXuiZM2iUDtHY/zN5kMCPSHzoA4n9LeHOcLvx4f1r0ADqZynTqVtY6mo3m/3k5hyo7Ef8C/WsUn/aabCrT8m/Dmuw2XdKWsKSbKeNrBzO+5T372kQp636/SBzIoDmmyrTUOkVIxobLl4ptqBdU3zayUt/htm0GisH5X/O3WXs/0fIVp8v0wa9XmtB/xby+I3Z0PkYyDe8SCWq8YreLGiu3j1ODuWc4xZ11T04Wsox2F5kKz6bzF69/ua+IsvK9eNkd0wGpVKgNAGpEaPG7v1siaPH6vO7Q5Chd4XQ0NGVfxI1GUKlLE+b7ipMp3sPoYV/yUWlrKSPtxeWpwxahibKPq952Ms2M4AobZQl2jIBLSWpsbkjWmloSdnqGsrq2LCSxHFdjgu4T198udcGtbcO5Z533MUnsKvscRYI/Npij/QCFBG78a/9+fG32lywUrzhXccg6hMzGMBsueDBgyVRyshmNIQAsGkfA3PAnl1HkAPfcr46DGlWhxoroRlkjJP3bpBaWVQf/7EG0Q3UfYSGil+25dNhR9UKhZ/6Z3UEUlX689UZrYFV5VlZGagSRuQbWCKIEpVqL5hT5pONm+xejZdCXjYGkRLGiLBIXkI+yk9GObo80h5199EnD0wMkSOAFKki7h/vG1vXC2uxXq36Zh/8c/LFkLVXD8qxfwv9/T5PrBI+5obDkwJVR6WCntjswB0DSgKwJ1uN69BMKwZENBK1DdowOn6Jr8eOnF/LNVr7GYrDekyNt2o/DNMsSk2Xv86fL3Cuv00UuqLuHjX2RjwaBQXR8jYWqWnKk/GTvbj4/UP6U1vANQl+EJ1SyWQAKlk8lvC0pcoLpHiu+FJJPjRfOD0NtD7UTAuaKI805LD4GYLIzGRcj41Ft1YbAQZmuTIkHhfIdyS5X6HOoRVae3jsI6DveV5kB1+m2S4erkGMwURGbV2plu2IrpiLKVHDjRqava6pD2+AZBPU058Q5KmjN4sHCcjcsggt/PPW+jz7PZMugsqkSJfTDYEwt2HZxnK39achZ4tBU+xR+2HsGDZ1JsAG2U1RZVYWR+W8h6iPqBvM1WR892hYZKJJjzqJJz2On+UwTWuwMuugX+n1dQ0vMzls7hw18wCUm7tdAIGyz5Ug3TClbhqaz+3DvBoUOuvqYutKKUtfQMH/T6QJ1O3OGrUhJlzG/avIDw1Xwd1Amu2BUN/NvcmZkYKyun4XA1P/fV32KQd7d077PaOIPH8QYvtabDO1VSFc7cYWwLzM2TpvGMOzZCOMDa0YcETQGcM+PH1inMAsGuWfamC3tWWVCWty0tYcCPqxC6Uvbx1WKzH+oalql1k1xSGgHZ/ip6xzCEUIQNmj7U3Q0CPKgSVhmeh2O3zY1t5n8aWoAVE9I/TVvZrUiWXFJz5KxzMh1obAaqGTewCRvglgwFlpxkiibzFqw+0R00froTUNZ4ILbf1eeI9T7E+GSUaVxTDbrNXrBq4HgK4sPDfP/ke4JhUCEJfD7HExg1VX5j+VQiiq/q2agNAk4Y+00wfQXLCw/73wIrHdTiGbZl2uV2a4cB6VDOxX6lZMsIfLul5xsZtMjhHEEHJGTYlmmX260dBqRaDXpHW0Lg26397VZjzRnWJrBn26V2ud3a23VIOoPFgDPpFqHtRltPIRMxQarVtJ9uBmNdnnrvW0xfLlJG+HW9Txrei3mTZzcddQ2WPvsi/zbB9q+la1f29n9Y8yHDtpjAM2zLtLcaUjvbPW1MyFtP3o72rCF7OUUjSli0per9b+ly1zBvEvKmQ4Ztjfa39fA8JIC2ZtFXOb7VnfhOc+JHiwUtV3Cxw/OQzi8mVHLHZcH8W43eUlhhzMjXH8jSNT3P3pPaU4Vn+5OvGRTQPVFBiQVba9Ji5X1SFI5/pVptPpKt239KW6u1NLbYqjpTTqnx30NqDJP1iBsuCewYa79VpcXCympMeWWG7Se01Q73mW44T3aJgXYBf1uBYH/xzCtDKJFXZvxrW83DE0Id/4TZzE4XGw6e1mY0ebsjQ+5KP1OBufNjYmm7vU1Zm0GG9V0ISOcXoaKDTNVw+t+76p7/uaSJeajMmrOx+t0F5dzbEd386RCnxPYTmqFdlZOHBTVcJh24XyyvmL22uonF5pYaX59TuiMdg2Vb67LeAaN7+jlNrNGYH/ii6OBpXRPz0C545qfiw2esw5yC/MXcPtp3Svf3rlqXhwrZf0r38q8lZ0oa7TCpLjgYaXlV3/lZiyyCQSsgw/ouNNmdX2m16Zf11fxr5d467n4BdLCO6O5cVFGJQ/OsO6im/kaJmN1+qeqyXi7Oebcf19JsdbZzK6OZUXr9ITUl/OSiJ68LG97NxWLpNO1ojt5sYQkR0nemR4UFYt+11vqDdfxunbOhOj3PFmD8xE9e7+JWoUt21s7ZWEPVHUrTLnj+pvCG8+iNFloU1bG4txSi6Cv55dYg1DdV8frUyKbXp6QwR7f7eWPlCQatgAzru1BDOr/CCtN7C60nTVHBkuIq67WZ1Izz2m3W09hLe/lvPnrOlfCniwzczPw8Q7oo6dh1WuaqfXX0uqJ/QIBSYjRZuK88cHXIA1dZG38GdVZuOWZdrN54drGvzymjBGWYZ24MCwsS3zkm+OMlFQxaYeE2653xqBgKDZRQKUbppa8kJEdK+6YoApSiOu05zSxzN1ZzVSJunp5JCupSplLMcR46X6ZdSftoaBfrIz53pms+/7vyw0WidW8lUpzrnaIQiaztfk3QqmvYnleV3R+Ux45i0CLIsL4LQdstVL58fn/0d7PsD33JLLA3NEc2/rwZfp7YMHej/vH6K92o4s8lThXquSKvdwfFNQOtrQebj9mzU1pce35OV9ugk9b7rgxZ+UbiqB72M9xsWwWIwkZSRKO39+fnSY126xEAtAeziqxfkYpZdIhtzzqMjbp87KgXnprl9BXt0S+0mXMYtBQyrI9CQHLLNw/HjOzhJxLbCxJqmeESysaHXfLz+Mnd3ci6+q8opPbFGk3sp7XWEVmhgeJLbM0C/B0VqS+dQevMuDzkoWtCohwKKTr55RJ+ikb3LD+Pv8LdQbeG+nseKV0dDDPvnvrjVx8qlef0mevPLFbv/z+LCc/aaAlkWB+FJrtWEYmacR2AwWQ5nqufv6lm23H7SRP3ZVOTd2ijNh86xLslKo7lWMsmOvPipp8pwUPqvMj9/arVW6iL4p+9db+ssw/m5g+KRh835zCda8G7bNSwxfN+uOOeR4tLSvmPjGX763a96N/vBbHC88/ZuzghwwocAlLb+WxZBdeizVH5iUMCrOfmZTXnuWcodWbsztDSOddlg/wfnWgvm5buwJOBBKFabb76tRzHxw7F1bf5FFc2426wXTp1XL7w57sfePLg4WP8RHNdbt2O5/z7PS8JSmHQtpBh2147DEiBSlGtVoij/h0P7jfviJg4OJBL01lYY1/pmSz//am4htMXba/1+ChS2m6s1aTJyXyDhygggHmOR1bPG6ipp7zWfrzFhEpWvZHIf3Qgq3n7KCI87M9fv3ns2VeXr1zHT7QYqut2v+LX81FZ5EDWIoLddBxk2JYR+G5tmXYYkMKDJLVan7k9Vmm16ae1lW7OTCfjBRXGBVtq5m6qYZ5G2421mmra7aEqT8YhXniQjzXBz99cw/eTu08ul33x0duffPH9R599e3aq2aA+8L6y4xRFyg2s+QS+6ZBhW8YjGVZoRLUar7RsFpeWr9m8m0tPGDMkNircnW9VVNdlZBdRIjEmTBXgx1rkpd8q1x4Q+kPJBGhsH783p4awFqmu0+QUWgfCdkqKdhmQDmfmqrV6pULWMSGKtcjpYuOt75ewdoGii7HUnjvGjxn17WfvNpxn1dqNs558Sac/52RcGjXEr8cskbh555FznorsENXCU8+TucVancFfKe+Zxt1G1fnmqnZduwa36OaqDBm2pbyaYRsqKC5btm4Hlx43YmBUhFf6NdvhwI9LOisYNN/oHoLeblSkxoS0w1PCxlw+dtTCOd+Gh51zIyJj8Q5qvjMbmnG6nRwpbXE0ahvIsC0j8AzbMu0wII3qqWiXrateFaAUXdJF6Mf3NYMurvu89ejWZfnCnzunpTpONNecqtvxnKkuz82FjOvbwpaGxlDXoLxXT+4l7t5dl5pGL5aUxFoKGbYFfCLDtkA77EMK8hPfPDLw+9Web7Rtx24ZGRjoJ/Szkykj/Odvrqu5mJ7nFh0VuXjeDw889vy/m7bxEy26srpdL/j1fEwW0a/pr1NBf/MID0dxWcfUiHff5tLUxp5d38bOWgoZtgV8IsO2gNB+kmdOlCgT4pzLfXS2dYvHii0vbnaVn3jKCK+MmBAyPz/lj199eP+MO86ZatKpD7yrO7O06e9SQR/k3WILGfYC8JUM2wLCCkhSiX19zKZWDQOlTPjSlBARjnA30CZ/9eaQVp5tmer3F78Hnf+KbbrJ1NrRvbdfGtAz6aK7BYtIJHruyYc+fuc1ieRsL5qIakqZv6kPf2oxu74sZkCa/I5LWxu/uV0maWS3IsO2PY9kWKPR3szQWIa9UIS1NjKpPb8Zzc24otCl0T2Vj0xQMTgfKghG9lCy1jHWX7wuk7ked8DtWaOptaN7lTLRu9NDE8IvotENvOuuvXL+z1+qVOc8BMFYtEW993WLwfmiy9QY6Tt3hrX+iaJGo3WXyaWu2/aRYduehzOsVFhZSWA1JP74Nnmgn+CWkQGfzgxT+eO8y7XwIPG3D4Vf2d8Dnd78/tIuWFjz6+/cy1RUxM/AHfcWCzOZW1tJCg0U//JE5Ng+Hu6r9wkD+vVevuDnjinJjhNNVem1O583qwv5KRMH+/30SGRAqxvBTPV7q7FiCxm2LXkww+qNCEhuoPojt4E0Ws9cHTUwTTHv6ahrBl2MhVfTrh7g/+sTkT2TPdP8pdVaL5cRV1Wpf/6t5re53MtUVMzP4F9/51CtTs9ajepJb04NeW96WFTwRVdVSoiPXTL/x+FDBzlOtGhLKCYZK47SBqHN8vzkEJknhitpdPZs6O/nekAXZVg5Mmyb8GyGrVNb77NH+04isCY7wY2yC1UFFJdXq7U6g9HkkegdEiB+6aaQm4cHbE/XHTljyCkzllabHZ9RfZFQ+YsjVOLEcGmPZNnQzopOcW49OsEdBqNRbQszfocPNjZPqMo/yzZQuapGHeDnmeGqI7orBqRFbj6qPXjGkJFnKKo0FVa2tuHIJwQE+P/y3Sevvf3hz7//eXaqSaPZ9+ZtVz09ovvVzEOq6+yPBQoJarQLPaQ+wxqNJikyrOd4NcNyTXbBQYK7jkJwAYkOfTq+KVFeXRcd5rE2ZdqdHtyj4Kisqo5LKI8fdZxu0Z19dAKdivkr5WqtvqpWExUe7KmuVD+5aHxfv/F9feyEetYTynUbWGuIxeI3XnqqV/euz77yttlsL6wtFvMbb72TmZnx/FOzaAbWOtQKV1ljvYECnUA0sb/4DFuGDOsj+AyLgHR+qgA/qkhSE2dZZU14cIBUcjF2X/sQOtcqr7I9d7W8THniuONHpqpqx7dRYarT+aVmi6W0siYmPJhBq910w4TExLh7Hnyqtu7sE05/n7fwVNaZTz9409+/VcVNSUWNxfZsjKhzw4xu3/66xUvFQUH0EgUFSYOCgmq12rDIMlF8eHCg0EZtgRNbhrUGJGp/ClMJ7iIKwR09YrEoIdp6kR3lBcoSDITNVmxZE8ErV4jOfTq3uarK8S2VawpbzwblB6PxomhbawNDB/Vf9ufshLhYx4nbd+6Zcsd9BYXFrKWowbzCdp5Buywy9JxxffrDR7U7dqnXrKv9a3HNz79Wf/5l8Owf/XfvoOhVUlHNQNj484y4yFAmPEI8nQkPCeRLrjoNnpgpXLVqLbWsUkKu0/rt2+P0qSHrtNOUhBjuVMOSW1zBwEM6JCf+vWB2/769HCdmnc6+8bYZ+w4cZs1H5VVuUTl3ctHwFgyG02cafkWUYL31KmXYWjUyrHDR3uEyLFWPosKEOMheiAFJJBJ1TIzirpLLLijT6fGkRSGi/ZJtu2Ew7a9kk8apemSdYfdepynUpBOqsrYj0XlGXglikscEB6vm//zlpAlXOE6sqqqedu8jy1asZs2UV1yhtg2bDFVdF82VAAAPlklEQVQFhAUHOn1qPOMiIMX06c5l2NyiMq3eZ54lcVGh/ZJTWMal0xKjhXkZskAbfAP9lam25xRQl0NWXinqSUJDeyQrr4Sr+6clRoX06s4aHODUZEf9DU4TOyZG+ymsQ1crq9U5dBpuEeKT2XyRVCr95N3XX3hqluNTuk0m07MvvfnRp9+4uZ0pu+UWUp+gtUfKTymnPes0g6mg0JiX3/CLQV06cRnWZLacyS9RazwwuB88iDIs7Rez7TCIjQwJCmjtpbVeItweSDqbjou0Pu3DZDZTZzj1hDMQhtKKGtoj3EWT8VGhdB4t8vOTdenccE7qZnCaIhaJunSI5Qb0V9dqTuWV6A3oT/KYmXdP/eHLD5TKcwbWf/fTbw88+qxGc54nluoNxlO5JVV11pF1tIO6dogVNTjJqPlzYcMvSqKjREoln2GNJnNWfgkyrHBwGZa7eDkmIjgx2iuPMvIIQQ+JSYgOS46N4NJFZdUnc6zPCmNw4dD2p71QVG7vu06ODaeAxKUVffs0nF+3aw+dUztNlMskPdMSuHoSLTAzp4gfGQGtd9moYYvn/RAVGeE4cdOWHbdMu7+4pNTlV2jjF5dX047gmse5x/E1vArQotZo1q5r+HXlYPtVus4ZNhcZ9gKzZtjcczJsUoxbz0q9UIQ+RjM6XEVnamKx9UxNq7du3JzC8opqNYZptSXa2rTNactbixhbmUV7pGtKbLTD6G3/cWOYq2bpys++aDiRCrseafHcoyqpNclaGmYX0r9om/WILp06Ll/4c++e3RwnZp7MuvHWGceOZzhOpLa1ItvG588JwlQB3TvGu7wmverrby2ubrQReP0kPn1OhtUhw14Y52RYnesMK0w+8DwkVaBfn85J1NHKXX9HhVa1rVWBNrFUIpZKpLhJsJdQCWU00bFtNp97A7qoMBVVjJzKLGl8nN/I4ZqNm50WottrvWwlYNK1TtOp7a5TUjTFIMo2dGKuN5qoTOQG+kttdzSRitvtFS3ckAGviggP+/PXbx579tXlK8/WacorKm+d/sBzzzwxcPBA2q2mc4OEQi5Liglr7IHWtGfVq9Y0nK7o31cSG+M4BRn2QmlWhhUm33hAH23KDnERsREhBaWV1OXKNYbSRtebTeiBaDNS25V0tBcUcteHTdBttzQMSCJ/P1lqSmPLpAXSi+IQNXPXqO2dHEZbrmrHdSWP3Ir0vORy2Rcfvf3JF99/9Nm3/ESDwfCft96ZMuWmyZOv5ydSF3dESJDT9UaOqOm14v0PXX4UMPHahhORYYXgvBlWgHzpibG0WekopxeVXNQfbqBiy0QlF50MoP/BK0RMJJXSKa2EypfgQL9A//OMzJEmJ/lfdYV6xUp+iiQ2NuLN1yTnXrbZEBWF9KJiiwovahK0BiQ6fze329uX0VZlbeXRB2d069Jp1pMv6fRnq2Xz5/9RVJD/yktPqwIDqErU9O0V1CtXV37yGXPVyyfv1VM5ZFBjX0SGbWPNzbAC5JOPMA/yVwb54La+GATfe7d25y5zmfX6JEXfPmEvPy9y+wY2VCwK82I9j2vjo/fysaMWzvn2znsfKys/e+3Xhk1bHn+yfPY3HzcdjSxqTdV3P7iMRiI/v7BnnmRuQIYFN/lkQALBokIq9KnHy55/OWDShOCZ97D22w8kHH8u+jsnN/+8s40fM2run+eMwj94+NhV19/+09cfde2c1ti3qMU1/JUXS599sWFMCnl8ljhC0EO2wOcgIIGHUcUo4oN35N27NTFP7R8LqN3Kb/gwSVQkg1aY8eBTa//dzFqqsKhkyp0PrF02LzKi0WtTqF1ONWN69Xc/Ok70Gz3Kb+QIBuBRCEjgeU1HI3NVdfUPsylR/c33stQUaUoHWUK8NDlZHOCicU8cHi6Nj3O5HGN2trmyirm/Vr17uZxu0ekMJ9KZ21q/SuZqz9yE9Ex2bmuiEae6umb9vD+vGzHUWFgk79FdmhDfcJ7AG6/XHz+h3byVe6scOjj0iUcYgKchIEFbq1uyjE8bTmXRS9P4zAHXXBX88AMuP6r+dY520xbmtpg5P4tDQhpONxUVWZuk3Nb6VdIXNyOONiE5KYF5QsSCv0qXWXeK6q5pgVNudDkPtcSWnD5jzM0LuG5i8MwZDGO3wQvQxA9ty2CsXbKUCUszy9bGy2IR83AxXVBY/OjTr/QeOv7x516nqkzDGe68dTJrBZVINClA2VVhfxSevvGaokihCH/j1eCH7g++7x5EI/AS1JCgTanXrrPU1jFhaeYo5MZvc+TZAc1Hj2dMm/lYSan1Ds1/LVkR4O/35ivPOM3z0H3Tfp5z9kHmndJSVi+Z4zhD+dvvuF+P1J840cSnktiYgAkeez46QEOoIUGbql3wFwM3bNyyY/LtM7loxPl17sJS23h6R9FRkY6VpIzMLMdbMzSXuazc6bGKAG0JAQnajuHkKeqEaNZXPNk+5jsNTfMXLrvz3kfVaufOtZ9+nd9wZqokOb796PNvWSvojxxlABcIAhK0HVnH1Ng/54Q8+Zj18n6Ze83FHmwf85E7in/wv2+eeelNlx/9+Mt8rdb5KRJUSbrj1rMjEVpZSdIfb8aAQwDPQh8StClRQID/uDH0smg0+qPHTCWlprJyU1mZtbFI42K0XWMDrIksOalZw75FUpnr6Uo/ea+ezG0uB0bXr1KyO6sk3nWQNXJf8yeee33hkhWNfbFOrf5t/qIZd97iNP3h+6b/MmcB//bjz7+7+oox7q+S2M9PHBEuoVd4uCytIwO4QES1Gq88sKS4tHzN5t1cesKYIbFRuKIbwO7eh59ZvW4jlx4/ZtS3n73LbMFm2szHd+894DhnRHjYt5+9d/uMWfQpNyUqMmLnhmUNl/nyf95zjElffPQ2H5MAWq+guGzZuh1cetyIgVERXnnKH5rsAC68wqLiSTff7RSN0jp2WPbnT/369Jg29SZ+YnFJ6YLFyxsu4ZH775Y5tIJ+8Ok3DMDXICABtDXH0RWUpl6fCZOnZZ487TjPwP69F8/9ISY6itIzpt3iGGw+++rHhsuMjAy/ZfLZB+WdPHW6NT1JABcEAhJAW3McXXHkWPqkW+4uLatwnOHGSVf/+es3AfX3UgoPC73p+gn8p1lncv7dtK3hYqknyfEt9SQxAJ+CgARwIeXlFzoN7551/90f/PcVp9kevPecsd1ffvtzw0U5DbdLzzyFShL4FgQkAKEQi8UUip58ZGbDjxLiY68YN5p/u2P3voOHjzWcDT1J4NMQkAAEIcDf/+dvP6bGusZmuH/GnY5vv3BVSaKepFsnX8e/RU8S+BYEJIALLyI8dNHc70dcMriJefr16TF4YF/+7T+r1+fmFTScbdb9d6GSBD4KAQmgrfkpFY5vO6elLvvz505pKef94v0z7nB8+8W3sxvOg0oS+C4EJIC2NnL4ED49sH/vv+Z8FxPt1pNzLxs1LCU5kX/7x1/LysorGs6GShL4KMkLL73CvKBOrTmVnc+lO6ckBLl6GCjAxYmCSrBKRYkrxo7+7IM35XKZm18UiUQqVdDKNRu4t2azWS6TDRs60Gm2gAD/0tLyA4ftt0mtqKikSpg7NTCAxtTWadKz7HdGTk2KC/D3Y16AWwcB+JhBo67hH0uhCgrctn5JgL/zCV9xSeng0WcvXaKAtGrJ7wygpXDrIABw4b4Zt/Pp6prauX8uaThPVGTENVeO5d+mZ576Z82/DEDYvBWQLAwPOQbwiltvmhQUGMC//fr7X51m2L33wK3TH/r7n7WOE/fsPcgAPMF7xbu3ApLCoU9Vp/dKqyDAxYka6O687exTYql17q/6J1ZQKJo6Y9bk2+/btnOP07dEYpwjQstpHYpxhdxbzy3y1nKVCjmf1mj1DAA8Z/rtN3/+zdkx319+90tiQtxHn3+3Zdsul/Nfe9X4F56axQBaSuPwBC+lQsG8w2sByeFKC41WxwDAcyIjwm6ZPGnun4u5t9RFRLUil3MOGzLgqcce6N+nGU8gBGhIrXUMSHLmHV4c1BASHMQlissqGQB4lNO9vRuiULRwzne///g5ohG0XnGp/Yq30BAV8xovBqS4qAgukVtYgm4kAM9yut2qI4Qi8CwqwPOL7VcaxNcX7N7gxYAUG2Nfb4uFHck4wwDAox6aOd1pCkIReMOhE1n8Q7z4gt0bvBiQosJC+Rs0HDh6EpUkAM/q3bPblBvsV78iFIGXUNF96HgWl1YFBkSGhTCv8dadGjhn8gq37LJf/dAhIXr8iAEMADzq2IlMuVzWMSWZAXjBqk17zuQVcekRg/okxUczr/HunRqS42NUQYFc+nRu0bHMbAYAHtWtSxqiEXjJkfTTfDSi6pFXoxHx+sVyw/r3kIjtYW/b3qNlFdUMAAAEr7S8aute+y16JRLxiEG9mTeJrAHJyxEpLDR46AB7o7bJbF6ydhsfbwEAQJiy84upuObfDu3fk7+Sx0soGIk0OqPJbGFetv9I+tGM0/zbXl1SBvTqJJN667JcAABoGYPRtPdw+sH6gQykR+eUPt07MS+TUP1IqzcaTV4PSMw60C7jSPrZX6iQy/r1SOuckqBw+2EwAADgPTq9IT0rd9+RTMdB0T27pPbulsa8T0oRiYKhzmBmbeJMbsGW3YecJkaFh8THRAT4Kf2UcgQnAIC2pNUbNFqdWqPLLSwtaXBXHeo3SoqPYW1CIROLzGaLWmdkbaWmTn3waOaZvEIGAABClZwQ26d7WqB3ngzrkr9CKrJYrAHJ0haNdmdVVFYfOJaZX1TKAABASOJjInt37ejVe9Y1JBLVByS9wWwwtVGrnSO9wVhQVHImr6iyura2Ts0AAOBCCArwDw0OSoyPjouKkMkuwHAzmUQspyY7Ckgms0WrN7ELrbq2TqPVi1jbVtYAAC5WFiaiznuVwwOILxSlXGIdZWextda1fasdAAAAq2+vY/ytg+RSCQMAAGhzfACyBySpROT1mwgBAACcSywWUQCyp/mpchkqSQAA0Kbk0rNh6GxKYg1T3r35NwAAAE8mEUscWufOiUAK2TmfAQAAeAmFG7nsnBjkXCVSyhGSAADAuyjQULhxnthwPqUcN+EGAAAvchlo7NchOaFJWp3RjCuTAADAo6x1I4XUZUuc64DE0RlMbfNkCgAAuBhIJSJF4yO6mwpIzPqkJrPeeAFucwcAAO2MXCqWSZsay32egETMFotObzbjzkIAANAiYjFVjOif8wyZO39A4pjMFmrBQ1QCAAD3UQySSyX8vRjOM7OlOUGGupSMJrMJox0AAKBJ3M0W3AxFnOYFJB4Xmeir9f8DAICLl8j2H/1PLKZQ1Lw4xPt/AAAA///VSeq9AAAABklEQVQDADwUwbuZ4qvQAAAAAElFTkSuQmCCdN5jgQ==',
    'launcher_scan': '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',
    'print_dlg': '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',
    'printer': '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',
    'recap': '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',
    'save_dlg': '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',
    'scan_prog': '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',
    'scanner_open': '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'
}


def guide_image_path(name):

    base_dirs = [
        os.path.dirname(os.path.abspath(__file__)),
        getattr(sys, "_MEIPASS", ""),
        os.getcwd()
    ]

    for base in base_dirs:

        if not base:
            continue

        path = os.path.join(
            base,
            "guide_images",
            name + ".png"
        )

        if os.path.exists(path):
            return path

    # The standalone edition recreates its included screenshots on first use.
    image_data = _EMBEDDED_GUIDE_IMAGES.get(name)
    if image_data:
        try:
            embedded_dir = os.path.join(APP_DIR, "guide_images")
            os.makedirs(embedded_dir, exist_ok=True)
            embedded_path = os.path.join(embedded_dir, name + ".png")
            if not os.path.exists(embedded_path):
                raw = zlib.decompress(base64.b64decode(image_data))
                with open(embedded_path, "wb") as image_file:
                    image_file.write(raw)
            return embedded_path
        except Exception:
            return ""

    return ""


LEARNING_RESOURCES = {
    "video": "guide_video.mp4",
    "pdf": "guide.pdf"
}


def learning_resource_path(resource_key):
    filename = LEARNING_RESOURCES.get(resource_key, "")
    if not filename:
        return ""

    for base in (
        os.path.dirname(os.path.abspath(__file__)),
        getattr(sys, "_MEIPASS", ""),
        os.getcwd()
    ):
        if not base:
            continue
        candidate = os.path.join(base, filename)
        if os.path.isfile(candidate):
            return candidate

    return ""



# ============================================================
# כלי חלון
# ============================================================

def center_window(window, width, height):

    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()

    width = min(
        width,
        max(500, screen_width - 40)
    )

    height = min(
        height,
        max(400, screen_height - 80)
    )

    x = max(
        0,
        (screen_width - width) // 2
    )

    y = max(
        0,
        (screen_height - height) // 2
    )

    window.geometry(
        f"{width}x{height}+{x}+{y}"
    )


# ============================================================
# מידע על USB
# ============================================================

def get_usb_drives():

    drives = []

    if sys.platform != "win32":
        return drives

    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32

        bitmask = kernel32.GetLogicalDrives()

        for index in range(26):

            if not (
                bitmask &
                (1 << index)
            ):
                continue

            drive = chr(
                65 + index
            ) + ":\\"

            drive_type = kernel32.GetDriveTypeW(
                drive
            )

            # 2 = removable drive
            if drive_type != 2:
                continue

            volume_name = ctypes.create_unicode_buffer(261)
            filesystem_name = ctypes.create_unicode_buffer(261)

            serial_number = ctypes.c_uint(0)
            max_component_length = ctypes.c_uint(0)
            filesystem_flags = ctypes.c_uint(0)

            result = kernel32.GetVolumeInformationW(
                ctypes.c_wchar_p(drive),
                volume_name,
                260,
                ctypes.byref(serial_number),
                ctypes.byref(max_component_length),
                ctypes.byref(filesystem_flags),
                filesystem_name,
                260
            )

            if result:

                serial = format(
                    serial_number.value,
                    "08X"
                )

                label = volume_name.value.strip()

            else:
                serial = ""
                label = ""

            drives.append(
                {
                    "drive": drive,
                    "serial": serial,
                    "label": label
                }
            )

    except Exception:
        pass

    return drives


def find_configured_usb():

    wanted_serial = str(
        CONFIG.get(
            "usb_serial",
            ""
        )
    ).strip().upper()

    if not wanted_serial:
        return None

    for usb in get_usb_drives():

        if (
            usb["serial"].upper()
            == wanted_serial
        ):
            return usb

    return None


# ============================================================
# Windows scanner discovery (WIA + Plug and Play diagnostics)
# ============================================================

def _enumerate_wia_scanners():
    """Enumerate WIA scanners without letting one faulty device hide the rest."""
    if os.name != "nt":
        return [], "WIA זמין רק ב-Windows"

    try:
        import pythoncom
        import win32com.client
    except Exception as exc:
        return [], "רכיבי pywin32 אינם זמינים: " + str(exc)[:180]

    initialized = False
    try:
        pythoncom.CoInitialize()
        initialized = True
        failures = []
        last_count = None
        factories = (
            ("Dispatch", getattr(win32com.client, "Dispatch", None)),
            ("DispatchEx", getattr(win32com.client, "DispatchEx", None)),
        )
        for factory_name, factory in factories:
            if not callable(factory):
                continue
            try:
                manager = factory("WIA.DeviceManager")
                infos = manager.DeviceInfos
                count = int(infos.Count)
                last_count = count
                found = []
                item_errors = []
                for index in range(1, count + 1):
                    try:
                        info = infos.Item(index)
                        if int(info.Type) != 1:
                            continue
                        device_id = str(info.DeviceID).strip()
                        try:
                            name = str(info.Properties.Item("Name").Value).strip()
                        except Exception:
                            name = ""
                        if not name:
                            name = "סורק " + (device_id[-8:] if device_id else str(index))
                        if device_id:
                            found.append({"name": name, "id": device_id})
                    except Exception as item_exc:
                        item_errors.append(str(item_exc)[:90])

                if found:
                    return found, f"WIA: נמצאו {len(found)} התקנים מתוך {count}"
                if item_errors:
                    failures.append(
                        f"{factory_name}: {count} התקנים; שגיאות בפריטים: "
                        + "; ".join(item_errors[:2])
                    )
                else:
                    failures.append(f"{factory_name}: DeviceInfos.Count={count}, ללא סורק מסוג WIA")
            except Exception as exc:
                failures.append(f"{factory_name}: {str(exc)[:130]}")

        count_text = "לא התקבלה רשימת התקנים" if last_count is None else f"נמצאו {last_count} התקנים"
        detail = count_text
        if failures:
            detail += ". " + " | ".join(failures[:2])
        return [], detail[:350]
    except Exception as exc:
        return [], "בדיקת WIA נכשלה: " + str(exc)[:220]
    finally:
        if initialized:
            try:
                pythoncom.CoUninitialize()
            except Exception:
                pass


def _windows_scanner_hardware():
    """Best-effort Windows PnP check; diagnostic only, not a scanning backend."""
    if os.name != "nt":
        return []
    powershell = shutil.which("powershell.exe") or shutil.which("pwsh.exe")
    if not powershell:
        return []

    scripts = (
        "$ErrorActionPreference='Stop'; "
        "Get-PnpDevice -PresentOnly | "
        "Where-Object { $_.Class -in @('Image','Camera') -or "
        "$_.FriendlyName -match '(?i)scanner|scan|imaging|epson|L3250' } | "
        "ForEach-Object { $_.FriendlyName }",
        "$ErrorActionPreference='Stop'; "
        "Get-CimInstance Win32_PnPEntity | "
        "Where-Object { $_.PNPClass -in @('Image','Camera') -or "
        "$_.Name -match '(?i)scanner|scan|imaging|epson|L3250' } | "
        "ForEach-Object { $_.Name }",
    )
    for script in scripts:
        try:
            completed = subprocess.run(
                [powershell, "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", script],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
                timeout=10, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
            )
            if completed.returncode == 0:
                names = []
                for line in completed.stdout.splitlines():
                    name = line.strip()
                    if name and name not in names:
                        names.append(name)
                if names:
                    return names[:8]
        except Exception:
            pass
    return []


def _enumerate_twain_scanners(parent_window=None):
    """Enumerate TWAIN sources such as the Epson Scan 2 scanner driver."""
    if os.name != "nt":
        return [], "TWAIN זמין רק ב-Windows"
    try:
        import twain
    except Exception as exc:
        return [], "רכיב TWAIN אינו מותקן: " + str(exc)[:160]

    manager = None
    try:
        manager = twain.SourceManager(parent_window=parent_window)
        names = []
        for raw_name in manager.source_list:
            name = str(raw_name).strip()
            if name and name not in names:
                names.append(name)
        return names, (
            "TWAIN: נמצאו " + str(len(names)) + " מקורות"
            if names else "TWAIN נטען, אך לא נמצאו מקורות סריקה"
        )
    except Exception as exc:
        return [], "בדיקת TWAIN נכשלה: " + str(exc)[:200]
    finally:
        if manager is not None:
            try:
                manager.close()
            except Exception:
                pass


# ============================================================
# Scroll
# ============================================================

# Live scroll containers across the application, including embedded dialogs.
_GEMACH_SCROLLABLE_FRAMES = []


# ============================================================
# Application-wide wheel controller
# ============================================================

_GEMACH_SCROLLABLE_FRAMES = []


class _ApplicationWheelController:
    """Single dispatcher for all Tk scroll areas in the main application."""

    def __init__(self, root_widget):
        self.root = root_widget
        self._hook = None
        self._hook_callback = None
        self._user32 = None
        self._kernel32 = None
        # Low-level hook diagnostics are queued and written by Tk's event loop.
        self._wheel_diag_queue = queue.Queue(maxsize=100)
        # Precision touchpads send many sub-120 wheel deltas. Accumulate them
        # instead of turning every tiny packet into a full Canvas scroll unit.
        self._wheel_delta_remainder = 0
        try:
            self.root.after(200, self._flush_wheel_diagnostics)
        except tk.TclError:
            pass

        # One dispatcher handles all scroll areas and all in-app dialogs.
        self._bind_ids = []
        for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            try:
                bind_id = self.root.bind_all(sequence, self._dispatch, add="+")
                if bind_id:
                    self._bind_ids.append((sequence, bind_id))
            except tk.TclError:
                pass

        # Tk 9 routes high-resolution Windows precision-touchpad packets
        # through <TouchpadScroll>, not <MouseWheel>. Tk 8.6 has no such
        # event, so only install this binding when the running Tk is 9+.
        try:
            tk_major = int(str(self.root.tk.call("package", "provide", "Tk")).split(".")[0])
            if tk_major >= 9:
                bind_id = self.root.bind_all(
                    "<TouchpadScroll>", self._dispatch_touchpad, add="+"
                )
                if bind_id:
                    self._bind_ids.append(("<TouchpadScroll>", bind_id))
                _log("Tk 9 TouchpadScroll binding installed.")
        except (tk.TclError, ValueError, TypeError) as exc:
            _log("Tk TouchpadScroll binding unavailable: " + repr(exc))

        # Tk does not consistently receive precision-touchpad wheel packets
        # from all native child HWNDs. Route only wheel packets whose HWND
        # belongs to this Tk process; the embedded Qt browser is a separate
        # process and continues to use its own independent browser hook.
        if os.name == "nt":
            try:
                self._install_windows_router()
            except Exception as exc:
                _log("Central Tk wheel router installation failed: " + repr(exc))

        self.root.bind("<Destroy>", self._on_root_destroy, add="+")

    def _install_windows_router(self):
        """Route wheel input from any Tk child HWND to the root dispatcher.

        The Windows hook does no Tk work. It identifies the process under the
        pointer and posts one wheel message to Tk's root HWND. The Tk event
        loop then performs hit-testing and selects the appropriate Canvas.
        The Qt browser is a separate process and handles its own viewport.
        """
        from ctypes import wintypes

        class _Point(ctypes.Structure):
            _fields_ = [("x", wintypes.LONG), ("y", wintypes.LONG)]

        class _LowLevelMouseEvent(ctypes.Structure):
            _fields_ = [
                ("pt", _Point),
                ("mouseData", wintypes.DWORD),
                ("flags", wintypes.DWORD),
                ("time", wintypes.DWORD),
                ("dwExtraInfo", ctypes.c_size_t),
            ]

        hook_proc_type = ctypes.WINFUNCTYPE(
            ctypes.c_ssize_t, ctypes.c_int, ctypes.c_size_t, ctypes.c_ssize_t
        )
        user32 = ctypes.WinDLL("user32", use_last_error=True)
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

        user32.WindowFromPoint.argtypes = [_Point]
        user32.WindowFromPoint.restype = wintypes.HWND
        user32.IsChild.argtypes = [wintypes.HWND, wintypes.HWND]
        user32.IsChild.restype = wintypes.BOOL
        user32.GetWindowThreadProcessId.argtypes = [
            wintypes.HWND, ctypes.POINTER(wintypes.DWORD)
        ]
        user32.GetWindowThreadProcessId.restype = wintypes.DWORD
        user32.PostMessageW.argtypes = [
            wintypes.HWND, wintypes.UINT, ctypes.c_size_t, ctypes.c_ssize_t
        ]
        user32.PostMessageW.restype = wintypes.BOOL
        user32.CallNextHookEx.argtypes = [
            wintypes.HHOOK, ctypes.c_int, ctypes.c_size_t, ctypes.c_ssize_t
        ]
        user32.CallNextHookEx.restype = ctypes.c_ssize_t
        user32.SetWindowsHookExW.argtypes = [
            ctypes.c_int, hook_proc_type, wintypes.HINSTANCE, wintypes.DWORD
        ]
        user32.SetWindowsHookExW.restype = wintypes.HHOOK
        user32.UnhookWindowsHookEx.argtypes = [wintypes.HHOOK]
        user32.UnhookWindowsHookEx.restype = wintypes.BOOL
        kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
        kernel32.GetModuleHandleW.restype = wintypes.HMODULE

        WH_MOUSE_LL = 14
        HC_ACTION = 0
        WM_MOUSEWHEEL = 0x020A
        WM_MOUSEHWHEEL = 0x020E
        root_hwnd = wintypes.HWND(int(self.root.winfo_id()))
        own_pid = int(os.getpid())

        def low_level_mouse_proc(code, message, data_pointer):
            # Keep the hook callback fast: queue diagnostics; never write files here.
            if code == HC_ACTION and message in (WM_MOUSEWHEEL, WM_MOUSEHWHEEL):
                try:
                    wheel = ctypes.cast(
                        data_pointer, ctypes.POINTER(_LowLevelMouseEvent)
                    ).contents
                    target = user32.WindowFromPoint(wheel.pt)
                    target_pid = wintypes.DWORD(0)
                    if target:
                        user32.GetWindowThreadProcessId(
                            target, ctypes.byref(target_pid)
                        )
                    raw_delta = (int(wheel.mouseData) >> 16) & 0xFFFF
                    delta = raw_delta - 0x10000 if raw_delta & 0x8000 else raw_delta
                    posted = False
                    # Only route vertical wheel events over this Tk process.
                    # Qt browser has a separate process and its own wheel hook.
                    if message == WM_MOUSEWHEEL and target_pid.value == own_pid and delta:
                        x = int(wheel.pt.x)
                        y = int(wheel.pt.y)
                        packed_wparam = (delta & 0xFFFF) << 16
                        packed_lparam = (((y & 0xFFFF) << 16) | (x & 0xFFFF))
                        posted = bool(user32.PostMessageW(
                            root_hwnd, WM_MOUSEWHEEL, packed_wparam, packed_lparam
                        ))
                        if posted:
                            try:
                                self._wheel_diag_queue.put_nowait(
                                    (hex(message), delta, int(target_pid.value), True)
                                )
                            except queue.Full:
                                pass
                            return 1
                    try:
                        self._wheel_diag_queue.put_nowait(
                            (hex(message), delta, int(target_pid.value), posted)
                        )
                    except queue.Full:
                        pass
                except Exception as exc:
                    try:
                        self._wheel_diag_queue.put_nowait(
                            ("hook-error", repr(exc), 0, False)
                        )
                    except queue.Full:
                        pass
            return user32.CallNextHookEx(None, code, message, data_pointer)

        callback = hook_proc_type(low_level_mouse_proc)
        module_handle = kernel32.GetModuleHandleW(None)
        hook_handle = user32.SetWindowsHookExW(
            WH_MOUSE_LL, callback, module_handle, 0
        )
        if not hook_handle:
            raise ctypes.WinError(ctypes.get_last_error())

        self._hook = hook_handle
        self._hook_callback = callback
        self._user32 = user32
        self._kernel32 = kernel32
        _log("Central Tk wheel router installed; Qt WebEngine remains a separate zone.")

    def _flush_wheel_diagnostics(self):
        """Write queued Win32 wheel-hook diagnostics outside the hook callback."""
        try:
            while True:
                item = self._wheel_diag_queue.get_nowait()
                _log(
                    "[TkWheelHook] message={} delta={} target_pid={} posted={}".format(
                        item[0], item[1], item[2], item[3]
                    )
                )
        except queue.Empty:
            pass
        except Exception:
            pass
        try:
            if self.root.winfo_exists():
                self.root.after(200, self._flush_wheel_diagnostics)
        except tk.TclError:
            pass

    def _nearest_scrollable(self, widget):
        current = widget
        while current is not None:
            if isinstance(current, ScrollableFrame):
                return current
            current = getattr(current, "master", None)
        return None

    def _units_for_event(self, event):
        number = getattr(event, "num", None)
        # X11 button events and standard wheel notches are discrete.
        if number == 4:
            return -1
        if number == 5:
            return 1

        delta = int(getattr(event, "delta", 0) or 0)
        if not delta:
            return 0

        # Precision touchpads commonly emit a stream of small deltas. Keep
        # their fractional notches until a full 120-point notch is accumulated.
        self._wheel_delta_remainder += delta
        units = int(self._wheel_delta_remainder / 120)
        self._wheel_delta_remainder -= units * 120
        return -units

    def _dispatch_touchpad(self, event):
        """Handle Tk 9's packed high-resolution precision-touchpad event."""
        try:
            packed = int(getattr(event, "delta", 0) or 0)
            if not packed:
                return None
            dx, dy = self.root.tk.splitlist(
                self.root.tk.call("::tk::PreciseScrollDeltas", packed)
            )
            dx, dy = int(dx), int(dy)
            if not dy:
                return None

            x = int(event.x_root)
            y = int(event.y_root)
            target = self.root.winfo_containing(x, y)

            # Leave native Tk scrolling widgets to Tk's own Tk 9 bindings.
            if target is not None:
                try:
                    if target.winfo_class() in (
                        "Text", "Treeview", "Listbox", "Entry", "TEntry",
                        "TCombobox", "Spinbox", "TSpinbox"
                    ):
                        return None
                except tk.TclError:
                    pass

            scroll = self._nearest_scrollable(target) if target is not None else None
            canvas = scroll.canvas if scroll is not None else None

            # Fallback for overlays and native child widgets: choose the
            # smallest registered viewport under the pointer.
            if canvas is None:
                candidates = []
                for frame in tuple(_GEMACH_SCROLLABLE_FRAMES):
                    try:
                        if not frame.winfo_exists() or not frame.winfo_ismapped():
                            continue
                        candidate = frame.canvas
                        if not candidate.winfo_exists() or not candidate.winfo_ismapped():
                            continue
                        left, top = candidate.winfo_rootx(), candidate.winfo_rooty()
                        right = left + candidate.winfo_width()
                        bottom = top + candidate.winfo_height()
                        if left <= x < right and top <= y < bottom:
                            area = max(1, candidate.winfo_width() * candidate.winfo_height())
                            candidates.append((area, candidate))
                    except (tk.TclError, AttributeError):
                        continue
                if candidates:
                    canvas = min(candidates, key=lambda item: item[0])[1]

            if canvas is None:
                return None

            first, last = canvas.yview()
            if last - first >= 0.9999:
                return "break"

            # Tk 9 expresses touchpad movement in pixels. Our Canvas uses
            # yscrollincrement=28, so accumulate sub-unit movement to avoid
            # moveto rounding it away or producing jumps.
            scale = float(self.root.tk.call("tk", "scaling"))
            pixels = round(-dy * scale * 0.75)
            increment = int(canvas.cget("yscrollincrement") or 0)
            if increment > 1:
                total = getattr(canvas, "_gemach_touchpad_remainder", 0) + pixels
                units = int(total / increment)
                canvas._gemach_touchpad_remainder = total - units * increment
                if units:
                    can_move = (
                        (units < 0 and first > 0.0001)
                        or (units > 0 and last < 0.9999)
                    )
                    if can_move:
                        canvas.yview_scroll(units, "units")
            elif pixels:
                height = max(1, canvas.winfo_height())
                canvas.yview_moveto(max(0.0, min(1.0, first + pixels * (last - first) / height)))

            try:
                _log(
                    f"[TkTouchpad] packed={packed} dx={dx} dy={dy} "
                    f"pixels={pixels} canvas={canvas!r} yview={canvas.yview()}"
                )
            except Exception:
                pass
            return "break"
        except (tk.TclError, AttributeError, TypeError, ValueError, ZeroDivisionError) as exc:
            try:
                _log("[TkTouchpad] dispatch error: " + repr(exc))
            except Exception:
                pass
            return None

    def _dispatch(self, event):
        """Scroll the scroll area physically beneath the touchpad pointer.

        Tk's widget ancestry can be misleading for embedded/native child
        windows and overlay dialogs. Prefer the normal ancestry hit-test, then
        fall back to the registered scroll frames using screen coordinates.
        """
        try:
            x = int(event.x_root)
            y = int(event.y_root)
            units = self._units_for_event(event)
            try:
                _log(
                    f"[TkWheel] received delta={getattr(event, 'delta', None)} "
                    f"num={getattr(event, 'num', None)} units={units} "
                    f"remainder={self._wheel_delta_remainder} screen=({x},{y})"
                )
            except Exception:
                pass
            if not units:
                return None

            target = self.root.winfo_containing(x, y)
            try:
                _log(
                    f"[TkWheel] hit={target!r} class="
                    f"{target.winfo_class() if target is not None else None}"
                )
            except Exception:
                pass
            if target is not None:
                try:
                    native_class = target.winfo_class()
                except tk.TclError:
                    native_class = ""

                if native_class in ("Treeview", "Text", "Listbox"):
                    try:
                        target.yview_scroll(units, "units")
                        return "break"
                    except (tk.TclError, AttributeError):
                        pass

                scroll = self._nearest_scrollable(target)
                while scroll is not None:
                    try:
                        first, last = scroll.canvas.yview()
                        can_move = (
                            (units < 0 and first > 0.0001)
                            or (units > 0 and last < 0.9999)
                        )
                        if can_move:
                            scroll.canvas.yview_scroll(units, "units")
                            return "break"
                    except tk.TclError:
                        pass
                    scroll = self._nearest_scrollable(
                        getattr(scroll, "master", None)
                    )

            # Fallback: locate a registered scroll frame by its actual
            # on-screen canvas rectangle. This also covers overlay dialogs
            # and widgets hosted through native child windows.
            candidates = []
            for frame in tuple(_GEMACH_SCROLLABLE_FRAMES):
                try:
                    if not frame.winfo_exists() or not frame.winfo_ismapped():
                        continue
                    canvas = frame.canvas
                    if not canvas.winfo_exists() or not canvas.winfo_ismapped():
                        continue
                    left = canvas.winfo_rootx()
                    top = canvas.winfo_rooty()
                    right = left + canvas.winfo_width()
                    bottom = top + canvas.winfo_height()
                    if left <= x < right and top <= y < bottom:
                        area = max(1, canvas.winfo_width() * canvas.winfo_height())
                        candidates.append((area, canvas))
                except (tk.TclError, AttributeError):
                    continue

            try:
                _log(f"[TkWheel] fallback_candidates={len(candidates)}")
            except Exception:
                pass

            # Smallest matching viewport is the innermost scroll region.
            for _area, canvas in sorted(candidates, key=lambda item: item[0]):
                try:
                    first, last = canvas.yview()
                    can_move = (
                        (units < 0 and first > 0.0001)
                        or (units > 0 and last < 0.9999)
                    )
                    if can_move:
                        canvas.yview_scroll(units, "units")
                        return "break"
                except tk.TclError:
                    continue
            return None
        except (tk.TclError, AttributeError, TypeError, ValueError):
            return None

    def _on_root_destroy(self, event):
        if event.widget is not self.root:
            return
        if self._hook and self._user32:
            try:
                self._user32.UnhookWindowsHookEx(self._hook)
            except Exception:
                pass
            self._hook = None


def _ensure_application_wheel_controller(root_widget):
    controller = getattr(root_widget, "_gemach_wheel_controller", None)
    if controller is None:
        controller = _ApplicationWheelController(root_widget)
        root_widget._gemach_wheel_controller = controller
    return controller


class ScrollableFrame(tk.Frame):
    """Reusable vertical scroll area registered with the application's central wheel controller."""

    def __init__(self, parent, bg="#f1f5fa"):
        super().__init__(parent, bg=bg, bd=0, highlightthickness=0)
        self._bg = bg
        self._root_widget = self._root()
        self._wheel_controller = _ensure_application_wheel_controller(self._root_widget)
        _GEMACH_SCROLLABLE_FRAMES.append(self)

        self.canvas = tk.Canvas(
            self, bg=bg, highlightthickness=0, bd=0,
            yscrollincrement=28, takefocus=True
        )
        self.scrollbar = ttk.Scrollbar(
            self, orient="vertical", command=self.canvas.yview
        )
        self.content = tk.Frame(self.canvas, bg=bg, bd=0, highlightthickness=0)
        self.window_id = self.canvas.create_window(
            (0, 0), window=self.content, anchor="nw"
        )
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.content.bind("<Configure>", self._update_scroll_region, add="+")
        self.canvas.bind("<Configure>", self._resize_content, add="+")
        self.bind("<Destroy>", self._on_destroy, add="+")
        self.after_idle(self._update_scroll_region)

    def _update_scroll_region(self, _event=None):
        try:
            self.canvas.configure(scrollregion=self.canvas.bbox("all") or (0, 0, 0, 0))
        except tk.TclError:
            pass

    def _resize_content(self, event):
        try:
            self.canvas.itemconfigure(self.window_id, width=max(1, event.width))
            self.after_idle(self._update_scroll_region)
        except tk.TclError:
            pass

    def _on_destroy(self, event):
        if event.widget is not self:
            return
        try:
            while self in _GEMACH_SCROLLABLE_FRAMES:
                _GEMACH_SCROLLABLE_FRAMES.remove(self)
        except Exception:
            pass




# ============================================================
# אפליקציה
# ============================================================


def parse_page_spec(spec, total_pages):
    """Convert a user page-range such as '1-3,5' into zero-based indexes."""
    raw = str(spec or "").strip().lower()
    if not raw or raw in ("all", "הכל", "כל העמודים"):
        return list(range(total_pages))
    selected = []
    for part in raw.replace(" ", "").split(","):
        if not part:
            continue
        if "-" in part:
            first_text, last_text = part.split("-", 1)
            first, last = int(first_text), int(last_text)
            if first < 1 or last < first or last > total_pages:
                raise ValueError(f"טווח העמודים {part} אינו תקין. במסמך יש {total_pages} עמודים.")
            selected.extend(range(first - 1, last))
        else:
            page = int(part)
            if page < 1 or page > total_pages:
                raise ValueError(f"העמוד {page} אינו קיים במסמך. במסמך יש {total_pages} עמודים.")
            selected.append(page - 1)
    result = []
    for page in selected:
        if page not in result:
            result.append(page)
    if not result:
        raise ValueError("לא נבחרו עמודים להדפסה.")
    return result


class Launcher(tk.Tk):

    def __init__(self):

        super().__init__()

        # Global widget defaults keep controls consistent and modern on Windows.
        self.option_add("*Button.Font", ("Arial", 10, "bold"))
        self.option_add("*Button.Relief", "flat")
        self.option_add("*Button.BorderWidth", 0)
        self.option_add("*Button.HighlightThickness", 0)
        self.option_add("*Button.Cursor", "hand2")
        self.option_add("*Button.Background", "#e5ebf3")
        self.option_add("*Button.Foreground", "#34465a")
        self.option_add("*Button.ActiveBackground", "#d5e0ec")
        self.option_add("*Button.ActiveForeground", "#1e3046")
        self.option_add("*Button.Padx", 14)
        self.option_add("*Button.Pady", 7)
        self.option_add("*Entry.Relief", "flat")
        self.option_add("*Entry.BorderWidth", 0)
        self.option_add("*Entry.HighlightThickness", 1)
        self.option_add("*Listbox.Relief", "flat")
        self.option_add("*Listbox.BorderWidth", 0)
        self.option_add("*Checkbutton.Font", ("Arial", 10))
        self.option_add("*Radiobutton.Font", ("Arial", 10))

        self.title(
            "עמדת השירות"
        )

        self.configure(
            bg="#f1f5fa"
        )

        self.minsize(
            820,
            540
        )

        self.protocol(
            "WM_DELETE_WINDOW",
            self.safe_close
        )

        self.session_dir = create_session_workspace()
        self._last_activity = time.monotonic()
        self._session_warning_shown = False
        self._active_jobs = 0
        self._session_check_id = None
        self._closing = False
        self._browser_processes = []
        self._ui_callbacks = queue.Queue()
        self._ui_queue_after_id = self.after(50, self._drain_ui_callbacks)
        self.bind_all("<Any-KeyPress>", self._mark_session_activity, add="+")
        self.bind_all("<Any-ButtonPress>", self._mark_session_activity, add="+")
        self.bind_all("<MouseWheel>", self._mark_session_activity, add="+")

        self.apply_window_settings()

        self.build_main()
        self._schedule_session_check()

        self.after(
            100,
            self.fit_main_window
        )

    # --------------------------------------------------------
    # ניהול סביבת משתמש זמנית ופרטיות
    # --------------------------------------------------------

    def _mark_session_activity(self, _event=None):
        self._last_activity = time.monotonic()
        self._session_warning_shown = False

    def _schedule_session_check(self):
        try:
            self._session_check_id = self.after(10000, self._check_session_timeout)
        except tk.TclError:
            self._session_check_id = None

    def _check_session_timeout(self):
        self._session_check_id = None
        try:
            timeout_minutes = int(CONFIG.get("session_timeout_minutes", 5))
        except (TypeError, ValueError):
            timeout_minutes = 5
        if timeout_minutes <= 0:
            self._schedule_session_check()
            return

        idle_seconds = time.monotonic() - self._last_activity
        timeout_seconds = timeout_minutes * 60
        remaining = timeout_seconds - idle_seconds

        if remaining <= 60 and remaining > 0 and not self._session_warning_shown:
            self._session_warning_shown = True
            self.show_notice(
                "warning", "העמדה עומדת להתאפס",
                "לא זוהתה פעילות. בעוד כדקה יסתיים השימוש והמסמכים הזמניים יימחקו.\n"
                "לחצו על 'הבנתי' או בצעו פעולה כדי להמשיך לעבוד.", parent=self
            )

        if idle_seconds >= timeout_seconds:
            if self._active_jobs:
                # Do not interrupt a scan, print, or email operation.
                self._schedule_session_check()
                return
            self.end_session(automatic=True)
            return
        self._schedule_session_check()

    def _session_documents_dir(self):
        folder = os.path.join(self.session_dir, "documents")
        os.makedirs(folder, exist_ok=True)
        return folder

    def _copy_into_session(self, source_path):
        source_path = os.path.abspath(source_path)
        if not os.path.isfile(source_path):
            raise FileNotFoundError("הקובץ שנבחר אינו זמין.")
        destination_dir = self._session_documents_dir()
        name = os.path.basename(source_path)
        stem, extension = os.path.splitext(name)
        destination = os.path.join(destination_dir, name)
        suffix = 2
        while os.path.exists(destination) and os.path.realpath(destination) != os.path.realpath(source_path):
            destination = os.path.join(destination_dir, f"{stem} ({suffix}){extension}")
            suffix += 1
        if os.path.realpath(destination) != os.path.realpath(source_path):
            shutil.copy2(source_path, destination)
        return destination

    def _job_started(self):
        self._active_jobs += 1

    def _job_finished(self):
        self._active_jobs = max(0, self._active_jobs - 1)
        self._last_activity = time.monotonic()

    def _post_ui(self, callback):
        """Queue a GUI callback safely from worker threads without calling Tk there."""
        try:
            self._ui_callbacks.put(callback)
        except Exception:
            pass

    def _drain_ui_callbacks(self):
        self._ui_queue_after_id = None
        if getattr(self, "_closing", False):
            return
        while True:
            try:
                callback = self._ui_callbacks.get_nowait()
            except queue.Empty:
                break
            try:
                callback()
            except tk.TclError:
                pass
            except Exception:
                pass
        try:
            self._ui_queue_after_id = self.after(50, self._drain_ui_callbacks)
        except tk.TclError:
            self._ui_queue_after_id = None

    def ask_confirmation(self, title, message, parent=None, confirm_text="אישור"):
        parent = parent or self
        dialog = self.create_modern_dialog(title, parent=parent)
        center_window(dialog, 520, 270)
        dialog.grab_set()
        result = {"value": False}
        content = tk.Frame(dialog._shell, bg=self.UI["background"])
        content.pack(fill="both", expand=True, padx=22, pady=18)
        card = tk.Frame(content, bg=self.UI["surface"],
                        highlightthickness=1, highlightbackground=self.UI["line"])
        card.pack(fill="both", expand=True)
        tk.Label(card, text=message, font=("Arial", 12),
                 bg=self.UI["surface"], fg=self.UI["text"],
                 wraplength=440, justify="center").pack(fill="both", expand=True, padx=22, pady=18)
        buttons = tk.Frame(card, bg=self.UI["surface"])
        buttons.pack(pady=(0, 18))
        def accept():
            result["value"] = True
            dialog.destroy()
        self.ui_button(buttons, confirm_text, accept, style="danger").pack(side="right", padx=5)
        self.ui_button(buttons, "ביטול", dialog.destroy, style="soft").pack(side="right", padx=5)
        dialog.bind("<Escape>", lambda _event: dialog.destroy())
        dialog.wait_window()
        return result["value"]

    def end_session(self, automatic=False):
        if self._active_jobs:
            if not automatic:
                self.show_notice("warning", "פעולה עדיין מתבצעת",
                                 "יש להמתין לסיום הסריקה, ההדפסה או שליחת הדואר לפני סיום השימוש.", parent=self)
            self._schedule_session_check()
            return
        if not automatic and not self.ask_confirmation(
            "סיום שימוש וניקוי",
            "האם לסיים את השימוש? המסמכים שהועתקו לעמדה והסריקות הזמניות יימחקו.\n"
            "קבצים ששמרתם במיקום אחר במחשב לא יימחקו.",
            parent=self, confirm_text="סיום וניקוי"
        ):
            return

        # Close open service dialogs before removing their temporary files.
        for child in list(self.winfo_children()):
            if isinstance(child, tk.Toplevel):
                try:
                    child.destroy()
                except tk.TclError:
                    pass
        old_session = self.session_dir
        try:
            safe_remove_session_workspace(old_session)
        except Exception:
            pass
        self.session_dir = create_session_workspace()
        self._last_activity = time.monotonic()
        self._session_warning_shown = False
        self.build_main()
        if automatic:
            self.show_notice("info", "העמדה מוכנה למשתמש הבא",
                             "הסתיים השימוש עקב חוסר פעילות. המסמכים הזמניים נמחקו והעמדה מוכנה.", parent=self)
        else:
            self.show_notice("info", "העמדה אופסה בהצלחה",
                             "המסמכים הזמניים נמחקו. אפשר להתחיל שימוש חדש.", parent=self)

    # --------------------------------------------------------
    # חלון ראשי
    # --------------------------------------------------------

    def apply_window_settings(self):

        self.attributes(
            "-topmost",
            bool(
                CONFIG.get(
                    "always_on_top",
                    False
                )
            )
        )

    def fit_main_window(self):

        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        if screen_width <= 900:
            width = max(
                820,
                screen_width - 30
            )
        else:
            width = min(
                1100,
                screen_width - 80
            )

        if screen_height <= 700:
            height = max(
                540,
                screen_height - 60
            )
        else:
            height = min(
                760,
                screen_height - 80
            )

        center_window(
            self,
            width,
            height
        )

    def clear(self):

        for widget in self.winfo_children():
            widget.destroy()

    # --------------------------------------------------------
    # מסך ראשי
    # --------------------------------------------------------

    def build_main(self):
        """Build the permanent navigation and the changing page area."""
        if getattr(self, "_browser_processes", None):
            self._terminate_browser_children()
        self._browser_host = None
        self._browser_page_frame = None
        self.clear()
        self.configure(bg="#edf2f8")
        self._active_page = "home"
        self._nav_buttons = {}

        shell = tk.Frame(self, bg="#edf2f8")
        shell.pack(fill="both", expand=True)

        # Fixed navigation rail (right side for Hebrew / RTL layout).
        sidebar = tk.Frame(shell, bg="#17283f", width=238, bd=0, highlightthickness=0)
        sidebar.pack(side="right", fill="y")
        sidebar.pack_propagate(False)
        self._sidebar = sidebar

        brand = tk.Frame(sidebar, bg="#17283f")
        brand.pack(fill="x", padx=18, pady=(20, 15))
        tk.Label(brand, text="G", font=("Arial", 23, "bold"),
                 bg="#294768", fg="#ffffff", width=2, height=1).pack(side="right", padx=(0, 10))
        brand_text = tk.Frame(brand, bg="#17283f")
        brand_text.pack(side="right", fill="x", expand=True)
        tk.Label(brand_text, text="עמדת השירות", font=("Arial", 14, "bold"),
                 bg="#17283f", fg="#ffffff", anchor="e").pack(anchor="e")
        tk.Label(brand_text, text="כל השירותים במקום אחד", font=("Arial", 8),
                 bg="#17283f", fg="#b9c9dc", anchor="e").pack(anchor="e", pady=(3, 0))

        tk.Frame(sidebar, bg="#344b67", height=1).pack(fill="x", padx=15, pady=(0, 9))

        nav_scroll = ScrollableFrame(sidebar, bg="#17283f")
        nav_scroll.pack(fill="both", expand=True, padx=(8, 3), pady=(0, 8))
        nav_body = nav_scroll.content
        nav_body.configure(bg="#17283f")

        def group_label(text):
            tk.Label(nav_body, text=text, font=("Arial", 8, "bold"),
                     bg="#17283f", fg="#91a6bf", anchor="e").pack(
                         fill="x", padx=12, pady=(12, 5))

        def add_nav(key, label, symbol, group=None):
            if group:
                group_label(group)
            button = tk.Button(
                nav_body, text=f"{symbol}   {label}",
                command=lambda selected=key: self.navigate_page(selected),
                font=("Arial", 10, "bold"), bg="#17283f", fg="#e9f0f8",
                activebackground="#2a4564", activeforeground="#ffffff",
                anchor="e", justify="right", relief="flat", bd=0,
                padx=13, pady=9, cursor="hand2", takefocus=True,
                highlightthickness=0
            )
            button.pack(fill="x", padx=4, pady=2)
            self._nav_buttons[key] = button

        add_nav("home", "דף הבית", "⌂", "תפריט ראשי")
        add_nav("scan", "סריקת מסמך", "▤", "שירותים")
        add_nav("print", "הדפסת מסמך", "▣")
        add_nav("email", "שליחת דואר", "✉")
        add_nav("web", "גלישה באינטרנט", "◎")
        add_nav("documents", "המסמכים שלי", "▧", "קבצים ומידע")
        add_nav("share", "תיקיית שיתוף", "▣")
        add_nav("guides", "מדריכים", "☷", "עזרה ותמיכה")
        add_nav("help", "מרכז עזרה", "?")
        add_nav("admin", "הגדרות מנהל", "⚙", "ניהול העמדה")

        side_footer = tk.Frame(sidebar, bg="#17283f")
        side_footer.pack(fill="x", side="bottom", padx=12, pady=(4, 14))
        tk.Frame(side_footer, bg="#344b67", height=1).pack(fill="x", pady=(0, 10))
        tk.Button(
            side_footer, text="↻   סיום שימוש וניקוי", command=self.end_session,
            font=("Arial", 9, "bold"), bg="#344258", fg="#f3f6fb",
            activebackground="#4a5d75", activeforeground="#ffffff",
            relief="flat", bd=0, anchor="e", padx=12, pady=9,
            cursor="hand2", highlightthickness=0
        ).pack(fill="x", pady=3)
        tk.Button(
            side_footer, text="×   יציאה מהתוכנה", command=self.safe_close,
            font=("Arial", 9, "bold"), bg="#533a4a", fg="#ffeef0",
            activebackground="#6a4657", activeforeground="#ffffff",
            relief="flat", bd=0, anchor="e", padx=12, pady=9,
            cursor="hand2", highlightthickness=0
        ).pack(fill="x", pady=3)
        tk.Label(side_footer, text="במקרה תקיעה: Ctrl+Alt+Shift+F12",
                 font=("Arial", 7), bg="#17283f", fg="#91a6bf").pack(pady=(8, 0))

        # Changing content pane. Its header stays fixed while the body scrolls.
        workspace = tk.Frame(shell, bg="#edf2f8")
        workspace.pack(side="left", fill="both", expand=True)
        self._workspace = workspace

        page_header = tk.Frame(workspace, bg="#ffffff",
                               highlightthickness=1, highlightbackground="#e0e7f0")
        page_header.pack(fill="x", padx=18, pady=(16, 10))
        header_inner = tk.Frame(page_header, bg="#ffffff")
        header_inner.pack(fill="x", padx=22, pady=15)
        header_titles = tk.Frame(header_inner, bg="#ffffff")
        header_titles.pack(side="right", fill="x", expand=True)
        self._page_title_label = tk.Label(
            header_titles, text="שלום, מה תרצו לעשות היום?",
            font=("Arial", 21, "bold"), bg="#ffffff", fg="#17283f", anchor="e"
        )
        self._page_title_label.pack(anchor="e")
        self._page_subtitle_label = tk.Label(
            header_titles, text="בחרו שירות מהתפריט הקבוע בצד.",
            font=("Arial", 10), bg="#ffffff", fg="#65758b", anchor="e"
        )
        self._page_subtitle_label.pack(anchor="e", pady=(4, 0))
        self._page_status_label = tk.Label(
            header_inner, text="● מוכן לשימוש", font=("Arial", 9, "bold"),
            bg="#ffffff", fg="#23856b", anchor="w"
        )
        self._page_status_label.pack(side="left", padx=(8, 0))

        content_host = tk.Frame(workspace, bg="#edf2f8")
        content_host.pack(fill="both", expand=True, padx=(18, 10), pady=(0, 14))
        self._main_page_scroll = ScrollableFrame(content_host, bg="#edf2f8")
        self._main_page_scroll.pack(fill="both", expand=True)
        self._main_page_body = self._main_page_scroll.content
        self._main_page_body.configure(bg="#edf2f8")

        # The browser gets a dedicated viewport inside the same workspace.
        # It is not a Toplevel and does not create a separate visible window.
        self._browser_page_frame = tk.Frame(
            content_host, bg="#ffffff", bd=0, highlightthickness=1,
            highlightbackground="#dce4ee"
        )
        browser_top = tk.Frame(self._browser_page_frame, bg="#f4f7fb", height=34)
        browser_top.pack(fill="x", side="top")
        browser_top.pack_propagate(False)
        tk.Label(
            browser_top, text="גלישה באינטרנט בתוך עמדת השירות",
            font=("Arial", 9, "bold"), bg="#f4f7fb", fg="#53677e", anchor="e"
        ).pack(side="right", padx=12, pady=7)
        self._browser_status_label = tk.Label(
            browser_top, text="הדפדפן יופעל בעת הכניסה למסך", font=("Arial", 8),
            bg="#f4f7fb", fg="#718096", anchor="w"
        )
        self._browser_status_label.pack(side="left", padx=12, pady=7)
        self._browser_host = tk.Frame(self._browser_page_frame, bg="#ffffff", bd=0)
        self._browser_host.pack(fill="both", expand=True)
        self._browser_page_frame.pack_forget()

        self.bind("<F1>", lambda _event: self.navigate_page("help"))
        self.navigate_page("home")
        self.after(100, self.fit_main_window)

    def navigate_page(self, page_key, _service_confirmed=False):
        """Switch the content pane while the sidebar remains fixed and visible."""
        service_keys = ("scan", "print", "email", "web", "share")
        if page_key in service_keys and not _service_confirmed:
            self.confirm_service_selection(
                page_key,
                lambda selected=page_key: self.navigate_page(
                    selected, _service_confirmed=True
                )
            )
            return

        pages = {
            "home": ("שלום, מה תרצו לעשות היום?", "בחרו שירות מהתפריט הקבוע בצד, והתוכן יופיע כאן."),
            "scan": ("סריקת מסמך", "סרקו דפים ושמרו אותם כקובץ דיגיטלי."),
            "print": ("הדפסת מסמך", "בחרו מסמך, בדקו את התצוגה המקדימה ושלחו להדפסה."),
            "email": ("שליחת דואר", "כתבו הודעה וצרפו מסמכים מתוך העמדה."),
            "web": ("גלישה באינטרנט", "הדפדפן יוצג באזור התוכן של החלון הראשי."),
            "documents": ("המסמכים שלי", "המסמכים הזמניים של השימוש הנוכחי מרוכזים במקום אחד."),
            "share": ("תיקיית שיתוף", "עיינו בקבצים שנמצאים בתיקייה המשותפת."),
            "guides": ("מדריכים", "בחרו מדריך מצולם או הסבר כתוב."),
            "help": ("מרכז עזרה", "הסבר פשוט על השימוש בעמדת השירות."),
            "admin": ("הגדרות מנהל", "הגדרות ותפעול העמדה מיועדים למנהל מורשה."),
        }
        if page_key not in pages:
            page_key = "home"
        self._active_page = page_key

        for key, button in getattr(self, "_nav_buttons", {}).items():
            selected = key == page_key
            try:
                button.configure(
                    bg="#31577f" if selected else "#17283f",
                    fg="#ffffff" if selected else "#e9f0f8",
                    activebackground="#31577f" if selected else "#2a4564",
                )
            except tk.TclError:
                pass

        title, subtitle = pages[page_key]
        self._page_title_label.configure(text=title)
        self._page_subtitle_label.configure(text=subtitle)
        self._page_status_label.configure(text="● מוכן לשימוש", fg="#23856b")

        if page_key == "web":
            # Hide the scrolling page and show the browser viewport in the same
            # main window. The Tk host frame remains alive while other pages are
            # selected, so the embedded browser can preserve its current page.
            self._main_page_scroll.pack_forget()
            self._browser_page_frame.pack(fill="both", expand=True)
            self._browser_page_frame.update_idletasks()
            self.after(180, self.web_browser)
            return

        self._browser_page_frame.pack_forget()
        if not self._main_page_scroll.winfo_manager():
            self._main_page_scroll.pack(fill="both", expand=True)

        for child in list(self._main_page_body.winfo_children()):
            child.destroy()
        self._main_page_scroll.canvas.yview_moveto(0)

        if page_key == "home":
            self._render_home_page()
        elif page_key in ("scan", "print", "email", "share"):
            self._render_service_page(page_key)
        elif page_key == "documents":
            self._render_documents_page()
        elif page_key == "guides":
            self._render_guides_page()
        elif page_key == "help":
            self._render_help_page()
        elif page_key == "admin":
            self._render_admin_page()

    def _render_home_page(self):
        body = self._main_page_body
        welcome = tk.Frame(body, bg="#ffffff", highlightthickness=1,
                           highlightbackground="#dce4ee")
        welcome.pack(fill="x", padx=16, pady=(14, 10))
        tk.Label(welcome, text="ברוכים הבאים לעמדת השירות",
                 font=("Arial", 17, "bold"), bg="#ffffff", fg="#1d2b3d",
                 anchor="e").pack(fill="x", padx=20, pady=(16, 4))
        tk.Label(welcome, text="כל הפעולות נמצאות בתפריט הצד. בחרו פעולה, קראו את ההסבר והתחילו.",
                 font=("Arial", 10), bg="#ffffff", fg="#65758b",
                 anchor="e", justify="right", wraplength=760).pack(fill="x", padx=20, pady=(0, 16))

        grid_host = tk.Frame(body, bg="#edf2f8")
        grid_host.pack(fill="x", padx=8, pady=2)
        definitions = [
            ("scan", "▤", "סריקת מסמך", "סריקת דפים ושמירה לקובץ", "#2f80c9"),
            ("print", "▣", "הדפסת מסמך", "הדפסת PDF או תמונה", "#d18a32"),
            ("email", "✉", "שליחת דואר", "שליחת הודעה וקובץ מצורף", "#a65b91"),
            ("web", "◎", "גלישה באינטרנט", "פתיחת אתרים וחיפוש מידע", "#329879"),
            ("documents", "▧", "המסמכים שלי", "ריכוז המסמכים של השימוש הנוכחי", "#7564b5"),
            ("share", "▣", "תיקיית שיתוף", "גישה לקבצים משותפים", "#587e9d"),
            ("guides", "☷", "מדריכים", "הסברים מצולמים ופשוטים", "#37866f"),
            ("help", "?", "מרכז עזרה", "עזרה והכוונה בשימוש בעמדה", "#64748b"),
        ]
        for index, (key, symbol, title, detail, accent) in enumerate(definitions):
            row, col = divmod(index, 2)
            card = tk.Frame(grid_host, bg="#ffffff", highlightthickness=1,
                            highlightbackground="#dce4ee")
            card.grid(row=row, column=col, sticky="nsew", padx=8, pady=8)
            grid_host.columnconfigure(col, weight=1, uniform="service_cards")
            stripe = tk.Frame(card, bg=accent, height=4)
            stripe.pack(fill="x")
            inner = tk.Frame(card, bg="#ffffff")
            inner.pack(fill="both", expand=True, padx=15, pady=13)
            tk.Label(inner, text=symbol, font=("Arial", 24, "bold"),
                     bg="#ffffff", fg=accent).pack(anchor="e")
            tk.Label(inner, text=title, font=("Arial", 13, "bold"),
                     bg="#ffffff", fg="#1d2b3d", anchor="e").pack(fill="x", pady=(4, 2))
            tk.Label(inner, text=detail, font=("Arial", 9), bg="#ffffff",
                     fg="#65758b", anchor="e", justify="right").pack(fill="x")
            tk.Button(inner, text="פתיחה", command=lambda k=key: self.navigate_page(k),
                      font=("Arial", 9, "bold"), bg="#edf3fa", fg="#285e9b",
                      activebackground="#dce9f7", relief="flat", bd=0,
                      padx=14, pady=7, cursor="hand2").pack(anchor="w", pady=(10, 0))

    def _render_service_page(self, key):
        body = self._main_page_body
        cfg = CONFIG.get("buttons", {}).get(key, {})
        defaults = {
            "scan": ("סריקה הופכת דפים לקובץ דיגיטלי.", "סריקה"),
            "print": ("בחרו מסמך PDF או תמונה, בדקו את ההגדרות ושלחו למדפסת.", "הדפסה"),
            "email": ("אפשר לכתוב הודעה, לבחור נמען ולצרף מסמכים.", "שליחת דואר"),
            "web": ("הדפדפן יוצג כאן בתוך חלון עמדת השירות.", "גלישה"),
            "share": ("אפשר לעיין בקבצים שבתיקייה שהוגדרה על ידי מנהל העמדה.", "פתיחת תיקייה"),
        }
        detail, action_label = defaults[key]
        self.ui_section(body, "מה אפשר לעשות כאן?", cfg.get("description") or detail)
        _, steps = self.ui_section(body, "איך זה עובד?", "שלושה צעדים פשוטים")
        step_text = {
            "scan": ("1. בוחרים סורק ואיכות", "2. מניחים את הדף ולוחצים על סריקה", "3. שומרים את הדפים לקובץ PDF"),
            "print": ("1. בוחרים מסמך", "2. בוחרים מדפסת ומספר עותקים", "3. בודקים ולוחצים על הדפסה"),
            "email": ("1. מזינים כתובת נמען", "2. כותבים נושא והודעה", "3. מצרפים קובץ ולוחצים שליחה"),
            "web": ("1. מקלידים כתובת או מילת חיפוש", "2. ממתינים לטעינת האתר", "3. משתמשים בכפתורי הניווט בדפדפן"),
            "share": ("1. פותחים את התיקייה המשותפת", "2. בוחרים קובץ מהרשימה", "3. פותחים או מעתיקים אותו למסמכים שלי"),
        }[key]
        for text in step_text:
            tk.Label(steps, text="•  " + text, font=("Arial", 11),
                     bg=self.UI["surface"], fg=self.UI["text"],
                     anchor="e", justify="right").pack(fill="x", pady=5)
        price = str(cfg.get("price", "")).strip()
        if cfg.get("show_price") and price:
            tk.Label(body, text=f"עלות השירות: {price}", font=("Arial", 12, "bold"),
                     bg="#e8f4ee", fg="#23856b", padx=16, pady=10).pack(fill="x", padx=16, pady=6)

        action_map = {
            "scan": self.scan_dialog,
            "print": self.print_dialog,
            "email": self.email_dialog,
            "web": self.web_browser,
            "share": self.open_shared_folder,
        }
        actions = tk.Frame(body, bg="#edf2f8")
        actions.pack(fill="x", padx=18, pady=(12, 20))
        self.ui_button(actions, action_label + " עכשיו", action_map[key],
                       style="primary", padx=24, pady=11).pack(side="right", padx=(0, 8))
        if key in ("scan", "print", "email"):
            self.ui_button(actions, "הצגת מדריך", lambda k=key: self.show_guide(k),
                           style="soft").pack(side="right", padx=8)
        self.ui_button(actions, "חזרה לדף הבית", lambda: self.navigate_page("home"),
                       style="soft").pack(side="left")

    def _render_documents_page(self):
        body = self._main_page_body
        self.ui_section(body, "כל המסמכים במקום אחד",
                        "כאן ניתן לפתוח את המסמכים שהועתקו לעמדת השירות במהלך השימוש הנוכחי.")
        _, info = self.ui_section(body, "מה אפשר לעשות?", "בחירה, תצוגה מקדימה, הדפסה וצירוף לדואר.")
        for line in ("•  לראות את רשימת המסמכים הזמניים.",
                     "•  לפתוח PDF, תמונות וקובצי טקסט בתצוגה פנימית.",
                     "•  לשלוח מסמך בדואר או להעביר אותו להדפסה.",
                     "•  לסיים שימוש ולמחוק את העותקים הזמניים."):
            tk.Label(info, text=line, font=("Arial", 10), bg=self.UI["surface"],
                     fg=self.UI["text"], anchor="e", justify="right").pack(fill="x", pady=4)
        self.ui_button(body, "פתיחת המסמכים שלי", self.documents_hub,
                       style="primary").pack(anchor="e", padx=22, pady=(8, 18))

    def _render_guides_page(self):
        body = self._main_page_body
        self.ui_section(body, "לומדים צעד אחר צעד",
                        "אפשר לפתוח מדריכים מצולמים, סרטון או את המדריך הכתוב.")
        _, group = self.ui_section(body, "מדריכים זמינים")
        options = [
            ("סריקה והדפסה", "הדרכה מצולמת לביצוע הפעולות", lambda: self.show_steps_guide("print")),
            ("סריקה ושליחה בדואר", "הדרכה על שמירת קובץ ושליחתו", lambda: self.show_steps_guide("email")),
        ]
        for title, detail, command in options:
            row = tk.Frame(group, bg="#f7f9fc", highlightthickness=1,
                           highlightbackground=self.UI["line"])
            row.pack(fill="x", pady=5)
            text_area = tk.Frame(row, bg="#f7f9fc")
            text_area.pack(side="right", fill="both", expand=True, padx=12, pady=9)
            tk.Label(text_area, text=title, font=("Arial", 11, "bold"),
                     bg="#f7f9fc", fg=self.UI["text"], anchor="e").pack(anchor="e")
            tk.Label(text_area, text=detail, font=("Arial", 9),
                     bg="#f7f9fc", fg=self.UI["muted"], anchor="e").pack(anchor="e", pady=(3, 0))
            self.ui_button(row, "פתיחה", command, style="primary", padx=14).pack(side="left", padx=10, pady=8)
        resources = tk.Frame(group, bg=self.UI["surface"])
        resources.pack(fill="x", pady=(8, 0))
        if learning_resource_path("video"):
            self.ui_button(resources, "צפייה בסרטון", lambda: self.open_learning_resource("video"),
                           style="soft").pack(side="right", padx=5)
        if learning_resource_path("pdf"):
            self.ui_button(resources, "המדריך הכתוב", lambda: self.open_learning_resource("pdf"),
                           style="soft").pack(side="right", padx=5)

    def _render_help_page(self):
        body = self._main_page_body
        self.ui_section(body, "לא צריך להכיר מחשבים",
                        "כל פעולה נפתחת עם הסבר. בחרו שירות בתפריט הצד ופעלו לפי ההוראות.")
        _, steps = self.ui_section(body, "שלושה צעדים פשוטים")
        entries = [
            ("1", "בוחרים שירות", "למשל סריקה, הדפסה או שליחת דואר."),
            ("2", "קוראים את ההסבר", "העמוד מציג מה צריך להכין ומה יקרה לאחר הלחיצה."),
            ("3", "מתחילים את הפעולה", "הכלי ייפתח בחלון עבודה. אפשר לחזור לתפריט הקבוע."),
        ]
        for number, title, detail in entries:
            row = tk.Frame(steps, bg="#f7f9fc")
            row.pack(fill="x", pady=5)
            tk.Label(row, text=number, font=("Arial", 13, "bold"), bg="#e6eef8",
                     fg=self.UI["primary"], width=3, pady=8).pack(side="right", padx=(0, 12))
            text_area = tk.Frame(row, bg="#f7f9fc")
            text_area.pack(side="right", fill="x", expand=True, pady=6)
            tk.Label(text_area, text=title, font=("Arial", 10, "bold"),
                     bg="#f7f9fc", fg=self.UI["text"], anchor="e").pack(anchor="e")
            tk.Label(text_area, text=detail, font=("Arial", 9), bg="#f7f9fc",
                     fg=self.UI["muted"], anchor="e", justify="right").pack(anchor="e", pady=(2, 0))
        self.ui_section(body, "צריכים עזרה נוספת?",
                        "לחצו על 'מדריכים' בתפריט הצד כדי לראות הסברים מצולמים או לפתוח את המדריך הכתוב.")

    def _render_admin_page(self):
        body = self._main_page_body
        self.ui_section(body, "אזור מנהל", "כניסה באמצעות סיסמת מנהל. משתמשים רגילים אינם צריכים להיכנס לכאן.")
        self.ui_section(body, "כלי ניהול", "שינוי הגדרות השירותים, חיבור תיקיית השיתוף, פרטי הדואר ובדיקת תקינות העמדה.")
        self.ui_button(body, "כניסת מנהל", self.admin_login,
                       style="primary").pack(anchor="e", padx=22, pady=(8, 18))

    def confirm_service_selection(self, service_key, on_confirm):
        """Require an explicit user approval before entering a paid/managed service."""
        service_names = {
            "scan": "סריקת מסמך",
            "print": "הדפסת מסמך",
            "email": "שליחת אימייל",
            "web": "גלישה באינטרנט",
            "share": "תיקיית שיתוף",
        }
        cfg = CONFIG.get("buttons", {}).get(service_key, {})
        service_name = str(cfg.get("title") or service_names.get(service_key, "השירות"))
        price = str(cfg.get("price", "")).strip()

        # Avoid stacking multiple approval screens after repeated clicks.
        current = getattr(self, "_service_confirm_dialog", None)
        if current is not None:
            try:
                if current.winfo_exists():
                    current.lift()
                    return
            except tk.TclError:
                pass

        dialog = self.create_modern_dialog("אישור בחירת שירות")
        self._service_confirm_dialog = dialog

        content = tk.Frame(dialog._shell, bg=self.UI["background"])
        content.pack(fill="both", expand=True, padx=24, pady=26)

        card = tk.Frame(
            content, bg=self.UI["surface"],
            highlightthickness=1, highlightbackground=self.UI["line"]
        )
        card.pack(fill="both", expand=True)

        tk.Label(
            card, text="לפני שממשיכים",
            font=("Arial", 18, "bold"), bg=self.UI["surface"],
            fg=self.UI["text"], anchor="center"
        ).pack(fill="x", padx=24, pady=(24, 10))

        tk.Label(
            card, text=service_name,
            font=("Arial", 14, "bold"), bg=self.UI["surface"],
            fg=self.UI["primary"], anchor="center"
        ).pack(fill="x", padx=24, pady=5)

        if price:
            price_text = "מחיר השירות: " + price
            price_color = self.UI["success"]
        else:
            price_text = "לא הוגדר מחיר לשירות זה"
            price_color = self.UI["muted"]

        tk.Label(
            card, text=price_text,
            font=("Arial", 16, "bold"), bg=self.UI["surface"],
            fg=price_color, anchor="center"
        ).pack(fill="x", padx=24, pady=(12, 8))

        tk.Label(
            card, text="להמשך השימוש בשירות, לחצו על «אישור והמשך».",
            font=("Arial", 10), bg=self.UI["surface"],
            fg=self.UI["muted"], anchor="center"
        ).pack(fill="x", padx=24, pady=(0, 18))

        state = {"finished": False}

        def finish(approved=False):
            if state["finished"]:
                return
            state["finished"] = True
            try:
                dialog.destroy()
            except tk.TclError:
                pass
            if getattr(self, "_service_confirm_dialog", None) is dialog:
                self._service_confirm_dialog = None
            if approved:
                on_confirm()

        buttons = tk.Frame(card, bg=self.UI["surface"])
        buttons.pack(pady=(0, 22))
        self.ui_button(
            buttons, "אישור והמשך", lambda: finish(True),
            style="primary", padx=26
        ).pack(side="right", padx=6)
        self.ui_button(
            buttons, "ביטול", lambda: finish(False),
            style="soft", padx=26
        ).pack(side="right", padx=6)

        dialog.bind("<Escape>", lambda _event: finish(False), add="+")
        dialog.bind("<Return>", lambda _event: finish(True), add="+")
        dialog.bind(
            "<Destroy>",
            lambda event: setattr(self, "_service_confirm_dialog", None)
            if event.widget is dialog and getattr(self, "_service_confirm_dialog", None) is dialog
            else None,
            add="+"
        )
        return dialog

    @staticmethod
    def _blend_hex(first, second, amount):
        first = first.lstrip("#")
        second = second.lstrip("#")
        a = tuple(int(first[i:i + 2], 16) for i in (0, 2, 4))
        b = tuple(int(second[i:i + 2], 16) for i in (0, 2, 4))
        values = [round(x + (y - x) * amount) for x, y in zip(a, b)]
        return "#%02x%02x%02x" % tuple(values)

    @staticmethod
    def _rounded_canvas_rect(canvas, x1, y1, x2, y2, radius, **kwargs):
        radius = max(2, min(radius, (x2 - x1) / 2, (y2 - y1) / 2))
        points = [
            x1 + radius, y1, x2 - radius, y1,
            x2, y1, x2, y1 + radius,
            x2, y2 - radius, x2, y2,
            x2 - radius, y2, x1 + radius, y2,
            x1, y2, x1, y2 - radius,
            x1, y1 + radius, x1, y1
        ]
        return canvas.create_polygon(points, smooth=True, splinesteps=20, **kwargs)

    def draw_balloon_menu(self, canvas, hint):
        """Draw the modern service-card home screen (legacy method name kept)."""
        canvas.delete("all")
        width = max(canvas.winfo_width(), 720)
        height = max(canvas.winfo_height(), 300)

        # Quiet cool gradient background and very subtle decorative light.
        top = "#f4f7fb"
        bottom = "#e8eef6"
        steps = max(60, min(180, int(height / 2)))
        for index in range(steps):
            ratio = index / max(1, steps - 1)
            y = index * height / steps
            canvas.create_line(
                0, y, width, y,
                fill=self._blend_hex(top, bottom, ratio),
                width=max(2, height / steps + 1)
            )
        canvas.create_oval(width - 250, -160, width + 90, 180,
                           fill="#e4ebf5", outline="")
        canvas.create_oval(-160, height - 120, 130, height + 160,
                           fill="#e9eff7", outline="")

        definitions = [
            ("scan", "סריקת מסמך", "הפיכת דף לקובץ דיגיטלי", "#2f80c9", "#ddecfa", "מסמכים"),
            ("print", "הדפסת מסמך", "הדפסה פשוטה וברורה", "#d18a32", "#fbf0df", "מסמכים"),
            ("email", "שליחת אימייל", "שליחת הודעה או קובץ", "#a65b91", "#f5e7f1", "תקשורת"),
            ("web", "גלישה באינטרנט", "חיפוש ופתיחת אתרים", "#329879", "#e2f2ec", "אינטרנט"),
            ("share", "תיקיית שיתוף", "גישה לקבצים משותפים", "#7564b5", "#ece9f8", "קבצים"),
        ]
        visible = []
        for key, title, description, accent, pale, category in definitions:
            cfg = CONFIG["buttons"].get(key, {})
            if cfg.get("enabled", False):
                visible.append((key, str(cfg.get("title", title)).strip() or title,
                                description, accent, pale, category))

        if not visible:
            canvas.create_text(width / 2, height / 2,
                               text="אין כרגע שירותים פעילים. פנו למנהל העמדה.",
                               font=("Arial", 17, "bold"), fill="#64748b")
            return

        card_w = min(274, max(198, width / 4.0))
        card_h = min(190, max(126, height * 0.355))
        if len(visible) <= 3:
            xs = [width * (i + 1) / (len(visible) + 1) for i in range(len(visible))]
            centers = [(x, height * 0.53) for x in xs]
        elif len(visible) == 4:
            centers = [
                (width * 0.29, height * 0.29), (width * 0.71, height * 0.29),
                (width * 0.29, height * 0.75), (width * 0.71, height * 0.75)
            ]
        else:
            centers = [
                (width * 0.19, height * 0.29),
                (width * 0.50, height * 0.29),
                (width * 0.81, height * 0.29),
                (width * 0.35, height * 0.76),
                (width * 0.65, height * 0.76),
            ][:len(visible)]

        for index, (item, (cx, cy)) in enumerate(zip(visible, centers), start=1):
            key, title, description, accent, pale, category = item
            tag = "service_" + key
            x1, x2 = cx - card_w / 2, cx + card_w / 2
            y1, y2 = cy - card_h / 2, cy + card_h / 2
            hovered = getattr(self, "_service_hover", None) == key
            lift = 4 if hovered else 0
            y1 -= lift
            y2 -= lift

            # Layered shadows create a subtle floating / 3D card effect.
            self._rounded_canvas_rect(canvas, x1 + 7, y1 + 11, x2 + 7, y2 + 11, 24,
                                      fill="#cbd5e2", outline="", tags=(tag,))
            self._rounded_canvas_rect(canvas, x1 + 3, y1 + 5, x2 + 3, y2 + 5, 24,
                                      fill="#dbe3ed", outline="", tags=(tag,))
            body = self._rounded_canvas_rect(
                canvas, x1, y1, x2, y2, 22,
                fill="#ffffff" if not hovered else "#fbfdff",
                outline=self._blend_hex(accent, "#ffffff", 0.54 if hovered else 0.76),
                width=2 if hovered else 1,
                tags=(tag, "service_body")
            )

            # Accent rail, subtle category label and service number.
            self._rounded_canvas_rect(canvas, x1 + 18, y1 + 16, x1 + 64, y1 + 21, 3,
                                      fill=accent, outline="", tags=(tag,))
            canvas.create_text(x2 - 20, y1 + 20, anchor="ne", text=f"{index:02d}",
                               font=("Arial", 9, "bold"), fill="#a4afbd", tags=(tag,))

            icon_cx = cx
            icon_cy = y1 + min(71, card_h * 0.37)
            self.draw_service_icon(canvas, key, icon_cx, icon_cy, accent, tag)

            title_y = y1 + card_h * 0.70
            canvas.create_text(cx, title_y, text=title,
                               font=("Arial", 15, "bold"), fill="#1d2c40",
                               width=card_w - 32, justify="center", tags=(tag,))
            canvas.create_text(cx, y1 + card_h * 0.84, text=description,
                               font=("Arial", 9), fill="#748397",
                               width=card_w - 28, justify="center", tags=(tag,))

            def on_click(_event, selected=key):
                self.navigate_page(selected)

            def on_enter(_event, selected=key, label=title, desc=description,
                         card_body=body, card_accent=accent):
                self._service_hover = selected
                canvas.configure(cursor="hand2")
                canvas.itemconfigure(card_body, fill="#f9fbff", outline=card_accent, width=2)
                hint.configure(text=label + "  ·  " + desc)

            def on_leave(_event, card_body=body, card_accent=accent):
                self._service_hover = None
                canvas.configure(cursor="")
                canvas.itemconfigure(card_body, fill="#ffffff",
                                     outline=self._blend_hex(card_accent, "#ffffff", 0.76), width=1)
                hint.configure(text="בחרו אחד מהשירותים כדי להתחיל")

            canvas.tag_bind(tag, "<Button-1>", on_click)
            canvas.tag_bind(tag, "<Enter>", on_enter)
            canvas.tag_bind(tag, "<Leave>", on_leave)

    def draw_service_icon(self, canvas, key, cx, cy, accent, tag):
        """Polished dimensional icon badge with soft highlights and vector glyphs."""
        radius = 34
        darker = self._blend_hex(accent, "#132238", 0.42)
        lighter = self._blend_hex(accent, "#ffffff", 0.42)
        canvas.create_oval(cx - radius + 3, cy - radius + 7,
                           cx + radius + 3, cy + radius + 7,
                           fill="#d6deea", outline="", tags=(tag,))
        canvas.create_oval(cx - radius, cy - radius, cx + radius, cy + radius,
                           fill=darker, outline="", tags=(tag,))
        canvas.create_oval(cx - radius + 2, cy - radius + 2,
                           cx + radius - 2, cy + radius - 2,
                           fill=accent, outline="", tags=(tag,))
        canvas.create_arc(cx - radius + 4, cy - radius + 4,
                          cx + radius - 4, cy + radius - 4,
                          start=25, extent=140, style="arc",
                          outline=lighter, width=3, tags=(tag,))
        canvas.create_oval(cx - 22, cy - 25, cx - 9, cy - 14,
                           fill=self._blend_hex(accent, "#ffffff", 0.68),
                           outline="", tags=(tag,))

        glyph = "#ffffff"
        shadow = darker
        def line(points, color=glyph, width=3):
            shifted = []
            for i in range(0, len(points), 2):
                shifted.extend((points[i] + 1.5, points[i + 1] + 2))
            canvas.create_line(*shifted, fill=shadow, width=width + 1,
                               capstyle="round", joinstyle="round", tags=(tag,))
            canvas.create_line(*points, fill=color, width=width,
                               capstyle="round", joinstyle="round", tags=(tag,))

        if key == "scan":
            canvas.create_rectangle(cx - 15, cy - 20, cx + 10, cy + 17,
                                    fill="#ffffff", outline="#e5f2ff", width=1, tags=(tag,))
            line([cx - 9, cy - 10, cx + 4, cy - 10], accent, 2)
            line([cx - 9, cy - 3, cx + 4, cy - 3], accent, 2)
            line([cx - 9, cy + 4, cx - 1, cy + 4], accent, 2)
            canvas.create_oval(cx + 1, cy + 1, cx + 22, cy + 22,
                               outline=glyph, width=3, tags=(tag,))
            line([cx + 17, cy + 17, cx + 25, cy + 25], glyph, 3)
        elif key == "print":
            canvas.create_rectangle(cx - 16, cy - 20, cx + 16, cy - 6,
                                    fill="#ffffff", outline="#e5f2ff", width=1, tags=(tag,))
            self._rounded_canvas_rect(canvas, cx - 23, cy - 8, cx + 23, cy + 15, 6,
                                      fill="#ffffff", outline="#e5f2ff", width=1, tags=(tag,))
            canvas.create_rectangle(cx - 15, cy + 4, cx + 15, cy + 21,
                                    fill="#f4f9ff", outline="#dceafa", width=1, tags=(tag,))
            line([cx - 8, cy + 12, cx + 8, cy + 12], accent, 2)
            canvas.create_oval(cx + 12, cy - 2, cx + 17, cy + 3,
                               fill=accent, outline="", tags=(tag,))
        elif key == "email":
            self._rounded_canvas_rect(canvas, cx - 23, cy - 15, cx + 23, cy + 16, 5,
                                      fill="#ffffff", outline="#f8eaf4", width=1, tags=(tag,))
            line([cx - 20, cy - 11, cx, cy + 3, cx + 20, cy - 11], accent, 3)
            line([cx - 19, cy + 12, cx - 5, cy + 1], accent, 2)
            line([cx + 19, cy + 12, cx + 5, cy + 1], accent, 2)
        elif key == "web":
            canvas.create_oval(cx - 22, cy - 22, cx + 22, cy + 22,
                               outline=glyph, width=3, tags=(tag,))
            canvas.create_oval(cx - 10, cy - 22, cx + 10, cy + 22,
                               outline=glyph, width=2, tags=(tag,))
            canvas.create_arc(cx - 20, cy - 11, cx + 20, cy + 11,
                              start=0, extent=180, style="arc",
                              outline=glyph, width=2, tags=(tag,))
            canvas.create_arc(cx - 20, cy - 11, cx + 20, cy + 11,
                              start=180, extent=180, style="arc",
                              outline=glyph, width=2, tags=(tag,))
            line([cx - 20, cy, cx + 20, cy], glyph, 2)
        elif key == "share":
            self._rounded_canvas_rect(canvas, cx - 21, cy - 14, cx + 20, cy + 18, 5,
                                      fill="#ffffff", outline="#eeeafd", width=1, tags=(tag,))
            self._rounded_canvas_rect(canvas, cx - 14, cy - 21, cx + 24, cy + 11, 5,
                                      fill="#f6f4ff", outline="#e4dffd", width=1, tags=(tag,))
            line([cx - 7, cy - 4, cx + 14, cy - 4], accent, 2)
            line([cx - 7, cy + 3, cx + 8, cy + 3], accent, 2)

    # --------------------------------------------------------
    # מראה חלונות מודרני
    # --------------------------------------------------------

    def create_modern_dialog(self, title, parent=None):
        """Create an in-app page layer instead of a separate operating-system window.

        The returned object is a real Tk Frame, so existing screen-building
        functions can continue using pack/grid/bind/winfo and _shell.
        """
        parent = parent or self
        dialog = tk.Frame(
            parent, bg=self.UI["background"],
            highlightthickness=1, highlightbackground="#cbd6e3", bd=0
        )
        dialog._gemach_embedded_dialog = True
        dialog._gemach_title = str(title)

        # Compatibility methods for the former Toplevel-based screens.
        # Geometry and modality are intentionally contained by the main app.
        dialog.title = lambda *_args, **_kwargs: None
        dialog.transient = lambda *_args, **_kwargs: None
        dialog.resizable = lambda *_args, **_kwargs: None
        dialog.overrideredirect = lambda *_args, **_kwargs: None
        dialog.geometry = lambda *_args, **_kwargs: None
        dialog.grab_set = lambda *_args, **_kwargs: None
        dialog.grab_release = lambda *_args, **_kwargs: None
        dialog.protocol = lambda _name, callback=None: setattr(
            dialog, "_gemach_close_callback", callback
        )

        # Stack the new screen inside its parent. Closing it reveals the
        # previous in-app screen without creating another desktop window.
        dialog.place(relx=0, rely=0, relwidth=1, relheight=1)
        dialog.lift()

        shell = tk.Frame(
            dialog, bg=self.UI["background"],
            highlightthickness=0, highlightbackground="#cbd6e3", bd=0
        )
        shell.pack(fill="both", expand=True)
        dialog._shell = shell

        titlebar = tk.Frame(shell, bg="#17283f", height=42)
        titlebar.pack(fill="x", side="top")
        titlebar.pack_propagate(False)
        tk.Label(
            titlebar, text=str(title), font=("Arial", 11, "bold"),
            bg="#17283f", fg="#ffffff", anchor="e"
        ).pack(side="right", padx=14, fill="y")
        close_button = tk.Button(
            titlebar, text="← חזרה", command=dialog.destroy,
            font=("Arial", 9, "bold"), bg="#344b67", fg="#ffffff",
            activebackground="#49627f", activeforeground="#ffffff",
            relief="flat", bd=0, padx=14, cursor="hand2"
        )
        close_button.pack(side="left", padx=8, pady=6)

        dialog.bind("<Escape>", lambda _event: dialog.destroy())
        dialog.bind("<Alt-F4>", lambda _event: dialog.destroy())
        return dialog

    def create_scrollable_body(self, dialog, bg=None):
        """Create a dialog body with a visible vertical scrollbar and wheel support.

        Returns (host, content). Put fixed action bars in host and the long
        form/content inside content so the buttons remain visible while scrolling.
        """
        bg = bg or self.UI["background"]
        host = tk.Frame(dialog._shell, bg=bg, bd=0, highlightthickness=0)
        host.pack(fill="both", expand=True)
        scroll = ScrollableFrame(host, bg=bg)
        scroll.pack(fill="both", expand=True)
        return host, scroll.content

    def show_notice(self, kind, title, message, parent=None):
        parent = parent or self
        dialog = self.create_modern_dialog(title, parent=parent)
        message_text = str(message)
        height = 260 if len(message_text) < 130 else 310
        center_window(dialog, 540, height)
        dialog.grab_set()

        palette = {
            "info": ("i", "#3977bd", "#eaf2fc", "מידע"),
            "warning": ("!", "#b47a24", "#fbf3e4", "לתשומת לבכם"),
            "error": ("×", "#b34e5c", "#faecee", "נדרשת בדיקה"),
        }
        symbol, accent, pale, label = palette.get(kind, palette["info"])
        content = tk.Frame(dialog._shell, bg=self.UI["background"])
        content.pack(fill="both", expand=True, padx=22, pady=20)

        card = tk.Frame(content, bg=self.UI["surface"],
                        highlightthickness=1, highlightbackground=self.UI["line"])
        card.pack(fill="both", expand=True)
        head = tk.Frame(card, bg=self.UI["surface"])
        head.pack(fill="x", padx=22, pady=(19, 10))
        tk.Label(head, text=symbol, font=("Arial", 20, "bold"),
                 bg=pale, fg=accent, width=3, height=1).pack(side="right", padx=(12, 0))
        tk.Label(head, text=label, font=("Arial", 10, "bold"),
                 bg=self.UI["surface"], fg=accent, anchor="e").pack(side="right")

        tk.Label(
            card, text=message_text, font=("Arial", 12),
            bg=self.UI["surface"], fg=self.UI["text"],
            wraplength=455, justify="center"
        ).pack(fill="both", expand=True, padx=25, pady=(4, 16))
        self.ui_button(card, "הבנתי", dialog.destroy, style="primary",
                       padx=34, pady=9).pack(pady=(0, 18))
        dialog.bind("<Return>", lambda _event: dialog.destroy())
        return dialog

    def ask_text(self, title, prompt, show=None):
        dialog = self.create_modern_dialog(title)
        center_window(dialog, 520, 285)
        dialog.grab_set()
        result = {"value": None}

        content = tk.Frame(dialog._shell, bg=self.UI["background"])
        content.pack(fill="both", expand=True, padx=24, pady=20)
        card = tk.Frame(content, bg=self.UI["surface"],
                        highlightthickness=1, highlightbackground=self.UI["line"])
        card.pack(fill="both", expand=True)

        tk.Label(
            card, text=prompt, font=("Arial", 13, "bold"),
            bg=self.UI["surface"], fg=self.UI["text"],
            wraplength=440, justify="center"
        ).pack(padx=25, pady=(22, 14))
        entry = self.ui_entry(card, show=show, justify="center")
        entry.pack(fill="x", padx=28, ipady=9, pady=(0, 10))
        if show:
            tk.Label(card, text="ההקלדה מוסתרת על המסך.",
                     font=("Arial", 9), bg=self.UI["surface"],
                     fg=self.UI["muted"]).pack(pady=(0, 8))

        buttons = tk.Frame(card, bg=self.UI["surface"])
        buttons.pack(pady=(6, 19))

        def accept():
            result["value"] = entry.get()
            dialog.destroy()

        def cancel():
            dialog.destroy()

        self.ui_button(buttons, "אישור", accept, style="primary").pack(side="right", padx=5)
        self.ui_button(buttons, "ביטול", cancel, style="soft").pack(side="right", padx=5)
        entry.bind("<Return>", lambda _event: accept())
        dialog.bind("<Escape>", lambda _event: cancel())
        entry.focus_set()
        dialog.wait_window()
        return result["value"]

    UI = {
        "background": "#f3f6fb",
        "surface": "#ffffff",
        "text": "#1d2b3d",
        "muted": "#65758b",
        "line": "#dce4ee",
        "primary": "#2866a6",
        "primary_hover": "#1f538a",
        "success": "#23856b",
        "success_hover": "#1c6d57",
        "soft": "#e8eef6",
        "soft_hover": "#dce5f0",
        "danger": "#a94755",
    }

    def ui_button(self, parent, text, command, style="primary", **kwargs):
        styles = {
            "primary": (self.UI["primary"], "#ffffff", self.UI["primary_hover"]),
            "success": (self.UI["success"], "#ffffff", self.UI["success_hover"]),
            "soft": (self.UI["soft"], self.UI["text"], self.UI["soft_hover"]),
            "danger": ("#f8e9eb", self.UI["danger"], "#f0dadd"),
        }
        bg, fg, active = styles.get(style, styles["primary"])
        options = {
            "text": text,
            "command": command,
            "font": ("Arial", 11, "bold"),
            "bg": bg,
            "fg": fg,
            "activebackground": active,
            "activeforeground": fg,
            "disabledforeground": "#98a4b3",
            "relief": "flat",
            "bd": 0,
            "highlightthickness": 0,
            "padx": 20,
            "pady": 10,
            "cursor": "hand2",
            "takefocus": True,
        }
        options.update(kwargs)
        return tk.Button(parent, **options)

    def ui_section(self, parent, title, subtitle=None, **pack_options):
        card = tk.Frame(
            parent,
            bg=self.UI["surface"],
            highlightthickness=1,
            highlightbackground=self.UI["line"],
            bd=0
        )
        card.pack(fill="x", padx=16, pady=8, **pack_options)
        heading = tk.Frame(card, bg=self.UI["surface"])
        heading.pack(fill="x", padx=18, pady=(14, 5))
        tk.Label(
            heading, text=title, font=("Arial", 14, "bold"),
            bg=self.UI["surface"], fg=self.UI["text"], anchor="e"
        ).pack(anchor="e")
        if subtitle:
            tk.Label(
                heading, text=subtitle, font=("Arial", 10),
                bg=self.UI["surface"], fg=self.UI["muted"],
                anchor="e", justify="right", wraplength=820
            ).pack(anchor="e", pady=(3, 0))
        body = tk.Frame(card, bg=self.UI["surface"])
        body.pack(fill="both", expand=True, padx=18, pady=(6, 16))
        return card, body

    def ui_entry(self, parent, value="", *, show=None, justify="right", width=None):
        entry = tk.Entry(
            parent,
            font=("Arial", 12),
            show=show or "",
            justify=justify,
            relief="flat",
            bd=0,
            bg="#f8fafd",
            fg=self.UI["text"],
            insertbackground=self.UI["text"],
            highlightthickness=1,
            highlightbackground=self.UI["line"],
            highlightcolor=self.UI["primary"],
            width=width or 20
        )
        if value:
            entry.insert(0, str(value))
        return entry

    def ui_heading(self, parent, title, subtitle=None):
        wrap = tk.Frame(parent, bg=self.UI["background"])
        wrap.pack(fill="x", padx=24, pady=(18, 10))
        tk.Label(
            wrap, text=title, font=("Arial", 21, "bold"),
            bg=self.UI["background"], fg=self.UI["text"], anchor="e"
        ).pack(anchor="e")
        if subtitle:
            tk.Label(                wrap, text=subtitle, font=("Arial", 11),
                bg=self.UI["background"], fg=self.UI["muted"],
                anchor="e", justify="right", wraplength=820
            ).pack(anchor="e", pady=(4, 0))
        return wrap

    # --------------------------------------------------------
    # כרטיס
    # --------------------------------------------------------

    def create_card(
        self,
        parent,
        key,
        icon,
        row,
        col
    ):

        cfg = CONFIG["buttons"][key]

        card = tk.Frame(
            parent,
            bg="white",
            bd=1,
            relief="solid",
            highlightthickness=1,
            highlightbackground="#dce4ee"
        )
        card.grid(
            row=row,
            column=col,
            padx=9,
            pady=9,
            sticky="nsew"
        )

        inner = tk.Frame(card, bg="white")
        inner.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=12
        )

        tk.Label(
            inner,
            text=icon,
            font=("Arial", 34),
            bg="white",
            fg="#2d6cdf"
        ).pack(pady=(0, 2))

        tk.Label(
            inner,
            text=cfg.get("title", key),
            font=("Arial", 19, "bold"),
            bg="white",
            fg="#20252b"
        ).pack()

        tk.Label(
            inner,
            text=cfg.get("description", ""),
            font=("Arial", 12),
            bg="white",
            fg="#596572",
            wraplength=370,
            justify="center"
        ).pack(pady=(6, 8))

        price = str(cfg.get("price", "")).strip()
        if cfg.get("show_price", False) and price:
            tk.Label(
                inner,
                text=f"עלות: {price}",
                font=("Arial", 12, "bold"),
                bg="white",
                fg="#238636"
            ).pack(pady=(0, 7))

        buttons = tk.Frame(inner, bg="white")
        buttons.pack(pady=(4, 2))

        tk.Button(
            buttons,
            text="התחלה",
            command=lambda k=key: self.navigate_page(k),
            font=("Arial", 13, "bold"),
            bg="#2d6cdf",
            fg="white",
            activebackground="#245bb7",
            activeforeground="white",
            relief="flat",
            padx=28,
            pady=10,
            cursor="hand2"
        ).pack(side="left", padx=5)

        tk.Button(
            buttons,
            text="איך עושים?",
            command=lambda k=key: self.show_guide(k),
            font=("Arial", 12),
            bg="#edf1f5",
            fg="#30363d",
            activebackground="#d9dfe6",
            relief="flat",
            padx=16,
            pady=10,
            cursor="hand2"
        ).pack(side="left", padx=5)

    # --------------------------------------------------------
    # הסבר
    # --------------------------------------------------------

    def show_learning_resources(self):
        dialog = self.create_modern_dialog("מרכז ההדרכה")
        dialog.resizable(True, True)
        center_window(dialog, 610, 475)
        dialog.grab_set()

        body_host, body = self.create_scrollable_body(dialog)
        self.ui_heading(body, "מרכז ההדרכה", "בחרו את סוג ההדרכה שמתאים לכם.")

        _, card_body = self.ui_section(body, "מדריכים זמינים", "אפשר לפתוח מדריך מצולם, סרטון או הסבר כתוב.")
        options = [
            ("הדרכה מצולמת: סריקה והדפסה", "מדריך שלב אחר שלב עם תמונות", lambda: self.show_steps_guide("print"), True),
            ("הדרכה מצולמת: סריקה ושליחה במייל", "הסבר מלא על שמירה ושליחת קובץ", lambda: self.show_steps_guide("email"), True),
            ("צפייה בסרטון הדרכה", "סרטון שמציג את הפעולות בעמדה", lambda: self.open_learning_resource("video"), bool(learning_resource_path("video"))),
            ("פתיחת המדריך הכתוב", "מסמך שאפשר לקרוא או להדפיס", lambda: self.open_learning_resource("pdf"), bool(learning_resource_path("pdf"))),
        ]
        for title, subtitle, action, available in options:
            if not available:
                continue
            row = tk.Frame(card_body, bg="#f7f9fc", highlightthickness=1,
                           highlightbackground=self.UI["line"])
            row.pack(fill="x", pady=5)
            text_area = tk.Frame(row, bg="#f7f9fc")
            text_area.pack(side="right", fill="both", expand=True, padx=14, pady=9)
            tk.Label(text_area, text=title, font=("Arial", 11, "bold"),
                     bg="#f7f9fc", fg=self.UI["text"], anchor="e").pack(anchor="e")
            tk.Label(text_area, text=subtitle, font=("Arial", 9),
                     bg="#f7f9fc", fg=self.UI["muted"], anchor="e").pack(anchor="e", pady=(2, 0))
            self.ui_button(row, "פתיחה", lambda fn=action: (dialog.destroy(), fn()),
                           style="primary", padx=16, pady=8).pack(side="left", padx=10, pady=9)

        self.ui_button(body, "חזרה למסך הראשי", dialog.destroy,
                       style="soft").pack(pady=(3, 15))

    def open_learning_resource(self, resource_key):
        path = learning_resource_path(resource_key)
        if not path:
            self.show_notice(
                "info", "חומר ההדרכה לא נמצא",
                "קובץ ההדרכה אינו נמצא בתיקיית התוכנה. פנו למנהל העמדה.", parent=self
            )
            return
        if resource_key == "pdf":
            self.preview_file(path, parent=self)
        elif resource_key == "video":
            self.video_player(path, parent=self)
        else:
            self.show_notice("info", "סוג ההדרכה אינו מוכר", "לא ניתן לפתוח את סוג ההדרכה הזה מתוך העמדה.", parent=self)

    def show_help(self):
        dialog = self.create_modern_dialog("מרכז עזרה")
        dialog.resizable(True, True)
        center_window(dialog, 620, 490)
        dialog.grab_set()

        body_host, body = self.create_scrollable_body(dialog)
        self.ui_heading(body, "איך משתמשים בעמדה?", "לא צריך להכיר מחשבים. בוחרים פעולה ופועלים לפי ההסבר.")

        _, card_body = self.ui_section(body, "שלושה צעדים פשוטים")
        steps = [
            ("1", "בוחרים שירות", "למשל סריקה, הדפסה או שליחת אימייל."),
            ("2", "קוראים את ההסבר", "החלון הבא מסביר מה עומדים לעשות."),
            ("3", "לוחצים על הכפתור הראשי", "הכלי ייפתח בתוך עמדת השירות ותוכלו להמשיך."),
        ]
        for number, title, detail in steps:
            row = tk.Frame(card_body, bg="#f7f9fc")
            row.pack(fill="x", pady=5)
            tk.Label(row, text=number, font=("Arial", 14, "bold"),
                     bg="#e6eef8", fg=self.UI["primary"], width=3, pady=9).pack(side="right", padx=(0, 12))
            text_area = tk.Frame(row, bg="#f7f9fc")
            text_area.pack(side="right", fill="x", expand=True, pady=7)
            tk.Label(text_area, text=title, font=("Arial", 11, "bold"),
                     bg="#f7f9fc", fg=self.UI["text"], anchor="e").pack(anchor="e")
            tk.Label(text_area, text=detail, font=("Arial", 10),
                     bg="#f7f9fc", fg=self.UI["muted"], anchor="e").pack(anchor="e", pady=(2, 0))

        tip = tk.Label(
            body,
            text="נתקעתם? אפשר לחזור למסך הראשי ולפתוח את מרכז ההדרכה. אם התוכנה לא נפתחת, פנו למנהל העמדה.",
            font=("Arial", 10, "bold"), bg="#eaf1f8", fg="#52667e",
            wraplength=530, justify="center", padx=16, pady=12
        )
        tip.pack(fill="x", padx=20, pady=(0, 8))
        self.ui_button(body, "הבנתי, תודה", dialog.destroy).pack(pady=(0, 16))

    def show_explanation(self, key):
        cfg = CONFIG["buttons"].get(key, {})
        title = cfg.get("title", "פעולה")
        dialog = self.create_modern_dialog(title)
        dialog.resizable(True, True)
        center_window(dialog, 600, 430)
        dialog.grab_set()

        body_host, body = self.create_scrollable_body(dialog)
        self.ui_heading(body, title, cfg.get("description", ""))

        _, info = self.ui_section(body, "מה יקרה עכשיו?", "הכלי ייפתח בתוך עמדת השירות.")
        tk.Label(
            info,
            text="פעלו לפי ההוראות שיופיעו בחלון הבא.\nאפשר לחזור למסך הראשי בכל שלב ולפתוח את המדריך.",
            font=("Arial", 12), bg=self.UI["surface"], fg=self.UI["text"],
            justify="center", wraplength=495
        ).pack(fill="x", pady=(4, 10))
        price = str(cfg.get("price", "")).strip()
        if cfg.get("show_price", False) and price:
            tk.Label(info, text=f"עלות השירות: {price}",
                     font=("Arial", 12, "bold"), bg=self.UI["surface"],
                     fg=self.UI["success"]).pack(pady=(3, 0))

        actions = tk.Frame(body, bg=self.UI["background"])
        actions.pack(fill="x", padx=22, pady=(7, 16))
        self.ui_button(actions, "התחלת הפעולה", lambda: self.confirm_launch(dialog, key),
                       style="primary", padx=20).pack(side="right", padx=5)
        self.ui_button(actions, "הראו לי איך", lambda: (dialog.destroy(), self.show_guide(key)),
                       style="soft").pack(side="right", padx=5)
        self.ui_button(actions, "חזרה", dialog.destroy, style="soft").pack(side="left", padx=5)

    def show_guide(self, key):
        cfg = CONFIG["buttons"].get(key, {})
        dialog = self.create_modern_dialog("מדריך פשוט")
        dialog.resizable(True, True)
        center_window(dialog, 600, 430)
        dialog.grab_set()

        body_host, body = self.create_scrollable_body(dialog)
        self.ui_heading(body, "מדריך פשוט", cfg.get("title", ""))
        _, card_body = self.ui_section(body, "כך מבצעים את הפעולה")
        guide_text = cfg.get("guide", "אין הסבר שהוגדר.")
        tk.Label(
            card_body, text=guide_text, font=("Arial", 13),
            bg=self.UI["surface"], fg=self.UI["text"],
            wraplength=490, justify="right", anchor="e"
        ).pack(fill="both", expand=True, pady=8)

        actions = tk.Frame(body, bg=self.UI["background"])
        actions.pack(fill="x", padx=22, pady=(2, 16))
        self.ui_button(actions, "חזרה להסבר", lambda: (dialog.destroy(), self.show_explanation(key)),
                       style="primary").pack(side="right", padx=5)
        self.ui_button(actions, "סגירה", dialog.destroy, style="soft").pack(side="left", padx=5)

    def show_steps_guide(self, guide_key):
        guide = GUIDES[guide_key]
        steps = guide["steps"]
        dialog = self.create_modern_dialog("הדרכה: " + guide["title"])
        screen_width = dialog.winfo_screenwidth()
        screen_height = dialog.winfo_screenheight()
        center_window(dialog, min(760, screen_width - 60), min(760, screen_height - 80))
        dialog.grab_set()
        dialog.configure(bg=self.UI["background"])

        state = {"index": 0, "photo": None}
        body_host, body = self.create_scrollable_body(dialog)
        self.ui_heading(body, guide["title"], "עברו שלב אחר שלב. אפשר לחזור לשלב הקודם בכל רגע.")

        panel = tk.Frame(body, bg=self.UI["surface"],
                         highlightthickness=1, highlightbackground=self.UI["line"])
        panel.pack(fill="both", expand=True, padx=22, pady=(0, 12))

        counter_label = tk.Label(panel, font=("Arial", 11, "bold"),
                                 bg=self.UI["surface"], fg=self.UI["primary"])
        counter_label.pack(pady=(15, 8))
        progress_bg = tk.Frame(panel, bg="#e7edf5", height=7)
        progress_bg.pack(fill="x", padx=28)
        progress_bg.pack_propagate(False)
        progress_fill = tk.Frame(progress_bg, bg=self.UI["primary"], height=7)
        image_label = tk.Label(panel, bg=self.UI["surface"])
        image_label.pack(pady=12)
        text_label = tk.Label(
            panel, font=("Arial", 15, "bold"), bg=self.UI["surface"],
            fg=self.UI["text"], wraplength=640, justify="center"
        )
        text_label.pack(fill="x", padx=26, pady=(5, 18))

        nav = tk.Frame(body_host, bg=self.UI["background"])
        nav.pack(fill="x", padx=22, pady=(0, 12))

        def render():
            index = state["index"]
            text, image_name = steps[index]
            counter_label.config(text=f"שלב {index + 1} מתוך {len(steps)}")
            text_label.config(text=text)
            progress_fill.place(relx=0, rely=0, relheight=1,
                                relwidth=(index + 1) / len(steps))
            path = guide_image_path(image_name)
            photo = None
            if path:
                try:
                    photo = tk.PhotoImage(file=path)
                except Exception:
                    photo = None
            state["photo"] = photo
            image_label.config(image=photo if photo else "",
                               text="" if photo else "תמונת ההדרכה אינה זמינה",
                               fg=self.UI["muted"], font=("Arial", 10))
            prev_button.config(state="normal" if index > 0 else "disabled")
            next_button.config(text="סיום ההדרכה" if index == len(steps) - 1 else "השלב הבא ←")

        def go_next():
            if state["index"] < len(steps) - 1:
                state["index"] += 1
                render()
            else:
                dialog.destroy()

        def go_prev():
            if state["index"] > 0:
                state["index"] -= 1
                render()

        prev_button = self.ui_button(nav, "→ השלב הקודם", go_prev, style="soft")
        prev_button.pack(side="right")
        next_button = self.ui_button(nav, "השלב הבא ←", go_next, style="primary")
        next_button.pack(side="left")
        self.ui_button(nav, "יציאה", dialog.destroy, style="soft").pack(side="left", padx=8)
        render()

    def confirm_launch(
        self,
        dialog,
        key
    ):

        try:
            dialog.grab_release()
        except Exception:
            pass

        dialog.destroy()

        self.launch(
            key
        )

    def launch(
        self,
        key
    ):
        """Open the built-in service modules; no external desktop app is launched."""
        if key == "scan":
            self.scan_dialog()
            return
        if key == "print":
            self.print_dialog()
            return
        if key == "email":
            self.email_dialog()
            return
        if key == "web":
            self.navigate_page("web")
            return
        if key == "share":
            self.open_shared_folder()
            return

        self.show_notice(
            "info",
            "השירות אינו זמין",
            "השירות שבחרתם אינו מוגדר בעמדה. פנו למנהל העמדה.",
            parent=self
        )

    # ========================================================
    # סריקה פנימית באמצעות Windows Image Acquisition (WIA)
    # ========================================================

    def scan_dialog(self, on_close=None):
        win = self.create_modern_dialog("סריקת מסמך")
        center_window(win, 860, 690)
        win.grab_set()

        body_host, body = self.create_scrollable_body(win)
        self.ui_heading(body, "סריקת מסמך", "הניחו דף אחד בסורק. אפשר לסרוק כמה דפים ולשמור את כולם בקובץ PDF אחד.")

        _, settings = self.ui_section(body, "הגדרות סריקה", "בחרו סורק, איכות וצבע לפני תחילת הסריקה.")
        row = tk.Frame(settings, bg=self.UI["surface"])
        row.pack(fill="x", pady=4)
        tk.Label(row, text="סורק:", font=("Arial", 10, "bold"), bg=self.UI["surface"], fg=self.UI["text"]).pack(side="right", padx=(0, 8))
        scanner_var = tk.StringVar()
        scanner_box = ttk.Combobox(row, textvariable=scanner_var, state="readonly", font=("Arial", 11), width=42)
        scanner_box.pack(side="right", padx=6)
        refresh_button = self.ui_button(row, "רענון סורקים", lambda: refresh_devices(), style="soft", padx=12, pady=7)
        refresh_button.pack(side="right", padx=6)

        options = tk.Frame(settings, bg=self.UI["surface"])
        options.pack(fill="x", pady=(10, 2))
        tk.Label(options, text="איכות:", font=("Arial", 10, "bold"), bg=self.UI["surface"], fg=self.UI["text"]).pack(side="right", padx=(0, 8))
        dpi_var = tk.StringVar(value="300")
        ttk.Combobox(options, textvariable=dpi_var, values=("150", "200", "300", "600"), state="readonly", width=8).pack(side="right", padx=6)
        tk.Label(options, text="נקודות לאינץ׳", font=("Arial", 9), bg=self.UI["surface"], fg=self.UI["muted"]).pack(side="right", padx=(0, 14))
        tk.Label(options, text="צבע:", font=("Arial", 10, "bold"), bg=self.UI["surface"], fg=self.UI["text"]).pack(side="right", padx=(10, 6))
        mode_var = tk.StringVar(value="צבע")
        ttk.Combobox(options, textvariable=mode_var, values=("צבע", "גווני אפור", "שחור לבן / טקסט"), state="readonly", width=18).pack(side="right", padx=6)

        _, preview_body = self.ui_section(body, "תצוגה מקדימה", "לאחר סריקה תופיע כאן תמונת הדף. אפשר להוסיף דפים נוספים.")
        preview_box = tk.Frame(preview_body, bg="#edf2f8", height=250, highlightthickness=1, highlightbackground=self.UI["line"])
        preview_box.pack(fill="both", expand=True)
        preview_box.pack_propagate(False)
        preview_label = tk.Label(preview_box, text="עדיין לא נסרק מסמך", font=("Arial", 14), bg="#edf2f8", fg=self.UI["muted"])
        preview_label.pack(expand=True)
        state = {"devices": [], "pages": [], "photo": None, "busy": False, "refreshing": False,
                 "action_pdf_path": None, "action_pdf_page_count": 0}
        status = tk.Label(body, text="ממתין לסריקה", font=("Arial", 10, "bold"), bg=self.UI["background"], fg=self.UI["muted"], anchor="e")
        status.pack(fill="x", padx=26, pady=(0, 4))

        def refresh_devices():
            if state.get("refreshing"):
                return
            state["refreshing"] = True
            scanner_box.configure(state="disabled")
            refresh_button.configure(state="disabled")
            status.config(text="בודק אילו סורקים מחוברים…", fg=self.UI["primary"])

            try:
                twain_parent_hwnd = int(win.winfo_id())
            except Exception:
                twain_parent_hwnd = 0

            def worker():
                found = []
                error = None
                details = []
                windows_devices = []
                try:
                    twain_names, twain_detail = _enumerate_twain_scanners(twain_parent_hwnd)
                    if twain_names:
                        found.extend({
                            "name": name, "id": name, "backend": "TWAIN"
                        } for name in twain_names)
                    details.append(twain_detail)

                    wia_devices, wia_detail = _enumerate_wia_scanners()
                    for device in wia_devices:
                        normalized = device["name"].strip().casefold()
                        if not any(item["name"].strip().casefold() == normalized for item in found):
                            found.append({
                                "name": device["name"],
                                "id": device["id"],
                                "backend": "WIA"
                            })
                    details.append(wia_detail)

                    if not found:
                        windows_devices = _windows_scanner_hardware()
                except Exception as exc:
                    error = "לא הצלחנו לבדוק את הסורק: " + str(exc)[:170]
                detail = " | ".join(part for part in details if part)

                def finish():
                    state["refreshing"] = False
                    try:
                        if not win.winfo_exists():
                            return
                        scanner_box.configure(state="readonly")
                        refresh_button.configure(state="normal")
                        state["devices"] = found
                        scanner_box["values"] = [
                            f'{item["name"]}  ·  {item.get("backend", "WIA")}'
                            for item in found
                        ]
                        if error:
                            status.config(text=error, fg=self.UI["danger"])
                        elif found:
                            scanner_box.current(0)
                            status.config(
                                text=f"נמצאו {len(found)} מקורות סריקה. {detail}",
                                fg=self.UI["success"]
                            )
                        else:
                            scanner_var.set("")
                            if windows_devices:
                                device_text = ", ".join(windows_devices[:3])
                                status.config(
                                    text=("Windows מזהה את ההתקן: " + device_text +
                                          ". לא נמצא מקור סריקה TWAIN או WIA. "
                                          "בדקו שמותקן Epson Scan 2 ושמנהל ההתקן שלו מעודכן. "
                                          + detail[:160]),
                                    fg=self.UI["danger"]
                                )
                            else:
                                status.config(
                                    text=("לא נמצאו מקורות סריקה TWAIN או WIA. "
                                          "בדקו חיבור USB/רשת והתקנת Epson Scan 2. "
                                          + detail[:160]),
                                    fg=self.UI["danger"]
                                )
                    except tk.TclError:
                        pass

                try:
                    self._post_ui(finish)
                except tk.TclError:
                    pass

            threading.Thread(target=worker, name="GemachScannerDiscovery", daemon=True).start()

        def on_scan_complete(path=None, error=None):
            state["busy"] = False
            scan_button.config(state="normal", text="סריקת דף")
            if error:
                status.config(text="הסריקה לא הצליחה.", fg=self.UI["danger"])
                self.show_notice("error", "לא הצלחנו לסרוק", "בדקו שהדף מונח בסורק ושהמכשיר פנוי.\n\n" + error, parent=win)
                return
            state["pages"].append(path)
            state["action_pdf_path"] = None
            state["action_pdf_page_count"] = 0
            try:
                from PIL import Image, ImageTk
                image = Image.open(path).convert("RGB")
                image.thumbnail((590, 215))
                photo = ImageTk.PhotoImage(image)
                state["photo"] = photo
                preview_label.config(image=photo, text="")
            except Exception:
                preview_label.config(image="", text="הדף נסרק ונשמר בהצלחה.")
            status.config(text=f"נסרקו {len(state['pages'])} דפים. אפשר להוסיף דף או לשמור ל-PDF.", fg=self.UI["success"])
            save_button.config(state="normal")
            clear_button.config(state="normal")
            email_scan_button.config(state="normal")
            print_scan_button.config(state="normal")

        def start_scan():
            if state["busy"]:
                return
            index = scanner_box.current()
            if index < 0 or index >= len(state["devices"]):
                self.show_notice("warning", "בחירת סורק", "בחרו סורק מהרשימה או לחצו על רענון סורקים.", parent=win)
                return
            selected_device = state["devices"][index]
            device_id = selected_device["id"]
            backend = selected_device.get("backend", "WIA")
            dpi = int(dpi_var.get())
            mode = {"צבע": 1, "גווני אפור": 2, "שחור לבן / טקסט": 4}.get(mode_var.get(), 1)
            pixel_type = {"צבע": "color", "גווני אפור": "gray",
                          "שחור לבן / טקסט": "bw"}.get(mode_var.get(), "color")
            try:
                scanner_parent_hwnd = int(win.winfo_id())
            except Exception:
                scanner_parent_hwnd = 0
            scan_dir = os.path.join(self.session_dir, "scans")
            os.makedirs(scan_dir, exist_ok=True)
            output = os.path.join(scan_dir, "scan_" + uuid.uuid4().hex + ".png")
            state["busy"] = True
            self._job_started()
            scan_button.config(state="disabled", text="סורק כעת…")
            status.config(text="הסורק עובד. נא להמתין ולא להוציא את הדף.", fg=self.UI["primary"])

            def worker():
                error = None
                try:
                    if backend == "TWAIN":
                        import twain
                        result = twain.acquire(
                            path=output,
                            ds_name=device_id,
                            dpi=dpi,
                            pixel_type=pixel_type,
                            parent_window=scanner_parent_hwnd,
                            show_ui=True,
                            modal=True,
                        )
                        if result is None:
                            raise RuntimeError("הסריקה בוטלה בחלון Epson Scan 2.")
                        if not os.path.exists(output):
                            raise RuntimeError("Epson Scan 2 לא יצר את קובץ הסריקה.")
                    else:
                        import pythoncom
                        import win32com.client
                        pythoncom.CoInitialize()
                        try:
                            manager = None
                            manager_errors = []
                            for create_manager in (
                                win32com.client.Dispatch,
                                getattr(win32com.client, "DispatchEx", win32com.client.Dispatch),
                            ):
                                try:
                                    manager = create_manager("WIA.DeviceManager")
                                    break
                                except Exception as manager_exc:
                                    manager_errors.append(str(manager_exc)[:100])
                            if manager is None:
                                raise RuntimeError(
                                    "Windows לא הצליח לפתוח את שירות הסריקה WIA: "
                                    + " | ".join(manager_errors[:2])
                                )
                            info_match = None
                            for item_index in range(1, int(manager.DeviceInfos.Count) + 1):
                                try:
                                    item_info = manager.DeviceInfos.Item(item_index)
                                    if int(item_info.Type) == 1 and str(item_info.DeviceID) == device_id:
                                        info_match = item_info
                                        break
                                except Exception:
                                    continue
                            if info_match is None:
                                raise RuntimeError(
                                    "הסורק שנבחר אינו מופיע עוד בממשק WIA. "
                                    "נתקו וחברו מחדש את הסורק, ולחצו על 'רענון סורקים'."
                                )
                            device = info_match.Connect()
                            scan_item = device.Items.Item(1)
                            for property_id, value in ((6146, mode), (6147, dpi), (6148, dpi)):
                                try:
                                    scan_item.Properties.Item(str(property_id)).Value = value
                                except Exception:
                                    try:
                                        scan_item.Properties.Item(property_id).Value = value
                                    except Exception:
                                        pass
                            image_file = scan_item.Transfer("{B96B3CAF-0728-11D3-9D7B-0000F81EF32E}")
                            image_file.SaveFile(output)
                        finally:
                            pythoncom.CoUninitialize()
                except Exception as exc:
                    error = str(exc)
                self._job_finished()
                try:
                    self._post_ui(lambda p=output, e=error: on_scan_complete(p if not e and os.path.exists(p) else None, e or ("קובץ הסריקה לא נוצר." if not os.path.exists(p) else None)))
                except Exception:
                    pass
            threading.Thread(target=worker, daemon=True).start()

        def clear_pages():
            for temp_path in list(state["pages"]):
                try:
                    if os.path.commonpath([os.path.realpath(self.session_dir), os.path.realpath(temp_path)]) == os.path.realpath(self.session_dir):
                        os.remove(temp_path)
                except (OSError, ValueError):
                    pass
            state["pages"].clear()
            state["photo"] = None
            state["action_pdf_path"] = None
            state["action_pdf_page_count"] = 0
            preview_label.config(image="", text="עדיין לא נסרק מסמך")
            save_button.config(state="disabled")
            clear_button.config(state="disabled")
            email_scan_button.config(state="disabled")
            print_scan_button.config(state="disabled")
            status.config(text="הסריקות נמחקו מהתצוגה. אפשר להתחיל מחדש.", fg=self.UI["muted"])

        def save_pdf():
            if not state["pages"]:
                return
            destination = self.internal_file_dialog(
                parent=win, title="שמירת הסריקה", mode="save", defaultextension=".pdf",
                initialdir=self._session_documents_dir(), initialfile="סריקה.pdf",
                filetypes=(("מסמך PDF", "*.pdf"), ("תמונת PNG", "*.png"))
            )
            if not destination:
                return
            try:
                from PIL import Image
                images = [Image.open(path).convert("RGB") for path in state["pages"]]
                if destination.lower().endswith(".png") and len(images) == 1:
                    images[0].save(destination, format="PNG")
                elif destination.lower().endswith(".png"):
                    raise ValueError("כדי לשמור כמה דפים, בחרו PDF. PNG מתאים לדף יחיד.")
                else:
                    images[0].save(destination, "PDF", save_all=True, append_images=images[1:], resolution=int(dpi_var.get()))
                for image in images:
                    image.close()
                if destination.lower().endswith(".pdf"):
                    state["action_pdf_path"] = destination
                    state["action_pdf_page_count"] = len(state["pages"])
                else:
                    state["action_pdf_path"] = None
                    state["action_pdf_page_count"] = 0
                # Keep a session copy available in the document center even if
                # the user chose another explicit save location.
                try:
                    self._copy_into_session(destination)
                except Exception:
                    pass
                self.show_notice("info", "הסריקה נשמרה", f"הקובץ נשמר בהצלחה:\n{destination}\nאפשר למצוא גם עותק זמני ב'המסמכים שלי'.", parent=win)
            except Exception as exc:
                self.show_notice("error", "שמירת הסריקה נכשלה", str(exc), parent=win)

        def get_scan_pdf_for_action():
            """Return a PDF containing all current scan pages for print/email actions."""
            pages = state["pages"]
            if not pages:
                self.show_notice("warning", "אין סריקה לשליחה", "סרקו לפחות דף אחד לפני בחירת הדפסה או שליחה במייל.", parent=win)
                return None

            cached = state.get("action_pdf_path")
            if (cached and os.path.isfile(cached)
                    and state.get("action_pdf_page_count") == len(pages)):
                return cached

            try:
                from PIL import Image
                documents_dir = self._session_documents_dir()
                os.makedirs(documents_dir, exist_ok=True)
                pdf_path = os.path.join(
                    documents_dir, "סריקה_" + uuid.uuid4().hex[:10] + ".pdf"
                )
                images = []
                try:
                    for page_path in pages:
                        with Image.open(page_path) as source:
                            images.append(source.convert("RGB"))
                    if not images:
                        raise ValueError("לא נמצאו דפים תקינים בסריקה.")
                    images[0].save(
                        pdf_path, "PDF", save_all=True,
                        append_images=images[1:], resolution=int(dpi_var.get())
                    )
                finally:
                    for image in images:
                        image.close()

                state["action_pdf_path"] = pdf_path
                state["action_pdf_page_count"] = len(pages)
                return pdf_path
            except Exception as exc:
                self.show_notice(
                    "error", "לא ניתן להכין את הסריקה",
                    "לא הצלחנו להכין קובץ לשליחה או להדפסה.\n\n" + str(exc),
                    parent=win
                )
                return None

        def print_scanned_document():
            pdf_path = get_scan_pdf_for_action()
            if pdf_path:
                self.print_dialog(path=pdf_path, parent=win)

        def email_scanned_document():
            pdf_path = get_scan_pdf_for_action()
            if pdf_path:
                self.email_dialog(initial_attachments=[pdf_path], parent=win)

        footer = tk.Frame(body_host, bg=self.UI["background"])
        footer.pack(fill="x", padx=24, pady=(6, 12))
        self.ui_button(footer, "סגירה", win.destroy, style="soft").pack(side="left")
        clear_button = self.ui_button(footer, "ניקוי דפים", clear_pages, style="soft", state="disabled").pack(side="left", padx=8)
        # Keep the actual button handle for enabling/disabling it after scanning.
        clear_button = footer.winfo_children()[-1]
        save_button = self.ui_button(footer, "שמירת כל הדפים ל-PDF", save_pdf, style="success", state="disabled")
        save_button.pack(side="left", padx=8)
        email_scan_button = self.ui_button(footer, "שליחה במייל", email_scanned_document, style="soft", state="disabled")
        email_scan_button.pack(side="left", padx=6)
        print_scan_button = self.ui_button(footer, "הדפסת הסריקה", print_scanned_document, style="soft", state="disabled")
        print_scan_button.pack(side="left", padx=6)
        scan_button = self.ui_button(footer, "סריקת דף", start_scan, style="primary")
        scan_button.pack(side="right")
        refresh_devices()
        if on_close:
            def _scan_closed(event):
                if event.widget is win:
                    try:
                        self.after(120, on_close)
                    except tk.TclError:
                        pass
            win.bind("<Destroy>", _scan_closed)

    # ========================================================
    # הדפסה פנימית של PDF ותמונות
    # ========================================================

    def print_dialog(self, path=None, parent=None):
        dialog_parent = parent or self
        if path is None:
            path = self.internal_file_dialog(
                parent=dialog_parent, title="בחירת מסמך להדפסה", mode="open",
                filetypes=(("מסמכי PDF ותמונות", "*.pdf *.png *.jpg *.jpeg *.bmp *.tif *.tiff"),
                           ("מסמך PDF", "*.pdf"), ("תמונות", "*.png *.jpg *.jpeg *.bmp *.tif *.tiff"))
            )
        if not path:
            return
        if os.path.splitext(path)[1].lower() not in (".pdf", ".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"):
            self.show_notice("warning", "סוג קובץ לא נתמך", "אפשר להדפיס מתוך העמדה קובצי PDF ותמונות. שמרו מסמך מסוג אחר כ-PDF תחילה.", parent=dialog_parent)
            return
        win = self.create_modern_dialog("הדפסת מסמך", parent=dialog_parent)
        center_window(win, min(860, win.winfo_screenwidth() - 40), min(700, win.winfo_screenheight() - 50))
        win.grab_set()
        body_host, body = self.create_scrollable_body(win)
        self.ui_heading(body, "הדפסת מסמך", "בחרו מדפסת, מספר עותקים ועמודים. המסמך יודפס מתוך עמדת השירות.")
        _, file_body = self.ui_section(body, "המסמך שנבחר")
        tk.Label(file_body, text=os.path.basename(path), font=("Arial", 11, "bold"), bg=self.UI["surface"], fg=self.UI["text"], anchor="e").pack(fill="x")
        tk.Label(file_body, text=path, font=("Arial", 9), bg=self.UI["surface"], fg=self.UI["muted"], anchor="e").pack(fill="x", pady=(4, 0))
        _, preview_body = self.ui_section(body, "תצוגה מקדימה", "כך נראה העמוד הראשון לפני ההדפסה.")
        preview_holder = tk.Frame(preview_body, bg="#edf2f8", height=150)
        preview_holder.pack(fill="x")
        preview_holder.pack_propagate(False)
        preview_label = tk.Label(preview_holder, text="טוען תצוגה מקדימה…", bg="#edf2f8", fg=self.UI["muted"], font=("Arial", 10))
        preview_label.pack(expand=True)
        preview_reference = {"photo": None}
        _, options = self.ui_section(body, "הגדרות הדפסה")
        printer_names = []
        default_printer = ""
        tk.Label(options, text="מדפסת:", font=("Arial", 10, "bold"), bg=self.UI["surface"], fg=self.UI["text"]).grid(row=0, column=2, sticky="e", pady=7)
        printer_var = tk.StringVar(value="")
        printer_box = ttk.Combobox(options, textvariable=printer_var, values=(), state="disabled", width=45)
        printer_box.grid(row=0, column=1, sticky="ew", padx=8, pady=7)
        tk.Label(options, text="מספר עותקים:", font=("Arial", 10, "bold"), bg=self.UI["surface"], fg=self.UI["text"]).grid(row=1, column=2, sticky="e", pady=7)
        copies_var = tk.StringVar(value="1")
        ttk.Spinbox(options, from_=1, to=20, textvariable=copies_var, width=8).grid(row=1, column=1, sticky="e", padx=8, pady=7)
        tk.Label(options, text="עמודים (לדוגמה 1-3,5 או הכל):", font=("Arial", 10, "bold"), bg=self.UI["surface"], fg=self.UI["text"]).grid(row=2, column=2, sticky="e", pady=7)
        pages_entry = self.ui_entry(options, "הכל", justify="left")
        pages_entry.grid(row=2, column=1, sticky="ew", padx=8, pady=7, ipady=7)
        color_var = tk.StringVar(value="צבע")
        tk.Label(options, text="הדפסה:", font=("Arial", 10, "bold"), bg=self.UI["surface"], fg=self.UI["text"]).grid(row=3, column=2, sticky="e", pady=7)
        ttk.Combobox(options, textvariable=color_var, values=("צבע", "שחור לבן"), state="readonly", width=15).grid(row=3, column=1, sticky="e", padx=8, pady=7)
        options.columnconfigure(1, weight=1)
        status = tk.Label(body, text="", font=("Arial", 10), bg=self.UI["background"], fg=self.UI["muted"], anchor="e")
        status.pack(fill="x", padx=25, pady=5)
        status.config(text="מאתר מדפסות ומכין תצוגה מקדימה…", fg=self.UI["primary"])
        busy = {"value": False}

        def begin_print():
            if busy["value"]:
                return
            if not printer_var.get():
                self.show_notice("warning", "בחירת מדפסת", "לא נמצאה מדפסת. חברו מדפסת והתקינו את מנהל ההתקן שלה.", parent=win)
                return
            try:
                copies = int(copies_var.get())
                if copies < 1 or copies > 20:
                    raise ValueError("אפשר לבחור בין עותק אחד ל-20 עותקים.")
            except Exception as exc:
                self.show_notice("warning", "מספר עותקים לא תקין", str(exc), parent=win)
                return
            busy["value"] = True
            self._job_started()
            print_button.config(state="disabled", text="מדפיס…")
            status.config(text="המסמך נשלח למדפסת. נא להמתין…", fg=self.UI["primary"])
            printer_name = printer_var.get()
            page_spec = pages_entry.get().strip()
            color_mode = color_var.get()

            def worker():
                error = None
                page_count = 0
                dc = None
                document_started = False
                try:
                    import win32print
                    import win32ui
                    import win32con
                    from PIL import Image, ImageWin
                    ext = os.path.splitext(path)[1].lower()
                    pages = []
                    if ext == ".pdf":
                        import fitz
                        document = fitz.open(path)
                        page_indexes = parse_page_spec(page_spec, document.page_count)
                        for page_index in page_indexes:
                            pix = document.load_page(page_index).get_pixmap(matrix=fitz.Matrix(1.6, 1.6), alpha=False)
                            import io
                            pages.append(Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB"))
                        document.close()
                    else:
                        with Image.open(path) as source_image:
                            count = getattr(source_image, "n_frames", 1)
                            page_indexes = parse_page_spec(page_spec, count)
                            for page_index in page_indexes:
                                source_image.seek(page_index)
                                pages.append(source_image.convert("RGB"))
                    dc = win32ui.CreateDC()
                    dc.CreatePrinterDC(printer_name)
                    printable_width = dc.GetDeviceCaps(win32con.HORZRES)
                    printable_height = dc.GetDeviceCaps(win32con.VERTRES)
                    dc.StartDoc(os.path.basename(path))
                    document_started = True
                    for _copy in range(copies):
                        for image in pages:
                            if color_mode == "שחור לבן":
                                image = image.convert("L").convert("RGB")
                            image.thumbnail((printable_width, printable_height), Image.Resampling.LANCZOS)
                            x = max(0, (printable_width - image.width) // 2)
                            y = max(0, (printable_height - image.height) // 2)
                            dc.StartPage()
                            ImageWin.Dib(image).draw(dc.GetHandleOutput(), (x, y, x + image.width, y + image.height))
                            dc.EndPage()
                            page_count += 1
                    dc.EndDoc()
                    document_started = False
                except Exception as exc:
                    error = str(exc)
                    if dc is not None and document_started:
                        try:
                            dc.AbortDoc()
                        except Exception:
                            pass
                finally:
                    if dc is not None:
                        try:
                            dc.DeleteDC()
                        except Exception:
                            pass
                self._job_finished()
                def finish():
                    busy["value"] = False
                    print_button.config(state="normal", text="הדפסת המסמך")
                    if error:
                        status.config(text="ההדפסה לא הושלמה.", fg=self.UI["danger"])
                        self.show_notice("error", "ההדפסה נכשלה", "לא הצלחנו להדפיס את המסמך. בדקו שהמדפסת מוכנה.\n\n" + error, parent=win)
                    else:
                        status.config(text=f"נשלחו {page_count} דפים למדפסת.", fg=self.UI["success"])
                        self.show_notice("info", "המסמך נשלח להדפסה", f"נשלחו {page_count} דפים למדפסת {printer_name}.", parent=win)
                try:
                    self._post_ui(finish)
                except Exception:
                    pass
            threading.Thread(target=worker, daemon=True).start()

        footer = tk.Frame(body_host, bg=self.UI["background"])
        footer.pack(fill="x", padx=24, pady=(6, 12))
        self.ui_button(footer, "סגירה", win.destroy, style="soft").pack(side="left")
        print_button = self.ui_button(footer, "הדפסת המסמך", begin_print, style="primary", state="disabled")
        print_button.pack(side="right")

        def load_print_setup():
            def worker():
                names = []
                default_name = ""
                printer_error = None
                preview_bytes = None
                preview_error = None
                try:
                    import win32print
                    flags = win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS
                    names = [row[2] for row in win32print.EnumPrinters(flags)]
                    try:
                        default_name = win32print.GetDefaultPrinter()
                    except Exception:
                        default_name = ""
                except Exception as exc:
                    printer_error = str(exc)
                try:
                    import io
                    from PIL import Image
                    extension = os.path.splitext(path)[1].lower()
                    if extension == ".pdf":
                        import fitz
                        with fitz.open(path) as pdf_preview:
                            if pdf_preview.page_count:
                                pix = pdf_preview.load_page(0).get_pixmap(matrix=fitz.Matrix(0.7, 0.7), alpha=False)
                                image = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
                            else:
                                image = None
                    else:
                        with Image.open(path) as source_preview:
                            image = source_preview.convert("RGB")
                    if image is not None:
                        image.thumbnail((760, 138))
                        buffer = io.BytesIO()
                        image.save(buffer, format="PNG")
                        preview_bytes = buffer.getvalue()
                        image.close()
                except Exception as exc:
                    preview_error = str(exc)

                def finish_setup():
                    try:
                        if not win.winfo_exists():
                            return
                        printer_box.configure(state="readonly" if names else "disabled")
                        printer_box["values"] = names
                        if names:
                            printer_var.set(default_name if default_name in names else names[0])
                            print_button.configure(state="normal")
                        else:
                            printer_var.set("")
                            status.config(text="לא נמצאה מדפסת מותקנת במחשב. אפשר לחבר מדפסת ולפתוח מחדש.", fg=self.UI["danger"])
                        if printer_error and not names:
                            status.config(text="לא הצלחנו לבדוק מדפסות: " + printer_error[:140], fg=self.UI["danger"])
                        if preview_bytes:
                            from PIL import Image, ImageTk
                            image = Image.open(io.BytesIO(preview_bytes))
                            preview_reference["photo"] = ImageTk.PhotoImage(image)
                            preview_label.config(image=preview_reference["photo"], text="")
                            image.close()
                        elif preview_error:
                            preview_label.config(text="לא ניתן להציג תצוגה מקדימה. אפשר להמשיך להדפסה.")
                        if names:
                            status.config(text=f"נמצאו {len(names)} מדפסות. אפשר להגדיר את ההדפסה.", fg=self.UI["success"])
                    except tk.TclError:
                        pass

                try:
                    self._post_ui(finish_setup)
                except tk.TclError:
                    pass

            threading.Thread(target=worker, name="GemachPrinterDiscovery", daemon=True).start()

        load_print_setup()

    # ========================================================
    # דפדפן בסיסי בתוך התוכנה
    # ========================================================

    def web_browser(self):
        """Start Qt WebEngine as a child HWND hosted inside the main content area."""
        if os.name != "nt":
            self._set_browser_status("הדפדפן המוטמע זמין ב-Windows בלבד", error=True)
            return

        host = getattr(self, "_browser_host", None)
        if host is None:
            self._set_browser_status("אזור הדפדפן עדיין לא מוכן", error=True)
            return

        # Reuse the existing browser process when the user returns to this page.
        alive = []
        for process in getattr(self, "_browser_processes", []):
            try:
                if process.poll() is None:
                    alive.append(process)
            except Exception:
                pass
        self._browser_processes = alive
        if alive:
            self._set_browser_status("הדפדפן פעיל בתוך העמדה")
            return

        try:
            host.update_idletasks()
            if not host.winfo_ismapped() or host.winfo_width() < 80 or host.winfo_height() < 80:
                self.after(220, self.web_browser)
                return
            parent_hwnd = int(host.winfo_id())
            if parent_hwnd <= 0:
                raise RuntimeError("לא ניתן לקבל מזהה חלון עבור אזור הדפדפן.")

            # Record Tk's logical geometry alongside the native HWND. This makes
            # DPI/packing mismatches measurable on the user's Windows machine.
            try:
                self.update_idletasks()
                diag_path = os.path.join(tempfile.gettempdir(), "gemach_browser_embed.log")
                with open(diag_path, "a", encoding="utf-8") as diag_file:
                    diag_file.write(
                        "[launcher] host_hwnd={} tk_size={}x{} tk_root={}x{}+{}+{}\n".format(
                            parent_hwnd, int(host.winfo_width()), int(host.winfo_height()),
                            int(self.winfo_width()), int(self.winfo_height()),
                            int(self.winfo_rootx()), int(self.winfo_rooty()),
                        )
                    )
            except Exception:
                pass

            if getattr(sys, "frozen", False):
                command = [sys.executable, "--gemach-browser-embed", str(parent_hwnd)]
            else:
                command = [sys.executable, os.path.abspath(__file__),
                           "--gemach-browser-embed", str(parent_hwnd)]

            creation_flags = 0
            if os.name == "nt":
                creation_flags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
                creation_flags |= getattr(subprocess, "CREATE_NO_WINDOW", 0)

            process = subprocess.Popen(
                command,
                cwd=os.path.dirname(os.path.abspath(
                    sys.executable if getattr(sys, "frozen", False) else __file__
                )),
                creationflags=creation_flags,
                close_fds=True,
            )
            self._browser_processes.append(process)
            self._set_browser_status("מפעיל מנוע גלישה בתוך החלון...")
            self.after(1600, lambda p=process: self._check_embedded_browser_process(p))
        except Exception as exc:
            self._set_browser_status("לא ניתן להפעיל את הדפדפן", error=True)
            self.show_notice(
                "error", "לא ניתן לפתוח את האינטרנט",
                "לא הצלחנו להפעיל את הדפדפן בתוך העמדה.\n\n" + str(exc)[:220],
                parent=self,
            )

    def _set_browser_status(self, message, error=False):
        label = getattr(self, "_browser_status_label", None)
        if label is not None:
            try:
                label.configure(text=message, fg="#b54747" if error else "#718096")
            except tk.TclError:
                pass

    def _check_embedded_browser_process(self, process):
        try:
            if process.poll() is not None:
                self._set_browser_status(
                    "הדפדפן לא הופעל. בדקו שרכיבי Qt WebEngine נכללו בהתקנה.", error=True
                )
            elif self._active_page == "web":
                self._set_browser_status("הדפדפן פועל בתוך חלון עמדת השירות")
        except Exception:
            pass

    def _terminate_browser_children(self):
        for process in list(getattr(self, "_browser_processes", [])):
            try:
                if process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=1.0)
                    except Exception:
                        process.kill()
            except Exception:
                pass
        self._browser_processes = []

    # ========================================================
    # שליחת דואר אלקטרוני מתוך העמדה (SMTP)
    # ========================================================

    def email_dialog(self, initial_attachments=None, parent=None):
        dialog_parent = parent or self
        settings = CONFIG.get("email_settings", {})
        if not settings.get("smtp_server") or not settings.get("sender_email"):
            self.show_notice("warning", "הדואר עדיין לא הוגדר", "כדי לשלוח הודעות מתוך העמדה, מנהל המערכת צריך להגדיר שרת דואר, כתובת שולח ופרטי חיבור בהגדרות מנהל.", parent=dialog_parent)
            return
        win = self.create_modern_dialog("שליחת אימייל", parent=dialog_parent)
        center_window(win, 850, 720)
        win.grab_set()
        body_host, body = self.create_scrollable_body(win)
        self.ui_heading(body, "שליחת אימייל", "כתבו הודעה, צרפו קבצים ושלחו. סיסמת החשבון תישאר זמנית בחלון ולא תישמר.")
        _, form = self.ui_section(body, "פרטי ההודעה")
        def field(label, value="", masked=False):
            frame = tk.Frame(form, bg=self.UI["surface"])
            frame.pack(fill="x", pady=5)
            tk.Label(frame, text=label, font=("Arial", 10, "bold"), bg=self.UI["surface"], fg=self.UI["text"], width=15, anchor="e").pack(side="right", padx=(0, 10))
            entry = self.ui_entry(frame, value, justify="left", show="*" if masked else None)
            entry.pack(side="right", fill="x", expand=True, ipady=7)
            return entry
        to_entry = field("אל כתובת:")
        subject_entry = field("נושא:")
        password_entry = field("סיסמת חשבון:", masked=True)
        if settings.get("smtp_user"):
            tk.Label(form, text="הסיסמה משמשת לשליחה זו בלבד ואינה נשמרת בקובץ ההגדרות.", font=("Arial", 9), bg=self.UI["surface"], fg=self.UI["muted"], anchor="e").pack(fill="x", pady=(0, 5))
        else:
            password_entry.config(state="disabled")
        _, message_body = self.ui_section(body, "תוכן ההודעה")
        message_wrap = tk.Frame(message_body, bg=self.UI["surface"])
        message_wrap.pack(fill="both", expand=True)
        text_box = tk.Text(message_wrap, height=8, font=("Arial", 11), wrap="word", relief="flat", bd=0,
                           bg="#f8fafd", fg=self.UI["text"], insertbackground=self.UI["text"], padx=10, pady=9)
        message_scroll = ttk.Scrollbar(message_wrap, orient="vertical", command=text_box.yview)
        text_box.configure(yscrollcommand=message_scroll.set)
        text_box.pack(side="right", fill="both", expand=True)
        message_scroll.pack(side="left", fill="y")
        _, attach_body = self.ui_section(body, "קבצים מצורפים", "אפשר לצרף מסמכים ותמונות.")
        attachments = []
        attach_list = tk.Listbox(attach_body, height=3, font=("Arial", 10), bg="#f8fafd", fg=self.UI["text"], relief="flat", selectbackground="#dceafa")
        attach_list.pack(fill="x", pady=(0, 7))
        for initial_path in (initial_attachments or []):
            if os.path.isfile(initial_path) and initial_path not in attachments:
                attachments.append(initial_path)
                attach_list.insert(tk.END, os.path.basename(initial_path))
        attach_actions = tk.Frame(attach_body, bg=self.UI["surface"])
        attach_actions.pack(fill="x")
        def add_attachments():
            chosen = self.internal_file_dialog(parent=win, title="בחירת קבצים לצירוף", mode="open", multiple=True) or ()
            for item in chosen:
                if item not in attachments:
                    attachments.append(item)
                    attach_list.insert(tk.END, os.path.basename(item))
        def remove_attachment():
            selected = list(attach_list.curselection())
            for index in reversed(selected):
                attachments.pop(index)
                attach_list.delete(index)
        self.ui_button(attach_actions, "צירוף קבצים", add_attachments, style="soft").pack(side="right")
        self.ui_button(attach_actions, "הסרת קובץ מסומן", remove_attachment, style="soft").pack(side="right", padx=8)
        status = tk.Label(body, text="", font=("Arial", 10), bg=self.UI["background"], fg=self.UI["muted"], anchor="e")
        status.pack(fill="x", padx=25, pady=4)
        busy = {"value": False}

        def send_message():
            if busy["value"]:
                return
            recipient = to_entry.get().strip()
            subject = subject_entry.get().strip()
            body_text = text_box.get("1.0", "end-1c")
            sender = str(settings.get("sender_email", "")).strip()
            smtp_user = str(settings.get("smtp_user", "")).strip()
            try:
                if not recipient or "@" not in recipient:
                    raise ValueError("הזינו כתובת דואר תקינה בשדה 'אל כתובת'.")
                if not sender or "@" not in sender:
                    raise ValueError("כתובת השולח בהגדרות מנהל אינה תקינה.")
                port = int(settings.get("smtp_port", "587"))
                if port < 1 or port > 65535:
                    raise ValueError("מספר יציאת שרת הדואר אינו תקין.")
            except Exception as exc:
                self.show_notice("warning", "צריך לבדוק את הפרטים", str(exc), parent=win)
                return
            password = password_entry.get() if smtp_user else ""
            if smtp_user and not password:
                self.show_notice("warning", "נדרשת סיסמה", "הזינו את סיסמת חשבון הדואר לפני השליחה.", parent=win)
                return
            message = EmailMessage()
            message["From"] = formataddr((str(settings.get("sender_name", "עמדת השירות")), sender))
            message["To"] = recipient
            message["Subject"] = subject
            message.set_content(body_text or " ")
            try:
                for file_path in attachments:
                    with open(file_path, "rb") as file_handle:
                        data = file_handle.read()
                    mime, _ = mimetypes.guess_type(file_path)
                    main_type, sub_type = (mime or "application/octet-stream").split("/", 1)
                    message.add_attachment(data, maintype=main_type, subtype=sub_type, filename=os.path.basename(file_path))
            except Exception as exc:
                self.show_notice("error", "לא ניתן לצרף קובץ", str(exc), parent=win)
                return
            busy["value"] = True
            self._job_started()
            send_button.config(state="disabled", text="שולח…")
            status.config(text="שולח את ההודעה. נא להמתין…", fg=self.UI["primary"])
            def worker():
                error = None
                try:
                    if port == 465:
                        with smtplib.SMTP_SSL(settings["smtp_server"], port, timeout=30, context=ssl.create_default_context()) as server:
                            if smtp_user:
                                server.login(smtp_user, password)
                            server.send_message(message)
                    else:
                        with smtplib.SMTP(settings["smtp_server"], port, timeout=30) as server:
                            server.ehlo()
                            if port != 25:
                                server.starttls(context=ssl.create_default_context())
                                server.ehlo()
                            if smtp_user:
                                server.login(smtp_user, password)
                            server.send_message(message)
                except Exception as exc:
                    error = str(exc)
                self._job_finished()
                def finish():
                    busy["value"] = False
                    send_button.config(state="normal", text="שליחת ההודעה")
                    if smtp_user:
                        password_entry.delete(0, tk.END)
                    if error:
                        status.config(text="השליחה לא הצליחה.", fg=self.UI["danger"])
                        self.show_notice("error", "לא הצלחנו לשלוח", "בדקו את הגדרות שרת הדואר והסיסמה.\n\n" + error, parent=win)
                    else:
                        status.config(text="ההודעה נשלחה בהצלחה.", fg=self.UI["success"])
                        self.show_notice("info", "ההודעה נשלחה", f"ההודעה נשלחה אל {recipient}.", parent=win)
                        to_entry.delete(0, tk.END)
                        subject_entry.delete(0, tk.END)
                        text_box.delete("1.0", tk.END)
                        attachments.clear()
                        attach_list.delete(0, tk.END)
                try:
                    self._post_ui(finish)
                except Exception:
                    pass
            threading.Thread(target=worker, daemon=True).start()

        footer = tk.Frame(body_host, bg=self.UI["background"])
        footer.pack(fill="x", padx=24, pady=(6, 12))
        self.ui_button(footer, "סגירה", win.destroy, style="soft").pack(side="left")
        send_button = self.ui_button(footer, "שליחת ההודעה", send_message, style="primary")
        send_button.pack(side="right")

    # ========================================================
    # מרכז מסמכים זמני למשתמש הנוכחי
    # ========================================================

    def documents_hub(self):
        """One place to import, preview, print and email session documents."""
        win = self.create_modern_dialog("המסמכים שלי")
        center_window(win, min(1040, win.winfo_screenwidth() - 40), min(720, win.winfo_screenheight() - 60))
        win.grab_set()
        body_host, body = self.create_scrollable_body(win)
        self.ui_heading(body, "המסמכים שלי", "המסמכים שתוסיפו כאן זמינים רק במהלך השימוש הנוכחי. בסיום השימוש העותקים הזמניים יימחקו.")

        _, list_body = self.ui_section(body, "רשימת המסמכים", "בחרו מסמך אחד כדי להציג, להדפיס או לצרף אותו לדואר.")
        style = ttk.Style(win)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("GemachDocs.Treeview", font=("Arial", 11), rowheight=34,
                        background="#ffffff", foreground=self.UI["text"],
                        fieldbackground="#ffffff", borderwidth=0)
        style.configure("GemachDocs.Treeview.Heading", font=("Arial", 10, "bold"),
                        background="#edf2f8", foreground="#52667e", relief="flat")
        wrap = tk.Frame(list_body, bg=self.UI["surface"])
        wrap.pack(fill="both", expand=True)
        tree = ttk.Treeview(wrap, columns=("type", "size"), show="tree headings",
                            style="GemachDocs.Treeview", selectmode="browse")
        tree.heading("#0", text="שם המסמך", anchor="e")
        tree.heading("type", text="סוג", anchor="center")
        tree.heading("size", text="גודל", anchor="center")
        tree.column("#0", anchor="e", width=500, stretch=True)
        tree.column("type", anchor="center", width=110, stretch=False)
        tree.column("size", anchor="center", width=110, stretch=False)
        scroll = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="right", fill="both", expand=True)
        scroll.pack(side="left", fill="y")
        status = tk.Label(body, text="", font=("Arial", 10), bg=self.UI["background"], fg=self.UI["muted"], anchor="e")
        status.pack(fill="x", padx=26, pady=(0, 4))
        items = {}

        printable = {".pdf", ".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}

        def selected_path():
            chosen = tree.selection()
            return items.get(chosen[0]) if chosen else None

        def refresh():
            tree.delete(*tree.get_children())
            items.clear()
            folder = self._session_documents_dir()
            try:
                names = sorted((name for name in os.listdir(folder)
                                if os.path.isfile(os.path.join(folder, name))), key=str.casefold)
            except OSError as exc:
                status.config(text="לא ניתן להציג את המסמכים: " + str(exc), fg=self.UI["danger"])
                return
            for index, name in enumerate(names):
                full = os.path.join(folder, name)
                try:
                    size = os.path.getsize(full)
                except OSError:
                    size = 0
                if size < 1024 * 1024:
                    size_text = f"{max(1, round(size / 1024))} KB"
                else:
                    size_text = f"{size / (1024 * 1024):.1f} MB"
                extension = os.path.splitext(name)[1].lower().lstrip(".").upper() or "קובץ"
                iid = str(index)
                items[iid] = full
                tree.insert("", "end", iid=iid, text=name, values=(extension, size_text))
            status.config(text=f"נמצאו {len(items)} מסמכים בסביבת העבודה הזמנית." if items else "עדיין אין מסמכים. לחצו על 'הוספת מסמך' כדי להתחיל.",
                          fg=self.UI["muted"])
            update_buttons()

        def update_buttons(_event=None):
            path = selected_path()
            enabled = bool(path and os.path.isfile(path))
            for button in (preview_button, mail_button, delete_button):
                button.config(state="normal" if enabled else "disabled")
            printable_selected = bool(enabled and os.path.splitext(path)[1].lower() in printable)
            print_button.config(state="normal" if printable_selected else "disabled")

        def add_documents():
            chosen = self.internal_file_dialog(
                parent=win, title="בחירת מסמכים להוספה", mode="open", multiple=True,
                filetypes=(("כל המסמכים", "*.pdf *.png *.jpg *.jpeg *.bmp *.tif *.tiff *.txt *.csv *.docx *.xlsx *.pptx *.mp4"),
                           ("כל הקבצים", "*.*"))
            ) or ()
            added, failures = 0, []
            for source in chosen:
                try:
                    self._copy_into_session(source)
                    added += 1
                except Exception as exc:
                    failures.append(f"{os.path.basename(source)}: {exc}")
            refresh()
            if failures:
                self.show_notice("warning", "חלק מהמסמכים לא נוספו",
                                 f"נוספו {added} מסמכים.\n" + "\n".join(failures[:5]), parent=win)
            elif added:
                status.config(text=f"נוספו {added} מסמכים. אפשר לבחור פעולה מהרשימה.", fg=self.UI["success"])

        def preview_selected():
            path = selected_path()
            if path:
                self.preview_file(path, parent=win)

        def print_selected():
            path = selected_path()
            if path:
                self.print_dialog(path=path)

        def mail_selected():
            path = selected_path()
            if path:
                self.email_dialog(initial_attachments=[path])

        def delete_selected():
            path = selected_path()
            if not path:
                return
            if not self.ask_confirmation("הסרת מסמך", "להסיר את העותק הזמני של המסמך מהעמדה?\nהקובץ המקורי שממנו הועתק לא יימחק.", parent=win, confirm_text="הסרה"):
                return
            try:
                os.remove(path)
                refresh()
            except OSError as exc:
                self.show_notice("error", "לא ניתן להסיר את המסמך", str(exc), parent=win)

        def scan_new():
            try:
                win.grab_release()
            except tk.TclError:
                pass
            win.destroy()
            self.scan_dialog(on_close=self.documents_hub)

        tree.bind("<<TreeviewSelect>>", update_buttons)
        tree.bind("<Double-1>", lambda _event: preview_selected())
        tree.bind("<Return>", lambda _event: preview_selected())

        footer = tk.Frame(body_host, bg=self.UI["background"])
        footer.pack(fill="x", padx=24, pady=(6, 12))
        self.ui_button(footer, "סגירה", win.destroy, style="soft").pack(side="left")
        self.ui_button(footer, "הוספת מסמך", add_documents, style="soft").pack(side="right", padx=4)
        self.ui_button(footer, "סריקה חדשה", scan_new, style="soft").pack(side="right", padx=4)
        delete_button = self.ui_button(footer, "הסרת עותק", delete_selected, style="danger", state="disabled")
        delete_button.pack(side="right", padx=4)
        mail_button = self.ui_button(footer, "שליחה בדואר", mail_selected, style="soft", state="disabled")
        mail_button.pack(side="right", padx=4)
        print_button = self.ui_button(footer, "הדפסה", print_selected, style="soft", state="disabled")
        print_button.pack(side="right", padx=4)
        preview_button = self.ui_button(footer, "תצוגה", preview_selected, style="primary", state="disabled")
        preview_button.pack(side="right", padx=4)
        refresh()

    # ========================================================
    # תיקיית שיתוף מוגנת
    # ========================================================

    def get_share_folder(self):

        usb = find_configured_usb()

        if usb is None:

            self.show_notice("warning", 
                "USB אינו מחובר",
                "הכונן החיצוני שהוגדר לעמדה אינו מחובר כרגע.\n"
                "חברו את הכונן או פנו למנהל העמדה.",
                parent=self
            )

            return None

        configured = str(
            CONFIG.get(
                "shared_folder",
                ""
            )
        ).strip()

        if not configured:

            self.show_notice("info", 
                "תיקיית שיתוף",
                "טרם הוגדרה תיקיית שיתוף.",
                parent=self
            )

            return None

        configured = os.path.normpath(
            configured
        )

        # אם המנהל שמר נתיב עם אות כונן,
        # מחליפים את אות הכונן באות הנוכחית
        drive, tail = os.path.splitdrive(
            configured
        )

        if drive:

            folder = os.path.join(
                usb["drive"],
                tail.lstrip("\\/")
            )

        else:

            folder = configured

        folder = os.path.abspath(
            folder
        )

        if not os.path.isdir(folder):

            self.show_notice("error", 
                "תיקייה אינה זמינה",
                "תיקיית הקבצים לא נמצאה בכונן המחובר.\n"
                "בדקו שהכונן הנכון מחובר ופנו למנהל העמדה.",
                parent=self
            )

            return None

        return folder

    def open_shared_folder(self):

        folder = self.get_share_folder()

        if not folder:
            return

        self.shared_browser(
            folder
        )

    # ========================================================
    # דפדפן קבצים מוגבל
    # ========================================================

    def video_player(self, path, parent=None):
        """Play the bundled training video in a Tkinter window, not an external media app."""
        parent=parent or self
        try:
            import cv2
            from PIL import Image, ImageTk
        except Exception as exc:
            self.show_notice("error","נגן הווידאו אינו זמין","רכיב הווידאו אינו כלול בחבילת ההפעלה. בקשו ממנהל העמדה ליצור חבילה מעודכנת.\n\n"+str(exc),parent=parent)
            return
        capture=cv2.VideoCapture(path)
        if not capture.isOpened():
            capture.release()
            self.show_notice("error","לא ניתן לפתוח את הסרטון","קובץ הווידאו אינו תקין או שאינו נגיש.",parent=parent)
            return
        fps=capture.get(cv2.CAP_PROP_FPS) or 25.0
        total=max(1,int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 1))
        win=self.create_modern_dialog("סרטון הדרכה",parent=parent)
        center_window(win,min(1000,win.winfo_screenwidth()-40),min(760,win.winfo_screenheight()-60))
        body_host, body = self.create_scrollable_body(win)
        self.ui_heading(body,"סרטון הדרכה","אפשר לעצור, להמשיך או לקפוץ קדימה ואחורה.")
        surface=tk.Frame(body,bg="#101b2b",highlightthickness=1,highlightbackground=self.UI["line"])
        surface.pack(fill="both",expand=True,padx=22,pady=8)
        frame_label=tk.Label(surface,text="טוען סרטון…",bg="#101b2b",fg="#ffffff",font=("Arial",14))
        frame_label.pack(fill="both",expand=True)
        state={"playing":False,"after":None,"frame":0,"photo":None,"closed":False}
        controls=tk.Frame(body,bg=self.UI["background"])
        controls.pack(fill="x",padx=24,pady=(4,4))
        status=tk.Label(body,text="",font=("Arial",9),bg=self.UI["background"],fg=self.UI["muted"],anchor="e")
        status.pack(fill="x",padx=25,pady=(0,8))
        seek_var=tk.IntVar(value=0)
        seek=tk.Scale(controls,from_=0,to=total-1,orient="horizontal",variable=seek_var,showvalue=False,
                      highlightthickness=0,bg=self.UI["background"],troughcolor="#dbe4ef",activebackground=self.UI["primary"],
                      length=430)
        seek.pack(side="right",fill="x",expand=True,padx=8)

        def time_text(frame_number):
            seconds=max(0,int(frame_number/max(fps,1)))
            return f"{seconds//60:02d}:{seconds%60:02d}"

        def show_next_frame():
            if state["closed"]:
                return
            if state["playing"]:
                self._last_activity = time.monotonic()
            ok,frame=capture.read()
            if not ok:
                pause()
                status.config(text="הסרטון הסתיים.")
                return
            state["frame"]=int(capture.get(cv2.CAP_PROP_POS_FRAMES))
            frame=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
            image=Image.fromarray(frame)
            image.thumbnail((900,500),Image.Resampling.LANCZOS)
            photo=ImageTk.PhotoImage(image)
            state["photo"]=photo
            frame_label.config(image=photo,text="")
            seek_var.set(max(0,min(total-1,state["frame"])))
            status.config(text=f"{time_text(state['frame'])} מתוך {time_text(total)}")
            if state["playing"]:
                state["after"]=win.after(max(15,int(1000/max(fps,1))),show_next_frame)

        def play():
            if state["closed"] or state["playing"]:
                return
            if state["frame"]>=total:
                capture.set(cv2.CAP_PROP_POS_FRAMES,0)
                state["frame"]=0
            state["playing"]=True
            play_button.config(text="השהיה")
            show_next_frame()

        def pause():
            state["playing"]=False
            if state["after"] is not None:
                try: win.after_cancel(state["after"])
                except Exception: pass
                state["after"]=None
            try:
                play_button.config(text="הפעלה")
            except Exception:
                pass

        def seek_to(value=None):
            if state["closed"]:
                return
            was_playing=state["playing"]
            pause()
            target=max(0,min(total-1,int(seek_var.get())))
            capture.set(cv2.CAP_PROP_POS_FRAMES,target)
            state["frame"]=target
            show_next_frame()
            if was_playing:
                state["playing"]=True
                play_button.config(text="השהיה")
                state["after"]=win.after(max(15,int(1000/max(fps,1))),show_next_frame)

        def jump(seconds):
            target=max(0,min(total-1,state["frame"]+int(seconds*fps)))
            seek_var.set(target)
            seek_to()

        def close_video():
            if state["closed"]:
                return
            pause()
            state["closed"]=True
            capture.release()
            win.destroy()

        play_button=self.ui_button(controls,"הפעלה",play,style="primary",padx=16,pady=7)
        play_button.pack(side="right",padx=5)
        self.ui_button(controls,"10 שנ׳ אחורה",lambda:jump(-10),style="soft",padx=10,pady=7).pack(side="right",padx=4)
        self.ui_button(controls,"10 שנ׳ קדימה",lambda:jump(10),style="soft",padx=10,pady=7).pack(side="right",padx=4)
        self.ui_button(controls,"מעבר",seek_to,style="soft",padx=14,pady=7).pack(side="left",padx=5)
        self.ui_button(body,"סגירה",close_video,style="soft").pack(anchor="w",padx=24,pady=(4,14))
        win.protocol("WM_DELETE_WINDOW",close_video)
        def cleanup_video(event):
            if event.widget is win:
                state["closed"]=True
                if state["after"] is not None:
                    try: win.after_cancel(state["after"])
                    except Exception: pass
                    state["after"]=None
                capture.release()
        win.bind("<Destroy>",cleanup_video)
        # Load the first frame so the viewer is not blank before the user presses Play.
        show_next_frame()
        capture.set(cv2.CAP_PROP_POS_FRAMES,0)
        state["frame"]=0
        seek_var.set(0)

    def preview_file(self, path, parent=None):
        """Preview common file types inside the service station, without launching another app."""
        parent = parent or self
        extension = os.path.splitext(path)[1].lower()
        if extension == ".mp4":
            self.video_player(path, parent=parent)
            return
        if extension not in (".pdf", ".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".txt", ".csv", ".log"):
            self.show_notice("warning", "סוג הקובץ אינו נתמך בתצוגה", "אפשר להציג בתוך העמדה קובצי PDF, תמונות וקובצי טקסט.\n\nהקובץ המקורי נשאר בתיקייה המשותפת ולא שונה.", parent=parent)
            return

        win = self.create_modern_dialog("תצוגת קובץ", parent=parent)
        center_window(win, min(1040, win.winfo_screenwidth() - 40), min(760, win.winfo_screenheight() - 60))
        body_host, body = self.create_scrollable_body(win)
        self.ui_heading(body, os.path.basename(path), "תצוגה בתוך עמדת השירות. הקובץ המקורי אינו משתנה.")
        card, content = self.ui_section(body, "תוכן הקובץ")
        state={"index":0,"count":1,"document":None,"image":None,"photo":None}
        status=tk.Label(content,text="",font=("Arial",10,"bold"),bg=self.UI["surface"],fg=self.UI["muted"],anchor="e")
        status.pack(fill="x",pady=(0,8))
        viewer=tk.Frame(content,bg="#edf2f8",height=500,highlightthickness=1,highlightbackground=self.UI["line"])
        viewer.pack(fill="both",expand=True)
        viewer.pack_propagate(False)
        image_label=tk.Label(viewer,bg="#edf2f8")
        image_label.pack(fill="both",expand=True)
        text_view=None

        if extension in (".txt", ".csv", ".log"):
            image_label.pack_forget()
            text_wrap=tk.Frame(viewer,bg="white")
            text_wrap.pack(fill="both",expand=True)
            text_view=tk.Text(text_wrap,wrap="word",font=("Arial",11),bg="white",fg=self.UI["text"],relief="flat",padx=14,pady=14)
            text_scroll=ttk.Scrollbar(text_wrap,orient="vertical",command=text_view.yview)
            text_view.configure(yscrollcommand=text_scroll.set)
            text_view.pack(side="right",fill="both",expand=True)
            text_scroll.pack(side="left",fill="y")
            try:
                with open(path,"r",encoding="utf-8-sig",errors="replace") as file_handle:
                    content_text=file_handle.read(2_000_000)
                text_view.insert("1.0",content_text)
                text_view.config(state="disabled")
                status.config(text="קובץ טקסט · תצוגה בלבד")
            except Exception as exc:
                text_view.insert("1.0","לא ניתן לקרוא את הקובץ:\n"+str(exc))
                text_view.config(state="disabled")
        else:
            try:
                if extension==".pdf":
                    import fitz
                    state["document"]=fitz.open(path)
                    state["count"]=state["document"].page_count
                else:
                    from PIL import Image
                    state["image"]=Image.open(path)
                    state["count"]=getattr(state["image"],"n_frames",1)
            except Exception as exc:
                win.destroy()
                self.show_notice("error","לא ניתן להציג את הקובץ",str(exc),parent=parent)
                return

            def show_page():
                try:
                    from PIL import Image, ImageTk
                    if state["document"] is not None:
                        page=state["document"].load_page(state["index"])
                        pixmap=page.get_pixmap(matrix=__import__("fitz").Matrix(1.35,1.35),alpha=False)
                        import io
                        current=Image.open(io.BytesIO(pixmap.tobytes("png"))).convert("RGB")
                    else:
                        state["image"].seek(state["index"])
                        current=state["image"].convert("RGB")
                    current.thumbnail((900,470),Image.Resampling.LANCZOS)
                    photo=ImageTk.PhotoImage(current)
                    state["photo"]=photo
                    image_label.config(image=photo,text="")
                    status.config(text=f"עמוד {state['index']+1} מתוך {state['count']}")
                    prev_button.config(state="normal" if state["index"]>0 else "disabled")
                    next_button.config(state="normal" if state["index"]<state["count"]-1 else "disabled")
                except Exception as exc:
                    status.config(text="לא ניתן להציג את העמוד: "+str(exc)[:150],fg=self.UI["danger"])
            def previous_page():
                if state["index"]>0:
                    state["index"]-=1
                    show_page()
            def next_page():
                if state["index"]<state["count"]-1:
                    state["index"]+=1
                    show_page()

            footer=tk.Frame(body_host,bg=self.UI["background"])
            footer.pack(fill="x",padx=24,pady=(6,12))
            self.ui_button(footer,"סגירה",win.destroy,style="soft").pack(side="left")
            prev_button=self.ui_button(footer,"העמוד הקודם",previous_page,style="soft",state="disabled")
            prev_button.pack(side="right",padx=5)
            next_button=self.ui_button(footer,"העמוד הבא",next_page,style="primary",state="normal" if state["count"]>1 else "disabled")
            next_button.pack(side="right",padx=5)
            show_page()
            return

        footer=tk.Frame(body_host,bg=self.UI["background"])
        footer.pack(fill="x",padx=24,pady=(6,12))
        self.ui_button(footer,"סגירה",win.destroy,style="soft").pack(side="left")

    def shared_browser(self, root_folder):
        win = self.create_modern_dialog("הקבצים המשותפים")
        screen_width = win.winfo_screenwidth()
        screen_height = win.winfo_screenheight()
        center_window(win, min(940, screen_width - 50), min(700, screen_height - 70))
        root_folder = os.path.abspath(root_folder)
        current = {"path": root_folder}
        items = []

        body_host, body = self.create_scrollable_body(win)
        self.ui_heading(body, "הקבצים המשותפים", "בחרו קובץ ולחצו על 'פתיחת הקובץ'. כדי להיכנס לתיקייה, בחרו אותה ולחצו 'פתיחת תיקייה'.")

        card, card_body = self.ui_section(body, "תוכן התיקייה", "לחיצה אחת מסמנת פריט. אין צורך בלחיצה כפולה.")
        path_label = tk.Label(card_body, text="", font=("Arial", 9),
                              bg=self.UI["surface"], fg=self.UI["muted"], anchor="e")
        path_label.pack(fill="x", pady=(0, 8))

        style = ttk.Style(win)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure(
            "Gemach.Treeview", font=("Arial", 12), rowheight=36,
            background="#ffffff", foreground=self.UI["text"],
            fieldbackground="#ffffff", borderwidth=0
        )
        style.configure(
            "Gemach.Treeview.Heading", font=("Arial", 10, "bold"),
            background="#edf2f8", foreground="#52667e", relief="flat"
        )
        style.map("Gemach.Treeview", background=[("selected", "#dceafa")],
                  foreground=[("selected", self.UI["text"])])
        tree_wrap = tk.Frame(card_body, bg=self.UI["surface"])
        tree_wrap.pack(fill="both", expand=True)
        tree = ttk.Treeview(tree_wrap, columns=("kind",), show="tree headings",
                            style="Gemach.Treeview", selectmode="browse")
        tree.heading("#0", text="שם הפריט", anchor="e")
        tree.heading("kind", text="סוג", anchor="center")
        tree.column("#0", anchor="e", width=600, stretch=True)
        tree.column("kind", anchor="center", width=120, stretch=False)
        scrollbar = ttk.Scrollbar(tree_wrap, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="right", fill="both", expand=True)
        scrollbar.pack(side="left", fill="y")

        status_label = tk.Label(body, text="", font=("Arial", 10),
                                bg=self.UI["background"], fg=self.UI["muted"])
        status_label.pack(fill="x", padx=26, pady=(0, 4))

        def inside_root(path):
            try:
                return os.path.commonpath([root_folder, os.path.abspath(path)]) == root_folder
            except Exception:
                return False

        def refresh():
            tree.delete(*tree.get_children())
            items.clear()
            path = current["path"]
            path_label.config(text="מיקום נוכחי: " + (os.path.basename(path.rstrip("\\/")) or "התיקייה הראשית"))
            try:
                names = sorted(os.listdir(path), key=lambda name: (not os.path.isdir(os.path.join(path, name)), name.casefold()))
            except Exception as exc:
                self.show_notice("error", "לא ניתן להציג את התיקייה",
                                 "לא הצלחנו להציג את הקבצים. בדקו שהכונן מחובר. אם הבעיה חוזרת, פנו למנהל העמדה.\n\n" + str(exc), parent=win)
                return
            for name in names:
                full = os.path.abspath(os.path.join(path, name))
                if not inside_root(full):
                    continue
                is_dir = os.path.isdir(full)
                index = len(items)
                items.append(full)
                tree.insert("", "end", iid=str(index), text=("📁  " if is_dir else "📄  ") + name,
                            values=("תיקייה" if is_dir else "קובץ",))
            if not items:
                status_label.config(text="התיקייה ריקה כרגע.")
            else:
                status_label.config(text=f"נמצאו {len(items)} פריטים. בחרו פריט מהרשימה.")
            back_button.config(state="normal" if current["path"] != root_folder else "disabled")
            open_button.config(state="disabled", text="פתיחת הפריט הנבחר")

        def selected_path():
            selected = tree.selection()
            if not selected:
                return None
            try:
                return items[int(selected[0])]
            except (ValueError, IndexError):
                return None

        def update_selection(_event=None):
            path = selected_path()
            if not path:
                open_button.config(state="disabled", text="פתיחת הפריט הנבחר")
            elif os.path.isdir(path):
                open_button.config(state="normal", text="פתיחת התיקייה הנבחרת")
            else:
                open_button.config(state="normal", text="פתיחת הקובץ הנבחר")

        def open_selected(_event=None):
            path = selected_path()
            if not path:
                self.show_notice("info", "צריך לבחור פריט", "סמנו קובץ או תיקייה מהרשימה ואז לחצו על כפתור הפתיחה.", parent=win)
                return
            if not inside_root(path):
                return
            if os.path.isdir(path):
                current["path"] = os.path.abspath(path)
                refresh()
                return
            self.preview_file(path, parent=win)

        def go_back():
            if current["path"] == root_folder:
                return
            parent_path = os.path.dirname(current["path"])
            if inside_root(parent_path):
                current["path"] = parent_path
                refresh()

        tree.bind("<<TreeviewSelect>>", update_selection)
        tree.bind("<Double-1>", open_selected)
        tree.bind("<Return>", open_selected)

        footer = tk.Frame(body_host, bg=self.UI["background"])
        footer.pack(fill="x", padx=24, pady=(6, 12))
        back_button = self.ui_button(footer, "חזרה לתיקייה הקודמת", go_back, style="soft")
        back_button.pack(side="right")
        self.ui_button(footer, "סגירה", win.destroy, style="soft").pack(side="left")
        open_button = self.ui_button(footer, "פתיחת הפריט הנבחר", open_selected, style="primary", state="disabled")
        open_button.pack(side="left", padx=8)
        refresh()

    def admin_login(self):

        password = self.ask_text("כניסת מנהל", "הזינו סיסמת מנהל:", show="*")

        if password is None:
            return

        if not verify_admin_password(password):

            self.show_notice("error", 
                "גישה נדחתה",
                "הסיסמה שגויה.",
                parent=self
            )

            return

        if CONFIG.get("must_change_password", True):
            self.show_notice("warning", "נדרשת החלפת סיסמה",
                             "למען אבטחת העמדה, יש להחליף את סיסמת ברירת המחדל לפני פתיחת הגדרות המנהל.", parent=self)
            self.change_password()
            if CONFIG.get("must_change_password", True):
                return

        self.admin_page()

    # ========================================================
    # מסך מנהל
    # ========================================================

    def admin_page(self):
        win = self.create_modern_dialog("הגדרות מנהל")
        screen_width = win.winfo_screenwidth()
        screen_height = win.winfo_screenheight()
        center_window(win, min(1050, screen_width - 40), min(800, screen_height - 50))
        win.grab_set()

        def close_admin():
            try:
                win.grab_release()
            except Exception:
                pass
            win.destroy()

        win.bind("<Escape>", lambda _event: close_admin())

        outer = ScrollableFrame(win._shell, bg=self.UI["background"])
        outer.pack(fill="both", expand=True)
        content = outer.content
        self.ui_heading(content, "הגדרות מנהל", "המסך הזה מיועד להגדרת העמדה. שינויים ייכנסו לתוקף לאחר שמירת ההגדרות.")

        _, general = self.ui_section(content, "הגדרות כלליות", "אפשר להשאיר את ברירות המחדל אם אינכם בטוחים מה לשנות.")
        top_var = tk.BooleanVar(value=bool(CONFIG.get("always_on_top", False)))
        usb_var = tk.BooleanVar(value=bool(CONFIG.get("show_usb", True)))
        timeout_var = tk.StringVar(value=str(CONFIG.get("session_timeout_minutes", 5)))
        tk.Checkbutton(general, text="השאר את חלון העמדה מעל חלונות אחרים",
                       variable=top_var, bg=self.UI["surface"], fg=self.UI["text"],
                       activebackground=self.UI["surface"], font=("Arial", 11),
                       anchor="e", justify="right").pack(anchor="e", pady=4)
        tk.Checkbutton(general, text="הפעל זיהוי כונן USB",
                       variable=usb_var, bg=self.UI["surface"], fg=self.UI["text"],
                       activebackground=self.UI["surface"], font=("Arial", 11),
                       anchor="e", justify="right").pack(anchor="e", pady=4)
        timeout_row = tk.Frame(general, bg=self.UI["surface"])
        timeout_row.pack(fill="x", pady=6)
        tk.Label(timeout_row, text="איפוס אוטומטי לאחר חוסר פעילות:", font=("Arial", 10, "bold"),
                 bg=self.UI["surface"], fg=self.UI["text"]).pack(side="right", padx=(0, 10))
        ttk.Combobox(timeout_row, textvariable=timeout_var, values=("3", "5", "10", "15"),
                     state="readonly", width=6).pack(side="right")
        tk.Label(timeout_row, text="דקות (מומלץ 5 בעמדה ציבורית)", font=("Arial", 9),
                 bg=self.UI["surface"], fg=self.UI["muted"]).pack(side="right", padx=8)
        self.ui_button(general, "בדיקת תקינות העמדה", self.run_diagnostics, style="soft").pack(anchor="e", pady=(8, 0))

        _, usb_body = self.ui_section(content, "חיבור כונן USB", "בחרו את הכונן שבו נמצאת תיקיית השיתוף.")
        usb_status = tk.Label(usb_body, text="", font=("Arial", 10, "bold"),
                              bg=self.UI["surface"], anchor="e")
        usb_status.pack(fill="x", pady=(0, 7))
        usb_list = tk.Listbox(
            usb_body, height=4, font=("Arial", 11), activestyle="none",
            selectmode=tk.SINGLE, bg="#f8fafd", fg=self.UI["text"],
            selectbackground="#dceafa", selectforeground=self.UI["text"],
            relief="flat", bd=0, highlightthickness=1,
            highlightbackground=self.UI["line"]
        )
        usb_list.pack(fill="x", pady=4)
        detected_usb = []

        def refresh_usb_list():
            usb_list.delete(0, tk.END)
            detected_usb.clear()
            drives = get_usb_drives()
            configured_serial = str(CONFIG.get("usb_serial", "")).upper()
            if not drives:
                usb_list.insert(tk.END, "לא נמצא כונן USB מחובר")
                usb_status.config(text="● לא מחובר כונן USB", fg="#b34e5c")
                return
            found_configured = False
            for usb in drives:
                detected_usb.append(usb)
                configured = bool(usb["serial"].upper() == configured_serial and configured_serial)
                found_configured = found_configured or configured
                label = usb.get("label") or "כונן ללא שם"
                text = f'{usb["drive"]}   ·   {label}' + ("   ✓ הכונן שנבחר" if configured else "")
                usb_list.insert(tk.END, text)
            if found_configured:
                usb_status.config(text="● הכונן שהוגדר מחובר", fg=self.UI["success"])
            else:
                usb_status.config(text="● נמצא כונן USB. בחרו אותו מהרשימה.", fg="#b47a24")

        def select_usb():
            selection = usb_list.curselection()
            if not selection or selection[0] >= len(detected_usb):
                self.show_notice("info", "בחירת כונן", "בחרו כונן USB מהרשימה.", parent=win)
                return
            usb = detected_usb[selection[0]]
            CONFIG["usb_serial"] = usb["serial"]
            CONFIG["usb_label"] = usb["label"]
            CONFIG["usb_drive"] = usb["drive"]
            refresh_usb_list()
            self.show_notice("info", "הכונן נבחר", f'הכונן {usb["drive"]} ({usb["label"] or "ללא שם"}) נבחר לעמדה.', parent=win)

        usb_actions = tk.Frame(usb_body, bg=self.UI["surface"])
        usb_actions.pack(fill="x", pady=(6, 0))
        self.ui_button(usb_actions, "רענון רשימה", refresh_usb_list, style="soft").pack(side="right")
        self.ui_button(usb_actions, "בחירת הכונן המסומן", select_usb, style="primary").pack(side="right", padx=8)
        refresh_usb_list()

        _, share_body = self.ui_section(content, "תיקיית שיתוף", "מומלץ לבחור תיקייה שנמצאת בתוך כונן ה-USB שנבחר למעלה.")
        share_row = tk.Frame(share_body, bg=self.UI["surface"])
        share_row.pack(fill="x")
        share_entry = self.ui_entry(share_row, CONFIG.get("shared_folder", ""), justify="left")
        share_entry.pack(side="right", fill="x", expand=True, ipady=8)
        self.ui_button(share_row, "בחירת תיקייה…", lambda: self.browse_folder(share_entry),
                       style="soft").pack(side="left", padx=(10, 0))

        _, services_body = self.ui_section(content, "הגדרת השירותים", "הכלים מופעלים מתוך עמדת השירות עצמה. אין צורך להגדיר תוכנות חיצוניות.")
        entries = {}
        desc_entries = {}
        guide_entries = {}
        price_entries = {}

        service_names = {
            "scan": "סריקת מסמך",
            "print": "הדפסת מסמך",
            "email": "שליחת אימייל",
            "web": "גלישה באינטרנט",
            "share": "תיקיית שיתוף",
        }

        for key in ("scan", "print", "email", "web", "share"):
            cfg = CONFIG["buttons"][key]
            card = tk.Frame(services_body, bg="#f8fafd",
                            highlightthickness=1, highlightbackground=self.UI["line"])
            card.pack(fill="x", pady=6)
            header = tk.Frame(card, bg="#f8fafd")
            header.pack(fill="x", padx=14, pady=(10, 6))
            tk.Label(header, text=cfg.get("title", service_names[key]),
                     font=("Arial", 12, "bold"), bg="#f8fafd",
                     fg=self.UI["text"], anchor="e").pack(side="right")
            enabled_var = tk.BooleanVar(value=bool(cfg.get("enabled", True)))
            price_var = tk.BooleanVar(value=bool(cfg.get("show_price", False)))
            tk.Checkbutton(header, text="השירות זמין למשתמשים",
                           variable=enabled_var, bg="#f8fafd", fg=self.UI["text"],
                           activebackground="#f8fafd", font=("Arial", 9)).pack(side="left", padx=6)
            tk.Checkbutton(header, text="הצג מחיר", variable=price_var,
                           bg="#f8fafd", fg=self.UI["text"], activebackground="#f8fafd",
                           font=("Arial", 9)).pack(side="left", padx=6)

            form = tk.Frame(card, bg="#f8fafd")
            form.pack(fill="x", padx=14, pady=(0, 12))
            tk.Label(form, text="אופן הפעלה:", font=("Arial", 9, "bold"),
                     bg="#f8fafd", fg=self.UI["muted"]).grid(row=0, column=2, sticky="e", pady=4)
            program_entry = None
            tk.Label(form, text="כלי פנימי — מופעל מתוך עמדת השירות",
                     font=("Arial", 10, "bold"), bg="#f8fafd", fg=self.UI["success"],
                     anchor="e").grid(row=0, column=1, columnspan=2, sticky="ew", padx=8, pady=4)

            tk.Label(form, text="מחיר:", font=("Arial", 9, "bold"),
                     bg="#f8fafd", fg=self.UI["muted"]).grid(row=1, column=2, sticky="e", pady=4)
            price_entry = self.ui_entry(form, cfg.get("price", ""))
            price_entry.grid(row=1, column=1, sticky="ew", padx=8, pady=4, ipady=5)

            tk.Label(form, text="תיאור קצר למשתמש:", font=("Arial", 9, "bold"),
                     bg="#f8fafd", fg=self.UI["muted"]).grid(row=2, column=2, sticky="e", pady=4)
            desc_entry = self.ui_entry(form, cfg.get("description", ""))
            desc_entry.grid(row=2, column=1, columnspan=2, sticky="ew", padx=8, pady=4, ipady=5)

            tk.Label(form, text="הוראות למשתמש:", font=("Arial", 9, "bold"),
                     bg="#f8fafd", fg=self.UI["muted"]).grid(row=3, column=2, sticky="e", pady=4)
            guide_entry = self.ui_entry(form, cfg.get("guide", ""))
            guide_entry.grid(row=3, column=1, columnspan=2, sticky="ew", padx=8, pady=4, ipady=5)
            form.columnconfigure(1, weight=1)

            entries[key] = (program_entry, enabled_var, price_var)
            desc_entries[key] = desc_entry
            guide_entries[key] = guide_entry
            price_entries[key] = price_entry

        _, mail_body = self.ui_section(content, "הגדרות שליחת דואר", "נדרשים פרטי שרת דואר. הסיסמה אינה נשמרת; המשתמש יקליד אותה בעת שליחה.")
        mail_cfg = CONFIG.get("email_settings", {})
        mail_fields = {}
        mail_form = tk.Frame(mail_body, bg=self.UI["surface"])
        mail_form.pack(fill="x")
        mail_specs = (
            ("smtp_server", "שרת SMTP", "לדוגמה: smtp.example.com"),
            ("smtp_port", "יציאת שרת", "587 או 465"),
            ("smtp_user", "שם משתמש", "בדרך כלל כתובת הדואר"),
            ("sender_email", "כתובת השולח", "כתובת שתופיע כשולח ההודעה"),
            ("sender_name", "שם השולח", "לדוגמה: עמדת השירות"),
        )
        for row_index, (key, label_text, placeholder) in enumerate(mail_specs):
            tk.Label(mail_form, text=label_text + ":", font=("Arial", 9, "bold"),
                     bg=self.UI["surface"], fg=self.UI["muted"]).grid(row=row_index, column=2, sticky="e", pady=5)
            entry = self.ui_entry(mail_form, mail_cfg.get(key, ""), justify="left")
            entry.grid(row=row_index, column=1, sticky="ew", padx=8, pady=5, ipady=5)
            mail_fields[key] = entry
        mail_form.columnconfigure(1, weight=1)

        footer = tk.Frame(content, bg=self.UI["background"])
        footer.pack(fill="x", padx=16, pady=(8, 22))

        def save_and_close():
            try:
                CONFIG["always_on_top"] = top_var.get()
                CONFIG["show_usb"] = usb_var.get()
                CONFIG["session_timeout_minutes"] = int(timeout_var.get())
                CONFIG["cleanup_on_exit"] = True
                CONFIG["shared_folder"] = share_entry.get().strip()
                for key in entries:
                    program_entry, enabled_var, price_var = entries[key]
                    CONFIG["buttons"][key]["program"] = program_entry.get().strip() if program_entry is not None else ""
                    CONFIG["buttons"][key]["enabled"] = enabled_var.get()
                    CONFIG["buttons"][key]["show_price"] = price_var.get()
                    CONFIG["buttons"][key]["price"] = price_entries[key].get().strip()
                    CONFIG["buttons"][key]["description"] = desc_entries[key].get().strip()
                    CONFIG["buttons"][key]["guide"] = guide_entries[key].get().strip()
                CONFIG["email_settings"] = {
                    key: entry.get().strip() for key, entry in mail_fields.items()
                }
                save_config(CONFIG)
                self.apply_window_settings()
                close_admin()
                self.build_main()
                self.show_notice("info", "ההגדרות נשמרו", "השינויים נשמרו בהצלחה.", parent=self)
            except Exception as exc:
                self.show_notice("error", "לא ניתן לשמור", "אירעה בעיה בשמירת ההגדרות.\n\n" + str(exc), parent=win)

        self.ui_button(footer, "שמירת ההגדרות", save_and_close, style="primary").pack(side="right", padx=5)
        self.ui_button(footer, "שינוי סיסמת מנהל", self.change_password, style="soft").pack(side="right", padx=5)
        self.ui_button(footer, "סגירה ללא שמירה", close_admin, style="soft").pack(side="left", padx=5)

    def run_diagnostics(self):
        """Show a local health check without changing any device settings."""
        checks = []
        def module_check(module_name, label):
            try:
                __import__(module_name)
                checks.append((label, True, "הרכיב זמין"))
            except Exception as exc:                checks.append((label, False, str(exc)[:110]))

        checks.append(("מערכת הפעלה", True, f"{sys.platform} · Python {sys.version.split()[0]}"))
        password_changed = not bool(CONFIG.get("must_change_password", True))
        checks.append(("סיסמת מנהל", password_changed,
                       "סיסמת המנהל הוחלפה" if password_changed else "יש להחליף את סיסמת ברירת המחדל"))
        module_check("PIL", "תמונות ותצוגה מקדימה")
        module_check("fitz", "קריאת מסמכי PDF")
        module_check("win32print", "חיבור למדפסות Windows")
        module_check("win32com.client", "חיבור WIA לסורקים")
        module_check("twain", "חיבור TWAIN / Epson Scan 2")
        module_check("PySide6.QtWebEngineWidgets", "מנוע דפדפן Qt WebEngine")
        module_check("cv2", "נגן וידאו")
        folder = self._session_documents_dir()
        try:
            free_mb = shutil.disk_usage(folder).free / (1024 * 1024)
            checks.append(("מקום פנוי בכונן", free_mb > 300, f"כ-{free_mb:,.0f} MB פנויים"))
        except Exception as exc:
            checks.append(("מקום פנוי בכונן", False, str(exc)[:110]))

        # Probe WIA itself so the result distinguishes an installed API from
        # an actually discoverable scanner device.
        try:
            twain_sources, twain_detail = _enumerate_twain_scanners()
            wia_scanners, wia_detail = _enumerate_wia_scanners()
            if twain_sources:
                checks.append(("סורקים מחוברים", True,
                               "TWAIN: " + ", ".join(twain_sources[:3])))
            elif wia_scanners:
                checks.append(("סורקים מחוברים", True,
                               "WIA: " + ", ".join(item["name"] for item in wia_scanners[:3])))
            else:
                pnp_devices = _windows_scanner_hardware()
                if pnp_devices:
                    checks.append((
                        "סורקים מחוברים", False,
                        "Windows מזהה: " + ", ".join(pnp_devices[:3]) +
                        "; TWAIN/WIA לא מצאו מקור. " + twain_detail[:70]
                    ))
                else:
                    checks.append(("סורקים מחוברים", False,
                                   (twain_detail + " | " + wia_detail)[:140]))
        except Exception as exc:
            checks.append(("סורקים מחוברים", False, str(exc)[:140]))

        mail_cfg = CONFIG.get("email_settings", {})
        mail_ready = bool(mail_cfg.get("smtp_server") and mail_cfg.get("sender_email"))
        checks.append(("הגדרות דואר", mail_ready,
                       "שרת הדואר וכתובת השולח הוגדרו" if mail_ready else "יש להגדיר שרת SMTP וכתובת שולח"))

        # Enumerate installed printers if the Windows print API is available.
        try:
            import win32print
            flags = win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS
            printers = [item[2] for item in win32print.EnumPrinters(flags)]
            checks.append(("מדפסות מותקנות", bool(printers), ", ".join(printers[:3]) if printers else "לא נמצאה מדפסת"))
        except Exception as exc:
            checks.append(("מדפסות מותקנות", False, str(exc)[:110]))

        win = self.create_modern_dialog("בדיקת תקינות העמדה")
        center_window(win, 760, 590)
        win.grab_set()
        body_host, body = self.create_scrollable_body(win)
        self.ui_heading(body, "בדיקת תקינות העמדה", "הבדיקה קוראת את מצב הרכיבים בלבד ואינה משנה הגדרות.")
        _, results = self.ui_section(body, "תוצאות הבדיקה")
        for label, ok, detail in checks:
            row = tk.Frame(results, bg=self.UI["surface"])
            row.pack(fill="x", pady=4)
            color = self.UI["success"] if ok else self.UI["danger"]
            mark = "✓" if ok else "!"
            tk.Label(row, text=mark, font=("Arial", 13, "bold"), fg=color,
                     bg=self.UI["surface"], width=3).pack(side="right")
            tk.Label(row, text=label, font=("Arial", 10, "bold"), fg=self.UI["text"],
                     bg=self.UI["surface"], width=24, anchor="e").pack(side="right")
            tk.Label(row, text=detail, font=("Arial", 9), fg=self.UI["muted"],
                     bg=self.UI["surface"], anchor="e", justify="right", wraplength=360).pack(side="right", fill="x", expand=True, padx=8)
        footer = tk.Frame(body_host, bg=self.UI["background"])
        footer.pack(fill="x", padx=24, pady=(4, 12))
        self.ui_button(footer, "סגירה", win.destroy, style="primary").pack(side="left")

    def internal_file_dialog(self, title='בחירת קובץ', parent=None, mode='open',
                             multiple=False, initialdir=None, initialfile='',
                             filetypes=None, defaultextension=''):
        """File and folder selection rendered inside the main application."""
        parent = parent or self
        folder = os.path.abspath(initialdir or self._session_documents_dir())
        if not os.path.isdir(folder): folder = os.path.expanduser('~')
        state = {'result': None, 'done': False, 'folder': folder}
        win = self.create_modern_dialog(title, parent=parent)
        body = tk.Frame(win._shell, bg=self.UI['background']); body.pack(fill='both', expand=True, padx=18, pady=14)
        tk.Label(body, text=title, font=('Arial', 15, 'bold'), bg=self.UI['background'], fg=self.UI['text'], anchor='e').pack(fill='x')
        path_var = tk.StringVar(value=folder)
        path_entry = tk.Entry(body, textvariable=path_var, justify='left'); path_entry.pack(fill='x', pady=8, ipady=5)
        frame = tk.Frame(body, bg=self.UI['surface']); frame.pack(fill='both', expand=True)
        listing = tk.Listbox(frame, font=('Arial', 11), selectmode=tk.EXTENDED if multiple else tk.BROWSE, bg='white', fg=self.UI['text'], selectbackground='#dceafa', relief='flat')
        listing.pack(side='right', fill='both', expand=True)
        scroll = ttk.Scrollbar(frame, orient='vertical', command=listing.yview); scroll.pack(side='left', fill='y'); listing.configure(yscrollcommand=scroll.set)
        name_var = tk.StringVar(value=initialfile)
        if mode == 'save':
            tk.Label(body, text='שם הקובץ לשמירה:', bg=self.UI['background'], fg=self.UI['text'], anchor='e').pack(fill='x')
            tk.Entry(body, textvariable=name_var, justify='right').pack(fill='x', ipady=5)
        status = tk.Label(body, text='', bg=self.UI['background'], fg=self.UI['muted'], anchor='e'); status.pack(fill='x', pady=5)
        entries = []
        allowed = set()
        for ft in (filetypes or ()):
            if len(ft) > 1:
                allowed.update(p[1:].lower() for p in str(ft[1]).split() if p.startswith('*.') and p != '*.*')
        def finish(value=None):
            if state['done']: return
            state['done'] = True; state['result'] = value
            try: win.grab_release()
            except Exception: pass
            win.destroy()
        def refresh():
            current = os.path.abspath(path_var.get())
            if not os.path.isdir(current): status.config(text='התיקייה אינה קיימת או שאינה נגישה.'); return
            state['folder'] = current; path_var.set(current); listing.delete(0, tk.END); entries.clear()
            try: names = sorted(os.listdir(current), key=lambda n: (not os.path.isdir(os.path.join(current,n)), n.casefold()))
            except OSError as exc: status.config(text='לא ניתן לקרוא את התיקייה: ' + str(exc)); return
            parent_dir = os.path.dirname(current)
            if parent_dir != current: entries.append(('..', parent_dir, True)); listing.insert(tk.END, 'תיקייה  ..')
            for name in names:
                full = os.path.join(current, name); is_dir = os.path.isdir(full)
                if not is_dir and allowed and not any(name.lower().endswith(ext) for ext in allowed): continue
                entries.append((name, full, is_dir)); listing.insert(tk.END, ('תיקייה  ' if is_dir else 'קובץ  ') + name)
            status.config(text=str(len(entries)) + ' פריטים. לחיצה כפולה תפתח תיקייה או תבחר קובץ.')
        def selected(): return [entries[i] for i in listing.curselection() if i < len(entries)]
        def activate(_event=None):
            items = selected()
            if not items: return
            if items[0][2]: path_var.set(items[0][1]); refresh()
            elif mode == 'open': finish(tuple(x[1] for x in items) if multiple else items[0][1])
            elif mode == 'save': name_var.set(items[0][0])
        def confirm():
            items = selected()
            if mode == 'directory': finish(items[0][1] if items and items[0][2] else state['folder']); return
            if mode == 'save':
                name = name_var.get().strip()
                if not name: status.config(text='יש להזין שם קובץ.'); return
                if defaultextension and not os.path.splitext(name)[1]: name += defaultextension
                finish(os.path.join(state['folder'], name)); return
            files = [x for x in items if not x[2]]
            if not files: status.config(text='בחרו קובץ מהרשימה.'); return
            finish(tuple(x[1] for x in files) if multiple else files[0][1])
        listing.bind('<Double-1>', activate); listing.bind('<Return>', activate); path_entry.bind('<Return>', lambda _e: refresh())
        controls = tk.Frame(body, bg=self.UI['background']); controls.pack(fill='x', pady=(8,0))
        self.ui_button(controls, 'תיקייה קודמת', lambda: (path_var.set(os.path.dirname(state['folder'])), refresh()), style='soft').pack(side='right')
        self.ui_button(controls, 'רענון', refresh, style='soft').pack(side='right', padx=6)
        self.ui_button(controls, 'ביטול', lambda: finish(None), style='soft').pack(side='left')
        self.ui_button(controls, 'בחירה', confirm, style='primary').pack(side='left', padx=6)
        refresh()
        done = tk.BooleanVar(value=False)
        win.bind('<Destroy>', lambda _e: done.set(True) if not state['done'] else None, add='+')
        try: win.grab_set(); listing.focus_set(); win.wait_variable(done)
        except (tk.TclError, RuntimeError): pass
        return state['result']
    def browse_program(self, entry):
        path = self.internal_file_dialog(title='בחירת תוכנה להפעלה', parent=self, mode='open',
                                         filetypes=(('תוכניות Windows', '*.exe'), ('כל הקבצים', '*.*')))
        if path: entry.delete(0, tk.END); entry.insert(0, path)

    def browse_folder(self, entry):
        path = self.internal_file_dialog(title='בחירת תיקיית שיתוף', parent=self, mode='directory')
        if path: entry.delete(0, tk.END); entry.insert(0, path)
    # ========================================================
    # שינוי סיסמה
    # ========================================================

    def change_password(self):

        old = self.ask_text("שינוי סיסמה", "הזינו סיסמה נוכחית:", show="*")

        if old is None:
            return

        if not verify_admin_password(old):

            self.show_notice("error", 
                "שגיאה",
                "הסיסמה הנוכחית שגויה.",
                parent=self
            )

            return

        new = self.ask_text("שינוי סיסמה", "הזינו סיסמה חדשה:", show="*")

        if new is None:
            return

        new = new.strip()

        if not new:

            self.show_notice("warning", 
                "שגיאה",
                "הסיסמה החדשה אינה יכולה להיות ריקה.",
                parent=self
            )

            return

        confirm = self.ask_text("אימות סיסמה", "הזינו שוב את הסיסמה החדשה:", show="*")

        if confirm is None:
            return

        if new != confirm:

            self.show_notice("error", 
                "שגיאה",
                "הסיסמאות אינן זהות.",
                parent=self
            )

            return

        old_hash_state = (CONFIG.get("password_hash"), CONFIG.get("password_salt"), CONFIG.get("must_change_password", True))
        set_admin_password(CONFIG, new)
        CONFIG["must_change_password"] = False

        try:

            save_config(
                CONFIG
            )

            self.show_notice("info", 
                "הצלחה",
                "הסיסמה שונתה בהצלחה.",
                parent=self
            )

        except Exception as exc:
            CONFIG["password_hash"], CONFIG["password_salt"], CONFIG["must_change_password"] = old_hash_state
            self.show_notice("error",
                "שגיאה",
                "לא ניתן לשמור את הסיסמה.\n\n" + str(exc),
                parent=self
            )

    # ========================================================
    # יציאה
    # ========================================================

    def _emergency_shutdown(self):
        """Best-effort cleanup called by a native hotkey thread when Tk is frozen."""
        self._terminate_browser_children()
        if not getattr(self, "_active_jobs", 0) and CONFIG.get("cleanup_on_exit", True):
            safe_remove_session_workspace(getattr(self, "session_dir", None))

    def safe_close(self):
        if getattr(self, "_closing", False):
            return
        active_jobs = int(getattr(self, "_active_jobs", 0) or 0)
        if active_jobs:
            confirmed = self.ask_confirmation(
                "סגירת עמדת השירות",
                "פעולת סריקה, הדפסה או דואר עדיין מסומנת כפעילה.\n"
                "אפשר להמתין, או לסגור בכל זאת. סגירה עכשיו עלולה לעצור את הפעולה באמצע.\n\n"
                "האם לסגור את התוכנה בכל זאת?",
                parent=self,
                confirm_text="סגירה בכל זאת",
            )
            if not confirmed:
                return

        self._closing = True
        try:
            if self._session_check_id:
                self.after_cancel(self._session_check_id)
        except Exception:
            pass
        try:
            if self._ui_queue_after_id:
                self.after_cancel(self._ui_queue_after_id)
        except Exception:
            pass

        # Close browser subprocesses before the main window exits.
        self._terminate_browser_children()

        # Close modal windows. Destroy callbacks release media handles and grabs.
        try:
            for child in list(self.winfo_children()):
                if isinstance(child, tk.Toplevel):
                    try:
                        child.destroy()
                    except tk.TclError:
                        pass
        except tk.TclError:
            pass

        # If a worker is still active, leave its private temp folder in place;
        # it is safer than deleting files while a scanner/printer may be writing.
        # The next normal session reset will remove it after the user action ends.
        if active_jobs == 0 and CONFIG.get("cleanup_on_exit", True):
            safe_remove_session_workspace(getattr(self, "session_dir", None))
        try:
            self.destroy()
        except tk.TclError:
            pass


# ============================================================
# חלון דפדפן מבודד בתהליך נפרד
# ============================================================

def _prepare_webengine_runtime():
    """Locate the Qt WebEngine subprocess, resources, and translations explicitly."""
    from PySide6.QtCore import QLibraryInfo

    def qt_path(path_name):
        try:
            enum_value = getattr(QLibraryInfo.LibraryPath, path_name)
            return QLibraryInfo.path(enum_value)
        except Exception:
            return ""

    executable_dirs = [
        qt_path("LibraryExecutablesPath"),
        qt_path("BinariesPath"),
    ]
    prefix = qt_path("PrefixPath")
    if prefix:
        executable_dirs.extend([
            os.path.join(prefix, "bin"),
            os.path.join(prefix, "libexec"),
            os.path.join(prefix, "Qt6", "bin"),
        ])

    process_candidates = []
    for folder in executable_dirs:
        if folder:
            candidate = os.path.join(folder, "QtWebEngineProcess.exe")
            if candidate not in process_candidates:
                process_candidates.append(candidate)

    process_path = next((p for p in process_candidates if os.path.isfile(p)), "")
    if process_path:
        os.environ["QTWEBENGINEPROCESS_PATH"] = process_path

    data_path = qt_path("DataPath")
    resources_candidates = []
    if data_path:
        resources_candidates.append(os.path.join(data_path, "resources"))
    app_dir = os.path.dirname(os.path.abspath(sys.executable))
    resources_candidates.extend([
        os.path.join(app_dir, "resources"),
        os.path.join(app_dir, "PySide6", "Qt", "resources"),
        os.path.join(app_dir, "PySide6", "Qt6", "resources"),
    ])
    resources_path = next((
        folder for folder in resources_candidates
        if os.path.isdir(folder)
        and os.path.isfile(os.path.join(folder, "qtwebengine_resources.pak"))
        and os.path.isfile(os.path.join(folder, "icudtl.dat"))
    ), "")
    if resources_path:
        os.environ["QTWEBENGINE_RESOURCES_PATH"] = resources_path

    translations_path = qt_path("TranslationsPath")
    locales_candidates = []
    if translations_path:
        locales_candidates.append(os.path.join(translations_path, "qtwebengine_locales"))
    locales_candidates.extend([
        os.path.join(app_dir, "qtwebengine_locales"),
        os.path.join(app_dir, "translations", "qtwebengine_locales"),
    ])
    locales_path = next((p for p in locales_candidates if os.path.isdir(p)), "")
    if locales_path:
        os.environ["QTWEBENGINE_LOCALES_PATH"] = locales_path

    _log("Qt WebEngine paths: " + repr({
        "process": process_path or process_candidates,
        "resources": resources_path or resources_candidates,
        "locales": locales_path or locales_candidates,
    }))

    if not process_path:
        raise RuntimeError(
            "לא נמצא QtWebEngineProcess.exe.\n"
            "בדקו שהותקנו PySide6 וגם PySide6-WebEngine באותה סביבת Python.\n"
            "נתיבים שנבדקו: " + "; ".join(process_candidates[:4])
        )
    if not resources_path:
        raise RuntimeError(
            "קובצי המשאבים של Qt WebEngine חסרים (qtwebengine_resources.pak / icudtl.dat).\n"
            "יש להתקין מחדש את PySide6-WebEngine. נתיבים שנבדקו: "
            + "; ".join(resources_candidates[:4])
        )


def run_browser_child(parent_hwnd=None):
    """Launch the isolated Qt WebEngine browser inside the Tk content frame."""
    try:
        _prepare_webengine_runtime()
        run_qt_browser_child(parent_hwnd)
    except Exception as exc:
        import traceback
        _log("Browser child failed: " + repr(exc) + "\n" + traceback.format_exc())
        _show_browser_start_error(
            "לא ניתן להפעיל את מנוע הדפדפן. פרטי התקלה:\n\n" + str(exc)[:700]
        )


def _show_browser_start_error(message):
    """Display browser startup errors in a small native Windows dialog."""
    try:
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        try:
            root.attributes("-topmost", True)
        except Exception:
            pass
        messagebox.showerror("לא ניתן לפתוח את האינטרנט", message, parent=root)
        root.destroy()
    except Exception:
        # The parent launcher remains alive even if an error dialog cannot be shown.
        pass


# ============================================================
# מנוע דפדפן Qt WebEngine — משולב בקובץ יחיד
# ============================================================

# -*- coding: utf-8 -*-
"""Qt WebEngine browser hosted inside the GemachStation Tk viewport.

The browser runs in a child process so Qt's GUI event loop never competes
with Tk's event loop. The native Qt window is parented to the Tk frame HWND.
"""
import os
import sys
import time
import ctypes
import tempfile
from ctypes import wintypes
from urllib.parse import quote_plus

from PySide6.QtCore import Qt, QUrl, QTimer
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QToolButton, QLineEdit, QSizePolicy, QFrame
)
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEnginePage, QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView


LOG_PATH = os.path.join(tempfile.gettempdir(), "gemach_browser_embed.log")


def _log(message):
    try:
        stamp = time.strftime("%Y-%m-%d %H:%M:%S")
        with open(LOG_PATH, "a", encoding="utf-8") as handle:
            handle.write(f"[{stamp}] [QtWebEngine] {message}\n")
    except Exception:
        pass


def _show_error(message):
    try:
        ctypes.windll.user32.MessageBoxW(
            None, str(message), "GemachStation – דפדפן",
            0x00000010 | 0x00040000
        )
    except Exception:
        pass


def _match_parent_dpi(user32, parent_hwnd):
    """Set this child process to the exact DPI awareness context of the Tk host."""
    try:
        get_context = user32.GetWindowDpiAwarenessContext
        get_context.argtypes = [wintypes.HWND]
        get_context.restype = ctypes.c_void_p
        context = get_context(wintypes.HWND(parent_hwnd))
        if context:
            setter = user32.SetProcessDpiAwarenessContext
            setter.argtypes = [ctypes.c_void_p]
            setter.restype = wintypes.BOOL
            setter(context)
            _log(f"DPI context matched from host HWND={parent_hwnd}")
    except Exception as exc:
        _log("DPI context could not be matched: " + repr(exc))


class _GemachPage(QWebEnginePage):
    """Keep links and popups in the embedded browser; reject non-web schemes."""

    def __init__(self, profile, browser):
        super().__init__(profile, browser)
        self._browser = browser
        self.newWindowRequested.connect(self._open_in_same_view)
        self.permissionRequested.connect(self._deny_permission)

    def acceptNavigationRequest(self, url, navigation_type, is_main_frame):
        scheme = url.scheme().lower()
        if scheme in ("http", "https", "about", "data", "blob"):
            return True
        _log(f"Blocked navigation scheme: {scheme}")
        return False

    def _open_in_same_view(self, request):
        try:
            url = request.requestedUrl()
            if url.scheme().lower() in ("http", "https"):
                # Qt WebEngine requires openIn() to accept a new-window request.
                # Reuse the existing page so links do not create a detached window.
                request.openIn(self._browser.page)
        except Exception as exc:
            _log("Popup navigation failed: " + repr(exc))

    def _deny_permission(self, permission):
        try:
            permission.deny()
        except Exception as exc:
            _log("Permission denial failed: " + repr(exc))


class _GemachBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("גלישה באינטרנט – עמדת השירות")
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_NativeWindow, True)
        self.setMinimumSize(320, 240)

        central = QWidget(self)
        central.setObjectName("browserRoot")
        central.setStyleSheet("#browserRoot { background: white; }")
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        toolbar = QFrame(central)
        toolbar.setObjectName("browserToolbar")
        toolbar.setFixedHeight(52)
        toolbar.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        toolbar.setStyleSheet(
            "#browserToolbar { background: #17283f; border: 0; }"
            "QToolButton { color: white; background: #344b67; border: 0;"
            "border-radius: 7px; min-width: 36px; min-height: 34px;"
            "padding: 0 9px; font: 10pt Arial; }"
            "QToolButton:hover { background: #456487; }"
            "QToolButton:pressed { background: #2678bd; }"
            "QLineEdit { color: #17283f; background: white; border: 1px solid #9aaabd;"
            "border-radius: 7px; padding: 6px 10px; font: 10pt Arial; }"
            "QLineEdit:focus { border: 2px solid #68b4f3; }"
        )
        bar = QHBoxLayout(toolbar)
        bar.setContentsMargins(9, 7, 9, 7)
        bar.setSpacing(6)

        def add_button(label, tooltip, callback):
            button = QToolButton(toolbar)
            button.setText(label)
            button.setToolTip(tooltip)
            button.clicked.connect(callback)
            bar.addWidget(button)
            return button

        add_button("‹", "חזרה", self._back)
        add_button("›", "קדימה", self._forward)
        add_button("↻", "רענון", self._reload)
        add_button("עצור", "עצירת טעינה", self._stop)
        add_button("הדפס", "הדפסת הדף הפתוח", self._print_page)

        self.address = QLineEdit(toolbar)
        self.address.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.address.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.address.setPlaceholderText("כתובת אתר או מילת חיפוש")
        self.address.returnPressed.connect(self._navigate)
        self.address.setClearButtonEnabled(True)
        self.address.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        bar.addWidget(self.address, 1)

        add_button("מעבר", "פתיחת כתובת או חיפוש", self._navigate)
        add_button("⌂", "דף הבית", self._home)

        layout.addWidget(toolbar)

        # An unnamed QWebEngineProfile is off-the-record: no persistent cookies,
        # cache, or local storage survive when the browser process exits.
        self.profile = QWebEngineProfile(self)
        self.profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.MemoryHttpCache)
        self.profile.setPersistentCookiesPolicy(
            QWebEngineProfile.PersistentCookiesPolicy.NoPersistentCookies
        )
        # Present a regular desktop Chromium/Chrome user agent to websites.
        # QtWebEngine's identifying token can make Google show a banner asking
        # the visitor to install Chrome even though this browser already uses
        # the Chromium engine. Keep the actual Chromium version from Qt.
        try:
            default_user_agent = self.profile.httpUserAgent()
            browser_user_agent = " ".join(
                part for part in default_user_agent.split()
                if not part.startswith("QtWebEngine/")
            )
            if browser_user_agent:
                self.profile.setHttpUserAgent(browser_user_agent)

            # Google also checks User-Agent Client Hints, not just the
            # classic User-Agent string. Advertise the same Chromium build
            # under the Chrome brand to avoid the repeated "Get Chrome"
            # suggestion on Google pages.
            try:
                chrome_version = ""
                for part in default_user_agent.split():
                    if part.startswith("Chrome/"):
                        chrome_version = part.split("/", 1)[1]
                        break
                if chrome_version:
                    hints = self.profile.clientHints()
                    hints.setFullVersion(chrome_version)
                    hints.setFullVersionList({"Google Chrome": chrome_version})
                    _log("Configured Chrome-compatible client hints: " + chrome_version)
            except Exception as hints_exc:
                _log("Could not configure browser client hints: " + repr(hints_exc))
        except Exception as exc:
            _log("Could not normalize browser user agent: " + repr(exc))
        self.profile.downloadRequested.connect(self._cancel_download)

        self.view = QWebEngineView(central)
        self.view.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.view.setAttribute(Qt.WidgetAttribute.WA_AcceptTouchEvents, True)
        self.page = _GemachPage(self.profile, self)
        self.view.setPage(self.page)
        self.view.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        settings = self.view.settings()
        settings.setAttribute(QWebEngineSettings.WebAttribute.PluginsEnabled, False)
        settings.setAttribute(QWebEngineSettings.WebAttribute.FullScreenSupportEnabled, False)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, False)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, False)
        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptCanOpenWindows, True)
        layout.addWidget(self.view, 1)
        self.setCentralWidget(central)

        self.view.urlChanged.connect(self._sync_address)
        self.view.titleChanged.connect(self._sync_title)
        self.view.loadStarted.connect(lambda: self.statusBar().showMessage("טוען את האתר..."))
        self.view.loadFinished.connect(self._load_finished)
        self.view.printRequested.connect(self._print_page)
        self.view.printFinished.connect(self._print_finished)
        # Also handle print() calls issued from embedded frames when supported.
        try:
            self.page.printRequestedByFrame.connect(
                lambda _frame: self._print_page()
            )
        except Exception:
            pass
        self._active_printer = None

        # Google is the browser's default home page and search engine.
        self.view.setUrl(QUrl("https://www.google.com/"))

    def _navigate(self):
        raw = self.address.text().strip()
        if not raw:
            return
        lowered = raw.lower()
        if lowered.startswith(("http://", "https://")):
            target = raw
        elif " " in raw or ("." not in raw and raw.lower() not in ("localhost",)):
            target = "https://www.google.com/search?q=" + quote_plus(raw)
        else:
            target = "https://" + raw
        url = QUrl(target)
        if url.scheme().lower() not in ("http", "https") or not url.isValid():
            self.statusBar().showMessage("יש להזין כתובת אתר או מילות חיפוש", 4000)
            return
        self.view.setUrl(url)

    def _home(self):
        self.view.setUrl(QUrl("https://www.google.com/"))

    def _back(self):
        if self.view.history().canGoBack():
            self.view.back()

    def _forward(self):
        if self.view.history().canGoForward():
            self.view.forward()

    def _reload(self):
        self.view.reload()

    def _stop(self):
        self.view.stop()

    def _print_page(self):
        """Show the printer chooser and print the current web page."""
        if getattr(self, "_active_printer", None) is not None:
            self.statusBar().showMessage("ההדפסה הקודמת עדיין מתבצעת...", 4000)
            return
        try:
            from PySide6.QtPrintSupport import QPrinter, QPrintDialog
            from PySide6.QtWidgets import QDialog

            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            try:
                printer.setResolution(300)
            except Exception:
                pass

            dialog = QPrintDialog(printer, self)
            dialog.setWindowTitle("הדפסת דף")
            if dialog.exec() != QDialog.DialogCode.Accepted:
                self.statusBar().showMessage("ההדפסה בוטלה", 3000)
                return

            # Keep a strong reference until Qt reports that printing finished.
            self._active_printer = printer
            self.statusBar().showMessage("שולח את הדף למדפסת...")
            self.view.print(printer)
        except Exception as exc:
            self._active_printer = None
            _log("Web page printing failed to start: " + repr(exc))
            self.statusBar().showMessage("לא ניתן להתחיל הדפסה. בדקו את חיבור המדפסת.", 6000)

    def _print_finished(self, success):
        self._active_printer = None
        if success:
            self.statusBar().showMessage("הדף נשלח למדפסת", 5000)
            _log("Web page print completed successfully")
        else:
            self.statusBar().showMessage("ההדפסה נכשלה. בדקו את המדפסת ונסו שוב.", 6000)
            _log("Web page print failed")

    def _sync_address(self, url):
        if url.scheme() in ("http", "https"):
            self.address.setText(url.toString())
        else:
            self.address.clear()

    def _sync_title(self, title):
        self.setWindowTitle((title or "גלישה באינטרנט") + " – עמדת השירות")

    def _load_finished(self, ok):
        self.statusBar().showMessage("האתר נטען" if ok else "לא ניתן לטעון את האתר", 2500)

    def _cancel_download(self, download):
        try:
            download.cancel()
            self.statusBar().showMessage("הורדת קבצים אינה זמינה בעמדת השירות", 5000)
        except Exception as exc:
            _log("Download cancellation failed: " + repr(exc))


def _win_handle_to_int(value):
    """Convert a Windows handle returned by ctypes/PySide to a plain integer."""
    if value is None:
        return 0
    raw = getattr(value, "value", value)
    if raw is None:
        return 0
    if isinstance(raw, (bytes, bytearray, memoryview)):
        raw = bytes(raw)
        return int.from_bytes(raw, byteorder=sys.byteorder, signed=False)
    return int(raw)


def _install_browser_wheel_hook(user32, kernel32, browser_view_hwnd, browser):
    """Route mouse and precision-touchpad wheel deltas directly to the web page."""
    from ctypes import wintypes

    class _Point(ctypes.Structure):
        _fields_ = [("x", wintypes.LONG), ("y", wintypes.LONG)]

    class _Rect(ctypes.Structure):
        _fields_ = [
            ("left", wintypes.LONG), ("top", wintypes.LONG),
            ("right", wintypes.LONG), ("bottom", wintypes.LONG),
        ]

    class _MsllHookStruct(ctypes.Structure):
        _fields_ = [
            ("pt", _Point),
            ("mouseData", wintypes.DWORD),
            ("flags", wintypes.DWORD),
            ("time", wintypes.DWORD),
            ("dwExtraInfo", ctypes.c_size_t),
        ]

    hook_proc_type = ctypes.WINFUNCTYPE(
        ctypes.c_ssize_t, ctypes.c_int, ctypes.c_size_t, ctypes.c_ssize_t
    )

    user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(_Rect)]
    user32.GetWindowRect.restype = wintypes.BOOL
    user32.CallNextHookEx.argtypes = [
        wintypes.HHOOK, ctypes.c_int, ctypes.c_size_t, ctypes.c_ssize_t
    ]
    user32.CallNextHookEx.restype = ctypes.c_ssize_t
    user32.SetWindowsHookExW.argtypes = [
        ctypes.c_int, hook_proc_type, wintypes.HINSTANCE, wintypes.DWORD
    ]
    user32.SetWindowsHookExW.restype = wintypes.HHOOK
    kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
    kernel32.GetModuleHandleW.restype = wintypes.HMODULE

    WH_MOUSE_LL = 14
    HC_ACTION = 0
    WM_MOUSEWHEEL = 0x020A
    WM_MOUSEHWHEEL = 0x020E
    view_handle = wintypes.HWND(_win_handle_to_int(browser_view_hwnd))
    rect = _Rect()

    def queue_page_scroll(css_x, css_y, delta_x, delta_y):
        # Find the scrollable element under the pointer, then bubble to parent
        # scrollers and finally the document. This avoids Chromium child-HWND
        # routing differences in an embedded, cross-process Qt window.
        script = (
            "(function(x,y,dx,dy){"
            "const root=document.scrollingElement||document.documentElement;"
            "let el=document.elementFromPoint(x,y);"
            "const can=(n,a,d)=>{"
            "const st=getComputedStyle(n);"
            "const ov=a==='y'?st.overflowY:st.overflowX;"
            "if(!/(auto|scroll|overlay)/.test(ov))return false;"
            "if(a==='y'){const m=n.scrollHeight-n.clientHeight;"
            "return m>1&&((d<0&&n.scrollTop>0)||(d>0&&n.scrollTop<m));}"
            "const m=n.scrollWidth-n.clientWidth;"
            "return m>1&&((d<0&&n.scrollLeft>0)||(d>0&&n.scrollLeft<m));"
            "};"
            "while(el&&el!==document.documentElement&&el!==document.body){"
            "if(dy&&can(el,'y',dy)){el.scrollTop+=dy;return 'element-y';}"
            "if(dx&&can(el,'x',dx)){el.scrollLeft+=dx;return 'element-x';}"
            "el=el.parentElement;"
            "}"
            "if(dx)root.scrollLeft+=dx;"
            "if(dy)root.scrollTop+=dy;"
            "return 'document';"
            "})(" + str(css_x) + "," + str(css_y) + ","
            + str(delta_x) + "," + str(delta_y) + ");"
        )

        def execute():
            try:
                browser.view.page().runJavaScript(script)
            except Exception as exc:
                _log("JavaScript wheel scroll failed: " + repr(exc))

        QTimer.singleShot(0, execute)

    def low_level_mouse_proc(code, message, data_pointer):
        if code == HC_ACTION and message in (WM_MOUSEWHEEL, WM_MOUSEHWHEEL):
            try:
                event = ctypes.cast(
                    data_pointer, ctypes.POINTER(_MsllHookStruct)
                ).contents
                if user32.GetWindowRect(view_handle, ctypes.byref(rect)):
                    px, py = int(event.pt.x), int(event.pt.y)
                    width = int(rect.right - rect.left)
                    height = int(rect.bottom - rect.top)
                    if width > 0 and height > 0 and (
                        rect.left <= px < rect.right and rect.top <= py < rect.bottom
                    ):
                        raw_delta = (int(event.mouseData) >> 16) & 0xFFFF
                        delta = raw_delta - 0x10000 if raw_delta & 0x8000 else raw_delta
                        scale_x = browser.view.width() / float(width)
                        scale_y = browser.view.height() / float(height)
                        css_x = int((px - rect.left) * scale_x)
                        css_y = int((py - rect.top) * scale_y)
                        if message == WM_MOUSEHWHEEL:
                            queue_page_scroll(css_x, css_y, delta, 0)
                        else:
                            # Handle vertical wheel inside the browser process.
                            # This hook is the sole owner of wheel input over the
                            # embedded Qt viewport; the parent Tk hook ignores it.
                            queue_page_scroll(css_x, css_y, 0, -delta)
                        return 1
            except Exception as exc:
                _log("Wheel forwarding failed: " + repr(exc))
        return user32.CallNextHookEx(None, code, message, data_pointer)

    callback = hook_proc_type(low_level_mouse_proc)
    module_handle = kernel32.GetModuleHandleW(None)
    hook_handle = user32.SetWindowsHookExW(
        WH_MOUSE_LL, callback, module_handle, 0
    )
    if not hook_handle:
        raise ctypes.WinError(ctypes.get_last_error())
    _log(
        "Direct page-scroll hook installed; target Qt WebEngine HWND="
        + str(_win_handle_to_int(browser_view_hwnd))
    )
    return hook_handle, callback


def run_qt_browser_child(parent_hwnd):
    """Create a Qt WebEngine window as a native child of the Tk browser host."""
    try:
        parent_hwnd = _win_handle_to_int(parent_hwnd)
    except (TypeError, ValueError):
        parent_hwnd = 0
    if os.name != "nt" or not parent_hwnd:
        _show_error("לא התקבל מזהה תקין של אזור הדפדפן ב-Windows.")
        return

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GetCurrentThreadId.argtypes = []
    kernel32.GetCurrentThreadId.restype = wintypes.DWORD
    user32.IsWindow.argtypes = [wintypes.HWND]
    user32.IsWindow.restype = wintypes.BOOL
    user32.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    user32.GetClientRect.restype = wintypes.BOOL
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.IsWindowVisible.restype = wintypes.BOOL
    user32.SetParent.argtypes = [wintypes.HWND, wintypes.HWND]
    user32.SetParent.restype = wintypes.HWND
    user32.SetWindowPos.argtypes = [
        wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
        ctypes.c_int, ctypes.c_int, wintypes.UINT
    ]
    user32.SetWindowPos.restype = wintypes.BOOL
    user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.ShowWindow.restype = wintypes.BOOL
    user32.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
    user32.GetAncestor.restype = wintypes.HWND
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user32.GetWindowThreadProcessId.restype = wintypes.DWORD
    user32.AttachThreadInput.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.BOOL]
    user32.AttachThreadInput.restype = wintypes.BOOL
    user32.SetFocus.argtypes = [wintypes.HWND]
    user32.SetFocus.restype = wintypes.HWND
    user32.GetParent.argtypes = [wintypes.HWND]
    user32.GetParent.restype = wintypes.HWND
    try:
        get_long = user32.GetWindowLongPtrW
        set_long = user32.SetWindowLongPtrW
    except AttributeError:
        get_long = user32.GetWindowLongW
        set_long = user32.SetWindowLongW
    get_long.argtypes = [wintypes.HWND, ctypes.c_int]
    get_long.restype = ctypes.c_ssize_t
    set_long.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t]
    set_long.restype = ctypes.c_ssize_t

    _match_parent_dpi(user32, parent_hwnd)
    if not user32.IsWindow(parent_hwnd):
        _show_error("אזור הדפדפן נסגר לפני הפעלת מנוע הגלישה.")
        return

    try:
        app = QApplication([sys.argv[0]])
        app.setApplicationName("GemachStation Browser")
        browser = _GemachBrowser()

        rect = wintypes.RECT()
        if not user32.GetClientRect(parent_hwnd, ctypes.byref(rect)):
            raise ctypes.WinError(ctypes.get_last_error())
        width = max(320, int(rect.right - rect.left))
        height = max(240, int(rect.bottom - rect.top))
        browser.resize(width, height)
        browser.show()
        app.processEvents()

        hwnd = _win_handle_to_int(browser.winId())
        GWL_STYLE = -16
        WS_CHILD = 0x40000000
        WS_POPUP = 0x80000000
        WS_CAPTION = 0x00C00000
        WS_THICKFRAME = 0x00040000
        WS_SYSMENU = 0x00080000
        WS_MINIMIZEBOX = 0x00020000
        WS_MAXIMIZEBOX = 0x00010000
        WS_VISIBLE = 0x10000000
        WS_CLIPSIBLINGS = 0x04000000
        WS_CLIPCHILDREN = 0x02000000
        SWP_NOZORDER = 0x0004
        SWP_FRAMECHANGED = 0x0020
        SWP_SHOWWINDOW = 0x0040
        SWP_NOACTIVATE = 0x0010
        SWP_NOCOPYBITS = 0x0100
        SW_SHOW = 5
        SW_HIDE = 0

        style = int(get_long(hwnd, GWL_STYLE))
        style &= ~(WS_POPUP | WS_CAPTION | WS_THICKFRAME | WS_SYSMENU |
                   WS_MINIMIZEBOX | WS_MAXIMIZEBOX)
        style |= WS_CHILD | WS_VISIBLE | WS_CLIPSIBLINGS | WS_CLIPCHILDREN
        ctypes.set_last_error(0)
        set_long(hwnd, GWL_STYLE, style)
        style_error = ctypes.get_last_error()
        if style_error:
            raise ctypes.WinError(style_error)

        ctypes.set_last_error(0)
        user32.SetParent(hwnd, parent_hwnd)
        parent_error = ctypes.get_last_error()
        if parent_error:
            raise ctypes.WinError(parent_error)
        actual_parent = _win_handle_to_int(user32.GetParent(hwnd))
        if actual_parent != parent_hwnd:
            raise RuntimeError(
                f"Windows לא הצמיד את חלון Qt לאזור הדפדפן (הורה בפועל: {actual_parent})."
            )

        # Make the web viewport a native target so Windows can route precise
        # high-resolution touchpad wheel events to its HWND.
        view_hwnd = _win_handle_to_int(browser.view.winId())
        wheel_hook_handle, wheel_hook_callback = _install_browser_wheel_hook(
            user32, kernel32, view_hwnd, browser
        )
        app.aboutToQuit.connect(
            lambda: user32.UnhookWindowsHookEx(wheel_hook_handle)
        )

        last_size = [None]
        last_visible = [None]

        def restore_browser_focus():
            """Restore keyboard focus after the Tk host was hidden and shown again."""
            try:
                GA_ROOT = 2
                host_root = _win_handle_to_int(user32.GetAncestor(parent_hwnd, GA_ROOT))
                foreground = _win_handle_to_int(user32.GetForegroundWindow())
                foreground_root = _win_handle_to_int(user32.GetAncestor(foreground, GA_ROOT))
                # Never steal focus from another application.
                if not host_root or foreground_root != host_root:
                    _log("Focus restore skipped: GemachStation is not foreground")
                    return

                browser.activateWindow()
                browser.address.setFocus(Qt.FocusReason.OtherFocusReason)
                app.processEvents()

                address_hwnd = _win_handle_to_int(browser.address.winId())
                current_thread = int(kernel32.GetCurrentThreadId())
                foreground_thread = int(
                    user32.GetWindowThreadProcessId(
                        wintypes.HWND(foreground), None
                    )
                )
                attached = False
                if foreground_thread and foreground_thread != current_thread:
                    attached = bool(user32.AttachThreadInput(
                        current_thread, foreground_thread, True
                    ))
                try:
                    user32.SetFocus(wintypes.HWND(address_hwnd))
                finally:
                    if attached:
                        user32.AttachThreadInput(
                            current_thread, foreground_thread, False
                        )
                _log("Browser keyboard focus restored to address bar")
            except Exception as focus_exc:
                _log("Browser focus restoration failed: " + repr(focus_exc))

        def sync_to_host():
            if not user32.IsWindow(parent_hwnd):
                _log("host window was destroyed; closing Qt browser")
                app.quit()
                return
            visible = bool(user32.IsWindowVisible(parent_hwnd))
            if not visible:
                if last_visible[0] is not False:
                    user32.ShowWindow(hwnd, SW_HIDE)
                    last_visible[0] = False
                return

            client = wintypes.RECT()
            if not user32.GetClientRect(parent_hwnd, ctypes.byref(client)):
                return
            w = max(1, int(client.right - client.left))
            h = max(1, int(client.bottom - client.top))
            if last_size[0] != (w, h):
                browser.setGeometry(0, 0, w, h)
                ok = user32.SetWindowPos(
                    hwnd, 0, 0, 0, w, h,
                    SWP_NOZORDER | SWP_NOACTIVATE | SWP_FRAMECHANGED |
                    SWP_SHOWWINDOW | SWP_NOCOPYBITS
                )
                if not ok:
                    _log("SetWindowPos failed: " + repr(ctypes.WinError(ctypes.get_last_error())))
                last_size[0] = (w, h)
                _log(f"host size synchronized: {w}x{h}")
            if last_visible[0] is not True:
                user32.ShowWindow(hwnd, SW_SHOW)
                last_visible[0] = True
                # Returning from another service page makes the browser visible
                # again but does not automatically restore keyboard focus.
                QTimer.singleShot(180, restore_browser_focus)

        if not user32.SetWindowPos(
            hwnd, 0, 0, 0, width, height,
            SWP_NOZORDER | SWP_FRAMECHANGED | SWP_SHOWWINDOW | SWP_NOCOPYBITS
        ):
            raise ctypes.WinError(ctypes.get_last_error())
        user32.ShowWindow(hwnd, SW_SHOW)
        # A child HWND must receive focus explicitly; otherwise mouse clicks can
        # work while the address bar and page ignore keyboard input.
        try:
            user32.SetActiveWindow(parent_hwnd)
            user32.SetFocus(hwnd)
            browser.activateWindow()
            browser.address.setFocus(Qt.FocusReason.OtherFocusReason)
        except Exception as focus_exc:
            _log("Initial browser focus could not be set: " + repr(focus_exc))
        _log(
            f"Qt browser attached: host={parent_hwnd}, child={hwnd}, "
            f"size={width}x{height}, child_parent={_win_handle_to_int(user32.GetParent(hwnd))}"
        )

        timer = QTimer()
        timer.setInterval(120)
        timer.timeout.connect(sync_to_host)
        timer.start()
        app.aboutToQuit.connect(timer.stop)
        sync_to_host()
        QTimer.singleShot(180, restore_browser_focus)
        app.exec()
    except Exception as exc:
        import traceback
        _log("Qt browser startup failed: " + repr(exc) + "\n" + traceback.format_exc())
        _show_error("לא ניתן להפעיל את מנוע הגלישה החדש.\n\n" + str(exc)[:700])


# ============================================================
# הפעלה
# ============================================================

if __name__ == "__main__":

    try:

        if len(sys.argv) > 1 and sys.argv[1] == "--gemach-browser-embed":
            parent_handle = sys.argv[2] if len(sys.argv) > 2 else 0
            run_browser_child(parent_handle)
        elif len(sys.argv) > 1 and sys.argv[1] == "--gemach-browser":
            _show_browser_start_error("הדפדפן מופעל כעת רק בתוך חלון עמדת השירות.")
        else:
            app = Launcher()
            start_emergency_exit_hotkey(app._emergency_shutdown)
            app.mainloop()

    except Exception as exc:

        try:

            root = tk.Tk()

            root.withdraw()

            error_window = tk.Toplevel(root)
            error_window.title("לא ניתן להפעיל את העמדה")
            error_window.configure(bg="#f3f6fb")
            error_window.geometry("520x250")
            error_window.transient(root)
            tk.Label(error_window, text="לא ניתן להפעיל את העמדה",
                     font=("Arial", 17, "bold"), bg="#f3f6fb", fg="#1d2b3d").pack(pady=(26, 12))
            tk.Label(error_window, text="אירעה שגיאה בעת פתיחת התוכנה.\nפנו למנהל העמדה והציגו לו את ההודעה הבאה:",
                     font=("Arial", 11), bg="#f3f6fb", fg="#52667e", justify="center").pack(pady=5)
            tk.Label(error_window, text=str(exc), font=("Arial", 9), bg="white", fg="#a94755",
                     wraplength=450, justify="left", padx=12, pady=10).pack(fill="x", padx=20, pady=8)
            tk.Button(error_window, text="סגירה", command=root.destroy, font=("Arial", 10, "bold"),
                      bg="#2866a6", fg="white", relief="flat", padx=24, pady=8).pack(pady=8)
            root.wait_window(error_window)

            root.destroy()

        except Exception:

            print(
                "שגיאה:",
                exc
            )