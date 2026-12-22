# Contributing

Every pull request into `main` needs approvals from two different reviewers other than the author.

Follow the [organization contribution rules](https://github.com/Pick-Your-AI/.github/blob/main/CONTRIBUTING.md) for branch naming, required checks, independent review and merging. See [AGENTS.md](AGENTS.md) for repository-specific guidance.

Search [README.md](README.md), [CHANGELOG.md](CHANGELOG.md), and [llms.txt](llms.txt) before proposing changes. Start a Decision issue for a new colour, font, logo variant or a change to a brand rule. When updating `adopters.json`, run `python scripts/check_adopters.py`.

## Local checks

Run the kit checks with Python 3.12 before opening a pull request:

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r scripts/requirements.txt
python scripts/build_tokens.py --check
python scripts/check_kit.py
python -m unittest discover -s tests -v
python scripts/brand_check.py --repo . --mode enforce
```
