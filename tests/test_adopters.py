import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_adopters as ca  # noqa: E402

DATA = {"repositories": ["site", "docs"], "private_repository_ids": [7]}


class AdoptersTest(unittest.TestCase):
    def test_committed_file_is_valid(self):
        data = ca.load()
        self.assertEqual(ca.validate(data), [])
        self.assertIn("Knowledge-Base", data["repositories"])

    def test_matrix_lists_private_adopters_by_id(self):
        self.assertEqual(ca.matrix(DATA), ["site", "docs", "id:7"])

    def test_validation_rules(self):
        self.assertTrue(ca.validate({"repositories": ["a", "A"]}))
        self.assertTrue(ca.validate({"repositories": ["a"], "private_repository_ids": ["7"]}))
        self.assertTrue(ca.validate({"repositories": ["a"], "private_repository_ids": [7, 7]}))
        self.assertTrue(ca.validate({"repositories": [ca.KIT]}))
        self.assertTrue(ca.validate({"repositories": [], "other": 1}))

    def test_compare_reports_missing_vendors_without_private_names(self):
        vendors = {1: {"name": "site", "private": False, "vendors": True},
                   2: {"name": "wiki", "private": False, "vendors": True},
                   7: {"name": "secret-a", "private": True, "vendors": True},
                   8: {"name": "secret-b", "private": True, "vendors": True},
                   9: {"name": "docs", "private": False, "vendors": False},
                   10: {"name": ca.KIT, "private": False, "vendors": True}}
        report = ca.compare(DATA, vendors)
        self.assertEqual(report["missing"], ["wiki", "private repository ID 8"])
        self.assertEqual(report["listed_without_kit_files"], ["docs"])
        self.assertNotIn("secret", json.dumps(report))

    def test_public_repository_listed_by_id_is_misplaced(self):
        report = ca.compare({"repositories": [], "private_repository_ids": [1]},
                            {1: {"name": "site", "private": False, "vendors": True}})
        self.assertEqual(report["misplaced"], ["site is public: list it by name"])


if __name__ == "__main__":
    unittest.main()
