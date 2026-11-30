#!/usr/bin/env python3
"""Small synthetic checks; no corpus records and no production paths touched.

Creates a temporary release-shaped fixture, invokes the read-only diagnostic,
checks its results, and removes the fixture. Run from any directory.
"""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
import audit_release_views as diagnostic


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def key(job, rid):
    return json.dumps([job, rid], separators=(",", ":"))


def wrapper(job, rid, layer, content):
    record = {"id": rid, "layer": layer, "content": content}
    return {"corpus_key": key(job, rid), "job_id": job, "native_record_id": rid,
            "record_sha256": hashlib.sha256(encoded(record)).hexdigest(),
            "assembly_state": diagnostic.ACTIVE, "record": record}


def fixture(root):
    left, right = "job:left", "job:right"
    records = [
        wrapper(left, "s1", "structure", {"primary": True}),
        wrapper(left, "s2", "structure", {"primary": True}),
        wrapper(right, "s3", "structure", {"primary": True}),
        wrapper(left, "claim:shared", "claims", {"assertion_mode": "hypothetical"}),
        wrapper(right, "claim:shared", "claims", {"assertion_mode": "asserted"}),
        wrapper(left, "cu", "claims", {"assertion_mode": "unresolved"}),
        wrapper(left, "orphan", "claims", {"assertion_mode": "asserted"}),
        wrapper(left, "p1", "positions", {"claim_id": "claim:shared", "local_status": "asserted locally"}),
        wrapper(right, "p2", "positions", {"claim_id": "claim:shared", "local_status": "asserted locally"}),
        wrapper(left, "pu", "positions", {"claim_id": "cu", "local_status": "source assertion; not independently reviewed"}),
        wrapper(left, "a1", "attributions", {}),
        wrapper(left, "e1", "edges", {}),
    ]
    (root / "tables").mkdir()
    for layer in diagnostic.LAYERS:
        (root / "tables" / (layer + ".jsonl")).write_bytes(
            b"".join(encoded(row) for row in records if row["record"]["layer"] == layer))
    (root / "per_sugya").mkdir()
    views = [
        (left, "s1", ["s1", "claim:shared", "cu", "p1", "pu", "a1", "e1", "missing-key"]),
        (left, "s2", ["s2", "claim:shared"]),
        (right, "s3", ["s3", "claim:shared", "p2"]),
    ]
    index = []
    for job, rid, member_ids in views:
        filename = rid + ".json"
        index.append({"sugya_key": key(job, rid), "file": filename})
        (root / "per_sugya" / filename).write_bytes(encoded({
            "sugya_key": key(job, rid),
            "contextual_record_keys": [key(job, member) for member in member_ids],
        }))
    (root / "per_sugya/INDEX.json").write_bytes(encoded(index))
    aux = {
        "entity_mentions": [
            {"record_key": key(left, "a1"), "assembly_state": diagnostic.ACTIVE},
            {"record_key": key(left, "a_old"), "assembly_state": "superseded"},
            {"record_key": key(left, "a_excluded"), "assembly_state": "excluded"}],
        "cross_link_proposals": [
            {"record_key": key(left, "e1"), "assembly_state": diagnostic.ACTIVE},
            {"record_key": key(left, "e_old"), "assembly_state": "superseded"}],
        "unresolved_ledger": [
            {"corpus_key": key(left, "cu"), "assembly_state": diagnostic.ACTIVE},
            {"corpus_key": key(left, "c_excluded"), "assembly_state": "excluded"},
            {"kind": "open_tail", "job_id": left, "value": "s1"}],
    }
    for stem, rows in aux.items():
        (root / (stem + ".jsonl")).write_bytes(b"".join(encoded(row) for row in rows))
    return records


def file_hashes(root):
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob("*") if p.is_file()}


class SyntheticReleaseChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.records = fixture(self.root)

    def test_nested_tuple_join_accounting_overlap_and_history(self):
        before = file_hashes(self.root)
        report = diagnostic.audit(self.root)
        self.assertEqual(before, file_hashes(self.root), "Diagnostic modified its inputs")
        self.assertEqual(report, diagnostic.audit(self.root), "Diagnostic was not deterministic")
        self.assertEqual(report["tables"]["records"], 12)
        views = report["per_sugya"]
        self.assertEqual(views["table_keys_missing_from_views_count"], 1)
        self.assertEqual(views["table_keys_missing_from_views"][0]["native_record_id"], "orphan")
        self.assertEqual(views["view_keys_missing_from_tables_count"], 1)
        self.assertEqual(views["records_with_multiple_memberships"], 1)
        self.assertEqual(views["multiple_membership_records"][0]["membership_count"], 2)
        query = report["status_query"]
        self.assertEqual(query["original_cohort"]["count"], 1)
        self.assertEqual(query["original_cohort"]["records"][0]["job_id"], "job:left")
        self.assertEqual(query["unresolved_expansion_separate"]["count"], 1)
        self.assertEqual(query["positions_with_missing_claims"], [])
        aux = report["auxiliary_ledgers"]
        self.assertEqual(aux["entity_mentions"]["non_active_record_rows"], 2)
        self.assertEqual(aux["cross_link_proposals"]["record_rows_by_state"]["superseded"], 1)
        self.assertEqual(aux["unresolved_ledger"]["record_rows_by_state"]["excluded"], 1)
        self.assertEqual(aux["unresolved_ledger"]["open_tail_rows"], 1)

    def test_duplicate_json_key_rejected(self):
        (self.root / "entity_mentions.jsonl").write_bytes(b'{"record_key":"a","record_key":"b"}\n')
        with self.assertRaises(diagnostic.InputError):
            diagnostic.audit(self.root)

    def test_duplicate_table_identity_rejected(self):
        path = self.root / "tables/structure.jsonl"
        path.write_bytes(path.read_bytes() + encoded(self.records[0]))
        with self.assertRaisesRegex(diagnostic.InputError, "duplicate corpus identity"):
            diagnostic.audit(self.root)

    def test_index_path_escape_rejected(self):
        (self.root / "per_sugya/INDEX.json").write_bytes(encoded([
            {"sugya_key": key("job:left", "s1"), "file": "../../outside.json"}]))
        with self.assertRaisesRegex(diagnostic.InputError, "Unsafe"):
            diagnostic.audit(self.root)


if __name__ == "__main__":
    unittest.main(verbosity=2)
