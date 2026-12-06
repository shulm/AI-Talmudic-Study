"""Bounded additive repair024. Default/--verify-only reads only; --freeze creates immutable outputs."""
import sys,json,copy,importlib.util,argparse
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent; OLD=OUT.parent/'detached_20261203_023'
ROOT=next(p for p in OUT.parents if (p/'research/bavli_production_v1/runner.py').exists())
spec=importlib.util.spec_from_file_location('native_runner',ROOT/'research/bavli_production_v1/runner.py');R=importlib.util.module_from_spec(spec);spec.loader.exec_module(R)
CMP=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/avodah_zarah_next20_20261203')
assert R.sha((CMP/'FREEZE.json').read_bytes())=='42c805af42edf2c298706ff032ebc0190e30c53946a5e37a84dd20b9ec8cd74f'
for n,h in R.read(CMP/'FREEZE.json')['files'].items():assert R.sha((CMP/n).read_bytes())==h
oldpins=R.read(OLD/'FREEZE.json')['files'];oldpins.update({'FREEZE.json':'1a6eee558f94f4c9f1b04c1d0c10405da21ebc6ae0af3abfc809f7ac45e3eb42','VERIFY_ONLY.json':'652987591d55e212a9194d3d83e5d88fc73f3d674dbc80958a6158438834ef63','REPRODUCIBILITY_ADDENDUM_001.json':'9c0ee2160f44886cceb799ffcfb9fdf29408240832c2d8434789e5353976e014','verify_frozen_001.py':'387446b015294cf9c18dcff7472e6ebf189feed4b0a94b53317ffaa66bfcb798'})
for n,h in oldpins.items():assert R.sha((OLD/n).read_bytes())==h,n
A=R.read(OLD/'AUTHORIZATION_025.json');oldreceipt=R.read(OLD/'RECEIPT.json')
for n,h in oldreceipt['production_files'].items():assert R.sha((ROOT/n).read_bytes())==h,n
JOB=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_avodah_zarah');j,ss=R.load(JOB);base=R.current(JOB)
assert R.sha(R.encoded(base))==A['base_snapshot_sha256'];assert R.read(JOB/'OWNER.json')==A['owner']
p23=R.read(OLD/'proposal.json');s23=R.read(OLD/'candidate.json');byref={x['ref'].replace('Avodah Zarah ',''):x for x in ss.values()};records=[]
def ev(ref,q):
 x=byref[ref];a=x['text'].index(q);return dict(segment_id=x['id'],start_char=a,end_char=a+len(q),quote=q)
def add(key,layer,ref,quote,content,links=(),uncertainty=(),origin='source_paraphrase'):
 r=dict(id='az024.'+key,layer=layer,evidence=[ev(ref,quote)],content=content,links=list(links),uncertainty=list(uncertainty),origin=origin);records.append(r);return r['id']
def claim(key,ref,quote,text,scope,links=(),conditions=(),uncertainty=()):return add(key,'claims',ref,quote,dict(proposition=text,scope=scope,conditions=list(conditions),assertion_mode='asserted'),links,uncertainty)
verse=claim('c11_citation','8a:11',"שנאמר ותיטב לה' משור פר מקרין מפריס",'The verse ותיטב לה\' משור פר מקרין מפריס is cited here as support for the one-horn teaching.','This distinct 8a:11 citation occurrence belongs to the teaching reported by Rav Yehuda in Shmuel name. The plural-word challenge and written-form answer remain separately represented.',links=['az025.c11_one','az025.u11_s'])
add('e11_support','edges','8a:11',"שנאמר ותיטב לה' משור פר מקרין מפריס",dict(source_id=verse,target_id='az025.c11_one',relation='support',explicitness='source_explicit'),[verse,'az025.c11_one'])
add('a11_citation_transmitter','attributions','8a:11','רב יהודה אמר שמואל',dict(surface='רב יהודה',role='transmitter',candidates=['רב יהודה'],scope=verse,transmission_chain=['רב יהודה','שמואל']),[verse])
add('a11_citation_authority','attributions','8a:11','אמר שמואל',dict(surface='שמואל',role='quoted_authority',candidates=['שמואל'],scope=verse,transmission_chain=[]),[verse])
claim('c7_observation','8a:7','לפי שראה אדם הראשון יום שמתמעט והולך','Adam observes the day becoming progressively shorter.','Narrated seasonal observation, distinct from his subsequent tentative explanation by sin and punishment.',links=['az025.u7_n'])
for key,target in [('a5_treaty_report','az025.ub5_t'),('a5_first_clause_report','az025.cb5_ifrome'),('a5_second_clause_report','az025.cb5_ifisrael')]:
 add(key,'attributions','8b:5','דכי אתא רב דימי אמר',dict(surface='רב דימי',role='transmitter',candidates=['רב דימי'],scope=target,transmission_chain=['רב דימי']),[target],['Rav Dimi is the named reporting voice for the continuing treaty narrative; no prior teacher is named. Immediate treaty parties remain distinct from reporter; first/second-person national orientation remains contextual.'])
claim('c14_before','8a:14','לפניו אסור','Before the listed public and royal festivals is prohibited.','Atomic timing component of az025.c14_public; festival scope supplied by the immediately preceding list, no number of days added.',links=['az025.c14_public'],conditions=['before Saturnalia, Kartesim, royal genusia or accession'])
claim('c14_after','8a:14','אחריו מותר','After the listed public and royal festivals is permitted.','Atomic timing component of az025.c14_public; same list, no extension to every private celebration.',links=['az025.c14_public'],conditions=['after Saturnalia, Kartesim, royal genusia or accession'])
claim('c8_adam_intent','8a:8','הוא קבעם לשם שמים','Adam established the days for Heaven.','Atomic intention component of az025.c8_intent; הוא refers to Adam in the continuing narrative.',links=['az025.c8_intent'])
claim('c8_other_intent','8a:8','והם קבעום לשם עבודת כוכבים','They established the days for idolatry.','Atomic contrasting intention component of az025.c8_intent; collective הם is not expanded to named historical persons.',links=['az025.c8_intent'],uncertainty=['The collective הם remains unnamed in this source segment.'])
composition=[dict(composite_id='az025.c14_public',atomic_component_ids=['az024.c14_before','az024.c14_after'],rule='Retain composite for joined source context; a proposition-counting or atomic export substitutes the two component IDs and excludes the composite from independent proposition counts.'),dict(composite_id='az025.c8_intent',atomic_component_ids=['az024.c8_adam_intent','az024.c8_other_intent'],rule='Retain contrast composite; atomic export selects the two intention components and does not count the composite as a third independent proposition.')]
notes={
'F01':('REPAIRED_PRODUCER', 'Added a separate 8a:11 citation claim, source-explicit support edge, Rav Yehuda transmitter and Shmuel quoted-authority scopes. The 8a:10 citation remains a different occurrence.'),
'F02':('READER_ONLY_PRESERVED','Producer c18_extra/e18_text already preserve conditional shorter-verse premise and support. Reader finding remains recorded; no reader edits or inferred agreement.'),
'F03':('READER_ONLY_PRESERVED','Producer e9_ob already connects Nisan-creation objection to seasonal fear. No named date-holder added; reader omission remains unresolved on its own side.'),
'F04':('REPAIRED_PRODUCER_GRANULARITY','Added atomic observation claim for shortening day. Observation was already present in utterance; this is claims-layer enrichment, not newly discovered wholly missing content.'),
'F05':('READER_ONLY_PRESERVED','Producer a15_s and a15_q already distinguish Rav Ashi adducing voice from unattributed Mishnah quoted authority. Reader source remains untouched.'),
'F06':('REPAIRED_PRODUCER','Added Rav Dimi transmitter attribution scopes over treaty utterance and each reciprocal conditional claim. Existing reporting speaker for battles and treaty-party attribution retained.'),
'F07':('UNCERTAINTY_PRESERVED','Mutual treaty parties retained. Roman immediate-voice orientation is plausible contextual inference, not a uniquely named direct speaker. Dimi reporting role is separate. No adjudication by order or invented individual speaker.'),
'F08':('REPRESENTATION_POLICY_PRESERVED','c10_fear assertion_mode describes Adam initial speech; p10_f and e10_cor encode its subsequent correction. Export must carry event-time assertion and final local status separately. No forced change to rejected mode or claim of cosmological error.'),
'F09':('ADDITIVE_ATOMIC_COMPONENTS_WITH_DEDUP_POLICY','Added separate before-prohibited and after-permitted components linked to retained combined claim. Composition map prevents counting composite plus components as three propositions.'),
'F10':('READER_ONLY_PRESERVED','Producer cb4_bar already represents separate baraita quotation proposition in addition to its objection question. Reader granularity finding remains preserved.'),
'F11':('MNEMONIC_RESTRICTION_PRESERVED','e6a/e6b remain editorial reconstruction of mnemonic support; c6_sign expressly says mnemonic, not independent legal proof. Export restriction forbids treating this as halakhic evidentiary support.'),
'F12':('ADDITIVE_ATOMIC_COMPONENTS_WITH_DEDUP_POLICY','Added separate Adam-for-Heaven and unnamed-collective-for-idolatry components. Retained original contrast with explicit composition mapping; no third independent proposition and no expansion of הם.')}
findings=R.read(CMP/'FINDINGS.json')['findings'];assert {f['id'] for f in findings}==set(notes)
dispositions=[dict(finding_id=f['id'],initial_side=f['side'],initial_category=f['category'],initial_assessment=f['assessment'],initial_resolution=f['resolution'],producer_disposition=notes[f['id']][0],reason=notes[f['id']][1]) for f in findings]
coverage=copy.deepcopy(p23['coverage'])
for cell in coverage:
 new=[r for r in records if r['layer']==cell['layer'] and any(e['segment_id']==cell['segment_id'] for e in r['evidence'])]
 if new:
  cell['record_ids'] += [r['id'] for r in new];cell['extraction_result']='records_found';cell['rationale']+=' Repair024 source reread additions: '+' | '.join(r['content'].get('proposition',r['content'].get('surface',r['content'].get('relation',''))) for r in new)
 if cell['layer']=='reconciliation':
  ref=ss[cell['segment_id']]['ref'];related=[f['id'] for f in findings if f['ref']==ref]
  if related:cell['rationale']+=' Repair024 finding dispositions: '+' | '.join(fid+': '+notes[fid][1] for fid in related)
p24={k:copy.deepcopy(v) for k,v in p23.items() if k not in ['records','coverage']};p24['records']=records;p24['coverage']=coverage
# Eight-layer coverage is replaced for identical cells, never extended.
assert {(c['segment_id'],c['layer']) for c in coverage}=={(c['segment_id'],c['layer']) for c in p23['coverage']}

def execute():
 state=R.empty()
 for h in base['proposals']:
  raw=(JOB/'proposals'/(h+'.json')).read_bytes();assert R.sha(raw)==h;prev=state['proposals'];state=R.validate_apply(state,json.loads(raw),ss,j);state['proposals']=prev+[h]
 assert R.encoded(state)==R.encoded(base)
 state=R.validate_apply(state,p23,ss,j);state['proposals']=base['proposals']+[R.sha((OLD/'proposal.json').read_bytes())];assert R.encoded(state)==(OLD/'candidate.json').read_bytes()
 ph=R.sha(R.encoded(p24));state=R.validate_apply(state,p24,ss,j);state['proposals']=s23['proposals']+[ph]
 rec={r['id']:r for r in state['records']};cells={(c['segment_id'],c['layer']):c for c in coverage}
 for r in p23['records']+records:
  for v in r['evidence']:assert r['id'] in cells[v['segment_id'],r['layer']]['record_ids']
  ct=r['content']
  if r['layer']=='attributions':assert ct['scope'] in rec and ct['scope'] in r['links']
  if r['layer']=='positions':assert ct['claim_id'] in r['links'] and (not ct['question_id'] or ct['question_id'] in r['links'])
  if r['layer']=='edges':assert ct['source_id'] in r['links'] and ct['target_id'] in r['links']
 assert len(coverage)==160 and len(cells)==160;assert all(x==215 for x in R.report(state,ss)['completed_by_layer'].values())
 assert len(state['coverage'])==len(s23['coverage']);assert state['open_tails']==s23['open_tails']
 assert all(x=='Avodah Zarah 8b:7' for x in R.report(state,ss)['next_unprocessed_by_layer'].values())
 for n,h in oldpins.items():assert R.sha((OLD/n).read_bytes())==h
 assert R.sha(R.encoded(R.current(JOB)))==A['base_snapshot_sha256'];assert R.read(JOB/'OWNER.json')==A['owner']
 disposition=dict(status='PRODUCER_REPAIR_PROPOSED_PENDING_COMPARATOR_RECHECK',initial_comparison_freeze_sha256=R.sha((CMP/'FREEZE.json').read_bytes()),findings=dispositions,composition=composition,export_restrictions=['Composite and component claims are not independent additive proposition counts.','Adam event-time asserted speech and corrected local status must both remain in downstream representations.','Calendar mnemonic edges are not halakhic proof.'],context_reread=['Avodah Zarah 8a:5-18','Avodah Zarah 8b:1-19','Avodah Zarah 9a:1-2'],context_new_coverage=0,reader_artifacts_modified=False)
 receipt=dict(status='FROZEN_ADDITIVE_REPAIR024_VERIFY_ONLY',authority='Parent /root explicit targeted repair024 dispatch after initial comparison freeze; no canonical promotion authority.',base_snapshot_sha256=A['base_snapshot_sha256'],prior_proposal_sha256=R.sha((OLD/'proposal.json').read_bytes()),prior_candidate_sha256=R.sha((OLD/'candidate.json').read_bytes()),proposal_sha256=ph,candidate_sha256=R.sha(R.encoded(state)),author_sha256=R.sha(Path(__file__).read_bytes()),initial_comparison_freeze_sha256=R.sha((CMP/'FREEZE.json').read_bytes()),original023_pins=oldpins,full_native_replay=dict(base_proposals=19,producer023=1,repair024=1),new_records=len(records),new_records_by_layer={l:sum(r['layer']==l for r in records) for l in R.LAYERS[:-1]},supersessions=0,retained_composites_with_component_policy=composition,core_count=20,coverage_cells=160,new_coverage_cells=0,completed_each_pass=215,next_ref='Avodah Zarah 8b:7',checks=['native load/schema/validate_apply','full base+023+024 replay','exact source quotes and Unicode offsets','typed FK and attribution scopes','dependency link closure','reverse coverage','primary partitions and exact open tails','same 160 cells; no context coverage','all frozen023 bytes unchanged','canonical owner and pointer unchanged'],canonical_writes=False,source_writes=False,reader_writes=False,ml_eligible=False,admission=False,review_state='pending independent repair recheck')
 return {'proposal.json':R.encoded(p24),'candidate.json':R.encoded(state),'DISPOSITIONS.json':R.encoded(disposition),'RECEIPT.json':R.encoded(receipt)}

if __name__=='__main__':
 parser=argparse.ArgumentParser();mode=parser.add_mutually_exclusive_group();mode.add_argument('--freeze',action='store_true');mode.add_argument('--verify-only',action='store_true');args=parser.parse_args()
 outputs=execute()
 if args.freeze:
  for n,b in outputs.items():R.immutable(OUT/n,b)
  pins={n:R.sha(b) for n,b in outputs.items()};pins['author_repair.py']=R.sha(Path(__file__).read_bytes());R.immutable(OUT/'FREEZE.json',R.encoded(dict(status='FROZEN_REPAIR024',files=pins)))
 else:
  f=R.read(OUT/'FREEZE.json')
  for n,pin in f['files'].items():assert R.sha((OUT/n).read_bytes())==pin,n
  for n,b in outputs.items():assert (OUT/n).read_bytes()==b,'non-deterministic '+n
 print(json.dumps(dict(status='PASS',mode='freeze' if args.freeze else 'verify-only',freeze_sha256=R.sha((OUT/'FREEZE.json').read_bytes()),proposal_sha256=R.sha(outputs['proposal.json']),candidate_sha256=R.sha(outputs['candidate.json']),receipt_sha256=R.sha(outputs['RECEIPT.json']),new_records=len(records),coverage_cells=160,new_coverage=0),sort_keys=True))
