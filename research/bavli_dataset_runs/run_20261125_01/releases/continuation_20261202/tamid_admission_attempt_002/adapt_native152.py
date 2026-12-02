"""Faithful producer-observation adapter, no fresh semantic/independent credit."""
import json,hashlib
from pathlib import Path
O=Path(__file__).resolve().parent
D=O/"candidate104";D.mkdir(exist_ok=True)
def rd(p):return json.loads(Path(p).read_text("utf-8-sig"))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(n,o):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+"\n",encoding="utf8");return dict(path=n,sha256=sha(p))
C=rd(O/"CONTEXT_AUTHORIZED_001.json");inv=rd(O/"CELL_EVIDENCE_INVENTORY_v2.json");native={};cov={(c["segment_id"],c["layer"]):c for c in C["coverage"]};props={}
for ref in C["proposal_refs"]:
 p=rd(O/ref["path"]);assert sha(O/ref["path"])==ref["sha256"];props[ref["sha256"]]=p
 for c in p["coverage"]:native[(c["segment_id"],c["layer"])]=(ref,dict(c,proposal_execution=p["execution"]))
reqs=[r for r in inv["cells"] if r["inventory_class"]=="EXISTING_NATIVE_AND_BATCH_EVIDENCE_SOURCE_SPECIFIC_ADAPTATION_REQUIRED"];assert len(reqs)==104
proof=[];rows=[]
for req in reqs:
 sid,layer=req["segment_id"],req["layer"];cell=cov[sid,layer];ref,reconstructed=native[sid,layer];assert reconstructed==cell and ref["sha256"]==req["proposal_sha256"]
 assert "Actual "+layer+" pass and raw omission reread" in cell["rationale"]
 feature=cell["rationale"].split(" Actual ",1)[0];assert feature and feature!=cell["rationale"]
 text=C["source_segments"][sid];span=dict(segment_id=sid,start=0,end=len(text),quote=text)
 expected={k:C["record_hashes"][k] for k,s in C["record_source_ids"].items() if sid in s}
 checked_layers=["structure","utterances","claims","attributions","questions","positions","edges"] if layer=="reconciliation" else [layer]
 observations=[];lineage=[]
 for l in checked_layers:
  lc=cov[sid,l];lp=native[sid,l][0];assert lc["extraction_state"]=="completed";assert "Actual "+l+" pass and raw omission reread" in lc["rationale"]
  record_hashes={k:C["record_hashes"][k] for k in lc["record_ids"]};assert all(sid in C["record_source_ids"][k] for k in record_hashes)
  observations.append(dict(observation_id="native152:"+sid+":"+l,source_spans=[span],feature_kind="other_explicit_source_feature",assessment=lc["rationale"],disposition="represented" if record_hashes else "not_applicable_to_layer",record_hashes=record_hashes,finding_ids=[],original_extraction_result=lc["extraction_result"],original_native_cell=dict(proposal=lp,coverage_cell_sha256=hashlib.sha256(json.dumps(lc,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()),adapter_interpretation="Disposition transcribes native completed/record_ids/extraction_result; assessment is byte-identical native source-specific rationale, not generated source analysis."))
  lineage.append(dict(layer=l,proposal=lp,execution=lc["proposal_execution"]))
 selected=expected if layer=="reconciliation" else {k:C["record_hashes"][k] for k in cell["record_ids"]}
 if layer=="reconciliation":assert set(cell["record_ids"])==set(expected)
 for r in C["restrictions"]:
  if r["finding_id"].startswith("native:") and r.get("record_key") in selected:observations.append(dict(observation_id="qualification:"+r["record_key"],source_spans=[span],feature_kind="other_explicit_source_feature",assessment="Preserved native uncertainty: "+"; ".join(r["native_uncertainty"]),disposition="retained_uncertainty",record_hashes={r["record_key"]:r["record_sha256"]},finding_ids=[r["finding_id"]]))
 obs=dict(kind="source_pass_observation",snapshot_sha256=C["snapshot_sha256"],source_sha256=C["source_sha256"],proposal_sha256=req["proposal_sha256"],coverage_cell_sha256=req["coverage_cell_sha256"],segment_id=sid,layer=layer,observer_id=cell["proposal_execution"]["agent_id"],observed_features=[feature],limitations="Producer-authored original pass observation permitted by209. Source-specific feature and complete pass rationale transcribed from exact native proposal; no new source reading, no new independent judgment or review credit. Existing152 batch comparison and202/current applicability remain separate. All native and review uncertainties, optional condition/link enrichment and reader omissions retained. Candidate adapter requires independent technical check and coordinator inventory extension; not actual admission.",quote=text,start=0,end=len(text),observations=observations,pass_disposition="complete_with_supported_uncertainty" if any(x["disposition"]=="retained_uncertainty" for x in observations) else "complete_no_additional_omission",original_source_feature_rationale=cell["rationale"],original_native_proposal=ref,checked_cell_lineage=lineage,prior_comparison=req["historical_comparison_evidence"],adapter_author="/root/audit_intake_20261201",adapter_status="CANDIDATE_NOT_YET_APPROVED",new_source_credit=0,new_comparison_credit=0)
 if layer=="reconciliation":obs.update(checked_layers=checked_layers,checked_record_hashes=expected)
 out=save("candidate104/observations/"+sid+"_"+layer+".json",obs);rows.append(dict(segment_id=sid,layer=layer,source_pass_evidence=out));proof.append(dict(requirement_id=req["requirement_id"],ref=req["ref"],layer=layer,original_feature=feature,native_proposal=req["proposal_sha256"],exact_rationale_copied=True,source_span_exact=True,record_scope_checked=True,complete_reconciliation_inventory_checked=layer=="reconciliation",source_pass_evidence=out))
old=rd(O/"evidence/omission_pass_partial.json");new=dict(old,cells=old["cells"]+rows,adapted_existing_cells=162,remaining_cells=304,status="CANDIDATE162_ADAPTERS_NOT_AUTHORIZED_FOR_ACTUAL_GATE");om=save("candidate104/omission_pass_162_candidate.json",new)
receipt=save("candidate104/ADAPTER_RECEIPT.json",dict(status="104_EXISTING_PRODUCER_OBSERVATIONS_ADAPTED_PENDING_REVIEW",snapshot_sha256=C["snapshot_sha256"],new_observations_created=0,existing_observations_adapted=104,source_specific_features=37,observations=proof,prior58_unchanged=True,combined_omission_evidence=om,remaining304="Existing native and174/177 per-ref evidence requires next bounded adaptation; no claim original observations missing.",new_source_credit=0,new_comparison_credit=0,core_admitted=False,ml_eligible=False,authorization_limitation="Outside existing132-file inventory. No change to actual001gate result or421baseline; coordinator must review exact files before authoritative successor."))
files=[dict(path=p.relative_to(O).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(D.rglob('*.json')) if p.name!='MANIFEST.json'];manifest=save("candidate104/MANIFEST.json",dict(files=files,receipt=receipt,source_copies_outside_Git=True));print(json.dumps(dict(manifest=manifest,receipt=receipt,combined=om)))
