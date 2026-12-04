from pathlib import Path
import json,hashlib,collections,datetime
O=Path(__file__).parent;R=O.parent;B=Path("F:/Sefaria_QA/readiness_20261203_cycle5/L02_sotah");C=B/"independent_comparison";pins={}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rd(p):pins[str(p)]=sha(p);return json.loads(p.read_text(encoding="utf8"))
def pin(p,h):assert sha(p)==h,str(p);pins[str(p)]=h
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
source_stage=rd(O/"SOURCE_STAGE.json");pin(B/"independent_reader/FINAL_SOURCE_ONLY_FREEZE.json","a476f7a3514fde6fc391411f080cf32f9be7ba3e4573fb706d38a10759e75b32")
for p,h in [(B/"REVIEWED_HANDOFF_023.json","b18bd23dce61d6fd08abb86f874aad8085196dd50b9af8ad45ced8667f397f6c"),(B/"detached/candidate_epoch4.json","3692c56e23dc69037cbc1cd80487bf4ef529f2faeb90694e8a75af70b952892e"),(B/"detached/predicted_snapshot.json","643b00c3f2c0e405457e10b91c0fd46f642705788c2b2ac3e3d0cab48fe37d1b"),(C/"FINAL_MANIFEST.json","80f1796c39dd98ab75a5cb47bf83684ad5022fc90f10c559c8705469bcaa4678")]:pin(p,h)
for f,h in rd(C/"FINAL_MANIFEST.json")["files"].items():pin(C/f,h)
for f,h in rd(B/"REVIEWED_HANDOFF_023.json")["files"].items():pin(B/f,h)
inputs=rd(C/"INPUT_HASHES.json")
for f,h in inputs["files"].items():pin(Path(f),h)
p=rd(B/"detached/candidate_epoch4.json");snap=rd(B/"detached/predicted_snapshot.json");q=rd(B/"independent_reader/SOURCE_ONLY_NATIVE_ADAPTED.json");pi={x["id"]:x for x in snap["records"]};ri={x["id"]:x for x in q["records"]};pc={(x["segment_id"],x["layer"]):x for x in p["coverage"]};rc={(x["segment_id"],x["layer"]):x for x in q["coverage"]};maps=rd(C/"CELL_COMPARISON_160.json");packet=rd(B/"SOURCE_PACKET.json");texts={x["id"]:x["text"] for x in packet["context"]};refs={x["id"]:x["ref"] for x in packet["context"]};seen={"reader":set(),"producer":set()};zeros=[]
assert len(maps)==160 and {(x["segment_id"],x["layer"]) for x in maps}==set(pc)==set(rc)
for x in maps:
 k=x["segment_id"],x["layer"];assert x["ref"]==refs[k[0]] and x["source_text_sha256"]==hashlib.sha256(texts[k[0]].encode()).hexdigest();assert x["source_assessment"] and x["layer_check"]
 for side,cv,idx in [("producer",pc[k],pi),("reader",rc[k],ri)]:
  assert x[side+"_record_ids"]==cv["record_ids"] and x[side+"_disposition"]==cv["extraction_result"];seen[side].update(cv["record_ids"])
  if not cv["record_ids"]:zeros.append({"ref":x["ref"],"layer":x["layer"],"side":side,"rationale":cv["rationale"],"assessment":x["source_assessment"]})
 assert x["producer_records"]==[pi[k] for k in x["producer_record_ids"]]
core=set(x["segment_id"] for x in p["coverage"]);missing={side:[x["id"] for x in rows if x["id"] not in seen[side]] for side,rows in [("producer",p["records"]),("reader",q["records"])]}
for side,idx in [("producer",pi),("reader",ri)]:assert not any(e["segment_id"] in core for k in missing[side] for e in idx[k]["evidence"])
# Exact record quotes use the pinned full source, including outside-core dependencies.
j=rd(B/"NEUTRAL_READER_JOB.json");src=rd(Path(j["source_file"]));alltexts={"seg_"+hashlib.sha256(f"Sotah|{src['versionTitle']}|{i}|{n}".encode()).hexdigest()[:20]:t for i,page in enumerate(src["text"]) for n,t in enumerate(page)};quotes=0
for rows in [p["records"],q["records"]]:
 for r in rows:
  for e in r["evidence"]:assert alltexts[e["segment_id"]][e["start_char"]:e["end_char"]]==e["quote"];quotes+=1
edges=rd(C/"DIRECTED_EDGE_AUDIT.json")
for x in edges:
 r=pi[x["id"]];assert x["edge"]==r["content"] and x["source_content"]==pi[r["content"]["source_id"]]["content"] and x["target_content"]==pi[r["content"]["target_id"]]["content"]
old=rd(R/"delegated267_progress/progress.json");sh={t["tractate"]:t["source_pin"]["sha256"] for t in old["tractates"]};su={(t["source_pin"]["sha256"],ref) for t in old["tractates"] for ref in t["source_refs"]};cu={(t["source_pin"]["sha256"],ref) for t in old["tractates"] for ref in t["comparison_refs"]}
for n in [278,284,291,304,317,318,324,326,335,356,359,384,388,389,395]:
 z=rd(R/f"delegated{n}_intake/audit.json")
 for row in z.get("readings",[z]):
  for ref in row["new_source_refs"]:su.add((sh[next(t for t in sh if ref.startswith(t+" "))],ref))
for n in [268,272,290,293,306,314,324,332,339,344,354,360,368,392,393,403,408]:
 for ref in rd(R/f"delegated{n}_intake/audit.json")["new_comparison_coordinates"]:cu.add((sh[next(t for t in sh if ref.startswith(t+" "))],ref))
assert len(su)==2906 and len(cu)==1801
core_refs=source_stage["core_refs"];sp=source_stage["source_sha256"];so=[r for r in core_refs if (sp,r) in su];sn=[r for r in core_refs if r not in so];co=[r for r in core_refs if (sp,r) in cu];cn=[r for r in core_refs if r not in co];plan=next(t for t in old["tractates"] if t["tractate"]=="Sotah");prob=[r for r in sn if r in plan["probability_refs"]];end=[r for r in sn if r in plan["endpoint_refs"]];outside=sorted(set(sn)-set(prob)-set(end))
verdict=rd(C/"VERDICT.json");findings=rd(C/"FINDINGS.json");history=rd(C/"COMPARATOR_TECHNICAL_HISTORY.json");readerhist=rd(C/"READER_TECHNICAL_HISTORY.json")
save("audit.json",{"status":"PASS_BOUNDED_TECHNICAL_INTAKE_WITH_PRESERVED_QUALIFICATIONS","source_stage_sha256":sha(O/"SOURCE_STAGE.json"),"source_stage":source_stage,"producer_records":len(p["records"]),"reader_records":len(q["records"]),"cells":160,"quote_bindings":quotes,"matrix_record_inventory_counts":{k:len(v) for k,v in seen.items()},"context_only_records_outside_matrix":missing,"zero_dispositions":zeros,"directed_edge_entries":len(edges),"mapping_limit":"Exact all-cell inventories and assessments checked; no exhaustive all-layer pairwise semantic mapping or independent semantic equivalence claimed.","original_comparator_verdict":verdict,"original_findings":findings,"original_comparator_technical_history":history,"original_reader_technical_history":readerhist,"source_baseline":2906,"comparison_baseline_mapped":1801,"comparison_baseline_reported":1807,"historical_unmapped":6,"prior_source_overlap_refs":so,"new_source_refs":sn,"new_probability_refs":prob,"new_endpoint_refs":end,"new_outside_plan_refs":outside,"recommended_unique_source_credit":len(sn),"recommended_source_total":2906+len(sn),"duplicate_comparison_coordinates":co,"new_comparison_coordinates":cn,"recommended_comparison_effort_credit":len(cn),"recommended_comparison_mapped":1801+len(cn),"recommended_comparison_reported":1807+len(cn),"credits_awarded":0,"canonical_writes":0,"admission":False,"eligibility":False,"limits":["Own source native/quotes/coverage/adaptation and comparison pins/matrix/zeros/directedbindings/dedup; no fresh semantic review.","Producer native replay and semantic verdict attributed comparator; no own production chain replay in412.","Reader blindness and chronology declared; missing source-freeze timestamps and prior NONBLIND reviewer history retained.","6b10 copied verse-exclusion zero-edge wording retained as comparator nonblocking documentation finding.","Initial operational lock append/failure and additive lock-free audit preserved; no claim initial invocation entirely mutation-free."],"utc":datetime.datetime.now(datetime.timezone.utc).isoformat()});save("INPUT_HASHES.json",pins);save("MANIFEST.json",{"files":{p.name:sha(p) for p in O.iterdir() if p.is_file() and p.name!="MANIFEST.json"}});print(json.dumps({"audit":sha(O/"audit.json"),"manifest":sha(O/"MANIFEST.json"),"source_overlap":so,"new_source":len(sn),"plan":prob+end,"comparison_overlap":co,"new_comparison":len(cn)}))
