import sys,json,copy
from pathlib import Path
OUT=Path(__file__).parent;ROOT=OUT
while not (ROOT/'research/bavli_production_v1/runner.py').exists():ROOT=ROOT.parent
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'));import runner
J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_rosh_hashanah');BASE='85052d7ae9cd0a063765ac9901879eefa9d8007554035778c5f0c635587ecf11';REVIEW=OUT.parent.parent/'rh_next20_017_review_20261127/comparison'
job,segs=runner.load(J);runner.authorize(J,'L03/rosh_hashanah',3);state=runner.current(J);assert runner.sha(runner.encoded(state))==BASE
old={r['id']:r for r in state['records']};S={s['ref']:s for s in segs.values()}
p={k:job[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256']};p.update(owner='L03/rosh_hashanah',epoch=3,execution={'route':'interactive_agent','agent_id':'/root/rosh_hashanah','model_id':None},records=[],coverage=[],open_tails=state['open_tails'])
P='rh.e3.b017.';mapping={};changes={}
def revision(k):
 a=P+k;r=copy.deepcopy(old[a]);r['id']=P+'fix1.'+k;r['supersedes']=a
 for f in ['review_state','release_state','ml_eligible']:r.pop(f,None)
 mapping[a]=r['id'];changes[a]=r;return r
spec={
'frame1':('אמר ריב"ל','speaker',['Rabbi Yehoshua ben Levi'],[],['Conventional expansion of printed ריב"ל; abbreviation itself is the source surface.']),
'ybl':('ריב"ל','speaker',['Rabbi Yehoshua ben Levi'],[],['Conventional expansion of printed ריב"ל; no full name printed in this occurrence.']),
'frame3':("דברי ר' יהודה",'quoted_authority',['Rabbi Yehudah'],[],[]),
'frame4':('רבי אליעזר בן יעקב אומר','quoted_authority',['Rabbi Eliezer ben Yaakov'],[],[]),
'frame8':('תנן התם','anonymous',[],[],['Quoted Mishnah is a textual frame, not a named speaker.']),
'frame10':('אמר רב אסי א"ר יוחנן','transmitter',['Rav Asi','Rabbi Yohanan'],['Rav Asi','Rabbi Yohanan'],['Separate yosi_variant attribution preserves alternate report; not appended to this chain.']),
'frame11':('אלא לומר לך','anonymous',[],[],['Exposition continues prior report; no new explicit named speaker in this segment.']),
'frame12':("אמר ליה ר' זירא לרב אסי",'speaker',['Rabbi Zeira'],[],['Rav Asi is addressee.']),
'frame13':('ודלמא','speaker',['Rabbi Zeira'],[],['Speaker carried from explicit address in12b13 across folio; not a new printed name.']),
'frame16':("א\"ל ר' ירמיה לר' זירא",'speaker',['Rabbi Yirmeyah','Rabbi Zeira'],[],['Yirmeyah asks; Zeira is addressee and answers at following א״ל in same segment. Candidates represent separately scoped turns, not uncertain identity.']),
'frame17':('בארבעים סאה','speaker',['Rabbi Zeira'],[],['Reply continuation from13a4; no explicit fresh speaker name.']),
'frame18':('שלשה על שלשה','speaker',['Rabbi Zeira'],[],['Reply continuation from13a4; no explicit fresh speaker name.']),
'frame19':('הדר א"ר ירמיה','speaker',['Rabbi Yirmeyah'],[],['Yirmeyah retracts then reports colleagues asking Kahana; those colleagues separately attributed.'])}
for k,(surface,role,candidates,chain,unc) in spec.items():
 r=revision(k);r['content'].update(surface=surface,role=role,candidates=candidates,transmission_chain=chain);r['uncertainty']=unc
r=revision('one_first');r['content'].update(source_id=P+'first_continuity',target_id=P+'third_first',relation='support');r['links']=[P+'first_continuity',P+'third_first'];r['evidence']=[]
for ref in ['Rosh Hashanah 12b:2','Rosh Hashanah 12b:3']:
 s=S[ref];r['evidence'].append(dict(segment_id=s['id'],start_char=0,end_char=len(s['text']),quote=s['text']))
def swap(v):
 if isinstance(v,str):return mapping.get(v,v)
 if isinstance(v,list):return [swap(x) for x in v]
 if isinstance(v,dict):return {k:swap(x) for k,x in v.items()}
 return v
# Every active dependent reference receives an immutable successor if necessary.
while True:
 found=False
 for a,r0 in old.items():
  if r0['release_state']!='valid' or a in changes:continue
  if swap([r0['content'],r0.get('links',[])])!=[r0['content'],r0.get('links',[])]:revision(a.removeprefix(P));found=True
 if not found:break
for a,r in changes.items():r['content']=swap(r['content']);r['links']=swap(r.get('links',[]));p['records'].append(r)
for c in state['coverage']:
 if any(x in mapping for x in c['record_ids']):
  c=copy.deepcopy(c);c.pop('proposal_execution',None);c['record_ids']=swap(c['record_ids']);c['rationale']+=' RH017 targeted review: attribution surfaces/roles/persons corrected and first-tithe continuity support grounded in inheritance proof; no coverage growth.';p['coverage'].append(c)
assert runner.sha((REVIEW/'FINDINGS.json').read_bytes())=='eae6eab5806c3b85bbda7693959702846ed4b07002a9f8a0410077dbb85cd439'
runner.validate_apply(state,p,segs,job);runner.immutable(OUT/'PROPOSAL.json',runner.encoded(p));runner.immutable(OUT/'PROMOTION.json',runner.encoded(runner.submit(J,OUT/'PROPOSAL.json','L03/rosh_hashanah',3)))
r=runner.replay(J);assert r['completed_by_layer']=={k:302 for k in runner.LAYERS};runner.immutable(OUT/'REPLAY.json',runner.encoded(r));ep=J/'exports/correction_017_20261127';runner.immutable(OUT/'EXPORT.json',runner.encoded(runner.export(J,ep)))
response={'status':'TARGETED_CORRECTION_PENDING_INDEPENDENT_RECHECK','snapshot_sha256':r['snapshot_sha256'],'proposal_sha256':runner.sha((OUT/'PROPOSAL.json').read_bytes()),'base_snapshot_sha256':BASE,'finding_sha256':runner.sha((REVIEW/'FINDINGS.json').read_bytes()),'dispositions':{'RH017_01':'13 attribution revisions preserve raw surfaces, actual people, anonymous frames, explicit chain/alternative separation, inherited-turn qualifications and conventional ריב״ל expansion caveat.','RH017_02':'First-continuity→third-first source-explicit support with12b2–3 evidence; original continuity derivation retained.'},'mapping':mapping,'new_rows':len(p['records']),'superseded_rows':len(p['records']),'coverage_cells_refreshed':len(p['coverage']),'completed_by_layer':r['completed_by_layer'],'remaining_per_layer':723,'next_ref':'Rosh Hashanah13a:8','next_source_index':[24,7],'open_tails':state['open_tails'],'source_sha256':job['source_sha256'],'export_path':str(ep),'export_manifest_sha256':runner.sha((ep/'manifest.json').read_bytes()),'independent_review_seen':True,'independent_acceptance_pending':True,'ml_eligible':False,'all_demanding_tasks':False,'tractate_delivered':False,'resume':'Exact correction recheck; next production under coordinator instructions at13a8, reuse context through13b2 and preserve withdrawn initial harvest proof. No additional cores.'}
runner.immutable(OUT/'RESPONSE.json',runner.encoded(response));runner.immutable(OUT/'RESUME.md',(response['resume']+'\nSnapshot '+r['snapshot_sha256']+'; proposal '+response['proposal_sha256']+'\n302/1025 per layer unchanged,723remain. OwnerL03/rosh_hashanah epoch3. Export '+str(ep)+'\n').encode());m={f.name:runner.sha(f.read_bytes()) for f in OUT.iterdir() if f.is_file() and f.name!='MANIFEST.json'};runner.immutable(OUT/'MANIFEST.json',runner.encoded(m));print(json.dumps({'snapshot':r['snapshot_sha256'],'proposal':response['proposal_sha256'],'response':m['RESPONSE.json'],'manifest':runner.sha((OUT/'MANIFEST.json').read_bytes()),'rows':len(p['records']),'coverage_cells':len(p['coverage'])}))
