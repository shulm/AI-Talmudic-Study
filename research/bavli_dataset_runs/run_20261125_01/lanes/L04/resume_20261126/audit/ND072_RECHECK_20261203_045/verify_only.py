"""Same-comparator P1 recheck. Default read-only; --freeze exclusive-writes receipts after all checks."""
from pathlib import Path
import json,hashlib,sys,subprocess,copy,datetime
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;C=O.parent
ROOT=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study')
L=ROOT/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126'
P=L/'nedarim/detached_20261203_072';OLD=L/'nedarim/detached_20261203_071'
def rd(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def enc(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def exclusive(n,b):
 with (O/n).open('xb') as f:f.write(b)
SPECS=[
 ('abaye','64b:2','לאביי דאמר אם כן אין נדרים ניתרין','אביי','fitabaye','abaye','The embedded explanation belongs to Abaye; the already-insolent application remains anonymous.'),
 ('rava','64b:3','לרבא דאמר אם כן אין נדרים נשאלין לחכם','רבא','ravawhy','rava','The quoted no-consultation explanation belongs to Rava; the challenge and following exception reply remain anonymous.'),
 ('huna','65b:1','לרב הונא דאמר נעשה כתולה נדרו בדבר','רב הונא','hunafit','huna','The contingent-vow explanation belongs to Rav Huna; the comparison of the two teachings remains anonymous.'),
 ('yohanan','65b:1',"לר' יוחנן דאמר כבר מת וכבר עשה תשובה",'רבי יוחנן','duplicate','yohanan','The already-dead/already-repented explanation belongs to Rabbi Yohanan; the redundancy challenge and unresolved קשיא do not become his speech.')]
assert sys.argv[1:] in [[],['--verify-only'],['--freeze']]
pins=rd(C/'INPUT_PINS.json')
assert sha(C/'MANIFEST.json')=='889954dfeeb96c4590b459a58859c077f7b437a4e0f4c1b540ab30fa7896c73c'
pins[str(C/'MANIFEST.json')]=sha(C/'MANIFEST.json')
for n,h in rd(C/'MANIFEST.json')['files'].items():pins[str(C/n)]=h
pins[str(P/'FREEZE_072.json')]='562ce02d1eef81829ef172022b395ec7086c5772028189ca0c3e18f51663237f'
for n,h in rd(P/'FREEZE_072.json')['files'].items():pins[str(P/n)]=h
assert sha(P/'proposal_072.json')=='908e5ceeadb58fa94f2f51de3e250b1c4c6d98dba5206953c6727e0bc18d8daa'
for n,h in pins.items():assert sha(Path(n))==h,n
before={n:(sha(Path(n)),Path(n).stat().st_mtime_ns) for n in pins}
p=rd(P/'proposal_072.json');old=rd(OLD/'proposal_071b.json')
oldrows={x['id']:x for x in old['records']};newrows={x['id']:x for x in p['records']}
replaced={x['supersedes']:x['id'] for x in p['records'] if x.get('supersedes')}
added=[x for x in p['records'] if not x.get('supersedes')]
assert len(replaced)==21 and len(added)==12 and len(p['records'])==33
# Independently compute the exact dependency closure from four outer utterances.
expected={'nd.r071.'+x[4]+'.u' for x in SPECS}
def refs(row):
 return set(row['links'])|{row['content'][k] for k in ['scope','claim_id','question_id','source_id','target_id'] if isinstance(row['content'].get(k),str) and row['content'][k].startswith('nd.')}
while True:
 expanded=expected|{x['id'] for x in oldrows.values() if refs(x)&expected}
 if expanded==expected:break
 expected=expanded
assert set(replaced)==expected
assert all(replaced[x]==x.replace('nd.r071.','nd.r072.',1) for x in replaced)
def remap(x):
 if isinstance(x,str):return replaced.get(x,x)
 if isinstance(x,list):return [remap(y) for y in x]
 if isinstance(x,dict):return {k:remap(v) for k,v in x.items()}
 return x
deltas=[]
for oldid,newid in replaced.items():
 a=oldrows[oldid];b=newrows[newid];e=remap(a);e['supersedes']=oldid
 if a['layer']=='utterances':
  key=next(x[0] for x in SPECS if oldid=='nd.r071.'+x[4]+'.u')
  e['content']['composition']='composite';e['links'].append('nd.r072.quoted_'+key+'.u')
 assert b==e,(oldid,'unexpected field delta')
 deltas.append(dict(old=a,new=b,allowed_changes='ID and dependency remap; outer utterance composition and scoped quote link only' if a['layer']=='utterances' else 'ID and dependency remap only'))
scope=rd(C/'SOURCE_BOUNDARIES.json');segments={x['id']:x for x in scope['core']};byref={x['ref']:x for x in scope['core']}
sourcepath=next(Path(n) for n in pins if n.endswith('Wikisource Talmud Bavli.json'));source=rd(sourcepath)
assessments=[]
for key,ref,quote,authority,outer,target,note in SPECS:
 s=byref['Nedarim '+ref];text=source['text'][s['source_index'][0]][s['source_index'][1]];assert text==s['text'] and text.count(quote)==1
 start=text.index(quote);ev=dict(segment_id=s['id'],start_char=start,end_char=start+len(quote),quote=quote)
 stem='nd.r072.quoted_'+key;u=newrows[stem+'.u'];a=newrows[stem+'.a'];edge=newrows[stem+'.quotation'];out=newrows['nd.r072.'+outer+'.u']
 for row in [u,a,edge]:assert row['evidence']==[ev] and not row['uncertainty'] and row['origin']=='source_paraphrase'
 assert u['content']['textual_voice']==authority and u['content']['discourse_role']=='embedded repeated quotation within anonymous application or question'
 assert a['content']['candidates']==[authority] and a['content']['scope']==u['id'] and a['content']['role']=='quoted_authority' and a['links']==[u['id']]
 assert edge['content']==dict(explicitness='source_explicit',relation='quotation',source_id=u['id'],target_id='nd.r071.'+target+'.c')
 assert edge['links']==[u['id'],'nd.r071.'+target+'.c']
 assert out['content']['textual_voice']=='anonymous discussion' and out['evidence'][0]['start_char']<=start<start+len(quote)<=out['evidence'][0]['end_char']
 assessments.append(dict(ref=s['ref'],source_text=text,evidence=ev,quotation=u,attribution=a,quotation_relation=edge,outer=out,retained_original_claim=oldrows['nd.r071.'+target+'.c'],assessment=note,result='P1 occurrence repaired; no expanded speaker scope',unique_topic_increment=0))
assert {x['id'] for x in added}=={'nd.r072.quoted_'+s[0]+end for s in SPECS for end in ['.u','.a','.quotation']}
# Every revised coverage cell is exact old inventory remapped plus appropriate new quote records.
oldcells={(x['segment_id'],x['layer']):x for x in old['coverage']}
affected={a['evidence']['segment_id'] for a in assessments};cd=[]
assert len(p['coverage'])==24 and {(c['segment_id'],c['layer']) for c in p['coverage']}=={(sid,l) for sid in affected for l in ['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']}
for c in p['coverage']:
 a=oldcells[(c['segment_id'],c['layer'])]
 ids=[replaced.get(x,x) for x in a['record_ids']]+[x['id'] for x in added if x['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in x['evidence'])]
 assert len(c['record_ids'])==len(set(c['record_ids'])) and set(c['record_ids'])==set(ids)
 assert c['rationale'].startswith(a['rationale']) and 'Other comparison uncertainties remain unresolved.' in c['rationale']
 assert c['extraction_state']==a['extraction_state'] and c['extraction_result']==a['extraction_result']
 cd.append(dict(old=a,new=c))
assert p['open_tails']==old['open_tails']==[]
# Native full historical replay and exact candidate validation; no shell redirection.
run=subprocess.run([sys.executable,'-B','-X','utf8',str(P/'verify_072.py'),'--verify-only'],capture_output=True,check=True,encoding='utf-8')
native=json.loads(run.stdout);assert native==rd(P/'VALIDATION_072.json')
assert native['candidate_snapshot_sha256']=='b6957f499debcf2b7cab2ed75f47e7881217a0b19fd5f89a9037ad885733a7a1'
assert native['native_historical_proposals']==72 and native['native_ordered_detached_proposals']==2
for n,h in pins.items():assert (sha(Path(n)),Path(n).stat().st_mtime_ns)==before[n],n
assessment=dict(status='P1_REPAIRED_EXACT072_SAME_COMPARATOR_BOUNDED_RECHECK',occurrences=assessments,original_verdict_preserved=True,remaining_findings=['R1','R2','R3','R4','U1','U2','U3','G1'],new_core_credit=0,no_scholarly_certification=True,admission=False,ml_eligible=False)
delta=dict(new_records=added,supersessions=deltas,coverage=cd,exact_dependency_closure=sorted(expected),unintended_record_or_content_changes=False,unintended_attribution_expansion=False,question_status_values_unchanged=True,source_conditions_and_unresolved_outcome_preserved=True)
validation=dict(status='PASS_NATIVE_AND_BOUNDED_SOURCE_RECHECK',native=native,input_pins=len(pins),input_hashes_and_mtimes_unchanged=True,independent_dependency_closure=True,exact_field_diff=True,occurrences=4,new_records=12,dependency_supersessions=21,updated_cells=24,affected_segments=3,new_core_credit=0,admission=False,ml_eligible=False)
artifacts={'INPUT_PINS.json':pins,'SOURCE_ASSESSMENT.json':assessment,'EXACT_DELTA.json':delta,'VALIDATION.json':validation}
if '--freeze' in sys.argv:
 for n,x in artifacts.items():exclusive(n,enc(x))
 names=list(artifacts)+['verify_only.py','REPORT.md']
 manifest=dict(files={n:sha(O/n) for n in names},excluded=['cache directories','transient views'],original_comparison_manifest_sha256=sha(C/'MANIFEST.json'),status=assessment['status'])
 exclusive('MANIFEST.json',enc(manifest))
 receipt=dict(completed_utc=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC'),manifest_sha256=sha(O/'MANIFEST.json'),proposal_sha256=sha(P/'proposal_072.json'),candidate_snapshot_sha256=native['candidate_snapshot_sha256'],status=assessment['status'],new_core_credit=0,admission=False,ml_eligible=False)
 exclusive('FINAL_RECEIPT.json',enc(receipt))
else:
 for n,x in artifacts.items():assert (O/n).read_bytes()==enc(x),n
 for n,h in rd(O/'MANIFEST.json')['files'].items():assert sha(O/n)==h,n
 assert rd(O/'FINAL_RECEIPT.json')['manifest_sha256']==sha(O/'MANIFEST.json')
print(json.dumps(dict(status=assessment['status'],native_replay='72 -> 071b -> 072 PASS',occurrences=4,dependency_supersessions=21,updated_cells=24,manifest_sha256=sha(O/'MANIFEST.json'),receipt_sha256=sha(O/'FINAL_RECEIPT.json'),new_core_credit=0,admission=False),ensure_ascii=False))
