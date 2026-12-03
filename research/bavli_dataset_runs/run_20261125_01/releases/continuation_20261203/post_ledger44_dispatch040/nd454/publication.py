import json,hashlib,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;W=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study');HEAD='6017edf65062f6af03b24c0040d46dd766c15bfd';L='research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126';FINAL='b6957f499debcf2b7cab2ed75f47e7881217a0b19fd5f89a9037ad885733a7a1';B=L+'/packages/nedarim/'+FINAL;bindings={}
def sha(b):return hashlib.sha256(b).hexdigest()
def local(p):return json.loads(Path(p).read_text('utf-8-sig'))
def blob(path,expected=None):
 b=subprocess.run(['git','show',HEAD+':'+path],cwd=W,capture_output=True,check=True).stdout;h=sha(b)
 if expected:assert h==expected,path
 bindings[path]=h;return b
def obj(path,expected=None):return json.loads(blob(path,expected))
for n,h in [('MANIFEST.json','7743b16bafe3cc57e08116d38681fee0fff0045b4e28a50dffc9215ced9ed543'),('REFERENCE_PINS_MANIFEST.json','b10fa4cee984a2a26a0c433f2ef847db4d9d462f3956a1db52ed2cae5752da57')]:
 assert sha((O/n).read_bytes())==h
 for f,hh in local(O/n)['files'].items():assert sha((O/f).read_bytes())==hh
pr=local(O/'PUBLICATION_PR_REMOTE.json');assert pr['head_sha']==HEAD and pr['draft'] and pr['state']=='open' and pr['merged'] is False
for token in ['437','442','450','P1','R1','U1','G1','ND121','four repeated quotation occurrences','UNPROMOTED']:assert token in pr['body']
package=obj(B+'/PACKAGE.json','c0b0af1da949b5622cd2790357c534b4269fca6b2e61885fda4506119adc08a9')
for n,h in package['files'].items():blob(B+'/'+n,h)
checkpoint=obj(L+'/LANE_CHECKPOINT_018.json','1eb76fc2fca7448226630f5436eabe13ac16172e84b4643393fa379a5bca81bd');nd=next(x for x in checkpoint['packages'] if x['tractate']=='nedarim')
assert nd['snapshot_sha256']==FINAL and nd['package_sha256']==bindings[B+'/PACKAGE.json'] and set(nd['completed_by_layer'].values())=={1125}
assert package['snapshot_sha256']==FINAL and package['owner']=={'epoch':3,'owner':'L04/nedarim_resume_20261126'} and not package['ml_eligible'] and not package['human_certified'] and not package['tractate_delivered']
prior=local(O/'audit.json');actual=prior['actual_receipts'];export=actual['ACTUAL038_EXPORT_MANIFEST.json']
assert obj(B+'/export/manifest.json')==export and package['export_manifest_sha256']==bindings[B+'/export/manifest.json']
for n,h in export['files'].items():assert package['files']['export/'+n]==h
assert obj(B+'/job/CURRENT.json')['snapshot_sha256']==FINAL
assert obj(B+'/job/OWNER.json')==package['owner']
snap=obj(B+'/job/snapshots/'+FINAL+'.json',FINAL);assert len(snap['proposals'])==74 and snap['proposals'][-2:]==['184da9afec88fab383f4d12768b07b132ca3809c9b1d176c5812ab1f723f3c47','908e5ceeadb58fa94f2f51de3e250b1c4c6d98dba5206953c6727e0bc18d8daa']
for h in snap['proposals']:assert package['files']['job/proposals/'+h+'.json']==h
copied=[]
for folder,localfolder in [('ND_SOURCE_INTAKE437_20261203_036','delegated437_source_intake'),('ND071_COMPARISON_INTAKE442_20261203_042','delegated442_intake'),('ND072_REPAIR_INTAKE450_20261203_047','delegated450_intake')]:
 F=R/localfolder;M=local(F/'MANIFEST.json');obj(L+'/audit/'+folder+'/MANIFEST.json',sha((F/'MANIFEST.json').read_bytes()))
 for n,h in M['files'].items():blob(L+'/audit/'+folder+'/'+n,h)
 copied.append(folder)
for n,h in prior['recovered_receipt_hashes'].items():blob(L+'/nedarim/detached_20261203_072/'+Path(n).name,h)
authority=obj(L+'/nedarim/detached_20261203_072/PROMOTION_AUTHORIZATION_038.json','505e363a8c844d75431ba10732b15016c9f8a4e758e4997d04b71fc17335a185');assert authority['repair_counts']['occurrences']==4 and authority['repair_counts']['new_occurrence_records']==12
for folder,localmanifest in [('ND071_COMPARISON_20261203_038',Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/nedarim_next20_20261203/MANIFEST.json')),('ND072_RECHECK_20261203_045',Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/nedarim_next20_20261203/recheck072/MANIFEST.json'))]:
 M=obj(L+'/audit/'+folder+'/MANIFEST.json',sha(localmanifest.read_bytes()))
 for n,h in M['files'].items():blob(L+'/audit/'+folder+'/'+n,h)
reader=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_nedarim_next20_20261203');receipt=local(reader/'FINAL_RECEIPT.json');blob(L+'/audit/ND071_SOURCE_FREEZE_20261203_035/FINAL_RECEIPT.json',sha((reader/'FINAL_RECEIPT.json').read_bytes()))
for n,h in receipt['files'].items():blob(L+'/audit/ND071_SOURCE_FREEZE_20261203_035/'+n,h)
policies={}
for name,value in prior['qualifications']['dereferenced_ND121_policies'].items():
 path=L+'/audit/'+('ND121_ENGINEERING_POLICY/' if name.startswith('ANSWER') else '')+name;policies[name]=obj(path);assert policies[name]==value
clar=local(R/'delegated450_intake/COUNT_CLARIFICATION.additive.json');assert clar['quoted_source_occurrences']==4 and clar['new_records']==12
out={'kind':'delegated454_additive_exact_ND038_publication','status':'PASS_EXACT_ND038_PUBLICATION_TECHNICAL_NO_CREDIT','head':HEAD,'pr':{'url':pr['url'],'draft':pr['draft'],'state':pr['state'],'merged':pr['merged'],'head_sha':pr['head_sha']},'package_sha256':bindings[B+'/PACKAGE.json'],'package_member_count':len(package['files']),'checkpoint_sha256':bindings[L+'/LANE_CHECKPOINT_018.json'],'nd_checkpoint':nd,'snapshot_sha256':FINAL,'full74_replay_binding':'Preliminary own full74 replay binds exact same snapshot/proposal bytes now verified committed; replay not redundantly repeated.','export_payloads':161,'copied_intakes_verified':copied,'qualification':'ND437 is source-only technical validation of frozen reader annotations, not a new independent blind semantic reading. ND442 preserves exact initial comparison findings. ND450 checks bounded P1 repair mechanically; same-comparator P1 closure only. Four quoted occurrences are represented by12 new records. Reader R1-R4, unresolved U1-U3, granularity G1 and source/continuation uncertainty remain; no full-history semantic certification, scholarly completeness, task eligibility or admission.','dereferenced_ND121':policies,'count_clarification_publication_boundary':'Original450 counts and committed038 authority explicitly say4 occurrences/12 records; PR body says four repeated quotation occurrences. Exact local COUNT_CLARIFICATION additive files are separately frozen and bound here; not present in committed450 copy and not claimed published.','local_count_clarification_sha256':sha((R/'delegated450_intake/COUNT_CLARIFICATION.additive.json').read_bytes()),'historical_labels':'Earlier UNPROMOTED and454pending labels preserved as historical statements; this additive audit completes exact publication check at6017edf6.','scope_exclusions':['TA449 addendum/status in same commit not implicitly verified','TA062','BB040','BB041','Other package semantic or publication claims'],'checkpoint_other_totals':'3439/zero delivered are checkpoint and PR reported lane totals; only ND038 package independently checked here.','preliminary_manifest_preserved':sha((O/'MANIFEST.json').read_bytes()),'reference_manifest_preserved':sha((O/'REFERENCE_PINS_MANIFEST.json').read_bytes()),'credit_awarded':0,'new_core':0,'new_effort':0,'admission':False,'canonical_writes':0}
for n,x in [('PUBLICATION.additive.json',out),('PUBLICATION_GIT_BINDINGS.json',bindings)]:
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
with (O/'PUBLICATION_MANIFEST.json').open('x',encoding='utf8') as f:json.dump({'files':{n:sha((O/n).read_bytes()) for n in ['publication.py','PUBLICATION.additive.json','PUBLICATION_GIT_BINDINGS.json','PUBLICATION_PR_REMOTE.json']},'preserves_preliminary_manifest':out['preliminary_manifest_preserved'],'preserves_reference_manifest':out['reference_manifest_preserved']},f,indent=2);f.write('\n')
print(json.dumps({'manifest':sha((O/'PUBLICATION_MANIFEST.json').read_bytes()),'git_bound_files':len(bindings),'package_members':len(package['files']),'head':HEAD,'status':out['status']}))
