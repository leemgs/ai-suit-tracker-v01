import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from test_extract_case_number import main


class SeenCheckpointTest(unittest.TestCase):
    def test_atomic_failure_keeps_old_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "seen.json"
            path.write_text('{"items": {}}', encoding="utf-8")
            with patch.object(main, "SEEN_FILE", str(path)), patch.object(main.json, "dump", side_effect=ValueError("encoding failed")):
                with self.assertRaises(ValueError):
                    main.save_seen({"items": {"one": {}}})
            self.assertEqual(json.loads(path.read_text()), {"items": {}})
            self.assertEqual(list(Path(directory).iterdir()), [path])

    def test_partial_failure_preserves_success_and_retry_skips(self):
        with tempfile.TemporaryDirectory() as directory:
            seen = Path(directory) / "seen.json"
            keywords = Path(directory) / "keywords.txt"
            keywords.write_text("synthetic\n", encoding="utf-8")
            items = [{"link": "https://example.test/one"}, {"link": "https://example.test/two"}]
            with patch.object(main, "SEEN_FILE", str(seen)), patch.object(main, "KEYWORDS_FILE", str(keywords)), patch.object(main, "google_search", return_value=items), patch.object(main, "fetch_page_text", return_value=("", "", "")), patch.object(main, "detect_country_and_court", return_value=("", "")), patch.object(main, "find_tracker_url", return_value=""), patch.object(main.time, "sleep"), patch.object(main, "create_issue", side_effect=["synthetic-one", RuntimeError("mock failure")]) as post:
                with self.assertRaises(RuntimeError):
                    main.main()
                self.assertEqual(post.call_count, 2)
                self.assertEqual(set(json.loads(seen.read_text())["items"]), {"https://example.test/one"})
                post.reset_mock(side_effect=True)
                post.return_value = "synthetic-two"
                main.main()
                post.assert_called_once()
                self.assertEqual(set(json.loads(seen.read_text())["items"]), {"https://example.test/one", "https://example.test/two"})


if __name__ == "__main__":
    unittest.main()
