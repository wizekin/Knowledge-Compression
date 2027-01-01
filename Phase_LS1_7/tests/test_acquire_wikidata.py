import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import acquire_wikidata


def response(payload):
    item = MagicMock()
    item.__enter__.return_value.read.return_value = payload
    return item


class WikidataPaginationTests(unittest.TestCase):
    @patch("acquire_wikidata.time.sleep")
    @patch("acquire_wikidata.urllib.request.urlopen")
    def test_paginates_and_writes_one_header(self, urlopen, _sleep):
        header = b"?lexeme\t?lemma\t?pos\t?sense\t?example\n"
        urlopen.side_effect = [
            response(header + b"L1\tbank\tnoun\tS1\tThe bank closed.\nL2\tbank\tnoun\tS2\tThe river bank flooded.\n"),
            response(header + b"L3\tlight\tnoun\tS3\tTurn on the light.\n"),
        ]
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "wikidata.tsv"
            report = acquire_wikidata.acquire(target, limit=2, max_pages=3)
            lines = target.read_bytes().splitlines()
            self.assertEqual(len(lines), 4)
            self.assertEqual(sum(line.startswith(b"?lexeme") for line in lines), 1)
            self.assertEqual(report["rows"], 3)
            self.assertEqual(report["pages"], 2)
            self.assertTrue(report["complete"])
            provenance = json.loads(target.with_suffix(".tsv.provenance.json").read_text())
            self.assertEqual(provenance["sha256"], report["sha256"])

    @patch("acquire_wikidata.time.sleep")
    @patch("acquire_wikidata.urllib.request.urlopen")
    def test_page_cap_fails_closed_without_writing_partial_tsv(self, urlopen, _sleep):
        header = b"?lexeme\t?lemma\t?pos\t?sense\t?example\n"
        full_page = header + b"L1\tbank\tnoun\tS1\tThe bank closed.\n"
        urlopen.return_value = response(full_page)
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "wikidata.tsv"
            with self.assertRaisesRegex(ValueError, "increase --max-pages"):
                acquire_wikidata.acquire(target, limit=1, max_pages=1)
            self.assertFalse(target.exists())
            self.assertFalse(target.with_suffix(".tsv.provenance.json").exists())

    def test_rejects_nonpositive_pagination_settings(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                acquire_wikidata.acquire(Path(directory) / "out.tsv", limit=0, max_pages=1)
            with self.assertRaises(ValueError):
                acquire_wikidata.acquire(Path(directory) / "out.tsv", limit=1, max_pages=0)


if __name__ == "__main__":
    unittest.main()
