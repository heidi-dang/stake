"""Materialize each distinct tracked blob/path across all reachable commit trees.

CI only. Files are written as regular files, never following historical symlinks.
Bound total materialization and fail closed when the checkout is incomplete.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

MAX_TOTAL = 256 * 1024 * 1024
MAX_BLOB = 10 * 1024 * 1024
MAX_PATHS = 100000


def git(*args):
    return subprocess.check_output(["git", *args])


def main():
    if git("rev-parse", "--is-shallow-repository").strip() != b"false":
        raise RuntimeError("Shallow repository")
    destination = Path(sys.argv[1])
    destination.mkdir()
    commits = git("rev-list", "--all").decode().splitlines()
    if not commits or len(commits) > 10000:
        raise RuntimeError("History commit count outside limits")
    pairs = set()
    total = 0
    for commit in commits:
        for record in git("ls-tree", "-r", "-z", commit).split(b"\0"):
            if not record:
                continue
            meta, original = record.split(b"\t", 1)
            _, kind, oid = meta.decode().split()
            if kind != "blob":
                raise RuntimeError("Non-blob tracked entry requires separate review")
            name = Path(original.decode("utf-8"))
            if name.is_absolute() or ".." in name.parts:
                raise RuntimeError("Unsafe historical path")
            pair = (oid, str(name))
            if pair in pairs:
                continue
            size = int(git("cat-file", "-s", oid))
            if size > MAX_BLOB or total+size > MAX_TOTAL or len(pairs) >= MAX_PATHS:
                raise RuntimeError("History scan resource budget exceeded")
            content = git("cat-file", "blob", oid)
            if len(content) != size:
                raise RuntimeError("Git blob length mismatch")
            # The blob ID and a path fingerprint prevent conflicting file/dir names.
            key = hashlib.sha256(original).hexdigest()
            target = destination / oid / key / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
            pairs.add(pair)
            total += size
    evidence = {"commits": len(commits), "distinct_blob_paths": len(pairs), "bytes": total}
    Path("history-security-evidence/blob-scope.json").write_text(json.dumps(evidence, indent=2))
    print(json.dumps(evidence))


if __name__ == "__main__":
    main()
