from pathlib import Path
import json,hashlib,sys,datetime
O=Path(__file__).parent;R=O.parent;B=Path("F:/Sefaria_QA/readiness_20261203_cycle5/L02_sotah");D=B/"independent_reader";pins={}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rd(p):pins[str(p)]=sha(p);return json.loads(p.read_text(encoding="utf8"))
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
freeze=rd(D/"FINAL_SOURCE_ONLY_FREEZE.json")
for n,h in freeze["files"].items():assert sha(D/n)==h
job=rd(B/"NEUTRAL_READER_JOB.json");packet=rd(B/"SOURCE_PACKET.json");assert sha(B/"SOURCE_PACKET.json")==job["source_packet_sha256"]
root=Path("C:/Users/David/.codex/worktrees/bavli-l02-production/AI Talmudic Study/research");rp=root/"bavli_production_v1/runner.py";assert sha(rp)=="b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0";sys.path.insert(0,str(rp.parent));import runner
m,rows=runner.source("F:/Sefaria-Export-master",root/"bavli_sugya_corpus_v1/source_manifest.json","Sotah");segs={s["id"]:s for s in rows};assert m["source_sha256"]==job["source_sha256"]==sha(Path(job["source_file"]))
q=rd(D/"SOURCE_ONLY_NATIVE_ADAPTED.json");p=rd(D/"SOURCE_ONLY_ORIGINAL.json");j=dict(tractate="Sotah",source_sha256=m["source_sha256"],**runner.hashes());state=runner.validate_apply(runner.empty(),q,segs,j)
try:runner.validate_apply(runner.empty(),p,segs,j)
except Exception as e:failure=str(e)
else:raise AssertionError("original expected failure missing")
assert failure==rd(D/"NATIVE_INITIAL_FAILURE.json")["error"]
core={s["id"] for s in job["cores"]};assert len(core)==20 and len(q["coverage"])==len({(c["segment_id"],c["layer"]) for c in q["coverage"]})==160 and {c["segment_id"] for c in q["coverage"]}==core
for c in job["cores"]:assert c["text_sha256"]==hashlib.sha256(segs[c["id"]]["text"].encode()).hexdigest()
for group in ["cores","context"]:
 for c in packet[group]:
  assert c.get("text",segs[c["id"]]["text"])==segs[c["id"]]["text"]
  if "text_sha256" in c:assert c["text_sha256"]==hashlib.sha256(segs[c["id"]]["text"].encode()).hexdigest()
quotes=0
for rec in q["records"]:
 for e in rec["evidence"]:assert segs[e["segment_id"]]["text"][e["start_char"]:e["end_char"]]==e["quote"];quotes+=1
changes=rd(D/"PRECOMPARATOR_TECHNICAL_EVENTS.json");orig={x["id"]:x for x in p["records"]};cur={x["id"]:x for x in q["records"]};assert orig.keys()==cur.keys();changed={k for k in orig if orig[k]!=cur[k]};assert changed=={x["record"] for x in changes if "record" in x}
for e in changes:
 if "record" in e:assert orig[e["record"]]==e["before"] and cur[e["record"]]==e["after"]
assert p["coverage"]==q["coverage"]
save("SOURCE_STAGE.json",{"status":"PASS_TECHNICAL_SOURCE_ONLY_BEFORE_COMPARISON_ACCESS","source_sha256":m["source_sha256"],"freeze_sha256":sha(D/"FINAL_SOURCE_ONLY_FREEZE.json"),"core_refs":[x["ref"] for x in job["cores"]],"records":len(q["records"]),"cells":160,"quote_bindings":quotes,"native_original_failure":failure,"adaptation_events":changes,"exposure":rd(D/"EXPOSURE_AND_PLAN_ORIGINAL.json"),"reviewer_history":"Existing NONBLIND Sotah comparator/intake history including 351/364/375 and prior cycles. This is not fresh blind reading. Reader blindness is declaration attributed, not independently observed.","freeze_timestamp_limit":"Original/final source freeze lacks timestamp; stage/order declarations are attributed, not authenticated telemetry.","utc":datetime.datetime.now(datetime.timezone.utc).isoformat()});save("SOURCE_PINS.json",pins);print("SOURCE_STAGE",sha(O/"SOURCE_STAGE.json"))
