"""Pinned source index.

Segment identity comes from the committed `source_index.json.gz` (row counts and
blank rows only, no text).  The Wikisource text itself stays outside Git; when a
local copy is supplied and its SHA-256 equals the pin, text is loaded and every
quotation is verified against it.  Without it the build runs in degraded mode
and marks evidence `not_checked`.
"""
from __future__ import annotations

import gzip
import html
import json
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

from . import ids

TAG = re.compile(r"<[^>]+>")
NON_HEB = re.compile(r"[^\u05d0-\u05ea]+")


def plain(text: str) -> str:
    """Display text: markup and entities removed, whitespace collapsed."""
    return " ".join(html.unescape(TAG.sub("", text)).split())


def normalize(text: str) -> str:
    """Search text: letters only (no niqqud, punctuation, markup or gershayim)."""
    t = unicodedata.normalize("NFKD", html.unescape(TAG.sub("", text)))
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r"[\"'\u05f3\u05f4\u2018\u2019\u201c\u201d\u05be]", lambda m: " " if m.group() == "\u05be" else "", t)
    return " ".join(NON_HEB.sub(" ", t).split())


@dataclass
class Segment:
    segment_id: str
    tractate: str
    order: int
    amud: int
    row: int
    raw: str | None = None

    @property
    def ref(self) -> str:
        return ids.ref(self.tractate, self.amud, self.row)


@dataclass
class SourceIndex:
    segments: dict[str, Segment] = field(default_factory=dict)
    by_tractate: dict[str, list[str]] = field(default_factory=dict)
    by_ref: dict[str, str] = field(default_factory=dict)
    pins: dict[str, dict] = field(default_factory=dict)
    text_state: dict[str, str] = field(default_factory=dict)

    @property
    def has_text(self) -> bool:
        return bool(self.text_state) and all(v == "verified" for v in self.text_state.values())

    @classmethod
    def load(cls, index_path: Path, source_root: Path | None) -> "SourceIndex":
        data = json.loads(gzip.decompress(index_path.read_bytes()))
        idx = cls()
        for tract in sorted(data["tractates"]):
            spec = data["tractates"][tract]
            idx.pins[tract] = {k: spec[k] for k in ("source_sha256", "segments", "relative_path")}
            text = None
            state = "unavailable"
            if source_root is not None:
                path = Path(source_root) / spec["relative_path"]
                if path.is_file():
                    blob = path.read_bytes()
                    if ids.sha256_bytes(blob) == spec["source_sha256"]:
                        text, state = json.loads(blob)["text"], "verified"
                    else:
                        state = "hash_mismatch"
            idx.text_state[tract] = state
            order = []
            for amud, n in enumerate(spec["rows"]):
                blanks = set(spec["blank"].get(str(amud), []))
                for row in range(n):
                    if row in blanks:
                        continue
                    sid = ids.segment_id(tract, amud, row)
                    seg = Segment(sid, tract, len(order), amud, row, text[amud][row] if text else None)
                    idx.segments[sid] = seg
                    idx.by_ref[seg.ref] = sid
                    order.append(sid)
            idx.by_tractate[tract] = order
            if len(order) != spec["segments"]:
                raise RuntimeError(f"{tract}: {len(order)} segments, pinned {spec['segments']}")
        return idx
