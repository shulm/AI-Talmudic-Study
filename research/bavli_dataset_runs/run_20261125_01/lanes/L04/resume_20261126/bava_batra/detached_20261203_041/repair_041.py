"""Exact targeted repair; pure native replay; --verify-only never writes."""
import sys,json,copy,importlib.util,collections
from pathlib import Path
D=Path(__file__).resolve().parent;PRE=D.parent/'detached_20261203_040'
ROOT=next(p for p in D.parents if (p/'research/bavli_production_v1/runner.py').exists())
spec=importlib.util.spec_from_file_location('pinned_runner',ROOT/'research/bavli_production_v1/runner.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
LANE=D.parent.parent;CMP=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/bava_batra_next20b_20261203')
def pin(p,h):assert r.sha(p.read_bytes())==h,str(p)
pin(CMP/'COMPARISON_FREEZE.json','ef032ba5b25656c1ffed0e054d5196ca581933be3ad8399ebe5f950b11111d3d')
for n,h in r.read(CMP/'COMPARISON_FREEZE.json')['files'].items():pin(CMP/n,h)
for n,h in r.read(PRE/'FREEZE_040.json')['files'].items():pin(PRE/n,h)
findings=r.read(CMP/'FINAL_FINDINGS.json');report040=r.read(CMP/'FINAL_REPORT.json');matrix040=r.read(CMP/'FINAL_CELL_MATRIX.json')
assert findings['verdict']==report040['verdict']=='REWORK_TARGETED';assert len(matrix040)==160
ready=r.read(LANE/'audit/BB_NEXT20_READINESS_20261203_030/READINESS.json')
for n,h in ready['actual_production_files'].items():pin(ROOT/n,h)
for k in ['source','original_schema']:pin(Path(ready[k]['path']),ready[k]['sha256'])
pin(ROOT/'research/bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json',ready['contract_sha256'])
JOB=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_bava_batra');meta,ss=r.load(JOB)
auth=r.read(PRE/'AUTHORIZATION_035.json');assert r.read(JOB/'OWNER.json')==auth['owner'];assert r.read(JOB/'CURRENT.json')['snapshot_sha256']==auth['base_snapshot_sha256']
base=r.read(PRE/'DETACHED_SNAPSHOT_040.json');pin(PRE/'DETACHED_SNAPSHOT_040.json','908e8a770270890c38ee4bc65ea2f8f211e02d6298fb1feebc462c38e7f082cd')
old={x['id']:x for x in base['records'] if x['release_state']=='valid'};refs={s['ref'].removeprefix('Bava Batra '):s for s in ss.values()}
def ev(ref,quote):
 t=refs[ref]['text'];assert t.count(quote)==1,(ref,quote);a=t.index(quote);return dict(segment_id=refs[ref]['id'],start_char=a,end_char=a+len(quote),quote=quote)
def clean(x):return {k:copy.deepcopy(v) for k,v in x.items() if k not in ['release_state','review_state','ml_eligible']}
changes={};added=[];just=[]
def change(key):
 rid='bb.d040.'+key
 if rid not in changes:changes[rid]=clean(old[rid])
 return changes[rid]
def add(key,layer,content,evidence,links=(),origin='source_paraphrase',uncertainty=()):
 rid='bb.d041.'+key;added.append(dict(id=rid,layer=layer,content=content,evidence=evidence,links=list(links),origin=origin,uncertainty=list(uncertainty)));return rid
def utter(key,ref,quote,voice,role):return add(key,'utterances',dict(textual_voice=voice,discourse_role=role,composition='atomic'),[ev(ref,quote)])
def attr(key,u,ref,quote,surface,candidates,role,extra=()):
 es=[ev(ref,quote)]+list(extra);assert not surface or any(surface in z['quote'] for z in es)
 return add(key,'attributions',dict(surface=surface,candidates=candidates,role=role,scope=u,transmission_chain=[]),es,[u])
def claim(key,u,ref,quote,text,scope):return add(key,'claims',dict(proposition=text,conditions=[],scope=scope,assertion_mode='asserted'),[ev(ref,quote)],[u])
def edge(key,a,b,ref,quote,relation='quotation',editorial=False):return add(key,'edges',dict(source_id=a,target_id=b,relation=relation,explicitness='editorial_reconstruction' if editorial else 'source_explicit'),[ev(ref,quote)],[a,b],origin='editorial_inference' if editorial else 'source_paraphrase')
# P01: keep the citing voice and original claim, but explicitly type citation acts
# and introduce a nested scriptural quoted authority. No interpretation changes holder.
quotes=[
 ('ami_possible','14a:7','תורה צוה לנו משה','Scripture: Deuteronomy 33:4'),
 ('rm_verse','14a:10',"אין בארון רק שני לוחות האבנים אשר הניח שם משה [וגו']",'Scripture: I Kings 8:9'),
 ('pillar_verse','14a:13',"אפריון עשה לו המלך שלמה מעצי הלבנון עמודיו עשה כסף רפידתו זהב מרכבו ארגמן וגו'",'Scripture: Song of Songs 3:9-10'),
 ('chest_verse','14a:14','ואת כלי הזהב אשר השבותם לו אשם תשימו בארגז מצדו ושלחתם אותו והלך','Scripture: I Samuel 6:8'),
 ('side_verse','14a:14',"לקוח את ספר התורה הזה ושמתם אותו מצד ארון ברית ה'",'Scripture: Deuteronomy 31:26'),
 ('huna_verse','14b:4',"אשר נקרא שם שם ה' צבאות יושב הכרובים עליו",'Scripture: II Samuel 6:2'),
 ('yosef_verse','14b:6','אשר שברת ושמתם','Scripture: Deuteronomy 10:2'),
 ('resh_lakish','14b:7','אשר שברת','Scripture: Exodus 34:1 / Deuteronomy 10:2')]
for key,ref,quote,voice in quotes:
 if key not in ['ami_possible','resh_lakish']:
  change(key+'.u')['content']['discourse_role']='scriptural citation by the textual citing voice; nested quoted voice represented separately'
  change(key+'.p')['content']['local_status']='asserted citation; holder records the citing authority, not authorship or an independently adopted interpretation of the verse. '+old['bb.d040.'+key+'.p']['content']['local_status']
 qu=utter('quote_'+key+'.u',ref,quote,voice,'nested scriptural quotation; no new contemporary speaker')
 attr('quote_'+key+'.a',qu,ref,quote,quote,[voice],'quoted_authority')
 qe=edge('quote_'+key+'.edge',qu,'bb.d040.'+key+'.u',ref,quote)
 just.append(dict(finding='P01',ref=ref,source=ev(ref,quote),new_quoted_voice=qu,quotation_edge=qe,retained_citing_utterance='bb.d040.'+key+'.u',judgment='Nested scriptural voice now distinct. Citing sage or reciter, interpretation, uncertainty and conditions retained. Verse identity is editorial bibliographic identification, not an invented historical speaker.'))
# P02: preserve the repeated transition twice as a discourse instruction.
for key,ref,voice,surf,anc in [('rm_transition','14a:11','רבי מאיר','ר"מ',ev('14a:11','דברי ר"מ')),('ry_transition','14a:13','רבי יהודה',"ר' יהודה",ev('14a:12',"ר' יהודה אומר"))]:
 qt='פירנסת ארון לארכו צא ופרנס ארון לרחבו';u=utter(key+'.u',ref,qt,voice,'calculation transition from length to width')
 attr(key+'.a',u,ref,qt,surf,[voice],'speaker',[anc])
 cl=claim(key+'.c',u,ref,qt,'Having accounted for the ark length, proceed to account for its width.','Discourse instruction within this attributed baraita; not a new normative ruling, choice or dispute.')
 just.append(dict(finding='P02',ref=ref,source=ev(ref,qt),added=[u,cl],judgment='Independent repeated occurrence retained as utterance and scoped discourse claim.'))
# P03: success results qualify their own reported attempts, not the normative rule.
for key,quote,prop,edgekey,target in [('huna_result','ולא איתרמי ליה אלא חד','Only one attained the discussed proportion.','huna_context','huna_writes.c'),('acha_result','ואיתרמי ליה','His single calf-hide scroll attained the discussed proportion.','acha_context','acha_writes.c')]:
 ref='14a:6';u=utter(key+'.u',ref,quote,'anonymous narrative','reported result of writing attempt(s)');attr(key+'.a',u,ref,quote,'',[],'anonymous')
 cl=claim(key+'.c',u,ref,quote,prop,'Narrative outcome, refining the same writing report; no exception to or modification of the proportion prohibition.')
 z=change(edgekey);z['content']=dict(source_id=cl,target_id='bb.d040.'+target,relation='qualification',explicitness='source_explicit');z['links']=[cl,'bb.d040.'+target];z['origin']='source_paraphrase'
 just.append(dict(finding='P03',ref=ref,source=ev(ref,quote),revised_edge='bb.d040.'+edgekey,new_source=cl,new_target='bb.d040.'+target,judgment='Result qualifies its own reported writing event. No edge now targets proportion prohibition. Composite original narrative retained without duplicate source-occurrence credit.'))
z=change('outside_support');z['content']=dict(source_id='bb.d040.ry_on_chest.c',target_id='bb.d040.ry_outside.c',relation='qualification',explicitness='editorial_reconstruction');z['links']=['bb.d040.ry_on_chest.c','bb.d040.ry_outside.c'];z['origin']='editorial_inference'
just.append(dict(finding='P03',ref='14a:14',source=z['evidence'],revised_edge='bb.d040.outside_support',judgment='On the chest is a more specific external placement, given that the chest is explicitly beside the ark. Reverse and reclassify as editorial qualification; exterior location alone no longer entails on-chest location. Both direct claims retained.'))
# Close exact reverse dependency set including scope FKs, then remap only IDs.
seeds=sorted(changes)
def deps(x):
 d=set(x['links']);c=x['content']
 if x['layer']=='attributions':d.add(c['scope'])
 if x['layer']=='positions':d.add(c['claim_id']);d.update([c['question_id']] if c['question_id'] else [])
 if x['layer']=='edges':d.update([c['source_id'],c['target_id']])
 return d
while True:
 more=[rid for rid,x in old.items() if rid not in changes and deps(x)&set(changes)]
 if not more:break
 for rid in more:changes[rid]=clean(old[rid])
mapping={rid:rid.replace('bb.d040.','bb.d041.',1) for rid in changes};assert all(k!=v for k,v in mapping.items())
def remap(v):
 if isinstance(v,str):return mapping.get(v,v)
 if isinstance(v,list):return [remap(x) for x in v]
 if isinstance(v,dict):return {k:remap(x) for k,x in v.items()}
 return v
replacements=[]
for rid,x in sorted(changes.items()):
 x=remap(x);x['supersedes']=rid;replacements.append(x)
added=remap(added);records=replacements+added
effective={rid:x for rid,x in old.items() if rid not in mapping};effective.update({x['id']:x for x in records})
original040=r.read(PRE/'PROPOSAL_040.json');core={x['segment_id'] for x in original040['coverage']};assert len(core)==20
cov=[];cellproof=[]
for cell in original040['coverage']:
 c=copy.deepcopy(cell);sid=c['segment_id'];layer=c['layer']
 ids=sorted(x['id'] for x in effective.values() if (layer=='reconciliation' or x['layer']==layer) and any(e['segment_id']==sid for e in x['evidence']))
 prior=set(c['record_ids']);remapped={mapping.get(x,x) for x in prior};assert remapped<=set(ids),'unintended core coverage loss'
 c['record_ids']=ids;c['extraction_result']='records_found' if ids else 'none_found_after_pass'
 if set(ids)!=prior:c['rationale']+=' Targeted041 reconciliation: P01 nested scriptural quotation voices; P02 source-attested width transitions; P03 restricted relation endpoints, where applicable. Original source facts, zero rationale and qualifications retained.'
 cov.append(c);cellproof.append(dict(segment_id=sid,layer=layer,old_ids=sorted(prior),new_ids=ids,remapped_original_ids=sorted(remapped),added_ids=sorted(set(ids)-remapped),lost_ids=[],original_zero_preserved=bool(ids)==bool(prior)))
tails=[mapping.get(x,x) for x in base['open_tails']]
p={k:copy.deepcopy(v) for k,v in original040.items() if k not in ['records','coverage','execution','open_tails']};p.update(records=records,coverage=cov,open_tails=tails,execution=dict(route='interactive_agent',agent_id='/root/bb040_writer',model_id=None))
if '--verify-only' not in sys.argv:r.immutable(D/('ATTEMPT_'+r.sha(r.encoded(p))+'.json'),r.encoded(p))
candidate=r.validate_apply(base,p,ss,meta);ph=r.sha(r.encoded(p));candidate['proposals']=base['proposals']+[ph]
active={x['id']:x for x in candidate['records'] if x['release_state']=='valid'}
for x in active.values():
 if not x['id'].startswith(('bb.d040.','bb.d041.')):continue
 c=x['content']
 if x['layer']=='attributions':assert c['scope'] in x['links'] and active[c['scope']]['layer']=='utterances';assert not c['surface'] or any(c['surface'] in e['quote'] for e in x['evidence'])
 if x['layer']=='positions':assert c['claim_id'] in x['links'] and active[c['claim_id']]['layer']=='claims';assert c['question_id'] is None or c['question_id'] in x['links'] and active[c['question_id']]['layer']=='questions'
 if x['layer']=='edges':assert c['source_id'] in x['links'] and c['target_id'] in x['links']
for rid,x in old.items():
 if rid not in mapping:assert active[rid]==x,('untouched changed',rid)
 else:assert next(y for y in candidate['records'] if y['id']==rid)==dict(x,release_state='superseded')
assert len(active)==len(old)+len(added)
for rid in set(changes)-set(seeds):
 expected=remap(clean(old[rid]));expected['supersedes']=rid;assert next(x for x in replacements if x['supersedes']==rid)==expected
for c in cov:
 expected={x['id'] for x in active.values() if (c['layer']=='reconciliation' or x['layer']==c['layer']) and any(e['segment_id']==c['segment_id'] for e in x['evidence'])};assert set(c['record_ids'])==expected
assert {(x['segment_id'],x['layer']) for x in base['coverage']}=={(x['segment_id'],x['layer']) for x in candidate['coverage']}
rep=r.report(candidate,ss);assert set(rep['completed_by_layer'].values())=={357};assert set(rep['next_unprocessed_by_layer'].values())=={'Bava Batra 14b:8'}
# Read-only replay of actual39 accepted history, then040, then041.
s=r.empty();canonical=r.current(JOB);assert len(canonical['proposals'])==39
for h in canonical['proposals']:
 raw=(JOB/'proposals'/(h+'.json')).read_bytes();assert r.sha(raw)==h;prev=s['proposals'];s=r.validate_apply(s,json.loads(raw),ss,meta);s['proposals']=prev+[h]
assert r.encoded(s)==r.encoded(canonical)
prev=s['proposals'];s=r.validate_apply(s,original040,ss,meta);s['proposals']=prev+[r.sha(r.encoded(original040))];assert r.encoded(s)==r.encoded(base)
prev=s['proposals'];s=r.validate_apply(s,p,ss,meta);s['proposals']=prev+[ph];assert r.encoded(s)==r.encoded(candidate)
qualified=dict(preserved_findings=[x for x in findings['findings'] if x['id'] in ['G01','G02','G03','U01']],original_findings_sha256=r.sha((CMP/'FINAL_FINDINGS.json').read_bytes()),original_failure_history_sha256=r.sha((CMP/'ORIGINAL_FAILURES.json').read_bytes()),comparison_freeze_sha256=r.sha((CMP/'COMPARISON_FREEZE.json').read_bytes()),prior040_delivery_sha256=r.sha((PRE/'DELIVERY_MANIFEST.json').read_bytes()),inherited_qualifications=r.read(PRE/'INHERITED_QUALIFICATIONS.json'),limitations=report040['limitations'],new_review_credit=0,new_source_credit=0,admission=False,ml_eligible=False)
proof=dict(seeds=seeds,mapping=mapping,dependent_only=sorted(set(changes)-set(seeds)),new_ids=[x['id'] for x in added],unchanged_active_records=len(old)-len(mapping),replaced=len(mapping),added=len(added),active_before=len(old),active_after=len(active),old_originals_preserved=True,all_untouched_records_exact=True,no_unintended_fact_loss='All original claims and propositions preserved, no deletion. Only six citing utterance discourse roles, six citation-position statuses and three relation contents are seed edits; all others pure ID closure.',native_replay='all39 accepted +040+041 exact bytes',core_cells=160,new_core_credit=0,typed_scope_check='all active040/041, historical exception remains outside scope',bidirectional_cell_coverage=True,cellproof=cellproof)
receipt=dict(status='TARGETED_REPAIR_FROZEN_PENDING_SAME_COMPARATOR_RECHECK',actual_start_utc='2026-12-03 20:57:37 UTC',base_snapshot_sha256=r.sha(r.encoded(base)),proposal_sha256=ph,candidate_snapshot_sha256=r.sha(r.encoded(candidate)),replacements=len(mapping),additions=len(added),record_counts=dict(collections.Counter(x['layer'] for x in records)),report=rep,new_core_credit=0,canonical_writes=0,admission=False,ml_eligible=False,promotion_authorized=False)
payloads={'REPAIR_PROPOSAL_041.json':r.encoded(p),'DETACHED_SNAPSHOT_041.json':r.encoded(candidate),'RECEIPT_041.json':r.encoded(receipt),'SOURCE_JUSTIFICATION.json':r.encoded(just),'DEPENDENCY_AND_LOSS_AUDIT.json':r.encoded(proof),'QUALIFICATIONS.json':r.encoded(qualified)}
if '--verify-only' in sys.argv:
 for n,b in payloads.items():assert (D/n).read_bytes()==b,n
 for n,h in r.read(D/'FREEZE_041.json')['files'].items():pin(D/n,h)
 print(json.dumps(dict(status='VERIFY_ONLY_PASS_NO_WRITES',proposal_sha256=ph,candidate_sha256=receipt['candidate_snapshot_sha256'],full_native_replay='39+040+041')))
else:
 for n,b in payloads.items():r.immutable(D/n,b)
 files={n:r.sha((D/n).read_bytes()) for n in list(payloads)+['repair_041.py']}
 r.immutable(D/'FREEZE_041.json',r.encoded(dict(files=files,agent='/root/bb040_writer',comparison_freeze_sha256=qualified['comparison_freeze_sha256'],canonical_base_sha256=auth['base_snapshot_sha256'],source_sha256=meta['source_sha256'],production_commit=ready['production_commit'],schema_sha256=meta['schema_sha256'],protocol_sha256=meta['protocol_sha256'],new_core_credit=0,independent_recheck_pending=True)))
 print(json.dumps(dict(status=receipt['status'],proposal_sha256=ph,candidate_sha256=receipt['candidate_snapshot_sha256'],replacements=len(mapping),additions=len(added))))
