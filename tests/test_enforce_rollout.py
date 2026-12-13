import datetime as dt
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import enforce_rollout as er  # noqa: E402

TODAY = dt.date(2027, 1, 8)


def repo(**kw):
    base = dict(name="r", private=False, default_branch="main", caller=".github/workflows/brand-check.yml",
                mode="warn", warn_since=dt.date(2026, 12, 9), adoption=None, adoption_closed=True, errors=0)
    base.update(kw)
    return er.Repo(**base)


class GatesTest(unittest.TestCase):
    def test_ready_after_thirty_days_with_no_errors(self):
        self.assertEqual(repo().next_step(TODAY), "open enforce PR")

    def test_each_gate_blocks(self):
        self.assertEqual(repo(warn_since=dt.date(2026, 12, 10)).next_step(TODAY), "wait: 30 days")
        self.assertEqual(repo(warn_since=None).next_step(TODAY), "wait: 30 days")
        self.assertEqual(repo(adoption="x#1", adoption_closed=False).next_step(TODAY), "wait: adoption issue")
        self.assertEqual(repo(errors=3).next_step(TODAY), "wait: enforce passes")
        self.assertEqual(repo(errors=None).next_step(TODAY), "wait: enforce passes")

    def test_required_check_only_after_enforce_and_only_public(self):
        self.assertEqual(repo(mode="enforce").next_step(TODAY), "add required check")
        self.assertEqual(repo(mode="enforce", required=True).next_step(TODAY), "done")
        self.assertTrue(repo(mode="enforce", private=True).next_step(TODAY).startswith("enforced (private"))
        self.assertEqual(repo(caller=None).next_step(TODAY), "no brand-check caller")


class ModeTest(unittest.TestCase):
    def test_mode_line_is_found_after_the_caller(self):
        text = (
            "jobs:\n  other:\n    with:\n      mode: warn\n"
            "  brand:\n    uses: Pick-Your-AI/pick-your-ai-brand-kit/.github/workflows/brand-check.yml@v1\n"
            "    with:\n      mode: warn # switch to enforce when the warning period ends\n      kit-ref: v1\n"
        )
        start = er.CALLER_RE.search(text).start()
        self.assertEqual(er.MODE_RE.findall(text[start:])[0][1], "warn")
        rewritten, count = er.MODE_RE.subn(r"\1enforce", text[start:], count=1)
        self.assertEqual(count, 1)
        self.assertIn("      mode: enforce", rewritten)
        self.assertIn("      mode: warn\n", text[:start])  # an unrelated job's mode is untouched


if __name__ == "__main__":
    unittest.main()
