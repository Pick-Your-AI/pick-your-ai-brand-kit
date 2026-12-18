# Contributing

Follow the [organization contribution rules](https://github.com/Pick-Your-AI/.github/blob/main/CONTRIBUTING.md) and [AGENTS.md](AGENTS.md). Changes use branches and pull requests (`contrib/<handle>/<topic>` or a short topic branch). An independent approval of the latest push is required before merge. Never bypass reviews or branch protections.

Search [README.md](README.md), [CHANGELOG.md](CHANGELOG.md), and [llms.txt](llms.txt) before proposing changes. Do not alter brand tokens, logos, or `adopters.json` without matching tests and decision records.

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
