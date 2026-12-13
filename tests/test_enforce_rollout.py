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
    WORKFLOW = (
        "jobs:\n"
        "  lint:\n    runs-on: ubuntu-latest\n    with:\n      mode: warn\n"
        "  brand:\n    uses: Pick-Your-AI/pick-your-ai-brand-kit/.github/workflows/brand-check.yml@v1\n"
        "    with:\n      mode: warn # switch to enforce when the warning period ends\n      kit-ref: v1\n"
        "  later:\n    with:\n      mode: warn\n"
    )

    def test_only_the_calling_job_is_read_and_rewritten(self):
        job, start, end = er.caller_job(self.WORKFLOW)
        self.assertEqual(job, "brand")
        new = er.switch_to_enforce(self.WORKFLOW)
        self.assertIn("      mode: enforce # warning period ended (decision 0005)\n", new)
        self.assertEqual(new.count("mode: warn"), 2)  # lint and later untouched

    def test_quoted_mode(self):
        text = self.WORKFLOW.replace("mode: warn # switch", 'mode: "warn" # switch')
        self.assertIn('mode: "enforce"', er.switch_to_enforce(text))

    def test_missing_mode_is_not_guessed(self):
        text = self.WORKFLOW.replace("      mode: warn # switch to enforce when the warning period ends\n", "")
        self.assertIsNone(er.switch_to_enforce(text))
        # a later job's mode must not be taken for the caller's
        _, start, end = er.caller_job(text)
        self.assertIsNone(er.MODE_RE.search(text, start, end))

    def test_check_context_follows_the_calling_job(self):
        self.assertEqual(er.context(repo(job="brand")), "brand / brand-check")
        self.assertEqual(er.context(repo(job="brand-check")), "brand-check / brand-check")


if __name__ == "__main__":
    unittest.main()
