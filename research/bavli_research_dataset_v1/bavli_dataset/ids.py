"""Persistent global identities.

Two identities are kept apart (Defect A):

* a *logical* ID names an occurrence/record across corrections.  It is derived
  only from the producer namespace, tractate, producer unit key and local ID --
  never from a line number, file order or traversal order;
* a *revision* ID names one exact content state of a logical record.
"""
from __future__ import annotations

import hashlib
import json
import re

EDITION = "Wikisource Talmud Bavli"


try:
    import orjson as _oj
except ImportError:          # optional accelerator; the fallback output is identical (tested)
    _oj = None


_EXP = re.compile(rb"\de[+-]?\d")


def canon_json_std(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def canon_json(value) -> str:
    if _oj is not None:
        try:
            out = _oj.dumps(value, option=_oj.OPT_SORT_KEYS)
            if not _EXP.search(out):      # exponent floats are the one place the two encoders differ
                return out.decode("utf-8")
        except TypeError:    # non-string keys, tuples as keys, huge integers
            pass
    return canon_json_std(value)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def content_sha(value) -> str:
    """Hash used by every producer patch file (compact, sorted, UTF-8)."""
    return sha256_bytes(canon_json(value).encode("utf-8"))


def _h(prefix: str, *parts) -> str:
    # \x1f cannot occur in producer identifiers, so joins are unambiguous.
    return prefix + hashlib.sha256("\x1f".join(str(p) for p in parts).encode("utf-8")).hexdigest()[:20]


def segment_id(tractate: str, amud: int, row: int) -> str:
    return "seg_" + hashlib.sha256(f"{tractate}|{EDITION}|{amud}|{row}".encode("utf-8")).hexdigest()[:20]


def daf(amud: int) -> str:
    return f"{amud // 2 + 1}{'ab'[amud % 2]}"


def ref(tractate: str, amud: int, row: int) -> str:
    return f"{tractate} {daf(amud)}:{row + 1}"


def occurrence_id(namespace: str, tractate: str, batch: str, unit_key: str) -> str:
    return _h("occ_", namespace, tractate, batch, unit_key)


def record_id(occ_id: str, local_id: str) -> str:
    return _h("rec_", occ_id, local_id)


def revision_id(rec_id: str, raw) -> str:
    return _h("rev_", rec_id, canon_json(raw))


def derived_id(prefix: str, *parts) -> str:
    return _h(prefix, *parts)


def slug(tractate: str) -> str:
    return re.sub(r"[^a-z]+", "_", tractate.lower()).strip("_")
