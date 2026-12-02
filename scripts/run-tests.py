#!/usr/bin/env python3
"""Run the check.py regression tests in parallel.

Splits the test cases across worker processes, one `python3 -m unittest` per shard, and
prints a combined result. The test that lints the live repository runs only with `--full`.
Uses only the standard library.
"""

from __future__ import annotations

import os
import subprocess
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTS = ROOT / "scripts" / "tests"


def collect_ids() -> list[str]:
    suite = unittest.defaultTestLoader.discover(str(TESTS), pattern="test_*.py", top_level_dir=str(TESTS))
    ids: list[str] = []

    def walk(item: unittest.TestSuite | unittest.TestCase) -> None:
        if isinstance(item, unittest.TestSuite):
            for child in item:
                walk(child)
        else:
            ids.append(item.id())

    walk(suite)
    return ids


def run_shard(test_ids: list[str], env: dict[str, str]) -> tuple[int, str]:
    completed = subprocess.run(
        [sys.executable, "-m", "unittest", *test_ids],
        cwd=TESTS,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    return completed.returncode, completed.stderr


def main(argv: list[str]) -> int:
    full = "--full" in argv
    workers = os.cpu_count() or 1
    for index, arg in enumerate(argv):
        if arg == "--workers" and index + 1 < len(argv):
            workers = max(1, int(argv[index + 1]))
    ids = collect_ids()
    shards = [ids[i::workers] for i in range(min(workers, len(ids)))]
    env = dict(os.environ, CHECK_FULL="1" if full else "0")
    failed = 0
    with ThreadPoolExecutor(max_workers=len(shards) or 1) as pool:
        for code, output in pool.map(lambda shard: run_shard(shard, env), shards):
            if code != 0:
                failed += 1
                print(output)
    print(f"{len(ids)} test(s) in {len(shards)} shard(s): {'FAILED' if failed else 'OK'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
