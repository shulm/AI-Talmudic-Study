"""Faithful producer-observation adapter, no fresh semantic/independent credit."""
import json,hashlib
from pathlib import Path
O=Path(__file__).resolve().parent
D=O/"candidate304";D.mkdir(exist_ok=True)
def rd(p):return json.loads(Path(p).read_text("utf-8-sig"))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(n,o):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+"\n",encoding="utf8");return dict(path=n,sha256=sha(p))
C=rd(O/"CONTEXT_AUTHORIZED_001.json");inv=rd(O/"CELL_EVIDENCE_INVENTORY_v2.json");native={};cov={(c["segment_id"],c["layer"]):c for c in C["coverage"]};props={}
for ref in C["proposal_refs"]:
 p=rd(O/ref["path"]);assert sha(O/ref["path"])==ref["sha256"];props[ref["sha256"]]=p
 for c in p["coverage"]:native[(c["segment_id"],c["layer"])]=(ref,dict(c,proposal_execution=p["execution"]))
reqs=[r for r in inv["cells"] if r["inventory_class"]=="EXISTING_NATIVE_AND_PER_REF_EVIDENCE_SOURCE_SPECIFIC_ADAPTATION_REQUIRED"];assert len(reqs)==304
proof=[];rows=[]
for req in reqs:
 sid,layer=req["segment_id"],req["layer"];cell=cov[sid,layer];ref,reconstructed=native[sid,layer];assert reconstructed==cell and ref["sha256"]==req["proposal_sha256"]
 assert "Actual "+layer+" pass" in cell["rationale"] and "omission" in cell["rationale"]
 feature=cell["rationale"].split(" Actual ",1)[0];assert feature and feature!=cell["rationale"]
 text=C["source_segments"][sid];span=dict(segment_id=sid,start=0,end=len(text),quote=text)
 expected={k:C["record_hashes"][k] for k,s in C["record_source_ids"].items() if sid in s}
 checked_layers=["structure","utterances","claims","attributions","questions","positions","edges"] if layer=="reconciliation" else [layer]
 observations=[];lineage=[]
 for l in checked_layers:
  lc=cov[sid,l];lp=native[sid,l][0];assert lc["extraction_state"]=="completed";assert "Actual "+l+" pass" in lc["rationale"] and "omission" in lc["rationale"]
  record_hashes={k:C["record_hashes"][k] for k in lc["record_ids"]};assert all(sid in C["record_source_ids"][k] for k in record_hashes)
  observations.append(dict(observation_id="native174177:"+sid+":"+l,source_spans=[span],feature_kind="other_explicit_source_feature",assessment=lc["rationale"],disposition="represented" if record_hashes else "not_applicable_to_layer",record_hashes=record_hashes,finding_ids=[],original_extraction_result=lc["extraction_result"],original_native_cell=dict(proposal=lp,coverage_cell_sha256=hashlib.sha256(json.dumps(lc,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()),adapter_interpretation="Disposition transcribes native completed/record_ids/extraction_result; assessment is byte-identical native source-specific rationale, not generated source analysis."))
  lineage.append(dict(layer=l,proposal=lp,execution=lc["proposal_execution"]))
 selected=expected if layer=="reconciliation" else {k:C["record_hashes"][k] for k in cell["record_ids"]}
 if layer=="reconciliation":
  missing=set(expected)-set(cell["record_ids"]);assert not(set(cell["record_ids"])-set(expected));assert missing<={"tam177.repair.gates_objection","tam177.repair.arcade_east_objection","tam177.repair.arcade_west_objection"}
  if missing:
   receipt_path="evidence/original/delegated202__semantic_delta_recheck.json";semantic=rd(O/receipt_path);issue="177-P1" if "tam177.repair.gates_objection" in missing else "177-P2";decision=next(x for x in semantic["decisions"] if x["issue"]==issue);assert req["ref"] in decision["refs"]
   observations.append(dict(observation_id="existing202:"+sid+":"+issue,source_spans=[span],feature_kind="reasoning",assessment=decision["assessment"],disposition="corrected_in_snapshot",record_hashes={k:expected[k] for k in sorted(missing)},finding_ids=[issue],original_semantic_receipt=dict(path=receipt_path,sha256=sha(O/receipt_path)),derivation="Existing202 NONBLIND source delta recheck plus independently verified unchanged177 current closure. No new review credit; supplements the older native reconciliation inventory with already-reviewed corrective edges."))
   lineage.append(dict(kind="existing202_semantic_delta_recheck",finding_id=issue,evidence=dict(path=receipt_path,sha256=sha(O/receipt_path)),current_applicability=dict(path="REVIEW_CURRENT_APPLICABILITY.json",sha256=sha(O/"REVIEW_CURRENT_APPLICABILITY.json"))))
 for r in C["restrictions"]:
  if r["finding_id"].startswith("native:") and r.get("record_key") in selected:observations.append(dict(observation_id="qualification:"+r["record_key"],source_spans=[span],feature_kind="other_explicit_source_feature",assessment="Preserved native uncertainty: "+"; ".join(r["native_uncertainty"]),disposition="retained_uncertainty",record_hashes={r["record_key"]:r["record_sha256"]},finding_ids=[r["finding_id"]]))
 obs=dict(kind="source_pass_observation",snapshot_sha256=C["snapshot_sha256"],source_sha256=C["source_sha256"],proposal_sha256=req["proposal_sha256"],coverage_cell_sha256=req["coverage_cell_sha256"],segment_id=sid,layer=layer,observer_id=cell["proposal_execution"]["agent_id"],observed_features=[feature],limitations="Producer-authored original pass observation permitted by209. Source-specific feature and complete pass rationale transcribed from exact native proposal; no new source reading, no new independent judgment or review credit. Existing174/177 per-ref comparisons and202/current applicability remain separate. Six reconciliation inventories also cite202 semantic delta review for preserved177 corrective edges; original native observer did not author that later review. All native and review uncertainties, optional condition/link enrichment and reader omissions retained. Candidate adapter requires independent technical check and coordinator inventory extension; not actual admission.",quote=text,start=0,end=len(text),observations=observations,pass_disposition="complete_with_supported_uncertainty" if any(x["disposition"]=="retained_uncertainty" for x in observations) else "complete_no_additional_omission",original_source_feature_rationale=cell["rationale"],original_native_proposal=ref,checked_cell_lineage=lineage,prior_comparison=req["historical_comparison_evidence"],adapter_author="/root/audit_intake_20261201",adapter_status="CANDIDATE_NOT_YET_APPROVED",new_source_credit=0,new_comparison_credit=0)
 if layer=="reconciliation":obs.update(checked_layers=checked_layers,checked_record_hashes=expected)
 out=save("candidate304/observations/"+sid+"_"+layer+".json",obs);rows.append(dict(segment_id=sid,layer=layer,source_pass_evidence=out));proof.append(dict(requirement_id=req["requirement_id"],ref=req["ref"],layer=layer,original_feature=feature,native_proposal=req["proposal_sha256"],exact_rationale_copied=True,source_span_exact=True,record_scope_checked=True,complete_reconciliation_inventory_checked=layer=="reconciliation",source_pass_evidence=out))
old=rd(O/"candidate104/omission_pass_162_candidate.json");new=dict(old,cells=old["cells"]+rows,adapted_existing_cells=466,remaining_cells=0,status="CANDIDATE466_ADAPTERS_NOT_AUTHORIZED_FOR_ACTUAL_GATE");om=save("candidate304/omission_pass_466_candidate.json",new)
receipt=save("candidate304/ADAPTER_RECEIPT.json",dict(status="304_EXISTING_PRODUCER_OBSERVATIONS_ADAPTED_PENDING_REVIEW",snapshot_sha256=C["snapshot_sha256"],new_observations_created=0,existing_observations_adapted=304,source_specific_features=140,observations=proof,prior162_unchanged=True,combined_omission_evidence=om,remaining_adapter_cells=0,provenance_and_chronology_blockers_unchanged=True,new_source_credit=0,new_comparison_credit=0,core_admitted=False,ml_eligible=False,authorization_limitation="Outside existing132-file inventory. No change to actual001gate result or421baseline; coordinator must review exact files before authoritative successor."))
files=[dict(path=p.relative_to(O).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(D.rglob('*.json')) if p.name!='MANIFEST.json'];manifest=save("candidate304/MANIFEST.json",dict(files=files,receipt=receipt,source_copies_outside_Git=True));print(json.dumps(dict(manifest=manifest,receipt=receipt,combined=om)))
