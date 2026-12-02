import json,hashlib,importlib.util,sys
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;G=Path("C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study/research/bavli_integration_release_v2_1_1/admission211.py")
spec=importlib.util.spec_from_file_location("admission211",G);gate=importlib.util.module_from_spec(spec);spec.loader.exec_module(gate)
def rd(p):return json.loads(Path(p).read_text("utf-8-sig"))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(n,o):(O/n).write_text(json.dumps(o,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
C=rd(O/"CONTEXT_proposed_v3.json");R=rd(O/"RECEIPT_proposed_v3.json");iv=rd(O/"TRUSTED_EVIDENCE_INVENTORY_PROPOSED.json");hashes={x["sha256"] for x in iv["files"]}
for row in iv["files"]:assert sha(O/row["path"])==row["sha256"]
ev=gate.Evidence(O,hashes);failed=[];passes=[]
def failure(key,owner,subject,evidence,need,classification):failed.append(dict(requirement_id=key,responsible_owner=owner,subject=subject,existing_evidence=evidence,required_completion=need,classification=classification))
pr=gate.check_prerequisites(C["coverage"],C["source_segments"]);assert pr["extraction_complete"] and pr["pass"];passes.append("Exact207sourceIDs complete in all8passes; no reconciliation prerequisite violations")
# Read-only checks against authentic artifacts. This does not mint authority or bypass the actual gate.
for bundle,compare in zip(R["readings"],R["comparisons"]):
 reading=ev.read(bundle["reading"],"source_only_reading");exp=ev.read(bundle["exposure"]);comp=ev.read(compare,"exact_version_comparison");core=set(reading["core_ids"]);assert core<=gate.source_spans(reading["source_findings"],C["source_segments"])
 expected={k for k,ss in C["record_source_ids"].items() if core&set(ss)};checked=set()
 for row in comp["record_checks"]:
  assert row["record_key"] not in checked;checked.add(row["record_key"]);assert C["record_hashes"][row["record_key"]]==row["record_sha256"]
  assert gate.source_spans(row["source_spans"],C["source_segments"])&core&set(C["record_source_ids"][row["record_key"]]);assert row["assessment"].strip()
 assert expected==checked;assert {x["segment_id"] for x in comp["omission_checks"]}==core
 passes.append(dict(cohort=reading["reader_id"],core_count=len(core),record_checks=len(checked),reading_source_spans=True,comparison_exact_current_record_scope=True))
 failure("exposure:"+reading["reader_id"],"GLOBAL_COORDINATOR /root and original review session custodian",dict(core_ids=sorted(core),reading_sha256=bundle["reading"]["sha256"],reader_id=reading["reader_id"]),[exp["original_declaration"],exp["declared_input_manifest"]],"Supply truthful observed_exposure and session_input_observation with actual session/input hash, observer authority and post-freeze attestation; declaration alone is insufficient. Locate existing session evidence if available; do not fabricate retroactive telemetry.","QUALIFYING_PROVENANCE_NOT_IDENTIFIED_IN_FROZEN_EVIDENCE")
 for field in ["started_at","finished_at"]:
  if comp[field] is None:failure("chronology:"+compare["path"]+":"+field,"Original comparison session custodian; /root/audit_intake_20261201 adapts",dict(comparison=compare,field=field,core_ids=sorted(core)),[comp["original_comparison"]],"Locate actual documented comparison chronology for this field, or an authorized supported chronology adapter; do not substitute file mtime or invent an event.","REQUIRED_CHRONOLOGY_FIELD_NOT_IDENTIFIED")
 if reading["frozen_at"] is None:failure("chronology:"+bundle["reading"]["path"]+":frozen_at","Original source-reading session custodian; coordinator",dict(reading=bundle["reading"],field="frozen_at",core_ids=sorted(core)),[reading["original_reading"]],"Locate actual initial30 reading freeze time/provenance; preserve original artifact and completed203 comparison. No repeat30 semantic comparison requested.","REQUIRED_CHRONOLOGY_FIELD_NOT_IDENTIFIED")
om=ev.read(R["omission_evidence"],"source_omission_pass");accepted=set();restrictions={x["finding_id"]:x for x in C["restrictions"]};cov={(x["segment_id"],x["layer"]):x for x in C["coverage"]};origin={}
for ref in C["proposal_refs"]:
 p=ev.read(ref)
 for cell in p["coverage"]:origin[cell["segment_id"],cell["layer"]]=(ref["sha256"],dict(cell,proposal_execution=p["execution"]))
assert set(origin)==set(cov) and all(origin[k][1]==v for k,v in cov.items())
for row in om["cells"]:
 k=row["segment_id"],row["layer"];x=ev.read(row["source_pass_evidence"],"source_pass_observation");assert k not in accepted;accepted.add(k);assert x["snapshot_sha256"]==C["snapshot_sha256"] and x["proposal_sha256"]==origin[k][0] and x["coverage_cell_sha256"]==gate.digest(cov[k]);assert C["source_segments"][k[0]][x["start"]:x["end"]]==x["quote"]
 ids=set()
 for z in x["observations"]:
  assert z["observation_id"] not in ids;ids.add(z["observation_id"]);assert gate.source_spans(z["source_spans"],C["source_segments"])=={k[0]};assert z["assessment"].strip();assert all(C["record_hashes"].get(a)==b and k[0] in C["record_source_ids"][a] for a,b in z["record_hashes"].items())
  if z["disposition"] in ["represented","corrected_in_snapshot"]:assert z["record_hashes"]
  if z["disposition"]=="retained_uncertainty":assert z["finding_ids"] and set(z["finding_ids"])<=restrictions.keys()
 assert (x["pass_disposition"]=="complete_with_supported_uncertainty")==any(z["disposition"]=="retained_uncertainty" for z in x["observations"])
 if k[1]=="reconciliation":assert set(x["checked_layers"])==set(gate.LAYERS[:-1]);assert x["checked_record_hashes"]=={a:C["record_hashes"][a] for a,b in C["record_source_ids"].items() if k[0] in b}
passes.append(dict(native_proposal_coverage_exact=True,validated_existing_203_observation_adapters=len(accepted),independent_review_of_adapters=False))
inv=rd(O/"CELL_EVIDENCE_INVENTORY_v2.json")
for row in inv["cells"]:
 if (row["segment_id"],row["layer"]) in accepted:continue
 failure(row["requirement_id"],row["responsible_owner"],{k:row[k] for k in ["segment_id","ref","layer","snapshot_sha256","proposal_sha256","coverage_cell_sha256","proposal_execution","record_ids"]},[row["native_evidence"],row["historical_comparison_evidence"]],"Assess existing native source-specific rationale with preserved per-ref/batch review; prepare faithful structured source_pass_observation including exact spans, feature/record correspondence, limitations, uncertainty and all-seven-layer reconciliation where required. Do not treat this adapter gap as an absent original observation.","EXISTING_EVIDENCE_REQUIRES_SOURCE_SPECIFIC_ADAPTATION")
assert len(accepted)==58 and sum(x["classification"]=="EXISTING_EVIDENCE_REQUIRES_SOURCE_SPECIFIC_ADAPTATION" for x in failed)==408
save("FINITE_REQUIREMENTS.json",dict(snapshot_sha256=C["snapshot_sha256"],gate_file_sha256=sha(G),required_cells=466,adapted_existing_cells=58,remaining_adapter_cells=408,missing_source_observations_claimed=None,provenance_groups=4,chronology_fields=9,failed_requirement_count=len(failed),requirements=failed,passes=passes,authority_status="Policy/evidence approval pending root exact authorization; separately tracked, not counted as missing source/review work",new_source_credit=0,new_comparison_credit=0,ml_eligible=False))
result=gate.validate_admission(R,C,O);save("GATE_ATTEMPT_PRE_AUTHORIZATION.json",dict(gate_file=str(G),gate_sha256=sha(G),context_sha256=sha(O/"CONTEXT_proposed_v3.json"),receipt_sha256=sha(O/"RECEIPT_proposed_v3.json"),result=result,finite_requirements_sha256=sha(O/"FINITE_REQUIREMENTS.json"),qualification="Real unmodified gate with actual current inputs; first authority hold is not used to mask separately enumerated substantive remaining requirements."));print(json.dumps(dict(errors=result["errors"],extraction_complete=result["extraction_complete"],requirements=len(failed),cell_adapter_gaps=408,exposure=4,chronology=9)))
