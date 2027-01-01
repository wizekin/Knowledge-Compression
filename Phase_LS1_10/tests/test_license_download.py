import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from download_license_text import download


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload
    def __enter__(self):
        return self
    def __exit__(self, *args):
        return False
    def read(self):
        return self.payload


class LicenseDownloadTests(unittest.TestCase):
    def test_retries_primary_then_uses_fallback_and_records_digest(self):
        payload = b"<license>GNU Free Documentation License Version 1.3</license>"
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "fdl.xml"
            with patch("download_license_text.urllib.request.urlopen",
                       side_effect=[OSError("network unavailable"), OSError("network unavailable"),
                                    FakeResponse(payload)]) as opener:
                result = download(["https://primary.invalid/license", "https://fallback.invalid/license"],
                                  target, ["GNU Free Documentation License", "Version 1.3"],
                                  attempts=2, sleep=lambda _: None)
            self.assertEqual(opener.call_count, 3)
            self.assertEqual(target.read_bytes(), payload)
            self.assertEqual(result["selected_url"], "https://fallback.invalid/license")
            self.assertEqual(result["sha256"], hashlib.sha256(payload).hexdigest())
            self.assertTrue(target.with_suffix(".xml.provenance.json").is_file())

    def test_rejects_html_error_page_even_when_http_request_succeeds(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "license.txt"
            with patch("download_license_text.urllib.request.urlopen",
                       return_value=FakeResponse(b"<html>temporarily unavailable</html>")):
                with self.assertRaises(RuntimeError):
                    download(["https://example.invalid/license"], target,
                             ["Attribution-ShareAlike"], attempts=1, sleep=lambda _: None)
            self.assertFalse(target.exists())

    def test_does_not_publish_partial_content_when_all_mirrors_fail(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "license.txt"
            with patch("download_license_text.urllib.request.urlopen", side_effect=OSError("offline")):
                with self.assertRaises(RuntimeError):
                    download(["https://one.invalid", "https://two.invalid"], target,
                             ["license"], attempts=1, sleep=lambda _: None)
            self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()
