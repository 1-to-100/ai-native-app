#!/usr/bin/env python3
"""Reset the practice clients used by `train-me practice` to their last committed state.

Restores only committed clients/practice-*/ folders from HEAD (discarding edits and removing files added since;
an uncommitted practice folder is left as is), and reseeds the
local practice issue store tmp/practice-issues/<slug>.json from scripts/practice-issues/<slug>.json. It touches
no other path, never commits, and never reaches GitHub. Options: --root PATH, --dry-run (say what would change).
Uses only the standard library.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

PREFIX = "practice-"


def git(root: Path, *args: str) -> str:
    completed = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        raise RuntimeError(f"git {' '.join(args[:2])} failed: {completed.stderr.strip()}")
    return completed.stdout


def main(argv: list[str]) -> int:
    root = Path(__file__).resolve().parent.parent
    dry_run = "--dry-run" in argv
    if "--root" in argv:
        root = Path(argv[argv.index("--root") + 1]).resolve()
    if argv[:1] in (["-h"], ["--help"]):
        print(__doc__ or "")
        return 0
    try:
        committed = sorted({line.split("/")[1] for line in git(root, "ls-tree", "-r", "--name-only", "HEAD", "--", "clients/").splitlines()
                            if line.startswith(f"clients/{PREFIX}")})
        present = sorted(p.name for p in (root / "clients").glob(f"{PREFIX}*") if p.is_dir())
        for slug in sorted(set(committed) | set(present)):
            pathspec = f"clients/{slug}"
            changed = git(root, "status", "--porcelain", "--untracked-files=all", "--", pathspec).strip()
            if dry_run:
                print(f"would reset {pathspec}/" + (" (changed)" if changed else " (unchanged)"))
                continue
            if slug not in committed:
                print(f"SKIP     {pathspec}/: not committed yet, so there is nothing to restore it to; left as is")
                continue
            git(root, "restore", "--source=HEAD", "--staged", "--worktree", "--", pathspec)
            git(root, "clean", "-fdq", "--", pathspec)
            print(f"reset    {pathspec}/" + (" (restored)" if changed else " (unchanged)"))
        seeds = root / "scripts" / "practice-issues"
        store = root / "tmp" / "practice-issues"
        for seed in sorted(seeds.glob(f"{PREFIX}*.json")) if seeds.is_dir() else []:
            if dry_run:
                print(f"would reseed tmp/practice-issues/{seed.name}")
                continue
            store.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(seed, store / seed.name)
            print(f"reseeded tmp/practice-issues/{seed.name}")
    except (RuntimeError, OSError) as exc:
        print(f"ERROR {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
