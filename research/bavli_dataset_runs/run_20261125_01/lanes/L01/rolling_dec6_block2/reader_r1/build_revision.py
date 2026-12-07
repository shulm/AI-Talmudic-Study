import json,hashlib,copy,datetime,importlib.util
from pathlib import Path
root=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L01/rolling_dec6_block2')
out=root/'reader_r1'; oldp=root/'reader/INDEPENDENT_PROPOSAL.json'
base=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1')
sourcep=Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Kodashim/Bekhorot/Hebrew/Wikisource Talmud Bavli.json')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
old=load(oldp); p=copy.deepcopy(old); records={r['id']:r for r in p['records']}; edits={}
def change(rid,reason,**content):
 records[rid]['content'].update(content); edits.setdefault(rid,[]).append(reason)
def clone(oldid,newid,reason,**content):
 r=copy.deepcopy(records[oldid]);r['id']=newid;r['content'].update(content);p['records'].append(r);records[newid]=r;edits[newid]=[reason];return r
# F03: rejected antecedent distinct from a valid implication.
newclaim='br2.claims.067'
r=clone('br2.claims.045',newclaim,'F03: explicit rejected equal-division interpretation',proposition='משמנין ביניהן פירושו חלוקה שווה בין הכהן ובעל הבית',conditions=[],assertion_mode='rejected')
r['evidence'][0]['quote']='משמנין ביניהן דכי הדדי פליגי';e=r['evidence'][0]; t=next(x['evidence'][0]['quote'] for x in p['records'] if x['id']=='br2.edges.023');e['start_char']=t.index(e['quote']);e['end_char']=e['start_char']+len(e['quote'])
r=clone('br2.positions.045','br2.positions.067','F03: rejected reading, not rejected conditional',holder_candidates=['פירוש מוצע לדברי רבי עקיבא, שנדחה בידי רבי יוחנן'],claim_id=newclaim,conditions=[],local_status='rejected interpretation; conditional consequence remains valid');r['links']=[newclaim];r['evidence']=copy.deepcopy(records[newclaim]['evidence'])
r=clone('br2.utterances.045','br2.utterances.067','F03: interpretive hypothesis voiced within רבי יוחנן argument',textual_voice='רבי יוחנן — מציג פירוש היפותטי לדחייה',discourse_role='rejected interpretation');r['links']=[newclaim];r['evidence']=copy.deepcopy(records[newclaim]['evidence'])
change('br2.edges.023','F03: burden-of-proof counterexample targets equal-division reading, not valid conditional',target_id=newclaim);records['br2.edges.023']['links']=['br2.claims.044',newclaim]
change('br2.claims.045','F03: make valid conditional status explicit',conditions=['אילו משמנין היה פירושו חלוקה שווה'],assertion_mode='conditional')
change('br2.positions.045','F03: conditional remains valid; antecedent rejected separately',conditions=['אילו משמנין היה פירושו חלוקה שווה'],local_status='valid conditional; antecedent rejected by contrary ruling')
r=clone('br2.edges.023','br2.edges.042','F03: conditional supplies inferential warrant for rejecting antecedent',source_id='br2.claims.045',target_id=newclaim,relation='objection');r['links']=['br2.claims.045',newclaim];r['content']['explicitness']='editorial_reconstruction';r['origin']='editorial_inference'
# F04 occurrence-level consequence.
change('br2.claims.025','F04: explicit כל שכן בידי אדם retained at this occurrence',proposition='רבי אליעזר סובר כרבי יוסי הגלילי: אפשר לצמצם בידי שמים, וכל שכן בידי אדם')
change('br2.positions.025','F04: position includes human-agency consequence via revised claim',local_status='reconciled: אפשר לצמצם בידי שמים וכל שכן בידי אדם; אינו מכריע את דעת החכמים')
# F05 actual interpreting voice, separate from the holder unchanged in positions.
for num in [13,14,65]:
 change(f'br2.utterances.{num:03}','F05: דבי רבי ינאי interpret named holders',textual_voice='דבי רבי ינאי — מפרשים את עמדת בעל הדעה')
for num in [23,25,28,29,31,32,33,38,40,63,64]:
 change(f'br2.utterances.{num:03}','F05: anonymous Gemara reconstructs/explains named holder',textual_voice='סתם הגמרא — פירוש או היסק בדעת בעל הדעה')
change('br2.utterances.048','F05: quoted anonymous Mishnah identified as Meir, not direct Meir speech',textual_voice='סתם המשנה המצוטט בגמרא; הגמרא מזהה את החיוב כרבי מאיר')
for num in [43,44]: change(f'br2.utterances.{num:03}','F05: distinguish Yohanan quoting Mishnah from quoted holder',textual_voice='רבי יוחנן — מצטט את הסיפא בשם בעל הדעה')
for num in [47,51,52]: change(f'br2.utterances.{num:03}','F05: Yohanan articulates imagined litigant argument',textual_voice='רבי יוחנן — משחזר טענת בעל הדין')
# F06 wording now states rejected alternatives, not rejected reports of rejection.
change('br2.claims.055','F06: alternative itself is rejected',proposition='רבי יוסי פוטר גם כשאין חליפין ביד כהן, מפני שחיוב מתנות עלול להביא לגיזה ועבודה',conditions=['השערת טעם רבי יוסי','אין חליפין ביד כהן'],assertion_mode='rejected')
change('br2.positions.055','F06: local rejection applies to proposed generalization',conditions=['השערת טעם רבי יוסי','אין חליפין ביד כהן'],local_status='rejected anonymous reconstruction of broader Yose exemption')
change('br2.utterances.055','F06: voice proposes and dismisses alternative',discourse_role='הצעת טעם והרחבת פטור הנדחים בקא משמע לן')
change('br2.claims.058','F06: alternative itself is rejected',proposition='רבי מאיר מחייב מתנות גם בספק מעשר כדי שלא תשתכח תורת מתנות',conditions=['השערת טעם רבי מאיר','ספק מעשר'],assertion_mode='rejected')
change('br2.positions.058','F06: local rejection applies to proposed generalization',conditions=['השערת טעם רבי מאיר','ספק מעשר'],local_status='rejected anonymous reconstruction of broader Meir liability')
change('br2.utterances.058','F06: voice proposes and dismisses alternative',discourse_role='הצעת טעם והרחבת חיוב הנדחים בקא משמע לן')
# Correct the scope description in holder attributions for the rejected proposed interpretations.
for suffix,holder in [('061','רבי יוסי'),('064','רבי מאיר')]:
 change('br2.attributions.'+suffix,'F06: anonymous proposal of named authority rationale, not his accepted position',scope=records['br2.attributions.'+suffix]['content']['scope'])
 records['br2.attributions.'+suffix]['uncertainty']=['הייחוס לבעל הדעה הוא השערת סתם הגמרא שנדחתה, לא עמדה סופית שלו.']
# New namespace throughout: external lineage avoids dangling supersedes in a standalone empty-graph validation.
ids={r['id']:r['id'].replace('br2.','br2r1.',1) for r in p['records']}
def remap(x):
 if isinstance(x,str):return ids.get(x,x)
 if isinstance(x,list):return [remap(v) for v in x]
 if isinstance(x,dict):return {k:remap(v) for k,v in x.items()}
 return x
p=remap(p)
p['owner']='postcomparison_reader_L01_Bekhorot_block2_r1'
for c in p['coverage']:
 c['record_ids']=[r['id'] for r in p['records'] if (c['layer']=='reconciliation' or r['layer']==c['layer']) and any(e['segment_id']==c['segment_id'] for e in r['evidence'])]
 c['extraction_result']='records_found' if c['record_ids'] else 'none_found_after_pass'
 if c['segment_id']=='seg_7f57b763f0cdf7afc53a':c['rationale']+=' תיקון F03: פירוש חלוקה שווה נדחה בנפרד מן התנאי התקף; קושיית הסיפא מכוונת לפירוש.'
 if c['segment_id']=='seg_1b3b9bc554b0a88f68cb':c['rationale']+=' תיקון F04: נשמר כל שכן בידי אדם בהופעה זו עצמה.'
# reconstruct inventory from original source and validate standalone empty graph.
s=load(sourcep);rows={}
for i,page in enumerate(s['text']):
 for j,t in enumerate(page):
  sid='seg_'+hashlib.sha256('|'.join(['Bekhorot',s['versionTitle'],str(i),str(j)]).encode()).hexdigest()[:20]
  rows[sid]=dict(id=sid,ref=f'Bekhorot {i//2+1}{"a" if i%2==0 else "b"}:{j+1}',source_index=[i,j],text=t,text_sha256=hashlib.sha256(t.encode()).hexdigest())
assert sha(sourcep)==p['source_sha256']
spec=importlib.util.spec_from_file_location('native',base/'runner.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
mod.validate_apply(mod.empty(),p,rows,p)
assert len(p['coverage'])==160
enc=lambda x:(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
write=lambda name,x:(out/name).write_bytes(enc(x))
write('PROPOSAL.json',p)
lineage=[]
for oldid,newid in ids.items():
 lineage.append(dict(old_record_id=oldid if oldid in {r['id'] for r in old['records']} else None,new_record_id=newid,change='semantic_correction' if oldid in edits else 'reissued_with_reference_remap',justification=edits.get(oldid,['No semantic change; standalone namespace and dependency reference remap']),derived_from='br2.claims.045' if oldid in ['br2.claims.067','br2.positions.067','br2.utterances.067'] else None))
write('LINEAGE.json',dict(original_sha256=sha(oldp),new_sha256=sha(out/'PROPOSAL.json'),supersedes_policy='External explicit lineage; no supersedes foreign keys because graph validates standalone against empty state.',records=lineage,findings_accepted=['F03','F04','F05','F06'],disagreements=[]))
write('VALIDATION.json',dict(status='PASS',records=len(p['records']),coverage_cells=160,context_coverage_cells=0,open_tails=p['open_tails'],native_runner_sha256=sha(base/'runner.py'),source_sha256=sha(sourcep),method='validate_apply(empty(), proposal, original-source reconstructed inventory, contract)',scholarly_review='requires comparator recheck',ml_eligible=False))
write('EXPOSURE.json',dict(phase='POSTCOMPARISON_CORRECTION_NOT_FRESH_BLIND_READING',agent_id='/root/bek_block2_reader',findings_sha256=sha(root/'comparator/FINDINGS.json'),original_reader_sha256=sha(oldp),comparison_exposure='Read all FINDINGS.json, including producer findings; did not open producer graph or other comparator artifacts.',correction_basis='Original source quotations and relevant continuation as independently read; accepted F03-F06 after source adjudication.',original_files_unchanged=True,failures=['Initial affected-record display truncated; compact utterance inventory subsequently read. No validation failures.'],utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),uncertainties_preserved=['Rava or Rav Pappa attribution at18b10','Interpreting voice distinct from holder; rejected anonymous proposed explanations not direct accepted tannaitic speech']))
manifest=dict(state='FROZEN_POSTCOMPARISON_READER_R1',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=[dict(path=f.name,bytes=f.stat().st_size,sha256=sha(f)) for f in sorted(out.iterdir()) if f.is_file() and f.name!='FROZEN_MANIFEST.json'])
write('FROZEN_MANIFEST.json',manifest)
print(json.dumps(dict(status='PASS',records=len(p['records']),proposal_sha256=sha(out/'PROPOSAL.json'),manifest_sha256=sha(out/'FROZEN_MANIFEST.json'))))
