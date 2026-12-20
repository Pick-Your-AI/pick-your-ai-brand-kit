"""Check adopters.json, the list of repositories the release workflow updates (issue #23).

  python scripts/check_adopters.py            # validate the file (kit-check runs this)
  python scripts/check_adopters.py --matrix   # JSON release matrix: names, then "id:N" for private adopters
  python scripts/check_adopters.py --live     # compare with repositories that actually vendor kit files

Public adopters are listed by name. Private adopters are listed by immutable repository ID only,
so this public repository never names them. --live needs an authenticated `gh` CLI that can read
the organization's repositories. It reports a private repository by ID only and exits 1 when a
repository that vendors kit files is missing or an entry uses the wrong type of identifier.
"""

from __future__ import annotations

import argparse
import base64
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORG = "Pick-Your-AI"
KIT = "pick-your-ai-brand-kit"
NAME = re.compile(r"[A-Za-z0-9_.-]{1,100}")
HEADER = re.compile(r"/\*! pick-your-ai-brand-kit v\d+\.\d+\.\d+ \|")
# Same file types vendor.py updates; the header, not the file name, identifies a copy.
CANDIDATE = re.compile(r"\.(?:css|scss|less|html)$")


class ScanError(RuntimeError):
    """A repository could not be read; the audit is incomplete."""


def load(path: Path = ROOT / "adopters.json") -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    errors = validate(data)
    if errors:
        raise SystemExit("adopters.json: " + "; ".join(errors))
    return data


def validate(data: dict) -> list[str]:
    errors = []
    names = data.get("repositories")
    ids = data.get("private_repository_ids", [])
    if not isinstance(names, list) or not all(isinstance(n, str) and NAME.fullmatch(n) for n in names):
        errors.append("repositories must be a list of repository names")
    elif len({n.lower() for n in names}) != len(names):
        errors.append("repositories lists a name twice")
    elif KIT in names:
        errors.append("the kit is the source, not an adopter")
    if not isinstance(ids, list) or not all(type(i) is int and i > 0 for i in ids):
        errors.append("private_repository_ids must be a list of positive integers")
    elif len(set(ids)) != len(ids):
        errors.append("private_repository_ids lists an ID twice")
    extra = set(data) - {"$comment", "repositories", "private_repository_ids"}
    if extra:
        errors.append("unexpected keys: " + ", ".join(sorted(extra)))
    return errors


def matrix(data: dict) -> list[str]:
    return list(data["repositories"]) + [f"id:{i}" for i in data.get("private_repository_ids", [])]


def compare(data: dict, vendors: dict[int, dict]) -> dict[str, list[str]]:
    """vendors: repository ID -> {"name", "private", "vendors": bool}. Private names never appear."""
    listed_names = {n.lower() for n in data["repositories"]}
    listed_ids = set(data.get("private_repository_ids", []))
    label = lambda rid, r: f"private repository ID {rid}" if r["private"] else r["name"]
    missing, stale, misplaced = [], [], []
    for rid, r in sorted(vendors.items()):
        if r["name"] == KIT:
            continue
        listed = rid in listed_ids or r["name"].lower() in listed_names
        if r["vendors"] and not listed:
            missing.append(label(rid, r))
        if listed and not r["vendors"]:
            stale.append(label(rid, r))
        if r["private"] and r["name"].lower() in listed_names:
            misplaced.append(f"{label(rid, r)}: list it by ID only")
        if not r["private"] and rid in listed_ids:
            misplaced.append(f"{r['name']} is public: list it by name")
    known = {rid for rid in vendors}
    for rid in sorted(listed_ids - known):
        stale.append(f"private repository ID {rid} (not visible)")
    for name in sorted(listed_names - {r["name"].lower() for r in vendors.values()}):
        stale.append(f"{name} (not visible)")
    return {"missing": missing, "listed_without_kit_files": stale, "misplaced": misplaced}


def gh(*args: str):
    result = subprocess.run(["gh", "api", *args], capture_output=True, text=True)
    if result.returncode != 0:
        raise ScanError(result.stderr.strip() or f"gh api exited with {result.returncode}")
    return json.loads(result.stdout)


def is_empty_repository(error: ScanError) -> bool:
    # GitHub answers 409 "Git Repository is empty" for a repository with no commits.
    return "Git Repository is empty" in str(error)


def vendors_kit(name: str, tree: dict, read_blob=None) -> bool:
    if tree.get("truncated"):
        raise ScanError("tree listing truncated")
    read_blob = read_blob or (lambda sha: base64.b64decode(gh(f"repos/{ORG}/{name}/git/blobs/{sha}")["content"]))
    for item in tree.get("tree", []):
        path = item["path"]
        if item["type"] != "blob" or not CANDIDATE.search(path) or "node_modules/" in path:
            continue
        if path.startswith(("tests/fixtures/", ".brand-kit/")):
            continue
        if HEADER.match(read_blob(item["sha"])[:200].decode("utf-8", "replace")):
            return True
    return False


def observe() -> dict[int, dict]:
    """Every non-archived repository; any read failure other than an empty repository aborts."""
    result = {}
    for page in gh("--paginate", "--slurp", f"orgs/{ORG}/repos?per_page=100&type=all"):
        for repo in page:
            if repo["archived"]:
                continue
            try:
                tree = gh(f"repos/{ORG}/{repo['name']}/git/trees/HEAD?recursive=1")
            except ScanError as error:
                if not is_empty_repository(error):
                    label = f"private repository ID {repo['id']}" if repo["private"] else repo["name"]
                    raise ScanError(f"could not read {label}; the audit is incomplete") from None
                tree = {"tree": []}
            result[repo["id"]] = {"name": repo["name"], "private": repo["private"], "vendors": vendors_kit(repo["name"], tree)}
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--matrix", action="store_true")
    group.add_argument("--live", action="store_true")
    args = parser.parse_args(argv)
    data = load()
    if args.matrix:
        print(json.dumps(matrix(data)))
        return 0
    if not args.live:
        print(f"adopters.json: {len(data['repositories'])} public, {len(data.get('private_repository_ids', []))} private by ID")
        return 0
    try:
        report = compare(data, observe())
    except ScanError as error:
        print(f"incomplete: {error}", file=sys.stderr)
        return 2
    for key, rows in report.items():
        for row in rows:
            print(f"{key}: {row}")
    return 1 if report["missing"] or report["misplaced"] else 0


if __name__ == "__main__":
    sys.exit(main())
