import os
import sys
import types
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))

# main.py exits at import time without these; the values are never used here.
os.environ.setdefault("GOOGLE_API_KEY", "test")
os.environ.setdefault("GOOGLE_CSE_ID", "test")

# Optional third-party modules that extract_case_number() does not need.
for _name in ("tldextract", "html2text"):
    try:
        __import__(_name)
    except ImportError:
        sys.modules[_name] = types.ModuleType(_name)

import main  # noqa: E402


class ExtractCaseNumberTest(unittest.TestCase):
    def test_federal_case_number_keeps_division_prefix(self):
        self.assertEqual(main.extract_case_number("Case No. 2:25-cv-12345 was filed"), "2:25-cv-12345")
        self.assertEqual(main.extract_case_number("Case No.: 3:23-cv-03417."), "3:23-cv-03417")

    def test_docket_and_plain_numbers(self):
        self.assertEqual(main.extract_case_number("docket no. 1:24-cv-00001"), "1:24-cv-00001")
        self.assertEqual(main.extract_case_number("filed as No. 23-cv-1234 today"), "23-cv-1234")

    def test_korean_case_number(self):
        self.assertEqual(main.extract_case_number("서울중앙지법 2025가합12345 사건"), "2025가합12345")

    def test_no_case_number(self):
        self.assertEqual(main.extract_case_number("nothing here"), "")


if __name__ == "__main__":
    unittest.main()
