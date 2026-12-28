"""Refresh the release inventory without overwriting operator instructions."""
import argparse
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "deploy.md"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def refresh(text):
    base = re.search(r"^Baseline: `([a-f0-9]{40})`", text, re.M)[1]
    head = git("log", "-1", "--format=%H", "--", ".", ":(exclude)deploy.md")
    git("merge-base", "--is-ancestor", base, head)
    history = f"{base}..{head}"
    commits = git("log", "--reverse", "--format=- %h %s", history)
    migrations = git("diff", "--name-only", history, "--", "apps/*/migrations/[0-9]*.py")
    files = "\n".join(f"- `{path}`" for path in migrations.splitlines())
    before, rest = text.split("<!-- inventory -->")
    _, after = rest.split("<!-- end inventory -->")
    return f"""{before}<!-- inventory -->
Target revision: `{head}`

### Commits in order

{commits or 'No new commits.'}

### Changed migration files

{files or 'No migration changes.'}
<!-- end inventory -->{after}"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    current = DOC.read_text(encoding="utf-8")
    updated = refresh(current)
    if args.check:
        if current != updated:
            raise SystemExit("Stale deploy.md. Run python .codex/refresh_deploy.py")
    else:
        DOC.write_text(updated, encoding="utf-8")
