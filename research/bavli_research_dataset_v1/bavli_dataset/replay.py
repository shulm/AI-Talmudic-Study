"""Correction replay (Defect F).

A `UnitStore` holds, for every producer unit, the ordered list of complete
states.  Each accepted patch must prove its expected-before state; a patch that
does not match is logged as a conflict and never applied or silently skipped.
"""
from __future__ import annotations

import copy

from . import ids


class UnitStore:
    def __init__(self, builder, archive, namespace, tractate):
        self.b, self.archive, self.namespace, self.tractate = builder, archive, namespace, tractate
        self.states: dict[str, list] = {}     # unit_id -> [(unit, artifact_id, patch_event|None)]
        self.batch: dict[str, str] = {}
        self.seq = 0

    def add(self, batch, unit, artifact_id):
        uid = unit["id"]
        if uid in self.states:
            raise ValueError(f"duplicate unit {uid} in {self.namespace}/{self.tractate}")
        self.states[uid] = [(unit, artifact_id, None)]
        self.batch[uid] = batch

    def current(self, uid):
        return self.states[uid][-1][0]

    def event(self, *, patch_artifact, unit_id, atom_id=None, target_kind, status, reason=None, before_sha=None, observed_sha=None,
              after_sha=None, expected_check=None, detail=None):
        self.seq += 1
        row = dict(patch_event_id=ids.derived_id("pat_", self.namespace, self.tractate, patch_artifact, self.seq, unit_id, atom_id),
                   namespace=self.namespace, family=self.archive.family, tractate=self.tractate, sequence=self.seq, patch_artifact_id=patch_artifact,
                   target_kind=target_kind, native_unit_id=unit_id, native_record_id=atom_id, expected_before_sha256=before_sha,
                   observed_before_sha256=observed_sha, after_sha256=after_sha, status=status, reason=reason, expected_check=expected_check, detail=detail)
        self.b.t["patch_events"].append(row)
        return row

    def _push(self, uid, unit, art, ev):
        self.states[uid].append((unit, art, ev))

    def replace_unit(self, uid, after, *, art, before_sha=None, before=None, after_sha=None, reason=None):
        if uid not in self.states:
            return self.event(patch_artifact=art, unit_id=uid, target_kind="unit", status="rejected_target_missing", reason=reason)
        cur, osha = self.current(uid), ids.content_sha(self.current(uid))
        want = before_sha or ids.content_sha(before)
        asha = ids.content_sha(after)
        if after_sha and asha != after_sha:
            return self.event(patch_artifact=art, unit_id=uid, target_kind="unit", status="rejected_after_hash_mismatch", reason=reason,
                              before_sha=want, observed_sha=osha, after_sha=after_sha)
        kw = dict(patch_artifact=art, unit_id=uid, target_kind="unit", reason=reason, before_sha=want, observed_sha=osha, after_sha=asha, expected_check="unit_sha256")
        if osha == want and osha != asha:
            ev = self.event(status="applied", **kw)
            self._push(uid, copy.deepcopy(after), art, ev)
            return ev
        if osha == asha:
            return self.event(status="already_effective" if want != asha else "no_content_change", **kw)
        return self.event(status="unresolved_expected_before_mismatch", **kw)

    def patch_atom(self, uid, aid, *, art, before=None, after=None, partial=False, append=False, reason=None, detail=None):
        kw = dict(patch_artifact=art, unit_id=uid, atom_id=aid, target_kind="record", reason=reason, detail=detail)
        if uid not in self.states:
            return self.event(status="rejected_target_missing", **kw)
        unit = self.current(uid)
        idx = next((i for i, a in enumerate(unit["atoms"]) if a["id"] == aid), None)
        if idx is None:
            return self.event(status="rejected_target_missing", **kw)
        cur = unit["atoms"][idx]
        if partial:
            ok = all(cur.get(k) == v for k, v in before.items())
            done = all(cur.get(k) == v for k, v in after.items())
            new = {**cur, **after}
        else:
            ok, done, new = cur == before, cur == after, after
        kw.update(before_sha=ids.content_sha(before), observed_sha=ids.content_sha({k: cur.get(k) for k in before} if partial else cur),
                  after_sha=ids.content_sha(after), expected_check="partial_fields" if partial else "full_record")
        if ok and not done:
            ev = self.event(status="applied", **kw)
            nu = copy.deepcopy(unit)
            nu["atoms"][idx] = copy.deepcopy(new)
            self._push(uid, nu, art, ev)
            return ev
        if done:
            return self.event(status="no_content_change" if before == after else "already_effective", **kw)
        return self.event(status="unresolved_expected_before_mismatch", **kw)

    def add_evidence(self, uid, aid, quote, sid, *, art):
        unit = self.states[uid][-1][0] if uid in self.states else None
        idx = next((i for i, a in enumerate(unit["atoms"]) if a["id"] == aid), None) if unit else None
        if idx is None:
            return self.event(patch_artifact=art, unit_id=uid, atom_id=aid, target_kind="evidence", status="rejected_target_missing")
        entry = {"quote": quote, "source_id": sid}
        if entry in unit["atoms"][idx]["evidence"]:
            return self.event(patch_artifact=art, unit_id=uid, atom_id=aid, target_kind="evidence", status="already_effective", detail=entry)
        osha = ids.content_sha(unit["atoms"][idx])
        nu = copy.deepcopy(unit)
        nu["atoms"][idx]["evidence"].append(entry)
        ev = self.event(patch_artifact=art, unit_id=uid, atom_id=aid, target_kind="evidence", status="applied", observed_sha=osha,
                        after_sha=ids.content_sha(nu["atoms"][idx]), expected_check="additive_anchor", detail=entry)
        # Consecutive additive anchors on one unit form one successor state.
        last = self.states[uid][-1]
        if last[2] is not None and last[1] == art and last[2]["target_kind"] == "evidence":
            self.states[uid][-1] = (nu, art, last[2])
        else:
            self._push(uid, nu, art, ev)
        return ev
