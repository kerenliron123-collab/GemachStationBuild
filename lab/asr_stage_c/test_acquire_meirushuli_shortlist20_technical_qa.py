import importlib.util
import hashlib
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("acquire_meirushuli_shortlist20_technical_qa.py")
spec = importlib.util.spec_from_file_location("qa", SCRIPT)
qa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qa)


def row(tractate, number):
    sha = f"{number:040x}"
    return {
        "tractate": tractate,
        "commons_sha1": sha,
        "daf_ref": f"Tosafot_on_{tractate}.{number}a",
        "canonical_ref": f"Tosafot on {tractate} {number}a:1",
        "source_as_listed": sha,
        "training_approval": "not_approved",
        "audio_downloaded": False,
        "audio_listened_to": False,
    }


class BatchTechnicalQATests(unittest.TestCase):
    def make_balanced_rows(self):
        rows = []
        number = 1
        for tractate in qa.TRACTATES:
            for _ in range(5):
                rows.append(row(tractate, number))
                number += 1
        return rows

    def test_shortlist_requires_twenty_balanced_unique_rows(self):
        rows = self.make_balanced_rows()
        counts = qa.validate_shortlist(rows)
        self.assertEqual(counts, {tractate: 5 for tractate in qa.TRACTATES})

    def test_shortlist_rejects_unbalanced_sample(self):
        rows = []
        number = 1
        counts = {"Shabbat": 6, "Eruvin": 4, "Pesachim": 5, "Berakhot": 5}
        for tractate, count in counts.items():
            for _ in range(count):
                rows.append(row(tractate, number))
                number += 1
        with self.assertRaisesRegex(ValueError, "sample_not_balanced"):
            qa.validate_shortlist(rows)

    def test_shortlist_rejects_duplicate_canonical_ref(self):
        rows = self.make_balanced_rows()
        rows[-1]["canonical_ref"] = rows[0]["canonical_ref"]
        with self.assertRaisesRegex(ValueError, "shortlist_repeats_canonical_ref"):
            qa.validate_shortlist(rows)

    def test_rights_gate_requires_every_row_to_pass(self):
        rows = self.make_balanced_rows()
        good = [
            {"rights_recheck_status": "individual_commons_page_metadata_match"}
            for _ in range(20)
        ]
        self.assertTrue(qa.rights_passes(rows, good))
        good[-1] = {
            "rights_recheck_status": "pending_metadata_mismatch_or_missing_field"
        }
        self.assertFalse(qa.rights_passes(rows, good))

    def test_download_payload_checks_size_and_sha1(self):
        payload = b"test audio bytes"
        expected = {
            "expected_size_bytes": len(payload),
            "commons_sha1": hashlib.sha1(payload).hexdigest(),
        }
        result = qa.verify_payload(expected, payload)
        self.assertEqual(result["size_bytes"], len(payload))
        self.assertEqual(result["commons_sha1"], expected["commons_sha1"])
        self.assertEqual(result["local_sha256"], hashlib.sha256(payload).hexdigest())

    def test_download_payload_rejects_hash_mismatch(self):
        payload = b"test audio bytes"
        expected = {
            "expected_size_bytes": len(payload),
            "commons_sha1": "0" * 40,
        }
        with self.assertRaisesRegex(RuntimeError, "download_sha1_mismatch"):
            qa.verify_payload(expected, payload)

    def test_download_url_host_is_restricted(self):
        payload = {
            "query": {
                "pages": [{
                    "imageinfo": [{"url": "https://example.com/file.ogg"}]
                }]
            }
        }
        with self.assertRaisesRegex(RuntimeError, "unexpected_commons_download_host"):
            qa.extract_download_url(payload)

    def test_rate_limit_backoff_is_conservative(self):
        from urllib.error import HTTPError
        rate_limited = HTTPError("https://upload.wikimedia.org/file.ogg", 429, "Too Many Requests", {}, None)
        self.assertEqual(qa.retry_delay(rate_limited, 0), 15.0)
        rate_limited.headers = {"Retry-After": "60"}
        self.assertEqual(qa.retry_delay(rate_limited, 0), 60.0)

    def test_server_error_backoff_is_bounded(self):
        from urllib.error import HTTPError
        unavailable = HTTPError("https://upload.wikimedia.org/file.ogg", 503, "Unavailable", {}, None)
        self.assertEqual(qa.retry_delay(unavailable, 0), 5.0)
        self.assertEqual(qa.retry_delay(unavailable, 6), 45.0)


if __name__ == "__main__":
    unittest.main()
