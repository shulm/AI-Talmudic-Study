"""Synthetic adversarial regression; never production admission evidence."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest
import admission211 as gate
import test_admission as baseline

spec = importlib.util.spec_from_file_location("old_gate21", Path(__file__).resolve().parents[1] / "bavli_integration_release_v2_1/admission21.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)

class AbstentionTests(unittest.TestCase):
    def fixture(self, result="abstained_ambiguous", observation=True, uncertain=False, exact=True):
        f = baseline.AdmissionTests()
        f.records_found_tail = True
        f.setUp()
        self.addCleanup(f.doCleanups)
        cell = next(c for c in f.ctx["coverage"] if c["segment_id"] == "s2" and c["layer"] == "claims")
        cell.update(extraction_result=result, record_ids=[])
        execution = cell["proposal_execution"]
        proposal = f.save("native_new", dict(coverage=[{k:v for k,v in c.items() if k != "proposal_execution"} for c in f.ctx["coverage"]], execution=execution))
        f.ctx["proposal_refs"] = [proposal]
        f.snapshot_ref = f.save("snapshot_new", dict(coverage=f.ctx["coverage"], proposals=[proposal["sha256"]]))
        f.ctx["snapshot_sha256"] = f.snapshot_ref["sha256"]
        f.receipt.update(snapshot_sha256=f.ctx["snapshot_sha256"], coverage_sha256=gate.digest(f.ctx["coverage"]))
        restrictions = []
        if uncertain:
            restrictions = [dict(finding_id="uncertain_claim", subject_type="source_span", binding_status="exact",
                snapshot_sha256=f.ctx["snapshot_sha256"], disposition="retained_uncertainty",
                origin_sha256=proposal["sha256"], task_consequence="No determinate claim attribution from this cell",
                source_cells=[dict(segment_id="s2" if exact else "s1", layer="claims")])]
        f.ctx["restrictions"] = restrictions
        f.receipt["restrictions"] = f.save("restr_new", dict(kind="applicable_restrictions", snapshot_sha256=f.ctx["snapshot_sha256"], entries=restrictions))
        f.ctx["restrictions_sha256"] = f.receipt["restrictions"]["sha256"]
        f.receipt["policy"] = f.mutate(f.receipt["policy"], permitted_restrictions={r["finding_id"]:dict(disposition=r["disposition"], rationale="Synthetic uncertainty retained") for r in restrictions})
        f.ctx["policy_sha256"] = f.receipt["policy"]["sha256"]
        f.receipt["comparisons"] = [f.mutate(ref, snapshot_sha256=f.ctx["snapshot_sha256"], findings_sha256=f.ctx["restrictions_sha256"]) for ref in f.receipt["comparisons"]]
        cells = []
        for i,c in enumerate(f.ctx["coverage"]):
            sid, layer = c["segment_id"],c["layer"]
            if (sid,layer)==("s2","claims") and not observation:
                continue
            text=f.ctx["source_segments"][sid]
            retained = uncertain and (sid,layer)==("s2","claims")
            obs = dict(observation_id="o"+str(i), feature_kind="attribution", assessment="Synthetic source pass observation only",
                       disposition="retained_uncertainty" if retained else "not_applicable_to_layer", record_hashes={},
                       finding_ids=["uncertain_claim"] if retained else [], source_spans=[dict(segment_id=sid,start=0,end=len(text),quote=text)])
            ref=f.save("new_obs"+str(i),dict(kind="source_pass_observation", source_sha256="source",snapshot_sha256=f.ctx["snapshot_sha256"],
                proposal_sha256=proposal["sha256"],coverage_cell_sha256=gate.digest(c),segment_id=sid,layer=layer,
                observer_id="synthetic-producer",observed_features=["Synthetic source feature"],limitations="Synthetic only",
                start=0,end=len(text),quote=text,observations=[obs],
                pass_disposition="complete_with_supported_uncertainty" if retained else "complete_no_additional_omission",
                checked_layers=list(gate.LAYERS[:-1]),checked_record_hashes={k:f.ctx["record_hashes"][k] for k,v in f.ctx["record_source_ids"].items() if sid in v}))
            cells.append(dict(segment_id=sid,layer=layer,source_pass_evidence=ref))
        f.receipt["omission_evidence"]=f.save("omissions_new",dict(kind="source_omission_pass",source_sha256="source",snapshot_sha256=f.ctx["snapshot_sha256"],cells=cells))
        return f

    def old_result(self,f):
        receipt=copy.deepcopy(f.receipt); context=copy.deepcopy(f.ctx)
        receipt["version"]=old.VERSION
        receipt["compatibility"]=f.mutate(receipt["compatibility"],gateway_version=old.VERSION)
        context["compatibility_sha256"]=receipt["compatibility"]["sha256"]
        context["approved_evidence_sha256"]=list(f.ctx["approved_evidence_sha256"])
        return old.validate_admission(receipt,context,f.root)

    def test_missing_unsampled_abstention_old_accepts_new_rejects(self):
        f=self.fixture(observation=False)
        self.assertTrue(self.old_result(f)["core_admitted"])
        result=f.result(); self.assertFalse(result["core_admitted"])
        self.assertIn("omission-pass evidence incomplete",str(result["errors"]))
        self.assertEqual(result["review"]["planned"],1)

    def test_empty_records_found_old_accepts_new_rejects_missing_observation(self):
        f=self.fixture(result="records_found",observation=False)
        self.assertTrue(self.old_result(f)["core_admitted"])
        self.assertFalse(f.result()["core_admitted"])

    def test_arbitrary_observation_does_not_clear_abstention(self):
        f=self.fixture()
        self.assertIn("lacks retained uncertainty observation",str(f.result()["errors"]))

    def test_wrong_cell_uncertainty_does_not_clear_abstention(self):
        f=self.fixture(uncertain=True,exact=False)
        self.assertIn("exact-cell retained uncertainty",str(f.result()["errors"]))

    def test_qualified_abstention_and_producer_observation_are_permitted(self):
        f=self.fixture(uncertain=True)
        result=f.result()
        self.assertTrue(result["core_admitted"],result)
        self.assertFalse(result["ml_eligible"])
        self.assertEqual(result["review"]["planned"],1)

    def test_producer_observation_does_not_replace_independent_comparison(self):
        f=self.fixture(uncertain=True)
        f.receipt["comparisons"]=[]
        self.assertIn("planned review incomplete",str(f.result()["errors"]))

    def test_unapproved_producer_observation_is_rejected(self):
        f=self.fixture(uncertain=True)
        ev=json.loads((f.root/f.receipt["omission_evidence"]["path"]).read_bytes())
        f.ctx["approved_evidence_sha256"].remove(ev["cells"][0]["source_pass_evidence"]["sha256"])
        self.assertIn("approved evidence inventory",str(f.result()["errors"]))

if __name__ == "__main__":
    unittest.main()
