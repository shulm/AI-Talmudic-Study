"""JSONL (authoritative), SQLite and Parquet (generated views)."""
from __future__ import annotations

import hashlib
import json
import sqlite3
from collections import Counter
from pathlib import Path

from . import ids, schema

SOURCE_TEXT = {"text", "text_plain", "text_normalized"}


def prepare(b):
    """Deterministic row order: by primary key, except source order where it matters."""
    out = {}
    for name, d in schema.TABLES.items():
        rows = b.t.get(name, [])
        if name in ("source_segments", "coverage"):
            pass
        elif d["pk"]:
            rows = sorted(rows, key=lambda r: tuple(r[k] if r[k] is not None else "" for k in d["pk"]))
        else:
            rows = sorted(rows, key=ids.canon_json)
        out[name] = (d.get("columns") or schema.infer(rows), rows)
    extra = set(b.t) - set(schema.TABLES)
    if extra:
        raise RuntimeError(f"tables without schema: {sorted(extra)}")
    return out


def write_jsonl(tables, folder: Path):
    folder.mkdir(parents=True, exist_ok=True)
    info = {}
    for name, (columns, rows) in tables.items():
        h, n = hashlib.sha256(), 0
        with open(folder / f"{name}.jsonl", "wb") as f:
            buf = []
            for r in rows:
                line = (ids.canon_json(r) + "\n").encode("utf-8")
                h.update(line)
                buf.append(line)
                n += len(line)
                if len(buf) >= 5000:
                    f.write(b"".join(buf))
                    buf = []
            f.write(b"".join(buf))
        info[name] = dict(rows=len(rows), bytes=n, sha256=h.hexdigest(), columns={c: t for c, t in columns})
    return info


VIEWS = """
CREATE VIEW effective_records AS SELECT * FROM records WHERE version_status='effective';
CREATE VIEW historical_records AS SELECT * FROM records WHERE version_status<>'effective';
CREATE VIEW effective_attributions AS SELECT a.*, r.kind, r.text, r.first_ref, r.tractate, r.argument_status, r.origin, r.review_state, r.conditions_state, r.commentary_derived
  FROM attributions a JOIN records r USING(revision_id) WHERE r.version_status='effective';
CREATE VIEW effective_relations AS SELECT * FROM relations WHERE version_status='effective';
CREATE TABLE record_places (record_id TEXT, occurrence_id TEXT, basis TEXT, PRIMARY KEY (record_id, occurrence_id)) WITHOUT ROWID;
INSERT INTO record_places SELECT record_id, occurrence_id, basis FROM occurrence_memberships
  UNION ALL SELECT record_id, occurrence_id, 'producer_unit' FROM records WHERE version_status='effective' AND occurrence_id IS NOT NULL AND namespace<>'canonical';
CREATE INDEX ix_places ON record_places(occurrence_id);
CREATE VIEW primary_occurrences AS SELECT * FROM occurrences WHERE analysis_role='primary';
"""
INDEXES = ["records(record_id,version_status)", "records(occurrence_id)", "records(tractate,kind)", "records(first_segment_id)", "record_evidence(segment_id)", "record_evidence(record_id)", "attributions(revision_id)",
           "attributions(person_id,role)", "transmissions(revision_id)", "conditions(revision_id)", "relations(src_record_id)", "relations(tgt_record_id)", "relations(type)", "aliases(native_id)", "aliases(object_id)",
           "occurrence_spans(segment_id)", "occurrences(tractate)", "occurrence_memberships(record_id)", "group_memberships(occurrence_id,group_type)", "parallel_edges(src_occurrence_id)", "parallel_edges(tgt_occurrence_id)",
           "restrictions(scope_id)", "source_segments(ref)", "source_segments(tractate,ordinal)", "person_aliases(person_id)", "scholar_edges(src_person_id)", "scholar_edges(tgt_person_id)", "review_events(scope_id)",
           "decision_candidates(problem_id)", "enrichment_queue(kind,tractate)", "thematic_edges(src_occurrence_id)", "thematic_edges(tgt_occurrence_id)"]


def fts_text(s):
    """Unicode61 splits Hebrew at quotes; drop vowels, HTML and gershayim so א"ר is one token."""
    from .source import plain
    t = plain(s or "")
    for c in "\"'״׳":
        t = t.replace(c, "")
    return t


def write_sqlite(tables, path: Path, meta: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".building")
    tmp.unlink(missing_ok=True)
    db = sqlite3.connect(tmp)
    db.executescript("PRAGMA page_size=8192; PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF; PRAGMA cache_size=-200000; PRAGMA foreign_keys=OFF;")
    for name, (columns, rows) in tables.items():
        d = schema.TABLES[name]
        ddl = [f'"{c}" {t if t != "BOOLEAN" else "INTEGER"}' for c, t in columns]
        if d["pk"]:
            ddl.append(f"PRIMARY KEY ({', '.join(d['pk'])})")
        have = {c for c, _ in columns}
        for c, target in d["fk"].items():
            if c in have:
                tt, tc = target.split(".")
                ddl.append(f"FOREIGN KEY ({c}) REFERENCES {tt}({tc})")
        small = d["pk"] and len(d["pk"]) > 1
        db.execute(f"CREATE TABLE {name} ({', '.join(ddl)}){' WITHOUT ROWID' if small else ''}")
        cs = [(c, t == "JSON") for c, t in columns]

        def gen():
            for r in rows:
                yield [ids.canon_json(v) if j and (v := r.get(c)) is not None else (None if j else r.get(c)) for c, j in cs]
        db.executemany(f"INSERT INTO {name} VALUES ({','.join('?' * len(cs))})", gen())
    db.executescript(VIEWS)
    for i, ix in enumerate(INDEXES):
        db.execute(f"CREATE INDEX ix_{i:02d} ON {ix}")
    # Contentless-delete is not needed: the database is rebuilt, never edited.
    db.execute("CREATE VIRTUAL TABLE fts_source USING fts5(segment_id UNINDEXED, tractate UNINDEXED, ref UNINDEXED, body, tokenize='unicode61')")
    db.executemany("INSERT INTO fts_source VALUES (?,?,?,?)", ((r["segment_id"], r["tractate"], r["ref"], fts_text(r["text"])) for r in tables["source_segments"][1] if r["text"] is not None))
    db.execute("CREATE VIRTUAL TABLE fts_occurrences USING fts5(occurrence_id UNINDEXED, tractate UNINDEXED, title, summary, tokenize='unicode61')")
    db.executemany("INSERT INTO fts_occurrences VALUES (?,?,?,?)", ((r["occurrence_id"], r["tractate"], fts_text(r["title"]), fts_text(r["summary"])) for r in tables["occurrences"][1]))
    db.execute("CREATE VIRTUAL TABLE fts_records USING fts5(record_id UNINDEXED, revision_id UNINDEXED, tractate UNINDEXED, kind UNINDEXED, body, tokenize='unicode61')")
    db.executemany("INSERT INTO fts_records VALUES (?,?,?,?,?)", ((r["record_id"], r["revision_id"], r["tractate"], r["kind"], fts_text(r["text"])) for r in tables["records"][1] if r["version_status"] == "effective" and r["text"]))
    for f in ("fts_source", "fts_records"):
        db.execute(f"CREATE VIRTUAL TABLE {f}_terms USING fts5vocab({f}, 'row')")
    db.execute("CREATE TABLE release_info (key TEXT PRIMARY KEY, value TEXT)")
    db.executemany("INSERT INTO release_info VALUES (?,?)", [(k, v if isinstance(v, str) else ids.canon_json(v)) for k, v in meta.items()])
    db.commit()
    bad = db.execute("PRAGMA foreign_key_check").fetchmany(20)
    db.execute("ANALYZE")
    db.commit()
    db.close()
    if bad:
        raise RuntimeError(f"foreign key violations: {bad}")
    path.unlink(missing_ok=True)
    tmp.rename(path)


def write_parquet(tables, folder: Path):
    import pyarrow as pa
    import pyarrow.parquet as pq
    folder.mkdir(parents=True, exist_ok=True)
    typ = {"TEXT": pa.string(), "INTEGER": pa.int64(), "REAL": pa.float64(), "BOOLEAN": pa.bool_(), "JSON": pa.string()}
    for name, (columns, rows) in tables.items():
        arrays = []
        for c, t in columns:
            vals = [r.get(c) for r in rows]
            arrays.append(pa.array([None if v is None else ids.canon_json(v) for v in vals] if t == "JSON" else vals, type=typ[t]))
        pq.write_table(pa.table(arrays, names=[c for c, _ in columns]), folder / f"{name}.parquet", compression="zstd")


def counts(b):
    return dict(records_by_family=nest(Counter((r["family"], r["version_status"]) for r in b.t["records"])), effective_by_kind=dict(sorted(Counter(r["kind"] for r in b.t["records"] if r["version_status"] == "effective").items())),
                occurrences_by_family=dict(sorted(Counter(o["family"] for o in b.t["occurrences"]).items())), corrections=nest(Counter((p["family"], p["status"]) for p in b.t["patch_events"])),
                evidence_match=nest(Counter((b.rev_family[e["revision_id"]], e["match_state"]) for e in b.t["record_evidence"])),
                transmissions=dict(sorted(Counter(x["state"] for x in b.t["transmissions"] if x["version_status"] == "effective").items())))


def nest(c):
    out = {}
    for (a, s), n in sorted(c.items()):
        out.setdefault(a, {})[s] = n
    return out


def schema_md(tables):
    lines = ["# Field reference", "", "Generated from `bavli_dataset/schema.py` and the built tables. JSON columns hold canonical JSON text in SQLite and Parquet, and native JSON in JSONL.", ""]
    for name, (columns, rows) in tables.items():
        d = schema.TABLES[name]
        lines += [f"## {name}", "", d["doc"], "", "Primary key: " + (", ".join(f"`{k}`" for k in d["pk"]) if d["pk"] else "none"), "", "| column | type | references |", "|---|---|---|"]
        lines += [f"| `{c}` | {t} | {d['fk'].get(c, '')} |" for c, t in columns] + [""]
    return "\n".join(lines)
