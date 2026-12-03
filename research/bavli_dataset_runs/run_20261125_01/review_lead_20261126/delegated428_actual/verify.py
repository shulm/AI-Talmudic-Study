from pathlib import Path
import json,hashlib,sys,subprocess,collections,datetime
O=Path(__file__).parent;R=O.parent;W=Path("C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study");D=W/"research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/avodah_zarah/detached_20261203_024";J=Path("F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_avodah_zarah");C=Path("C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study");A=C/"research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261203/AVODAH_ZARAH_PROMOTION_AUTHORIZATION_032.json";pins={};checks=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rd(p):pins[str(p)]=sha(p);return json.loads(p.read_text(encoding="utf8"))
def ck(n,b):checks.append({"check":n,"pass":bool(b)});assert b,n
def pin(p,h):ck("pin "+str(p),sha(p)==h);pins[str(p)]=h
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
queue=rd(R/"AZ_ACTUAL_QUEUE_427.json");target=queue["candidate"];pin(A,queue["authority032"]);a=rd(A);ck("committed authority",subprocess.check_output(["git","-C",str(C),"show","77d12b30:"+A.relative_to(C).as_posix()])==A.read_bytes());ck("authority ancestor",subprocess.run(["git","-C",str(C),"merge-base","--is-ancestor","77d12b30","HEAD"]).returncode==0);ck("authority target",a["expected_final_snapshot_sha256"]==target)
for n,key in [("ACTUAL032_RECEIPT.json","receipt_sha256"),("ACTUAL032_FULL_REPLAY.json","full_replay_sha256"),("ACTUAL032_EXPORT_MANIFEST.json","export_manifest_sha256")]:pin(D/n,queue[key])
actual=rd(D/"ACTUAL032_RECEIPT.json");reviews={}
for number in [414,416,418]:
 folder=R/("delegated414_source_intake" if number==414 else f"delegated{number}_intake");m=rd(folder/"MANIFEST.json")
 for f,h in m.get("files",m).items():pin(folder/f,h)
 reviews[str(number)]=rd(folder/"audit.json")
review=reviews["418"];ck("review exact target",review["candidate_sha256"]==target);tail=[x["proposal"] for x in review["native_own_full19base_plus023_plus024_chain"][-2:]]
before={str(p):sha(p) for p in J.rglob("*") if p.is_file()};ck("actual pointer",rd(J/"CURRENT.json")["snapshot_sha256"]==target);ck("owner3 exact",rd(J/"OWNER.json")==a["owner"]==actual["canonical_owner"] and a["owner"]["epoch"]==3);pin(J/"snapshots"/(target+".json"),target);snap=rd(J/"snapshots"/(target+".json"));ck("authorized ordered tail",all(h in json.dumps(a) for h in tail) and snap["proposals"][-2:]==tail)
rp=W/"research/bavli_production_v1";pin(rp/"runner.py","b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0");sys.dont_write_bytecode=True;sys.path.insert(0,str(rp));import runner
job,segs=runner.load(J);state=runner.empty()
for h in snap["proposals"]:
 p=J/"proposals"/(h+".json");pin(p,h);q=rd(p);old=state["proposals"];state=runner.validate_apply(state,q,segs,job);state["proposals"]=old+[h]
ck("full21 exact actual replay",len(snap["proposals"])==21 and runner.encoded(state)==(J/"snapshots"/(target+".json")).read_bytes());counts=collections.Counter(c["layer"] for c in state["coverage"] if c["extraction_state"]=="completed");ck("215 all8",len(counts)==8 and set(counts.values())=={215});receipts=[]
for i,h in enumerate(tail,1):
 s=rd(D/f"ACTUAL032_STEP{i}.json");idem=rd(D/f"ACTUAL032_IDEMPOTENT{i}.json");ck("submission "+str(i),s["proposal_sha256"]==h);ck("idempotence no regression "+str(i),idem=={"idempotent":True,"snapshot_sha256":target});ss=rd(J/"snapshots"/(s["snapshot_sha256"]+".json"));pin(J/"snapshots"/(s["snapshot_sha256"]+".json"),s["snapshot_sha256"]);ck("intermediate chain "+str(i),ss["proposals"]==snap["proposals"][:19+i]);receipts.append({"submit":s,"idempotence":idem})
m=rd(D/"ACTUAL032_EXPORT_MANIFEST.json");ck("66 export members",len(m["files"])==66)
for suffix in ["a","b"]:
 p=J/"exports"/("promotion032_"+target+"_"+suffix);pin(p/"manifest.json",queue["export_manifest_sha256"])
 for f,h in m["files"].items():pin(p/f,h)
 ck("coverage export "+suffix,rd(p/"coverage.json")==state["coverage"])
 for layer in ["structure","utterances","claims","positions","attributions","questions","edges"]:
  rows=[json.loads(s) for s in (p/(layer+".jsonl")).read_text(encoding="utf8").splitlines()];ck("export "+suffix+layer,rows==[r for r in state["records"] if r["layer"]==layer])
ck("canonical unchanged",before=={str(p):sha(p) for p in J.rglob("*") if p.is_file()})
save("PRELIMINARY_RECEIPT.json",{"status":"QUALIFIED_PASS_ACTUAL_SUCCESSOR_PUBLICATION_PENDING","snapshot_sha256":target,"owner":a["owner"],"completed":counts,"chain":snap["proposals"],"authority_sha256":sha(A),"checks":checks,"authenticated_submission_receipts":receipts,"preserved_reviews":reviews,"limits":["Own full21 actual native replay, authority, pointer/owner and two exports each66 listed files plus manifest checked.","Idempotent receipts authenticated and final pointer verified; no resubmit/replay mutating CLI or export generation run.","414/416/418 original reader findings, mapping limitations and helper failure remain. Composite deduplication and downstream attribution-inheritance enforcement remain UNTESTED; declarative metadata is not implementation proof.","Reviewer distinct from producer, NONBLIND technical intake, not fresh source-only reading or semantic rereview.","Combined BB/AZ exact publication package/commit verification pending."],"publication":"PENDING","new_credit":0,"admission":False,"eligibility":False,"canonical_writes":0,"utc":datetime.datetime.now(datetime.timezone.utc).isoformat()});save("INPUT_HASHES.json",pins);save("PRELIMINARY_MANIFEST.json",{"files":{p.name:sha(p) for p in O.iterdir() if p.is_file() and p.name!="PRELIMINARY_MANIFEST.json"}});print("RECEIPT",sha(O/"PRELIMINARY_RECEIPT.json"));print("MANIFEST",sha(O/"PRELIMINARY_MANIFEST.json"))
