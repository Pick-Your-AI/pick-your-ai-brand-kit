"""Roll brand-check from warn to enforce mode, repository by repository (decision 0005, issue #22).

Dry run by default: prints each repository's gates and what the next step would be.

  python scripts/enforce_rollout.py                      # readiness table for every adopter
  python scripts/enforce_rollout.py --repo pick-your-ai-market
  python scripts/enforce_rollout.py --apply enforce-prs  # open "switch to enforce" PRs (never merges)
  python scripts/enforce_rollout.py --apply require      # add the required check to rulesets

A repository is ready for enforce mode when all of these hold (decision 0005, "Warning period"):
  1. brand-check has run in warn mode for at least 30 days (dated from its first .brand-check.yml commit);
  2. its adoption issue under .github#53, if it has one, is closed;
  3. this kit's brand_check.py in enforce mode reports no errors on the default branch.
The required check is added only after a repository's default branch already calls brand-check in
enforce mode, and only to public repositories: rulesets aren't available for private repositories on
the organization's plan. Nothing is ever removed from a ruleset. Needs an authenticated `gh` CLI;
--apply require needs repository admin rights.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brand_check  # noqa: E402

KIT_ROOT = Path(__file__).resolve().parents[1]
ORG = "Pick-Your-AI"
KIT_REPO = "pick-your-ai-brand-kit"  # defines the reusable workflow; it does not adopt it
WARNING_DAYS = 30
ADOPTION_EPIC = (".github", 53)
NOT_ADOPTION_ISSUES = {(".github", 55)}  # the scope audit, not a repository's adoption issue
CALLER_RE = re.compile(r"pick-your-ai-brand-kit/\.github/workflows/brand-check\.yml@")
MODE_RE = re.compile(r"^(\s*mode:\s*)([\"']?)(warn|enforce)\2", re.M)
JOB_RE = re.compile(r"^(  )([A-Za-z0-9_-]+):\s*$", re.M)  # a job key under `jobs:`
REUSABLE_JOB = "brand-check"  # the job inside the kit's reusable workflow; checks report "<caller job> / brand-check"
GITHUB_ACTIONS_APP_ID = 15368
ENFORCE_BRANCH = "brand/enforce-mode"


class ApiError(RuntimeError):
    pass


def gh(*args: str, data: dict | None = None) -> tuple[int, str]:
    proc = subprocess.run(["gh", *args], capture_output=True, text=True,
                          input=json.dumps(data) if data is not None else None)
    return proc.returncode, proc.stdout


def api(path: str, method: str = "GET", data: dict | None = None):
    args = ["api", "-X", method, path] + (["--input", "-"] if data is not None else [])
    code, out = gh(*args, data=data)
    if code != 0:
        return None
    return json.loads(out) if out.strip() else {}


def paged(path: str) -> list:
    """All pages of a list endpoint. Fails closed: an API error stops the run instead of reading as empty."""
    code, out = gh("api", "--paginate", "--slurp", path)
    if code != 0:
        raise ApiError(f"GET {path} failed")
    return [item for page in json.loads(out) for item in page]


def required_api(path: str):
    result = api(path)
    if result is None:
        raise ApiError(f"GET {path} failed")
    return result


def caller_job(text: str) -> tuple[str, int, int] | None:
    """(job id, start, end) of the job that calls the kit's reusable workflow."""
    match = CALLER_RE.search(text)
    if not match:
        return None
    jobs = list(JOB_RE.finditer(text))
    before = [j for j in jobs if j.start() < match.start()]
    if not before:
        return None
    job = before[-1]
    after = [j for j in jobs if j.start() > match.start()]
    return job.group(2), job.start(), after[0].start() if after else len(text)


@dataclass
class Repo:
    name: str
    private: bool
    default_branch: str
    caller: str | None = None
    mode: str | None = None
    warn_since: dt.date | None = None
    adoption: str | None = None
    adoption_closed: bool = True
    errors: int | None = None
    warnings: int = 0
    job: str | None = None
    ruleset: dict | None = None
    required: bool = False
    notes: list[str] = field(default_factory=list)

    def gates(self, today: dt.date) -> dict[str, bool]:
        return {
            "30 days": bool(self.warn_since and (today - self.warn_since).days >= WARNING_DAYS),
            "adoption issue": self.adoption_closed,
            "enforce passes": self.errors == 0,
        }

    def next_step(self, today: dt.date) -> str:
        if self.caller is None:
            return "no brand-check caller"
        if self.mode == "warn":
            failing = [k for k, ok in self.gates(today).items() if not ok]
            return "open enforce PR" if not failing else "wait: " + ", ".join(failing)
        if self.private:
            return "enforced (private: no ruleset available)"
        return "done" if self.required else "add required check"


def file_text(repo: str, path: str, ref: str) -> str | None:
    meta = api(f"repos/{ORG}/{repo}/contents/{path}?ref={ref}")
    return base64.b64decode(meta["content"]).decode() if meta and "content" in meta else None


def find_caller(r: Repo) -> None:
    for item in api(f"repos/{ORG}/{r.name}/contents/.github/workflows?ref={r.default_branch}") or []:
        text = file_text(r.name, item["path"], r.default_branch) or ""
        found = caller_job(text)
        if found:
            r.caller, r.job = item["path"], found[0]
            mode = MODE_RE.search(text, found[1], found[2])
            r.mode = mode.group(3) if mode else "warn"  # the reusable workflow defaults to warn
            return


def warn_since(r: Repo) -> None:
    """Date brand-check started: the first commit of .brand-check.yml, else of a dedicated caller workflow.

    A caller inside a general workflow (for example ci.yml) predates brand-check, so its first
    commit is no evidence; the date then stays unknown and the 30-day gate stays closed.
    """
    paths = [".brand-check.yml"] + ([r.caller] if r.caller and r.caller.endswith("/brand-check.yml") else [])
    for path in paths:
        commits = paged(f"repos/{ORG}/{r.name}/commits?path={path}&sha={r.default_branch}&per_page=100")
        if commits:
            r.warn_since = dt.date.fromisoformat(commits[-1]["commit"]["committer"]["date"][:10])
            return
    r.notes.append("start date unknown: check by hand")


def adoption_issues() -> dict[str, list[tuple[int, str]]]:
    owner, number = ADOPTION_EPIC
    found: dict[str, list[tuple[int, str]]] = {}
    for issue in paged(f"repos/{ORG}/{owner}/issues/{number}/sub_issues?per_page=100"):
        repo = issue["repository_url"].rsplit("/", 1)[1]
        if (repo, issue["number"]) not in NOT_ADOPTION_ISSUES:
            found.setdefault(repo, []).append((issue["number"], issue["state"]))
    return found


def enforce_result(r: Repo, today: dt.date) -> None:
    with tempfile.TemporaryDirectory(prefix="enforce-rollout-") as tmp:
        proc = subprocess.run(["gh", "repo", "clone", f"{ORG}/{r.name}", tmp, "--", "--depth", "1", "--quiet"],
                              capture_output=True, text=True)
        if proc.returncode != 0:
            r.notes.append("clone failed")
            return
        report = brand_check.run(Path(tmp), KIT_ROOT, "enforce", None, today=today)
        live = [f for f in report.findings if not f.allowed_by]
        r.errors = sum(f.level == "error" for f in live) + len(report.config_problems)
        r.warnings = sum(f.level == "warning" for f in live)


def review_ruleset(r: Repo) -> None:
    if r.private:
        return
    for summary in required_api(f"repos/{ORG}/{r.name}/rulesets"):
        rs = required_api(f"repos/{ORG}/{r.name}/rulesets/{summary['id']}")
        if rs.get("source_type") != "Repository" or rs.get("enforcement") != "active" or rs.get("target") != "branch":
            continue
        includes = ((rs.get("conditions") or {}).get("ref_name") or {}).get("include") or []
        if not any(i in ("~DEFAULT_BRANCH", f"refs/heads/{r.default_branch}") for i in includes):
            continue
        for rule in rs.get("rules", []):
            if rule["type"] == "required_status_checks":
                if any(c["context"] == context(r) for c in rule["parameters"]["required_status_checks"]):
                    r.required = True
        if any(rule["type"] == "pull_request" for rule in rs.get("rules", [])):
            r.ruleset = rs


def context(r: Repo) -> str:
    return f"{r.job} / {REUSABLE_JOB}"


def switch_to_enforce(text: str) -> str | None:
    """The workflow text with the calling job's `mode:` set to enforce, or None if it has no mode line."""
    found = caller_job(text)
    if not found:
        return None
    _, start, end = found
    block, count = MODE_RE.subn(lambda m: f"{m.group(1)}{m.group(2)}enforce{m.group(2)}", text[start:end], count=1)
    if count != 1:
        return None
    block = block.replace("# switch to enforce when the warning period ends", "# warning period ended (decision 0005)")
    return text[:start] + block + text[end:]


def open_enforce_pr(r: Repo) -> str:
    new = switch_to_enforce(file_text(r.name, r.caller, r.default_branch) or "")
    if new is None:
        return f"no `mode:` line in the {r.job} job of {r.caller}; edit it by hand"
    existing = api(f"repos/{ORG}/{r.name}/pulls?head={ORG}:{ENFORCE_BRANCH}&state=open") or []
    if existing:
        return f"already open: {existing[0]['html_url']}"
    head = required_api(f"repos/{ORG}/{r.name}/git/ref/heads/{r.default_branch}")["object"]["sha"]
    if api(f"repos/{ORG}/{r.name}/git/refs", "POST", {"ref": f"refs/heads/{ENFORCE_BRANCH}", "sha": head}) is None:
        return f"branch {ENFORCE_BRANCH} exists without an open PR; delete it, then re-run"
    meta = api(f"repos/{ORG}/{r.name}/contents/{r.caller}?ref={ENFORCE_BRANCH}")
    written = meta and api(f"repos/{ORG}/{r.name}/contents/{r.caller}", "PUT", {
        "branch": ENFORCE_BRANCH, "sha": meta["sha"], "content": base64.b64encode(new.encode()).decode(),
        "message": "brand-check: switch to enforce mode\n\nThe warning period in brand kit decision 0005 has ended for this repository."})
    if not written:
        api(f"repos/{ORG}/{r.name}/git/refs/heads/{ENFORCE_BRANCH}", "DELETE")
        return f"could not update {r.caller}; removed {ENFORCE_BRANCH}"
    body = (f"Switches `brand-check` to **enforce** mode ([brand kit #22](https://github.com/{ORG}/pick-your-ai-brand-kit/issues/22)). "
            f"Gates from decision 0005: warn mode since {r.warn_since} (30+ days), adoption issue "
            f"{r.adoption or 'not applicable'} closed, and brand-check reports 0 errors in enforce mode "
            f"({r.warnings} warnings). Opened by `scripts/enforce_rollout.py`.")
    pr = api(f"repos/{ORG}/{r.name}/pulls", "POST", {"title": "brand-check: switch to enforce mode",
                                                     "head": ENFORCE_BRANCH, "base": r.default_branch, "body": body})
    if not pr:
        api(f"repos/{ORG}/{r.name}/git/refs/heads/{ENFORCE_BRANCH}", "DELETE")
        return f"PR creation failed; removed {ENFORCE_BRANCH}"
    return pr["html_url"]


def recent_check_names(r: Repo) -> set[str]:
    runs = required_api(f"repos/{ORG}/{r.name}/commits/{r.default_branch}/check-runs?per_page=100")
    return {run["name"] for run in runs.get("check_runs", [])}


def add_required_check(r: Repo) -> str:
    if context(r) not in recent_check_names(r):
        return f"no {context(r)!r} check on {r.default_branch} yet; skipped so no PR waits on a check that never reports"
    check = {"context": context(r), "integration_id": GITHUB_ACTIONS_APP_ID}
    if r.ruleset is None:
        rs = {"name": "Brand check required", "target": "branch", "enforcement": "active",
              "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
              "bypass_actors": [{"actor_id": None, "actor_type": "OrganizationAdmin", "bypass_mode": "always"}],
              "rules": [{"type": "required_status_checks", "parameters": {
                  "strict_required_status_checks_policy": False, "do_not_enforce_on_create": False,
                  "required_status_checks": [check]}}]}
        return "created ruleset" if api(f"repos/{ORG}/{r.name}/rulesets", "POST", rs) else "ruleset creation failed"
    rs = r.ruleset
    rules = rs["rules"]
    existing = next((x for x in rules if x["type"] == "required_status_checks"), None)
    if existing:
        existing["parameters"]["required_status_checks"].append(check)
    else:
        rules.append({"type": "required_status_checks", "parameters": {
            "strict_required_status_checks_policy": False, "do_not_enforce_on_create": False,
            "required_status_checks": [check]}})
    update = {k: rs[k] for k in ("name", "target", "enforcement", "conditions", "rules", "bypass_actors") if k in rs}
    ok = api(f"repos/{ORG}/{r.name}/rulesets/{rs['id']}", "PUT", update)
    return f"added to ruleset {rs['name']!r}" if ok else "ruleset update failed"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", action="append", help="limit to these repositories (repeatable)")
    parser.add_argument("--apply", choices=("enforce-prs", "require"), help="make changes (default: dry run)")
    parser.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today())
    parser.add_argument("--json", help="also write the table as JSON to this file")
    args = parser.parse_args()

    try:
        return report(args)
    except ApiError as error:
        print(f"stopped: {error}. Nothing after this point was checked or changed.", file=sys.stderr)
        return 2


def report(args) -> int:
    adoption = adoption_issues()
    names = args.repo or sorted(x["name"] for x in paged(f"orgs/{ORG}/repos?per_page=100&type=all")
                                if not x["archived"] and x["name"] != KIT_REPO)
    rows: list[Repo] = []
    for name in names:
        meta = api(f"repos/{ORG}/{name}")
        if meta is None:
            print(f"{name}: not found", file=sys.stderr)
            continue
        r = Repo(name, meta["private"], meta["default_branch"])
        find_caller(r)
        if r.caller is None:
            rows.append(r)
            continue
        warn_since(r)
        issues = adoption.get(name, [])
        r.adoption = ", ".join(f"{name}#{n}" for n, _ in issues) or None
        r.adoption_closed = all(state == "closed" for _, state in issues)
        if r.mode == "warn":
            enforce_result(r, args.today)
        review_ruleset(r)
        rows.append(r)

    print(f"{'repository':36} {'mode':8} {'warn since':11} {'adoption':10} {'errors':7} next step")
    for r in rows:
        errors = "-" if r.errors is None else str(r.errors)
        adopt = "-" if r.adoption is None else ("closed" if r.adoption_closed else "open")
        notes = f"  ({'; '.join(r.notes)})" if r.notes else ""
        print(f"{r.name:36} {r.mode or '-':8} {str(r.warn_since or '-'):11} {adopt:10} {errors:7} {r.next_step(args.today)}{notes}")
        if args.apply == "enforce-prs" and r.next_step(args.today) == "open enforce PR":
            print(f"    -> {open_enforce_pr(r)}")
        if args.apply == "require" and r.next_step(args.today) == "add required check":
            print(f"    -> {add_required_check(r)}")
    if args.json:
        Path(args.json).write_text(json.dumps([{**{k: str(v) if isinstance(v, dt.date) else v
                                                    for k, v in vars(r).items() if k != "ruleset"},
                                                 "next_step": r.next_step(args.today)} for r in rows], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
