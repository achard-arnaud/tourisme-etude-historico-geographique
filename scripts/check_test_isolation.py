#!/usr/bin/env python3
"""Run unittest and fail on new writes without reverting anyone's edits."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys


def snapshot(root):
    def paths(*args):
        data = subprocess.check_output(["git", "ls-files", "-z", *args], cwd=root)
        return {os.fsdecode(name) for name in data.split(b"\0") if name}

    # Include newly generated reports, even when the checkout was already dirty.
    names = paths("--cached") | paths("--others", "--exclude-standard", "--", "docs", "examples")
    files = {}
    for name in sorted(names):
        path = root / name
        if path.is_symlink():
            files[name] = ("link", os.readlink(path))
        elif path.is_file():
            with path.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            # Also flag a rewrite that eventually put the original bytes back.
            files[name] = (digest, path.stat().st_mtime_ns)
        else:
            files[name] = None
    return files


def checked_run(root, command):
    before = snapshot(root)
    try:
        status = subprocess.run(command, cwd=root).returncode
    finally:
        after = snapshot(root)
        changes = sorted(name for name in before.keys() | after.keys()
                         if before.get(name) != after.get(name))
        print(f"Test isolation: {len(before)} paths before, {len(after)} after, "
              f"{len(changes)} changed", file=sys.stderr)
        for name in changes:
            print(f"Changed during tests: {name}", file=sys.stderr)
    return status or int(bool(changes))


if __name__ == "__main__":
    raise SystemExit(checked_run(
        Path(__file__).resolve().parents[1],
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
    ))
