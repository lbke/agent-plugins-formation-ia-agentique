"""Push each committed .dist-claude-tracked/<plugin>/ folder to its own branch claude/<plugin>.

The Claude directory scans the whole tree of the submitted branch, so each plugin gets a
branch containing only that plugin, at the root. `git subtree split` is deterministic:
each publication is a fast-forward push. Never commit on claude/* branches by hand.
"""

import argparse
import subprocess
import sys
from pathlib import Path

DIST_DIR = ".dist-claude-tracked"


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout.strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--remote", default="origin")
    args = parser.parse_args()

    if git("branch", "--show-current") != "main":
        sys.exit("Run from the main branch.")
    if git("status", "--porcelain", "--", DIST_DIR):
        sys.exit(f"{DIST_DIR}/ has uncommitted changes: run 'just update-claude-tracked' and commit first.")

    for plugin_dir in sorted(p for p in Path(DIST_DIR).iterdir() if p.is_dir()):
        commit = git("subtree", "split", f"--prefix={plugin_dir.as_posix()}", "main")
        branch = f"claude/{plugin_dir.name}"
        print(f"== {branch} -> {commit}")
        subprocess.run(["git", "push", args.remote, f"{commit}:refs/heads/{branch}"], check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
