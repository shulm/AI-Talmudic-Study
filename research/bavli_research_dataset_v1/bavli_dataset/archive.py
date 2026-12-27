"""Layer A: catalogue and lazy reader for pinned, immutable producer artifacts."""
from __future__ import annotations

import json
import re

from . import ids

ROLE_RULES = [
    ("historical_version", r"/history/|HISTORICAL_IR|_v1\.jsonl$|partial_v1|IR_initial|/proposal\.json$|/batches?/|/superseded/"),
    ("correction", r"/quality_corrections/|/producer_audit/|/corrections/|/revisions_v\d|CORRECTIONS|ERRATA|AMENDMENTS|ANNOTATIONS|LINKS|REBUTTALS|CONTINUATIONS|producer_crosslinks|review\.json$|/CHANGES|QA_"),
    ("validation_or_review", r"VALIDATION|REVIEW|SPOT_CHECK|VERIFICATION|AUDIT|REPLAY|RECEIPT|CHECKPOINT|status\.json$|coverage\.json$|manifest|MANIFEST"),
    ("documentation_or_code", r"\.(md|py|txt|html)$"),
]


class Archive:
    """One pinned (commit, prefix)."""

    def __init__(self, store, builder, spec: dict):
        self.store, self.b, self.spec = store, builder, spec
        self.family, self.commit, self.prefix = spec["family"], spec["commit"], spec["prefix"]
        tree = store.tree_sha(self.commit, self.prefix)
        if spec.get("tree_sha") and tree != spec["tree_sha"]:
            raise RuntimeError(f"{spec['id']}: tree {tree} != pinned {spec['tree_sha']}")
        self.files = {path: (sha, size) for sha, size, path in store.tree(self.commit, self.prefix)}
        self.cache: dict[str, bytes] = {}
        self.ids: dict[str, str] = {}

    def match(self, pattern: str) -> list[str]:
        rx = re.compile(pattern)
        return [p for p in self.files if rx.search(p[len(self.prefix):])]

    def preload(self, paths) -> None:
        need = [p for p in paths if p not in self.cache]
        blobs = self.store.blobs([self.files[p][0] for p in need])
        for p in need:
            self.cache[p] = blobs[self.files[p][0]]

    def bytes(self, path: str) -> bytes:
        if path not in self.cache:
            self.preload([path])
        return self.cache[path]

    def json(self, path: str):
        return json.loads(self.bytes(path))

    def artifact(self, path: str, role: str | None = None) -> str:
        """Register an artifact that contributed content; returns its ID."""
        if path in self.ids:
            return self.ids[path]
        sha, size = self.files[path]
        aid = ids.derived_id("art_", self.commit, path)
        self.ids[path] = aid
        self.b.add("artifacts", artifact_id=aid, input_id=self.spec["id"], family=self.family, branch=self.spec["branch"],
                   commit=self.commit, path=path, git_blob=sha, sha256=ids.sha256_bytes(self.bytes(path)), bytes=size,
                   role=role or "effective_input", imported=True, restrictions=self.spec.get("restrictions", []))
        return aid

    def catalogue_rest(self) -> None:
        """Every remaining file is still accounted for, by Git blob hash."""
        for path in sorted(self.files):
            if path in self.ids:
                continue
            sha, size = self.files[path]
            role = "derived_or_other"
            for name, rx in ROLE_RULES:
                if re.search(rx, path):
                    role = name
                    break
            self.b.add("artifacts", artifact_id=ids.derived_id("art_", self.commit, path), input_id=self.spec["id"], family=self.family,
                       branch=self.spec["branch"], commit=self.commit, path=path, git_blob=sha, sha256=None, bytes=size, role=role,
                       imported=False, restrictions=self.spec.get("restrictions", []))


class Supplement:
    """Hash-pinned input that no producer branch carries.

    `published: false` marks annotation files that exist only on the project's machine. They are looked up
    in the unpublished-inputs folder and never committed. `data` is None when a reduced build runs without one.
    """

    def __init__(self, root, builder, spec, private=None, allow_missing=False):
        published = spec.get("published", True)
        self.path = (root / "supplemental_inputs" if published else private or root) / spec["file"]
        self.id = ids.derived_id("art_", "supplemental", spec["file"])
        self.data = self.path.read_bytes() if self.path.exists() else None
        if self.data is None and not (allow_missing and not published):
            raise SystemExit(f"Missing supplemental input {spec['file']} (expected at {self.path}). "
                             "Pass --unpublished-inputs DIR, or --reduced to build without the unpublished files.")
        if self.data is not None and ids.sha256_bytes(self.data) != spec["sha256"]:
            raise RuntimeError(f"supplemental input {spec['file']} does not match its pin")
        builder.add("artifacts", artifact_id=self.id, input_id=spec["id"], family=spec["family"], branch=None, commit=None, path=spec["file"],
                    git_blob=None, sha256=spec["sha256"], bytes=spec["bytes"], role="supplemental_input", imported=self.data is not None,
                    restrictions=[] if published else ["not_published_in_git"])
        if self.data is None:
            builder.reduced.append(spec["id"])
            builder.add("exclusions", exclusion_id=ids.derived_id("exc_", spec["id"]), scope="supplemental_input", input_id=spec["id"], path=spec["file"], reason="Unpublished input not available to this build", units=None, action="reduced_build")
