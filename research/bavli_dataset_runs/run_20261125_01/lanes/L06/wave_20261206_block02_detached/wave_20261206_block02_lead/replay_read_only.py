"""Read-only detached block02 replay. Historical failures remain expected failures."""
from pathlib import Path
import sys,json,hashlib
W=Path("C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study")
ROOT=Path("F:/Sefaria_QA/bavli_production_run_20261125_01/L06")
read=lambda p:json.loads(p.read_text(encoding="utf-8"))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for n,h in {"runner.py":"b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0","schema.json":"43638e2127e40eeb33124f5e884c980bcf8bd7a6a84ba37896b1c8f65cd7f7aa","PROTOCOL.md":"ee727cd4cb9f19f893a2d4f2232c7df0e9e323647d7336c6eae3edbc86b1ceb2"}.items():assert sha(W/"research/bavli_production_v1"/n)==h
sys.path.insert(0,str(W/"research/bavli_production_v1"));import runner as r
job=ROOT/"bavli_megillah";j,ss=r.load(job);base=r.current(job)
assert r.sha(r.encoded(base))=="479ac7eb20df29dc98e13ce545ebb3c36f58e94ca1fe165d52d4f17ee008d2bd","Base changed; inspect promotion authority, do not overwrite"
r.authorize(job,"/root/bava_kamma_owner",2)
s=r.empty()
for h in base["proposals"]:
 p=job/"proposals"/(h+".json");assert sha(p)==h;s=r.validate_apply(s,read(p),ss,j);s["proposals"].append(h)
assert r.encoded(s)==r.encoded(base)
p=ROOT/"wave_20261206_block02_producer";q=ROOT/"wave_20261206_block02_source"
for f,h in read(p/"ARTIFACT_MANIFEST.json")["files"].items():assert sha(p/f)==h
s=r.validate_apply(s,read(p/"proposal.json"),ss,j);s["proposals"].append(sha(p/"proposal.json"));assert r.encoded(s)==(p/"candidate_snapshot.json").read_bytes()
for f in ["FIRST_READING.json","FINAL_NATIVE.json"]:
 try:r.validate_apply(r.empty(),read(q/f),ss,j)
 except ValueError as e:assert str(e)=="open tails must exactly match active open structure"
 else:raise AssertionError("Historical failure unexpectedly absent")
v=r.validate_apply(r.empty(),read(q/"FINAL_NATIVE_V2.json"),ss,j)
a=read(ROOT/"wave_20261206_block02_lead/authority.json");cells={(i,l) for i in a["core_ids"] for l in r.LAYERS}
assert {(x["segment_id"],x["layer"]) for x in v["coverage"]}==cells
assert {(x["segment_id"],x["layer"]) for x in read(p/"proposal.json")["coverage"]}==cells
print(json.dumps({"status":"PASS_READ_ONLY_DETACHED","historical_proposals":len(base["proposals"]),"candidate_sha256":r.sha(r.encoded(s)),"reader_records":len(v["records"]),"core":20,"cells":160,"historical_reader_native_failures_preserved":2,"canonical_writes":0,"semantic_certification":False}))

d=q/"post_comparison_repair_001"
for rel,h in read(d/"FREEZE_MANIFEST.json")["files"].items():assert sha(d/rel)==h
chain=r.validate_apply(v,read(d/"CORRECTION_DELTA.json"),ss,j)
standalone=r.validate_apply(r.empty(),read(d/"REVISED_STANDALONE_NATIVE.json"),ss,j)
def active(x):return {i["id"]:{k:z for k,z in i.items() if k!="supersedes"} for i in x["records"] if i["release_state"]=="valid"}
assert active(chain)==active(standalone)
assert chain["coverage"]==standalone["coverage"] and chain["open_tails"]==standalone["open_tails"]
print(json.dumps({"post_comparison_native_chain_and_standalone":"PASS","active_records":len(active(standalone)),"cells":len(standalone["coverage"]),"canonical_writes":0}))
