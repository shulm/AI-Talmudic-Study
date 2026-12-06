import json,hashlib,datetime
from pathlib import Path
O=Path(__file__).resolve().parent;W=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study');L=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126';S='7dcdaf06ec41f73bd06b6fea9c9e742057b5573d9e28839bc6ddddf7e765154b';P=L/'packages/nedarim'/S;J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_nedarim');pins={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p):return json.loads(Path(p).read_text('utf-8-sig'))
def pin(p,h):assert sha(p)==h,str(p);pins[str(p)]=h
def save(n,x):
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
pin(P/'PACKAGE.json','0c8b41136d01b7b15ac44c697df89238fe88c0e8245ed0ac935658d4df1537c4');pk=rd(P/'PACKAGE.json');assert len(pk['files'])==247 and pk['snapshot_sha256']==S and pk['owner']==dict(epoch=3,owner='L04/nedarim_resume_20261126') and not pk['ml_eligible'] and not pk['tractate_delivered'] and not pk['human_certified']
for n,h in pk['files'].items():
 pin(P/n,h)
 if n.startswith('job/'):pin(J/n[4:],h)
inventory={p.relative_to(P).as_posix() for p in P.rglob('*') if p.is_file()}; extra=inventory-set(pk['files'])-{'PACKAGE.json'}; assert extra=={'job/.lock'}; assert set(pk['files'])|{'PACKAGE.json'}<=inventory
lock_observed=dict(path='job/.lock',sha256=sha(P/'job/.lock'),bytes=(P/'job/.lock').stat().st_size,role='Unlisted mutable runtime lock; excluded from immutable package payload and not canonical evidence')
pin(L/'LANE_CHECKPOINT_021.json','509cd9a0e03a701179b376439ebe44281c95923a07ad2f741a93da4745c1f2c2');cp=rd(L/'LANE_CHECKPOINT_021.json');assert cp['completed_unique_segments']==3499 and cp['complete_tractates']==cp['eligible_tractates']==0
out=dict(status='PASS_LOCAL_EXACT_PACKAGE_BINDING_PUBLICATION_PENDING',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),snapshot=S,payload_members=247,total_members=248,on_disk_files=249,unlisted_runtime_lock=lock_observed,original_failed_exact_inventory_assertion_preserved=True,job_bytes_equal_canonical=True,package_replay_report='Producer-reported in package; own full76 actual replay separately recorded in AUDIT.json. No copied-job replay performed here.',checkpoint=dict(completed=3499,delivered=0,eligible=0,scope='Header binding only, other tractates not audited'),publication='PENDING_EXACT_COMMIT_AND_REMOTE_CONFIRMATION',source_credit=0,comparison_credit=0,admission=False)
save('PACKAGE_AUDIT.json',out);save('PACKAGE_INPUT_HASHES.json',pins);save('PACKAGE_MANIFEST.json',dict(files={n:sha(O/n) for n in ['package.py','package_v2.py','PACKAGE_AUDIT.json','PACKAGE_INPUT_HASHES.json']}));print(json.dumps(dict(status=out['status'],manifest_sha256=sha(O/'PACKAGE_MANIFEST.json'))))
