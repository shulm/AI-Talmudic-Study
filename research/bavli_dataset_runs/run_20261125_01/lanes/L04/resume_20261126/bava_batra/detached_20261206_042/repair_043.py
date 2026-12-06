"""Bounded BB043 repair; deterministic pure validation; --verify-only writes nothing."""
import sys,json,copy,collections
from pathlib import Path
from helper_042 import r,D,JOB,meta,ss,AUTH,READY,ev,refs
C=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/bava_batra_next20c_20261203')
assert r.sha((C/'FREEZE.json').read_bytes())=='e2372bd03082e09efa1a2034d825dcb923f67b04fdfe860fee8e67414a64e1de'
assert r.sha((C/'FINDINGS.json').read_bytes())=='86a745a95cae24bd18029d671d4219e1a216c00a2bd5927fc4035e2d0068d37a'
old=r.read(D/'DETACHED_SNAPSHOT_042.json');assert r.sha(r.encoded(old))=='21b0754b4f016d86f5b31e5830e0ba3358475327f6c4861b969aad18bd750fc5'
active={x['id']:x for x in old['records'] if x['release_state']=='valid'}
changes={};added=[]
def change(key):
 rid='bb.d042.'+key
 if rid not in changes:
  changes[rid]={k:copy.deepcopy(v) for k,v in active[rid].items() if k not in ['review_state','release_state','ml_eligible']}
 return changes[rid]
def new(key,layer,content,evidence,links=(),uncertainty=(),origin='source_paraphrase'):
 rid='bb.d043.'+key;added.append(dict(id=rid,layer=layer,content=content,evidence=evidence,links=list(links),uncertainty=list(uncertainty),origin=origin));return rid
proofs=[('ethan_verse','רב'),('heman_proof','רב'),('job_efo_proof','רבי לוי בר לחמא'),('uz_tree','רבא')]
for key,who in proofs:
 uncertainty='F01: Named headline teaching is followed by proof exposition without a fresh speaker label. Scope may continue '+who+' or be anonymous exposition; neither is resolved here. Exclude proof-speaker targets from explicit direct-speech/scholar-choice export.'
 for suffix in ['u','a','c','p']:
  x=change(key+'.'+suffix);x['uncertainty'].append(uncertainty);x['origin']='editorial_inference'
  if suffix=='u':x['content']['textual_voice']='Unresolved: '+who+' continued scope or anonymous exposition'
  if suffix=='a':x['content']['candidates']=[who,'anonymous exposition (unresolved voice)']
  if suffix=='c':x['content']['scope']+='; '+uncertainty
  if suffix=='p':x['content']['holder_candidates']=[who,'anonymous exposition (unresolved voice)'];x['content']['local_status']+='; proof-speaker unresolved, not explicit named direct speech'
lex='F02: Pinned wording is בדמע. The English rendering in tears selects the tears interpretation; no lexical neutrality or textual-witness adjudication is claimed. Strict source-only export retains בדמע and this qualification.'
x=change('moses_tears.c');x['content']['proposition']='From this point God speaks and Moses writes בדמע (rendered here as in tears; an interpretive gloss).';x['content']['scope']='Rabbi Shimon alternative preserving Mosaic writing. '+lex;x['uncertainty'].append(lex)
x=change('moses_tears.p');x['content']['local_status']='asserted within Rabbi Shimon alternative; בדמע rendered in tears as selected lexical interpretation, not lexical adjudication';x['uncertainty'].append(lex)
# Exact source repetitions are new occurrences of already represented propositions.
reprises=[('joshua_reprise','15a:7','יהושע כתב ספרו','Joshua wrote his book.','joshua_books.c'),('samuel_reprise','15a:8','שמואל כתב ספרו','Samuel wrote his book.','samuel_books.c'),('david_reprise','15a:9','דוד כתב ספר תהלים על ידי עשרה זקנים','David wrote Psalms through ten elders.','david_psalms.c'),('moses_reprise','15a:11','משה כתב ספרו ופרשת בלעם ואיוב','Moses wrote his book, the Balaam section and Job.','moses_books.c')]
for key,ref,quote,text,target in reprises:
 evidence=[ev(ref,quote)]
 u=new(key+'.u','utterances',dict(textual_voice='anonymous discussion quoting earlier authorship list',discourse_role='local reprise of baraita',composition='composite' if key=='moses_reprise' else 'atomic'),evidence)
 new(key+'.a','attributions',dict(surface='',role='anonymous',candidates=[],scope=u,transmission_chain=[]),evidence,[u])
 cl=new(key+'.c','claims',dict(proposition=text,conditions=[],scope='Separate repeated source occurrence; not a new unique proposition or statement by the biblical author. Local opening to the ensuing argument.',assertion_mode='asserted'),evidence,[u])
 new(key+'.p','positions',dict(holder_candidates=[],claim_id=cl,question_id=None,conditions=[],local_status='Anonymous reprise of earlier authorship report, qualified by ensuing argument; no named scholar choice inferred'),evidence,[cl])
 new(key+'.quotation','edges',dict(source_id=cl,target_id='bb.d042.'+target,relation='quotation',explicitness='source_explicit'),evidence,[cl,'bb.d042.'+target])
# Local argument endpoints now target their locally repeated propositions; catalogue remains linked through quotations.
for key,field,reprise in [('joshua_death_objection','target_id','joshua_reprise'),('samuel_death_objection','target_id','samuel_reprise'),('ethan_objection','target_id','david_reprise'),('moses_authorship_support','source_id','moses_reprise')]:
 x=change(key);previous=x['content'][field];replacement='bb.d043.'+reprise+'.c';x['content'][field]=replacement;x['links']=[replacement if z==previous else z for z in x['links']]
# Explicit embedded quoted-authority roles are additional to the outer reporting level.
new('baruch_embedded.a','attributions',dict(surface='ברוך',role='quoted_authority',candidates=['ברוך'],scope='bb.d042.baruch_dictation.u',transmission_chain=[]),[ev('15a:5','ויאמר להם ברוך מפיו יקרא אלי את כל הדברים האלה ואני כותב על הספר בדיו')],['bb.d042.baruch_dictation.u'],uncertainty=['Embedded scriptural speaker in Jeremiah36:18 quoted by Rabbi Shimon; not a separate Talmud narrator.'],origin='source_paraphrase')
new('moses_embedded.a','attributions',dict(surface='משה',role='quoted_authority',candidates=['משה'],scope='bb.d042.moses_tree.u',transmission_chain=[]),[ev('15a:14','הכי קאמר להו משה לישראל ישנו לאותו אדם ששנותיו ארוכות כעץ ומגין על דורו כעץ')],['bb.d042.moses_tree.u'],uncertainty=['Embedded reconstructed Moses speech in anonymous interpretation defending Rava. Editorial reconstruction, not literal direct Mosaic speech or new Talmud narrator.'],origin='editorial_inference')
# Dialogue turn resolution is inference, even though the quoted words are exact.
for key,suffixes in [('job_named',['u','a','c','p']),('job_namesq',['u','a','q'])]:
 for suffix in suffixes:
  x=change(key+'.'+suffix);x['origin']='editorial_inference';x['uncertainty'].append('F04: Rabbi Shmuel bar Nahmani as responder is inferred from the sitting-before frame and alternating turns. The reply itself does not repeat his name; not direct explicit named attribution.')
# Preserve unknown scholar as descriptor, not an invented identifiable person; clarify role semantics.
for key in ['job_parable.a','lamb_counterq.a','lamb_parable.a']:
 x=change(key);x['uncertainty'].append('F04: unnamed scholar is a descriptive unresolved identity for ההוא מרבנן, never a known named scholar or person-catalogue identity.')
# Compute all active dependent revisions; no inherited pre042 record is rewritten.
def dependencies(x):
 out=list(x['links']);z=x['content']
 for k in ['scope','claim_id','question_id','source_id','target_id']:
  if z.get(k) in active:out.append(z[k])
 return set(out)
while True:
 before=len(changes)
 for rid,x in active.items():
  if rid not in changes and dependencies(x)&changes.keys():
   assert rid.startswith('bb.d042.'),'Unexpected historical dependency '+rid
   change(rid.removeprefix('bb.d042.'))
 if len(changes)==before:break
mapping={rid:rid.replace('bb.d042.','bb.d043.')+'.r1' for rid in changes}
records=[]
for rid,x in sorted(changes.items()):
 x['id']=mapping[rid];x['supersedes']=rid;x['links']=[mapping.get(z,z) for z in x['links']]
 for k in ['scope','claim_id','question_id','source_id','target_id']:
  z=x['content'].get(k)
  if z in mapping:x['content'][k]=mapping[z]
 records.append(x)
for x in added:
 x['links']=[mapping.get(z,z) for z in x['links']]
 for k in ['scope','claim_id','question_id','source_id','target_id']:
  z=x['content'].get(k)
  if z in mapping:x['content'][k]=mapping[z]
 records.append(x)
final_active={k:v for k,v in active.items() if k not in mapping};final_active.update({x['id']:x for x in records})
coverage=[]
for cell in r.read(D/'COVERAGE_160.json'):
 x=copy.deepcopy(cell);sid=x['segment_id'];layer=x['layer'];x['record_ids']=sorted(z['id'] for z in final_active.values() if (z['layer']==layer or layer=='reconciliation') and any(e['segment_id']==sid for e in z['evidence']))
 x['extraction_result']='records_found' if x['record_ids'] else 'none_found_after_pass'
 x['rationale']+=' BB043 omission reread: retain all repeated occurrences F03, unresolved proof attribution F01, selected tears gloss F02 and embedded/inferred roles F04 where relevant. Exact revised active-evidence inventory regenerated; no context denominator expansion.'
 coverage.append(x)
p=dict(schema_version=r.VERSION,tractate='Bava Batra',owner=AUTH['owner']['owner'],epoch=3,source_sha256=meta['source_sha256'],**r.hashes(),execution=dict(route='interactive_agent',agent_id='/root/bb042_writer',model_id=None),records=records,coverage=coverage,open_tails=old['open_tails'])
if '--verify-only' not in sys.argv:r.immutable(D/('ATTEMPT043_'+r.sha(r.encoded(p))+'.json'),r.encoded(p))
candidate=r.validate_apply(old,p,ss,meta);ph=r.sha(r.encoded(p));candidate['proposals']=old['proposals']+[ph]
ca={x['id']:x for x in candidate['records'] if x['release_state']=='valid'}
for x in ca.values():
 for dep in dependencies(x):assert dep in ca,(x['id'],dep)
 if x['layer']=='positions':
  assert ca[x['content']['claim_id']]['layer']=='claims'
  if x['content']['question_id']:assert ca[x['content']['question_id']]['layer']=='questions'
 if x['layer']=='edges':assert all(x['content'][k] in ca for k in ['source_id','target_id'])
 if x['id'].startswith('bb.d043.'):
  z=x['content']
  for k in ['scope','claim_id','question_id','source_id','target_id']:
   if z.get(k) and (k!='scope' or x['layer']=='attributions'):assert z[k] in ca and z[k] in x['links'],(x['id'],k)
  if x['layer']=='attributions':
   assert ca[z['scope']]['layer']=='utterances'
   assert not z['surface'] or any(z['surface'] in v['quote'] for v in x['evidence'])
for cell in coverage:
 expected={x['id'] for x in ca.values() if (x['layer']==cell['layer'] or cell['layer']=='reconciliation') and any(z['segment_id']==cell['segment_id'] for z in x['evidence'])};assert expected==set(cell['record_ids'])
assert len(coverage)==160
report=r.report(candidate,ss);assert set(report['completed_by_layer'].values())=={377};assert set(report['next_unprocessed_by_layer'].values())=={'Bava Batra 15a:16'}
state=r.empty()
for h in old['proposals']:
 path=JOB/'proposals'/(h+'.json') if h!=r.sha((D/'PROPOSAL_042.json').read_bytes()) else D/'PROPOSAL_042.json'
 raw=path.read_bytes();assert r.sha(raw)==h;prior=state['proposals'];state=r.validate_apply(state,json.loads(raw),ss,meta);state['proposals']=prior+[h]
assert r.encoded(state)==r.encoded(old)
state=r.validate_apply(state,p,ss,meta);state['proposals']=old['proposals']+[ph];assert r.encoded(state)==r.encoded(candidate)
dispositions=dict(F01=dict(status='RETAINED_UNRESOLVED_WITH_REVISED_PROVENANCE',proofs=[k for k,_ in proofs],action='Revised utterance, attribution, claim and position scope/origin; candidate named/anonymous alternatives not forced. Exclude explicit scholar-choice export.'),F02=dict(status='GLOSS_QUALIFIED',action=lex,abbreviations='Usual expansions Rabbi Yehuda and Rabbi Shimon remain explicit normalization choices; alternative Rabbi Nehemiah retained; no witness adjudication.'),F03=dict(status='FOUR_OCCURRENCES_ADDED',action='Four separate reprise utterance/anonymous-attribution/claim/position rows and quotation edges; local argument endpoints updated. Four occurrences, not four new unique propositions.'),F04=dict(status='TYPED_ROLES_AND_INFERENCE_REVISED',action='Embedded Baruch source-paraphrase quoted authority and reconstructed Moses editorial-inference quoted authority added; inferred responder records explicitly editorial; unknown scholar remains descriptor.'),F05=dict(status='QUALIFICATION_RETAINED',action='Reader omitted six producer target links; no all-pairs graph completeness certification or claim-count conflation. Preserve SA8 history: first selfaudit sa.e.reading.rule introduced misleading answer edge from Rav reading rule to alignment question; second additive sa.e.reading.rule.fix2 corrected it to qualification from compatibility answer to Rav rule before final standalone. It is a corrected historical semantic error, not currently unresolved. Native validation passed the earlier semantically wrong edge. No automatic copying of reader repair into producer.'),F06=dict(status='QUALIFICATION_RETAINED',action='Eight producer primary units, Job open tails and no context coverage retained; closed reader extent not outcome certification.'),F07=dict(status='QUALIFICATION_RETAINED',action='All160 cells retained, five question zero cells; reconciliation record-ID policy difference not missing facts.'),F08=dict(status='QUALIFICATION_RETAINED',action='Granularity/local status differences remain; compare scope conditions edges together; counts not accuracy or unique-topic counts.'))
receipt=dict(status='BOUNDED_DETACHED_REPAIR_FROZEN_NOT_PROMOTED',actual_start_utc='2026-12-06 18:51:34 UTC',agent='/root/bb042_writer',base042_sha256=r.sha(r.encoded(old)),canonical_base_sha256=AUTH['base_snapshot_sha256'],proposal_sha256=ph,candidate_sha256=r.sha(r.encoded(candidate)),core_cells=160,coverage_added=0,report=report,new_occurrences=4,revision_count=len(changes),added_records=len(added),counts=dict(collections.Counter(x['layer'] for x in records)),native_full_replay='41+042+043',dependency_closure=True,exact_source_quotes=True,tail_inventory_unchanged=True,original042_preserved=True,admission=False,promotion_authorized=False,ml_eligible=False,canonical_writes=0)
payloads={'REPAIR_PROPOSAL_043.json':r.encoded(p),'DETACHED_SNAPSHOT_043.json':r.encoded(candidate),'RECEIPT_043.json':r.encoded(receipt),'FINDING_DISPOSITIONS_043.json':r.encoded(dispositions),'REVISION_MAP_043.json':r.encoded(mapping),'COVERAGE_043_160.json':r.encoded(coverage),'QUALIFICATIONS_043.json':r.encoded(dict(inherit042_delivery_sha256=r.sha((D/'DELIVERY_MANIFEST.json').read_bytes()),inherit_scope_clarification_sha256=r.sha((D/'SCOPE_AUDIT_CLARIFICATION.json').read_bytes()),preserve=AUTH['preserve'],comparative_limits=dispositions,scope_rule='Native schema permits claim scopes; 419 inherited prose scopes retained separately from1 valid claim scope. New043 attribution scopes are typed utterances by local convention.'))}
if '--verify-only' in sys.argv:
 for name,b in payloads.items():assert (D/name).read_bytes()==b,name
 for name,h in r.read(D/'FREEZE_043.json')['files'].items():assert r.sha((D/name).read_bytes())==h,name
 print(json.dumps(dict(status='VERIFY_ONLY_PASS_NO_WRITES',proposal_sha256=ph,candidate_sha256=receipt['candidate_sha256'],native_full_replay='41+042+043',cells=160)));sys.exit()
for name,b in payloads.items():r.immutable(D/name,b)
files={name:r.sha((D/name).read_bytes()) for name in list(payloads)+['repair_043.py','helper_042.py','FREEZE_042.json','SCOPE_AUDIT_CLARIFICATION.json']}
for fp in list(D.glob('ATTEMPT043*'))+list(D.glob('PREFREEZE043*')):files[fp.name]=r.sha(fp.read_bytes())
r.immutable(D/'FREEZE_043.json',r.encoded(dict(files=files,comparator_freeze_sha256=r.sha((C/'FREEZE.json').read_bytes()),findings_sha256=r.sha((C/'FINDINGS.json').read_bytes()),original042_preserved=True,independent_recheck_pending=True)))
print(json.dumps(receipt,ensure_ascii=False))
