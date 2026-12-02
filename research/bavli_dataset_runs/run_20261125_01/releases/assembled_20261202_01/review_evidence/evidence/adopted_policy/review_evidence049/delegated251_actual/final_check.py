from pathlib import Path
import json,hashlib,sys,subprocess
O=Path(__file__).parent; R=O.parent; P=Path('F:/Sefaria_QA/readiness_20261202/L02_sotah/promoted'); V=P.parent/'detached/v2'; J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah'); hashes={}; checks=[]
def sha(p):
 p=Path(p); b=p.read_bytes(); h=hashlib.sha256(b).hexdigest(); hashes[str(p)]={'sha256':h,'bytes':len(b)}; return h
def read(p): sha(p); return json.loads(Path(p).read_text(encoding='utf8'))
def ck(n,v): checks.append({'check':n,'passed':bool(v)})
expected='36781cf8ec855d72533217ef3d2acb10468c855c84a3eb48ad4781d4f36cfd96'; ph='d2746eeb2c6ae55306a25bde2952c2bf6f7363291857f1892d1dc2b7b1d3b1fb'; ah='95300f2a7a70bd97cbf76faa43d27977bcd532677e2048db05cf705899bf533e'
co=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study'); ar='research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261202/SOTAH_PROMOTION_AUTHORIZATION_001.json'; auth=read(co/ar)
commit=subprocess.check_output(['git','rev-parse','9fe567b^{commit}'],cwd=co,text=True).strip(); blob=subprocess.check_output(['git','show',commit+':'+ar],cwd=co)
ck('exact authorization local and pinned coordinator commit',sha(co/ar)==ah and hashlib.sha256(blob).hexdigest()==ah and sha(P/'authorization.json')==ah)
ck('authorized scope matches reviewed candidate',auth['expected_snapshot_sha256']==expected and auth['proposal_sha256']==ph and auth['epoch']==4 and auth['owner']=='/root/sanhedrin')
promotion=read(P/'PROMOTION_RECEIPT.json')
for f,h in promotion['files'].items(): ck('promotion receipt '+f,sha(P/f)==h)
ck('review245 receipt unchanged',sha(R/'delegated245_recheck/RECEIPT.json')=='62fc015823ccf3b6a2cfe644c27de447c15e2958f09a8f298a46b17792437733')
review=read(R/'delegated245_recheck/RECEIPT.json')
before={str(f):sha(f) for f in J.rglob('*') if f.is_file()}
pointer=read(J/'CURRENT.json'); owner=read(J/'OWNER.json'); ck('actual current pointer and owner',pointer['snapshot_sha256']==expected and owner=={'epoch':4,'owner':'/root/sanhedrin'})
actual=read(J/'snapshots'/(expected+'.json')); ck('actual equals reviewed predicted snapshot',sha(J/'snapshots'/(expected+'.json'))==expected==sha(V/'predicted_snapshot_v2.json') and (J/'snapshots'/(expected+'.json')).read_bytes()==(V/'predicted_snapshot_v2.json').read_bytes())
ck('actual submitted exact authorized proposal',sha(J/'proposals'/(ph+'.json'))==ph==sha(V/'candidate_epoch4_v2.json') and (J/'proposals'/(ph+'.json')).read_bytes()==(V/'candidate_epoch4_v2.json').read_bytes())
rd=Path('C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study/research/bavli_production_v1')
for n in ['runner.py','schema.json','PROTOCOL.md']: sha(rd/n)
sys.path.insert(0,str(rd)); import runner as run
j,segs=run.load(J); state=run.empty()
ck('exact10chain reviewed base plusv2',len(actual['proposals'])==10 and actual['proposals']==review['read_only_replay']['historical_proposals']+[ph])
for h in actual['proposals']:
 fp=J/'proposals'/(h+'.json'); q=read(fp); ck('proposal hash '+h,sha(fp)==h); prev=state['proposals']; state=run.validate_apply(state,q,segs,j); state['proposals']=prev+[h]
ck('independent actual10chain replay exact',run.encoded(state)==(J/'snapshots'/(expected+'.json')).read_bytes())
report=run.report(state,segs); ck('121 completed all8layers',all(n==121 for n in report['completed_by_layer'].values()) and len(report['completed_by_layer'])==8)
ex=Path(promotion['export_path']); em=read(ex/'manifest.json'); ck('export manifest bound',sha(ex/'manifest.json')==promotion['export_manifest_sha256']==sha(P/'export_manifest.json') and em['snapshot_sha256']==expected)
for f,h in em['files'].items(): ck('export hash '+f,sha(ex/f)==h)
views={}
for layer in run.LAYERS[:-1]: views[layer+'.jsonl']=b''.join(run.encoded(r) for r in state['records'] if r['layer']==layer)
views['coverage.json']=run.encoded(state['coverage']); views['qualification.json']=run.encoded(dict(snapshot_sha256=expected,ml_eligible=False,review_state='unreviewed',policy='no qualification implemented; independent review required')); views['unresolved.json']=run.encoded([dict(id=r['id'],uncertainty=r['uncertainty']) for r in state['records'] if r['uncertainty']])
active=[r for r in state['records'] if r['release_state']=='valid']
for s in [r for r in active if r['layer']=='structure']:
 scopes={e['segment_id'] for e in s['evidence']}; rows=[r for r in active if any(e['segment_id'] in scopes for e in r['evidence'])]; views['per_sugya/'+hashlib.sha256(s['id'].encode()).hexdigest()+'.json']=run.encoded(dict(structure=s,records=rows,selection='segment-overlap context, not semantic containment'))
ck('all exported views independently reconstructed in memory',set(views)==set(em['files']) and all((ex/f).read_bytes()==b for f,b in views.items()))
idem=read(P/'idempotent_resubmit.json'); submit=read(P/'submit_result.json'); ck('promoter idempotency receipt bound to actual',idem.get('snapshot_sha256')==expected)
publication=None; pending=[]
work=Path('C:/Users/David/.codex/worktrees/bavli-l02-production/AI Talmudic Study'); package='research/bavli_dataset_runs/run_20261125_01/lanes/L02/sotah_20261202_promotion001'; pc='f6cf8984c8a26635a249a5d80f32483632bb6797'
m=read(work/package/'PACKAGE_MANIFEST.json'); mh=sha(work/package/'PACKAGE_MANIFEST.json')
ck('publication same actual snapshot and proposal',m['actual_snapshot_sha256']==expected and m['proposal_sha256']==ph and m['promotion_receipt_sha256']==sha(P/'PROMOTION_RECEIPT.json'))
for f,h in m['files'].items():
 local=work/package/f; git=subprocess.check_output(['git','show',pc+':'+package+'/'+f],cwd=work); ck('published blob '+f,sha(local)==h and hashlib.sha256(git).hexdigest()==h)
 if f.startswith('promoted/'): ck('published receipt exact source '+f,local.read_bytes()==(P/f[len('promoted/'):]).read_bytes())
 if f.startswith('export/'): ck('published export exact reconstructed '+f,local.read_bytes()==(ex/f[len('export/'):]).read_bytes())
 if f.startswith('accepted_proposals/'): ck('published proposal exact canonical '+f,local.read_bytes()==(J/'proposals'/Path(f).name).read_bytes())
 if f.startswith('review/'): ck('published review exact original '+f,local.read_bytes()==(R/f[len('review/'):]).read_bytes())
ck('published snapshot exact canonical',(work/package/'snapshot.json').read_bytes()==(J/'snapshots'/(expected+'.json')).read_bytes())
manifest_git=subprocess.check_output(['git','show',pc+':'+package+'/PACKAGE_MANIFEST.json'],cwd=work); ck('package manifest pinned commit',hashlib.sha256(manifest_git).hexdigest()==mh)
note='research/bavli_dataset_runs/run_20261125_01/lanes/L02/SOTAH_PROMOTION_20261202.md'; note_bytes=(work/note).read_bytes(); sha(work/note); ck('publication note pinned commit',subprocess.check_output(['git','show',pc+':'+note],cwd=work)==note_bytes)
remote=subprocess.check_output(['git','ls-remote','origin','refs/heads/codex/bavli-l02-production'],cwd=work,text=True).strip(); pr=json.loads(subprocess.check_output(['gh','pr','view','21','--json','headRefOid,isDraft,state,url'],cwd=work,text=True)); ck('independent remote branch and open draftPR21',remote.split()[0]==pc and pr['headRefOid']==pc and pr['isDraft'] and pr['state']=='OPEN')
import base64
remote_manifest=json.loads(subprocess.check_output(['gh','api','repos/shulm/AI-Talmudic-Study/contents/'+package+'/PACKAGE_MANIFEST.json?ref='+pc],cwd=work,text=True)); ck('remote exact manifest bytes',base64.b64decode(remote_manifest['content'])==manifest_git)
publication={'worktree':str(work),'package_path':package,'commit':pc,'manifest_sha256':mh,'manifest_file_count':len(m['files']),'remote_branch_observation':remote,'pr_observation':pr,'remote_manifest_bytes_checked':True,'qualification_note':note}
ck('preliminary receipt preserved',sha(O/'PRELIMINARY.json')=='64867037dff230deea8afbe187a7c44a4760198c4a74fd30b0926c6281c712ca')
ck('canonical files unchanged by independent verification',before=={str(f):sha(f) for f in J.rglob('*') if f.is_file()})
out={'status':'PENDING_PUBLICATION' if pending else ('PASS_ACTUAL_SUCCESSOR_CONFIRMATION' if all(c['passed'] for c in checks) else 'PENDING_TECHNICAL_EXCEPTION'),'checks':checks,'pending':pending,'actual_snapshot_sha256':expected,'actual_owner':owner,'authorization_sha256':ah,'authorization_coordinator_commit':commit,'actual_proposal_sha256':ph,'proposal_count':10,'completed_by_layer':report['completed_by_layer'],'export_file_count':len(views),'publication':publication,'independent_actions':'Read-only10chain native validation replay; exact exported views reconstructed in memory; no submit, resubmit, export or canonical mutator invoked.','promoter_claim_not_rerun':'Idempotent resubmit is authenticated promoter receipt; independent checker did not resubmit.','inherited_semantic_scope':review['semantic_assessments'],'retained_reader_limitations':review['reader_limitations_retained'],'coverage_delta_qualification':review['coverage_delta_qualification'],'qualifications':['Exact actual bytes equal previously reviewed v2; no new semantic reread or broad completeness verdict.','All160 appended rationales do not earn extra review credit;34 typed cells/126 rationale-only.','R02/R03 persist; no approval of source-only exposure telemetry.','Next4b:12 requires separate authorization.'],'canonical_mutations':0,'new_source_credit':0,'new_comparison_credit':0,'new_review_credit':0,'full_admission':False,'ml_eligible':False}
name='FINAL_RECEIPT.json'; (O/name).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8'); sha(O/name); sha(O/'final_check.py'); (O/'FINAL_HASH_MANIFEST.json').write_text(json.dumps(hashes,indent=2)+'\n',encoding='utf8')
print(json.dumps({'status':out['status'],'failed':[c for c in checks if not c['passed']],'pending':pending,'receipt':sha(O/name),'manifest':sha(O/'FINAL_HASH_MANIFEST.json')}))
