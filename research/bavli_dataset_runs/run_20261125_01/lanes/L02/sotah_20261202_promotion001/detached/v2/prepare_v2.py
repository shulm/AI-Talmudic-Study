from pathlib import Path
import sys,copy
sys.path.insert(0,'research/bavli_production_v1');import runner as r
root=Path('F:/Sefaria_QA/readiness_20261202/L02_sotah/detached');out=root/'v2';job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah');J,S=r.load(job);byref={x['ref']:x for x in S.values()};p=r.read(root/'candidate_epoch4.json');orig=copy.deepcopy(p);old={x['id']:x for x in p['records']};R=p['records'];prefix='sot.d1202.'
findpath=Path('C:/Users/David/Documents/ChatGPT/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/review_lead_20261126/delegated233_comparison/findings.json');findings=r.read(findpath)
# Re-read exact affected original strings, no independent readings.
refs=['Sotah 4a:'+str(i) for i in range(14,22)]+['Sotah 4b:1','Sotah 4b:9','Sotah 4b:10','Sotah 4b:11']
for ref in refs: print(ref,byref[ref]['text'])
def ev(ref,q=None):
 s=byref[ref];q=s['text'] if q is None else q;a=s['text'].index(q);return dict(segment_id=s['id'],start_char=a,end_char=a+len(q),quote=q)
changes={prefix+k:prefix+k+'.v2' for k in ['q15','q19','q20']}
# Include every dependency and semantic scope pointer to changed IDs.
while True:
 prev=len(changes)
 for x in R:
  content=x['content'];deps=x['links']+[content.get(k) for k in ['source_id','target_id','claim_id','question_id','scope']]
  if x['id'] not in changes and any(v in changes for v in deps if isinstance(v,str)):changes[x['id']]=x['id']+'.v2'
 if len(changes)==prev:break
for x in R:
 if x['id'] in changes:
  oldid=x['id'];x['id']=changes[oldid];x['links']=[changes.get(k,k) for k in x['links']]
  for key in ['source_id','target_id','claim_id','question_id','scope']:
   if isinstance(x['content'].get(key),str):x['content'][key]=changes.get(x['content'][key],x['content'][key])
lookup={x['id']:x for x in R}
x=lookup[changes[prefix+'q15']];x['content'].update(formulation='בשיעור הזמן לקשירת נימה בידי גרדי, האם דמרחק או דמקרב?',conditions=['משך קשירת נימה בידי גרדי','שתי אפשרויות מרחק; אין הכרעה']);x['evidence']=[ev('Sotah 4a:19')];x['links']=[prefix+'c14'];x['uncertainty']=['הפעילות היא קשירת נימה בידי גרדי; מושא המרחק אינו מוכרע. שתי החלופות בתיקו.']
x=lookup[changes[prefix+'q19']];x['content'].update(formulation='בשיעור הושטת יד לסל ליטול כיכר: האם מהודק או לא, חדש או ישן, חם או קר? שאלות החומר והמרקם נמשכות ב־4b:1.',conditions=['משך הושטת יד לסל ונטילת כיכר','שלוש זוגות ראשונים מתוך חמשת זוגות אותה שאלה']);x['evidence']=[ev('Sotah 4a:21')];x['links']=[prefix+'c18'];x['uncertainty']=['הפעילות ידועה; מושא כל תואר כגון חדש/ישן אינו מוכרע. אף אחת מחמש החלופות הזוגיות לא נבחרה; תיקו בהמשך.']
x=lookup[changes[prefix+'q20']];x['content'].update(formulation='בהמשך אותה שאלת משך נטילת הכיכר מן הסל: האם חיטים או שעורים, רך או קשה?',conditions=['אותה פעילות של הושטת יד לסל ליטול כיכר','המשך למהודק/לא,חדש/ישן,חם/קר ב־4a:21','כל חמשת זוגות החלופות בתיקו']);x['evidence']=[ev('Sotah 4a:21'),ev('Sotah 4b:1')];x['links']=[prefix+'c18',changes[prefix+'q19']];x['uncertainty']=['שתי החלופות הזוגיות האחרונות ממשיכות אותה שאלה; אין פתרון לאף אחד מחמשת הזוגות. אין קביעת מושא לתארים העמומים.']
def add(k,layer,ref,content,q=None,links=None,unc=None):
 row=dict(id='sot.d1202.v2.'+k,layer=layer,evidence=[ev(ref,q)],content=content,origin='source_paraphrase',links=links or [],uncertainty=unc or []);R.append(row);return row['id']
for key,ref,name,surface,target,quote in [
('quoted_eliezer','Sotah 4a:14','רבי אליעזר','ר"א','c02','התם אמר ר"א כדי מזיגת הכוס הכא כדי חזרת דקל'),
('quoted_joshua','Sotah 4a:15','רבי יהושע','רבי יהושע','c04','התם א"ר יהושע כדי לשתותו הכא אמר כדי מזיגת הכוס'),
('quoted_ben_azzai','Sotah 4a:16','בן עזאי','בן עזאי','c07','התם אמר בן עזאי כדי לצלות ביצה הכא אמר כדי לשתותו'),
('quoted_akiva','Sotah 4a:17','רבי עקיבא','רבי עקיבא','c09','התם אמר רבי עקיבא כדי לגומעה הכא אמר כדי לצלות ביצה'),
('quoted_judah','Sotah 4a:18','רבי יהודה בן בתירא','רבי יהודה בן בתירא','c12','התם א"ר יהודה בן בתירא כדי לגמוע שלש ביצים זו אחר זו הכא אמר כדי לגומעה'),
('akiva_relative','Sotah 4a:18','רבי עקיבא','רבי עקיבא','c13','לדבריו דרבי עקיבא קאמר דקאמר משערין בצליאה ובגמיעה')]:
 add(key,'attributions',ref,dict(surface=surface,role='quoted_authority',candidates=[name],scope=prefix+target+'; named reported measure or addressed prior view only; anonymous harmonizing voice preserved',transmission_chain=[]),quote,[prefix+target],['At 4a:14 expansion Eliezer is supported by explicit רבי אליעזר in preceding4a:11; not applied to distinct ר"א בן ירמיה.'] if key=='quoted_eliezer' else [])
quote='דכתיב בה (משלי ג, טו) יקרה היא מפנינים מכהן גדול שנכנס לפני ולפנים';ref='Sotah 4b:9'
u=add('torah_warrant_u','utterances',ref,dict(textual_voice='רבא',discourse_role='scriptural warrant within replacement interpretation',composition='atomic'),quote,[prefix+'u41'])
c=add('torah_warrant_c','claims',ref,dict(proposition='התורה מתוארת יקרה מפנינים, ונדרשת כיקרה מכהן גדול הנכנס לפני ולפנים; זהו הבסיס לקריאת נפש יקרה גם בלומד תורה.',conditions=['דרשת יקרה בהקשר התורה','טענת אפילו למד תורה'],scope='Scriptural warrant in Rava replacement reading, not a new practical ruling',assertion_mode='asserted'),quote,[u,prefix+'c41'])
add('torah_warrant_a','attributions',ref,dict(surface='רבא',role='speaker',candidates=['רבא'],scope=c,transmission_chain=[]),quote,[c],['Within explicit אלא אמר רבא discourse; no separate new authority invented.'])
add('torah_warrant_p','positions',ref,dict(holder_candidates=['רבא'],claim_id=c,question_id=None,conditions=['Scriptural explanation of Torah value in this interpretation'],local_status='Warrant supporting even-Torah-learner exception; not an independent practical ruling'),quote,[c])
add('torah_warrant_support','edges',ref,dict(source_id=c,target_id=prefix+'c41',relation='support',explicitness='source_explicit'),quote,[c,prefix+'c41'])
add('own_transmitted_distinction','edges','Sotah 4b:11',dict(source_id=prefix+'c44',target_id=prefix+'c42',relation='distinction',explicitness='source_explicit'),'ורבי יוחנן דידיה אמר כאילו כפר בעיקר',[prefix+'c44',prefix+'c42'],['Own saying versus transmission, not disagreement, retraction or mutually exclusive conclusions.'])
R[-1]['evidence'].insert(0,ev('Sotah 4b:10','א"ר יוחנן משום ר"ש בן יוחי'))
# Recompute only this draft's exact20 cells; preserve completed core denominator.
obs=r.read(root/'exact_cell_observations_epoch4.json');oldobs=copy.deepcopy(obs);fixnotes={
'Sotah 4a:19':'P01: question now names tying a weaver thread; distance referent remains unresolved; no unsupported abbreviation expansion.',
'Sotah 4a:21':'P01: question identifies reaching into basket for loaf; first three of five alternative pairs remain unresolved.',
'Sotah 4b:1':'P01: same loaf activity and preceding three pairs linked; wheat/barley and soft/hard complete five unresolved pairs.',
'Sotah 4a:14':'P02: named reported Eliezer scope added; anonymous harmonization unchanged.',
'Sotah 4a:15':'P02: named reported Joshua scope added; accepted conditional reason for rejecting equality unchanged.',
'Sotah 4a:16':'P02: named reported Ben Azzai scope added; anonymous equation remains anonymous.',
'Sotah 4a:17':'P02: named reported Akiva scope added; accepted conditional reason for rejecting equality unchanged.',
'Sotah 4a:18':'P02: reported Judah measure and Akiva-relative addressed view separately attributed; anonymous interpretation unchanged.',
'Sotah 4b:9':'P03: atomic Torah-value/inner-sanctuary warrant and supporting edge added; both objections and even-Torah exception unchanged.',
'Sotah 4b:10':'P04: explicit own/transmitted distinction evidence includes preceding reported Shimon ben Yohai statement.',
'Sotah 4b:11':'P04: c44 own saying distinguishes c42 transmitted saying, without asserted disagreement.'}
for cell in p['coverage']:
 sid=cell['segment_id'];layer=cell['layer'];items=[x for x in R if (layer=='reconciliation' or x['layer']==layer) and any(e['segment_id']==sid for e in x['evidence'])];cell['record_ids']=[x['id'] for x in items];cell['extraction_result']='records_found' if items else 'none_found_after_pass'
 ref=S[sid]['ref'];cell['rationale']+=' '+fixnotes.get(ref,'Unchanged source interpretation; v2 exact dependency/coverage reconciliation.')
for cell in obs['cells']:
 corresponding=next(x for x in p['coverage'] if x['segment_id']==cell['segment_id'] and x['layer']==cell['layer']);cell['produced_record_ids']=corresponding['record_ids'];cell['observed_result']=corresponding['extraction_result'];cell['observation']=corresponding['rationale'];cell['uncertainty']=[u for x in R if x['id'] in cell['produced_record_ids'] for u in x['uncertainty']]
# Frozen v1 is not accepted state; native supersedes cannot point into unaccepted draft.
# The draft lineage below replaces only dependency closure. All base rows remain byte-equivalent.
bh='91eb70119c85ce79a7db46b31fc6eea59519398cf0da6e6502dcfc959a4585b8';assert r.read(job/'OWNER.json')==dict(owner='/root/sanhedrin',epoch=4);assert r.read(job/'CURRENT.json')['snapshot_sha256']==bh;base=r.read(job/'snapshots'/(bh+'.json'));assert r.sha(r.encoded(base))==bh
state=r.empty()
for h in base['proposals']:
 path=job/'proposals'/(h+'.json');assert r.sha(path.read_bytes())==h;previous=state['proposals'];state=r.validate_apply(state,r.read(path),S,J);state['proposals']=previous+[h]
assert r.encoded(state)==r.encoded(base)
newhash=r.sha(r.encoded(p));pred=r.validate_apply(base,p,S,J);pred['proposals']=base['proposals']+[newhash]
assert len(p['coverage'])==160 and len({(x['segment_id'],x['layer']) for x in p['coverage']})==160
assert all(n==121 for n in r.report(pred,S)['completed_by_layer'].values());obs['candidate_sha256']=newhash
unchanged=[x['id'] for x in orig['records'] if x['id'] not in changes];newmap={x['id']:x for x in R};assert all(r.encoded(old[x])==r.encoded(newmap[x]) for x in unchanged)
lineage=dict(old_candidate_sha256=r.sha(r.encoded(orig)),new_candidate_sha256=newhash,changed_draft_ids=changes,unchanged_draft_ids=unchanged,new_additions=[x['id'] for x in R if x['id'] not in old and x['id'] not in changes.values()],policy='Unaccepted v1 immutable externally; changed draft IDs use v2 IDs with dependent closure. No native supersedes to unaccepted records. Base preserved; hypothetical chain base+v2 only.',findings_sha256=r.sha(findpath.read_bytes()),producer_repairs=['S233-P01','S233-P02','S233-P03','S233-P04'],reader_errors_not_copied=['S233-R02','S233-R03'])
for name,obj in [('candidate_epoch4_v2.json',p),('predicted_snapshot_v2.json',pred),('exact_cell_observations_v2.json',obs),('draft_lineage.json',lineage)]:r.immutable(out/name,r.encoded(obj))
assert r.read(job/'CURRENT.json')['snapshot_sha256']==bh;assert r.read(job/'OWNER.json')==dict(owner='/root/sanhedrin',epoch=4)
receipt=dict(status='DETACHED_V2_NOT_PROMOTED',base_snapshot_sha256=bh,owner=dict(owner='/root/sanhedrin',epoch=4),candidate_sha256=newhash,predicted_snapshot_sha256=r.sha(r.encoded(pred)),observations_sha256=r.sha(r.encoded(obs)),lineage_sha256=r.sha(r.encoded(lineage)),records=len(R),unchanged_v1_records=len(unchanged),revised_v1_records=len(changes),added_records=len(lineage['new_additions']),exact_cells=160,core_count=20,validation='PASS full base replay/in-memory native application/source evidence/dependency closure',canonical_unchanged=True,promotion_authorized=False,eligibility=False,review_exposure='Only bounded delegated233 findings read; no source-only readings or other comparison artifacts opened.',files={x.name:r.sha(x.read_bytes()) for x in out.iterdir() if x.is_file() and x.name!='V2_RECEIPT.json'})
r.immutable(out/'V2_RECEIPT.json',r.encoded(receipt));print('RESULT',receipt['candidate_sha256'],receipt['predicted_snapshot_sha256'],receipt['observations_sha256'],r.sha((out/'V2_RECEIPT.json').read_bytes()));print('COUNTS',len(R),len(unchanged),len(changes),len(lineage['new_additions']))
