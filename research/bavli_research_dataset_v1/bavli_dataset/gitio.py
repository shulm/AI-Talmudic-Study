"""Read producer artifacts as Git blobs at pinned commits.

Worktrees are never read: they are mutable and `core.autocrlf` may rewrite
line endings, which would invalidate every recorded hash.
"""
from __future__ import annotations

import subprocess
import threading
from pathlib import Path


class GitStore:
    def __init__(self, repo: Path):
        # ls-tree paths are relative to the working directory, so always run at the top level.
        self.repo = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "--show-toplevel"]).decode("utf-8").strip()

    def run(self, *args) -> bytes:
        return subprocess.check_output(["git", "-C", self.repo, *args])

    def has_commit(self, commit: str) -> bool:
        return subprocess.run(["git", "-C", self.repo, "cat-file", "-e", commit + "^{commit}"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0

    def tree(self, commit: str, prefix: str) -> list[tuple[str, int, str]]:
        """[(blob_sha, size, path)] sorted by path."""
        out = self.run("ls-tree", "-r", "-l", "-z", commit, "--", prefix).decode("utf-8")
        rows = []
        for line in out.split("\0"):
            if line:
                meta, path = line.split("\t", 1)
                _, kind, sha, size = meta.split()
                if kind == "blob":
                    rows.append((sha, int(size), path))
        return sorted(rows, key=lambda r: r[2])

    def tree_sha(self, commit: str, prefix: str) -> str:
        return self.run("rev-parse", f"{commit}:{prefix}").decode().strip()

    def blobs(self, shas: list[str]) -> dict[str, bytes]:
        shas = sorted(set(shas))
        if not shas:
            return {}
        proc = subprocess.Popen(["git", "-C", self.repo, "cat-file", "--batch"],
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE)

        def feed():
            proc.stdin.write(("\n".join(shas) + "\n").encode())
            proc.stdin.close()

        threading.Thread(target=feed, daemon=True).start()
        out = {}
        for sha in shas:
            head = proc.stdout.readline().split()
            if len(head) != 3 or head[1] != b"blob":
                raise RuntimeError(f"missing blob {sha}: {head!r}; run `git fetch origin`")
            out[sha] = proc.stdout.read(int(head[2]))
            proc.stdout.read(1)
        proc.wait()
        return out
