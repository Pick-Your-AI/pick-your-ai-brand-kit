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
        self.assertIn("pick-your-ai-knowledge-base", data["repositories"])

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

    def test_private_repository_must_be_listed_only_by_id(self):
        vendors = {7: {"name": "example-docs", "private": True, "vendors": True}}
        for ids in ([], [7]):
            with self.subTest(ids=ids):
                report = ca.compare({"repositories": ["Example-Docs"], "private_repository_ids": ids}, vendors)
                self.assertEqual(report["misplaced"], ["private repository ID 7: list it by ID only"])
                self.assertNotIn("example-docs", json.dumps(report).lower())
        by_id = ca.compare({"repositories": [], "private_repository_ids": [7]}, vendors)
        self.assertFalse(any(by_id.values()))

    def test_public_repository_listed_by_id_is_misplaced(self):
        report = ca.compare({"repositories": [], "private_repository_ids": [1]},
                            {1: {"name": "site", "private": False, "vendors": True}})
        self.assertEqual(report["misplaced"], ["site is public: list it by name"])


class ScanTest(unittest.TestCase):
    def test_header_found_whatever_the_file_name(self):
        header = b"/*! pick-your-ai-brand-kit v1.0.1 | tokens/tokens.css | MIT */"
        tree = {"tree": [{"type": "blob", "path": "assets/styles.css", "sha": "a"}]}
        self.assertTrue(ca.vendors_kit("site", tree, read_blob=lambda sha: header))
        self.assertFalse(ca.vendors_kit("site", tree, read_blob=lambda sha: b"body {}"))

    def test_fixtures_and_dependencies_are_ignored(self):
        header = b"/*! pick-your-ai-brand-kit v1.0.1 | x */"
        tree = {"tree": [{"type": "blob", "path": "node_modules/x/a.css", "sha": "a"},
                         {"type": "blob", "path": "tests/fixtures/b.css", "sha": "b"}]}
        self.assertFalse(ca.vendors_kit("site", tree, read_blob=lambda sha: header))

    def test_truncated_tree_is_an_incomplete_scan(self):
        with self.assertRaises(ca.ScanError):
            ca.vendors_kit("site", {"tree": [], "truncated": True})

    def test_only_an_empty_repository_is_tolerated(self):
        self.assertTrue(ca.is_empty_repository(ca.ScanError("gh: Git Repository is empty. (HTTP 409)")))
        self.assertFalse(ca.is_empty_repository(ca.ScanError("gh: API rate limit exceeded (HTTP 403)")))


if __name__ == "__main__":
    unittest.main()
