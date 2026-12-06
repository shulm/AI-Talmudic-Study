"""Additive producer repair P01-P05/S02; independent recheck remains pending."""
from helper_037 import *
import copy
CP=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_bava_batra_next20_20261203/comparisons')
cm=CP/'FROZEN_COMPARISON_MANIFEST_001.json';assert r.sha(cm.read_bytes())=='2751482793ad674482b51059264fe840fd49cf81b3cfdfca4c87676b4faa9c78'
for name,h in r.read(cm)['files'].items():assert r.sha((CP/name).read_bytes())==h
comparison=r.read(CP/'INITIAL_COMPARISON_001.json');matrix=r.read(CP/'MATRIX_160_001.json');assert len(matrix)==160
for name,h in r.read(D/'FREEZE_037.json')['files'].items():assert r.sha((D/name).read_bytes())==h
quals=r.read(D/'INHERITED_QUALIFICATIONS.json');assert r.sha((D/'INHERITED_QUALIFICATIONS.json').read_bytes())=='7351249e76a826de84a0d6f171f120bd50804acab6126609c7b4753b78d4fb7d'
prior=r.read(D/'DETACHED_SNAPSHOT_037.json');assert r.sha(r.encoded(prior))=='b7a5bae4df2967db233b7b470e10bf3a958dab556d34b51c62e51c79777bc5b1'
original=r.read(D/'PROPOSAL_037.json');old={x['id']:x for x in original['records']};changed={};new=[]
def change(short):
 rid='bb.d037.'+short
 if rid not in changed:changed[rid]=copy.deepcopy(old[rid])
 return changed[rid]
def antecedent(row):
 a=ev('13a:4','בית שמאי אומרים')
 if a not in row['evidence']:row['evidence'].append(a)
# P01: inherited argument speaker, including the verse cited by that speaker.
for key in ['maid','free','idle','world','verse','debt']:
 change(key+'.u')['content']['textual_voice']='בית שמאי — quoted collective argument'
 ar=change(key+'.a');ar['content'].update(surface='בית שמאי',role='collective',candidates=['בית שמאי']);antecedent(ar)
 if key!='idle':change(key+'.p')['content']['holder_candidates']=['בית שמאי']
 if key=='verse':change(key+'.u')['content']['discourse_role']='scriptural citation within Beit Shammai argument'
# The existing named force attribution also needs its literal antecedent evidence.
antecedent(change('force.a'))
# P02: report voice is anonymous; final adopted holders have distinct remedy positions.
change('return.u')['content'].update(textual_voice='anonymous narrator of quoted teaching',discourse_role='narrated retraction and adoption')
change('return.a')['content'].update(surface='',role='anonymous',candidates=[])
change('return.p')['content'].update(holder_candidates=[],local_status='Narrated occurrence of Beit Hillel retraction, not a self-report by that collective')
for key in ['force','debt']:
 new.append(dict(id='bb.d038.hillel_adopts_'+key,layer='positions',content=dict(holder_candidates=['בית הלל'],claim_id='bb.d037.'+key+'.c',question_id=None,conditions=['half slave and half free'],local_status='Adopted by Beit Hillel in the narrated retraction; original Beit Shammai remedy preserved'),evidence=[ev('13a:5','וחזרו ב"ה להורות כדברי ב"ש'),ev('13a:5', 'כופין את רבו ועושין אותו בן חורין' if key=='force' else 'וכותבין שטר על חצי דמיו')],links=['bb.d037.'+key+'.c','bb.d037.return.c'],uncertainty=['Adoption is reported by narrator; no direct Beit Hillel utterance is supplied.'],origin='source_paraphrase'))
new.append(dict(id='bb.d038.hillel_adopted_holder',layer='attributions',content=dict(surface='ב"ה',role='position_holder',candidates=['בית הלל'],scope='bb.d037.return.u',transmission_chain=[]),evidence=[ev('13a:5','וחזרו ב"ה להורות כדברי ב"ש')],links=['bb.d037.return.u'],uncertainty=['Holder role within a narrated adoption, not narrator identity.'],origin='source_paraphrase'))
# P03: the eventual compulsory remedy, not initial alternating days, supplies objection.
x=change('half_challenge');x['content']['source_id']='bb.d037.force.c';x['links']=['bb.d037.force.c','bb.d037.days.c'];x['evidence']=[ev('13a:4','מיתיבי'),ev('13a:5','אלא כופין את רבו ועושין אותו בן חורין'),ev('13a:5','וחזרו ב"ה להורות כדברי ב"ש')];x['uncertainty']=['Passage-level objection is explicit; attachment of its operative remedy to Rav Nahman’s alternating-days claim remains editorial endpoint reconstruction.']
# P04: personal-use speech, not shared rent, is the objection-bearing branch.
x=change('rent_objection');x['content']['source_id']='bb.d037.private.c';x['links']=['bb.d037.private.c','bb.d037.yehuda.c'];x['evidence']=[ev('13a:7','תא שמע'),ev('13a:7','עשאן לעצמו הרי עשיר אומר לעני'),ev('13b:1','קח לך עבדים וירחצו במרחץ קח לך זיתים ובא ועשה בבית הבד')];x['uncertainty']=['Endpoint represents the personal-use branch completed by both quoted demands; exact atomic endpoint is editorial reconstruction. S01 nested case-voice modeling remains open.']
# P05: reporter and approving authority are distinct; על פי is not a transmission chain.
change('precedent.a')['content'].update(role='transmitter',transmission_chain=[])
change('precedent.a')['uncertainty'].append('Transmitter denotes reporter of this event only; no teaching chain from approving authority is asserted.')
change('precedent.p')['content'].update(holder_candidates=[],local_status='Reported narrative fact; Rabbi Yehuda reports it and is not thereby the holder of the approving act')
new.append(dict(id='bb.d038.precedent_approver',layer='attributions',content=dict(surface='ר"א בן עזריה',role='quoted_authority',candidates=['רבי אלעזר בן עזריה'],scope='bb.d037.precedent.u',transmission_chain=[]),evidence=[ev('13b:10','על פי ר"א בן עזריה')],links=['bb.d037.precedent.u'],uncertainty=['Quoted approving authority of the narrated binding, not a teaching transmitter. Printed ר"א abbreviation retained; expanded candidate is conventional contextual identification, not separately verified textual witness.'],origin='source_paraphrase'))
# S02: exact literal surface, separate normalized identity.
change('ysep.a')['content']['surface']="ר' יהודה"
# Recursive reverse closure includes typed references even if not redundantly linked.
def deps(x):
 c=x['content'];out=list(x['links'])
 if x['layer']=='attributions':out.append(c['scope'])
 if x['layer']=='positions':out.extend([c['claim_id']]+([c['question_id']] if c['question_id'] else []))
 if x['layer']=='edges':out.extend([c['source_id'],c['target_id']])
 return out
while True:
 additional=[rid for rid,x in old.items() if rid not in changed and any(d in changed for d in deps(x))]
 if not additional:break
 for rid in additional:changed[rid]=copy.deepcopy(old[rid])
mapping={rid:rid.replace('bb.d037.','bb.d038.') for rid in changed}
def remap(x):
 x=copy.deepcopy(x);x['links']=[mapping.get(i,i) for i in x['links']]
 for k in ['scope','claim_id','question_id','source_id','target_id']:
  if k in x['content'] and isinstance(x['content'][k],str):x['content'][k]=mapping.get(x['content'][k],x['content'][k])
 return x
repair=[]
for rid,x in sorted(changed.items()):
 x=remap(x);x['id']=mapping[rid];x['supersedes']=rid;repair.append(x)
repair.extend(remap(x) for x in new)
active=[x for x in prior['records'] if x['release_state']=='valid' and x['id'] not in mapping]+repair
cov=[]
repair_notes={'13a:4':'P01 inherited Beit Shammai speaker restored including citation; P03 operative compelled remedy replaces erroneous alternating-days objection source.','13a:5':'P01 debt inherits Beit Shammai antecedent; P02 anonymous report separated from Beit Hillel adopted force/debt positions; P03 operative remedy included as objection evidence.','13a:7':'P04 challenge attaches to personal-use branch rather than rental sharing.','13b:1':'P04 cross-page personal-use speech supports corrected objection; S01 nested case-voice modeling remains open.','13b:9':"S02 literal ר' יהודה restored with normalized candidate separate.",'13b:10':'P05 reporter chain removed; approving authority has typed quoted_authority role and literal abbreviation; narrative report not equated with reporter-held approval.'}
for z in original['coverage']:
 z=copy.deepcopy(z);sid=z['segment_id'];layer=z['layer'];z['record_ids']=sorted(x['id'] for x in active if (layer=='reconciliation' or x['layer']==layer) and any(v['segment_id']==sid for v in x['evidence']));z['extraction_result']='records_found' if z['record_ids'] else 'none_found_after_pass'
 for rid,nid in mapping.items():z['rationale']=z['rationale'].replace(rid,nid)
 ref=ss[sid]['ref'].removeprefix('Bava Batra ')
 if ref in repair_notes:z['rationale']+=' Repair038 source reread: '+repair_notes[ref]
 cov.append(z)
p={k:copy.deepcopy(v) for k,v in original.items() if k not in ['records','coverage']};p.update(records=repair,coverage=cov)
candidate=r.validate_apply(prior,p,ss,meta);ph=r.sha(r.encoded(p));candidate['proposals']=prior['proposals']+[ph]
a={x['id']:x for x in candidate['records'] if x['release_state']=='valid'}
for x in a.values():
 if not (x['id'].startswith('bb.d037.') or x['id'].startswith('bb.d038.')):continue
 assert all(d in a for d in deps(x)),x['id']
 if x['layer']=='attributions':assert a[x['content']['scope']]['layer']=='utterances' and x['content']['scope'] in x['links']
for z in cov:
 expected={x['id'] for x in a.values() if (z['layer']=='reconciliation' or x['layer']==z['layer']) and any(v['segment_id']==z['segment_id'] for v in x['evidence'])};assert set(z['record_ids'])==expected
assert len(cov)==160 and {z['segment_id'] for z in cov}=={x['id'] for x in AUTH['core_coordinates']}
report=r.report(candidate,ss);assert set(report['completed_by_layer'].values())=={337};assert set(report['next_unprocessed_by_layer'].values())=={'Bava Batra 14a:3'}
assert r.sha(r.encoded(r.current(JOB)))==AUTH['base_snapshot_sha256'];assert set(r.report(r.current(JOB),ss)['completed_by_layer'].values())=={317}
# Audit literal surfaces across the effective window, with inherited evidence explicitly supplied.
window_ids={x['id'] for x in original['records']}|{x['id'] for x in repair};surface_audit=[]
for x in a.values():
 if x['id'] not in window_ids or x['layer']!='attributions':continue
 surface=x['content']['surface'];found=not surface or any(surface in v['quote'] for v in x['evidence']);assert found,(x['id'],surface)
 surface_audit.append(dict(id=x['id'],surface=surface,literal_evidence_match=found))
receipt=dict(status='DETACHED_REPAIR_FROZEN_RECHECK_PENDING',comparison_manifest_sha256=r.sha(cm.read_bytes()),inherited_qualifications_sha256=r.sha((D/'INHERITED_QUALIFICATIONS.json').read_bytes()),parent_snapshot_sha256=r.sha(r.encoded(prior)),proposal_sha256=ph,candidate_snapshot_sha256=r.sha(r.encoded(candidate)),canonical_snapshot_sha256=AUTH['base_snapshot_sha256'],canonical_completed_each_layer=317,candidate_completed_each_layer=337,core_count=20,cells=160,superseded_count=len(mapping),new_nonreplacement_count=len(new),repair_record_count=len(repair),mapping=mapping,record_counts=dict(collections.Counter(x['layer'] for x in repair)),findings_addressed=['P01','P02','P03','P04','P05','S02'],open_findings=['R01','R02','R03','R04','S01'],preserved_granularity=['G01','G02'],validation='Native schema and validate_apply passed; typed content/scope/link closure, reverse coverage, literal attribution surfaces, primary partitions and open tails verified; semantic recheck not self-certified',supplementary_scope_audit='Effective20-core graph only; inherited bb.alternative003.acquisition.a has prose scope, preserved unchanged and outside repair authority. Full-history native validate_apply passed.',source_reread=['13a:3–13b:1','13b:9–10'],next_unprocessed='Bava Batra 14a:3',open_tails=candidate['open_tails'],promotion_authorized=False,admission=False,ml_eligible=False,independent_recheck_pending=True)
judgments={f['id']:dict(original_judgment=f['judgment'],producer_disposition='Supported and corrected, pending independent recheck' if f['id'] in receipt['findings_addressed'] else 'Preserved separately without forced resolution or reader edits') for f in comparison['findings']}
payloads={'REPAIR_PROPOSAL_038.json':r.encoded(p),'DETACHED_SNAPSHOT_038.json':r.encoded(candidate),'RECEIPT_038.json':r.encoded(receipt),'FINDING_DISPOSITIONS_038.json':r.encoded(judgments),'SURFACE_AUDIT_038.json':r.encoded(surface_audit)}
if '--verify-only' in sys.argv:
 for name,b in payloads.items():assert (D/name).read_bytes()==b,name
 for name,h in r.read(D/'FREEZE_038.json')['files'].items():assert r.sha((D/name).read_bytes())==h,name
 print('VERIFY_ONLY_PASS',json.dumps(receipt,ensure_ascii=False))
else:
 for name,b in payloads.items():r.immutable(D/name,b)
 files={name:r.sha((D/name).read_bytes()) for name in list(payloads)+['repair_038.py','helper_037.py','FREEZE_037.json','INHERITED_QUALIFICATIONS.json']}
 r.immutable(D/'FREEZE_038.json',r.encoded(dict(files=files,comparison_manifest_sha256=r.sha(cm.read_bytes()),source_sha256=meta['source_sha256'],contract_sha256=AUTH['contract_sha256'],production_commit=AUTH['production_commit'],independent_recheck_pending=True)))
 print(json.dumps(receipt,ensure_ascii=False))
