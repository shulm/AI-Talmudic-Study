"""Additive response to KER-CMP-001/002; preserve 003 unresolved and 004 reader-side."""
import copy
import json
import pathlib
import sys

ROOT=pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'))
import runner
P=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_keritot')
LANE=pathlib.Path(__file__).parent
CMP=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/review/L02_resume_20261126/keritot_cmp_91a2a20c_20261127.json')
assert runner.sha(CMP.read_bytes())=='d402fca8421064ceb304e4b287ad1959ca81db7294862a5b234f5c0fa942249d'
EXPECTED='91a2a20c48916616ff97a3b4964b95c99a02e300be77ae9812940cc384cd2b9f'
assert runner.read(P/'CURRENT.json')['snapshot_sha256']==EXPECTED
assert runner.read(P/'OWNER.json')==dict(owner='/root/bava_metzia',epoch=2)
before=runner.replay(P)
meta,segments=runner.load(P)
state=runner.current(P)
byref={s['ref']:s for s in segments.values()}
R=[]
PREFIX='ker.e2.cmp1.'
def ev(ref,quote):
 s=byref['Keritot '+ref]; n=s['text'].index(quote)
 return dict(segment_id=s['id'],start_char=n,end_char=n+len(quote),quote=quote)
def add(key,layer,evidence,content,links=(),uncertainty=()):
 rid=PREFIX+key
 R.append(dict(id=rid,layer=layer,evidence=evidence,content=content,links=list(links),uncertainty=list(uncertainty),origin='source_paraphrase'))
 return rid
baraita=[ev('3b:22','בעבודת כוכבים אינו חייב אלא על דבר שיש בו מעשה כגון שזיבח וקיטר וניסך והשתחוה')]
challenge=[ev('3b:22','וקשיא לן השתחואה לית בה מעשה')]
bu=add('baraita.utterance','utterances',baraita,dict(textual_voice='unnamed cited baraita',discourse_role='quoted act-requirement rule and examples, within preserved composite',composition='composite'),['ker.e2.b5.worship.baraita.u'])
ba=add('baraita.attribution','attributions',baraita,dict(surface='unnamed cited baraita introduced by מיתיבי',role='quoted_authority',candidates=[],scope='Only the cited rule requiring an act for idolatry liability and its slaughter/incense/libation/bowing examples; excludes the ensuing anonymous וקשיа לן challenge.',transmission_chain=[]),[bu,'ker.e2.b5.worship.baraita.c'])
cu=add('challenge.utterance','utterances',challenge,dict(textual_voice='anonymous Gemara',discourse_role='anonymous challenge concerning bowing after the cited baraita',composition='atomic'),['ker.e2.b5.worship.baraita.u','ker.e2.b5.worship.baraita.q'])
ca=add('challenge.attribution','attributions',challenge,dict(surface='וקשיא לן',role='anonymous',candidates=[],scope='The anonymous challenge that bowing lacks an act, distinct from the preceding cited-baraita voice.',transmission_chain=[]),[cu,'ker.e2.b5.worship.baraita.q'])

prohibition=[ev('3b:29','אמר אביי האי מאן דבעי למיצמד זיבורא ועקרבא אסור')]
exception=[ev('3b:29','ואי קאתו בתריה שרי')]
full=[ev('3b:29','אמר אביי האי מאן דבעי למיצמד זיבורא ועקרבא אסור ואי קאתו בתריה שרי')]
unc=['Source term זיבורא retained without taxonomic precision. Atomic components supplement, and do not replace or count as omissions of, the preserved composite claim.']
pc=add('binding.prohibition','claims',prohibition,dict(proposition='Abaye prohibits binding זיבורא and a scorpion, subject to the stated defensive-pursuit exception.',conditions=['binding זיבורא and scorpion','subject to exception when they pursue the person'],scope='Prohibition component of Keritot 3b:29; qualified by the following ואי clause.',assertion_mode='asserted'),['ker.e2.b5.abaye.animals.c','ker.e2.b5.abaye.animals.u','ker.e2.b5.abaye.animals.a'],unc)
ec=add('binding.pursuit_exception','claims',exception,dict(proposition='If they pursue the person, the binding is permitted.',conditions=['זיבורא and scorpion pursue the person','same binding action as preceding clause'],scope='Defensive-pursuit exception in Keritot 3b:29, within Abaye’s statement.',assertion_mode='conditional'),['ker.e2.b5.abaye.animals.c','ker.e2.b5.abaye.animals.u','ker.e2.b5.abaye.animals.a'],unc)
pp=add('binding.prohibition.position','positions',prohibition,dict(holder_candidates=['אביי'],claim_id=pc,question_id=None,conditions=['binding זיבורא and scorpion','subject to defensive-pursuit exception'],local_status='Prohibition component; not an exceptionless prohibition.'),[pc,'ker.e2.b5.abaye.animals.p'],unc)
ep=add('binding.exception.position','positions',full,dict(holder_candidates=['אביי'],claim_id=ec,question_id=None,conditions=['they pursue the person'],local_status='Express conditional permission; not blanket permission.'),[ec,'ker.e2.b5.abaye.animals.p'],unc)
qe=add('binding.qualification','edges',full,dict(source_id=ec,target_id=pc,relation='qualification',explicitness='source_explicit'),[ec,pc])

# Add an unresolved interpretation note in supported schema layers, leaving both originals intact.
lip=[ev('4a:1','אבל בעלמא עקימת שפתיו הוי מעשה')]
ambiguity=['KER-CMP-003 remains unresolved: reader takes this as continuation of Rava; producer took it as anonymous implication. No renewed speaker marker occurs. The named candidate Rava is not a resolved attribution, and the alternative is an unnamed textual voice. Exact-holder qualification unavailable.']
lu=add('lips.unresolved_voice','utterances',lip,dict(textual_voice='Unresolved: continuation of Rava or anonymous Gemara implication',discourse_role='preserved alternative voice readings of the lip-movement implication',composition='uncertain'),['ker.e2.b5.lips.general.u'],ambiguity)
la=add('lips.unresolved_attribution','attributions',lip,dict(surface='אבל בעלמא עקימת שפתיו הוי מעשה (no renewed speaker marker)',role='speaker',candidates=['רבא'],scope='Unresolved voice for this clause: Rava continuation versus anonymous implication. Rava is the sole named candidate, not a selected holder; original anonymous reading retained.',transmission_chain=[]),[lu,'ker.e2.b5.lips.general.a','ker.e2.b5.lips.general.p'],ambiguity)

coverage=[]
for c0 in state['coverage']:
 matches=[r['id'] for r in R if r['layer']==c0['layer'] and any(e['segment_id']==c0['segment_id'] for e in r['evidence'])]
 if matches:
  c={k:copy.deepcopy(v) for k,v in c0.items() if k!='proposal_execution'}
  c['record_ids']+=matches
  c['extraction_result']='records_found'
  c['rationale']+=' Targeted additive KER-CMP correction: cited versus challenging voice, explicit qualification between already-present composite components, or unresolved voice alternatives. No new visited source scope or independent approval.'
  coverage.append(c)
proposal={k:meta[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256']}
proposal.update(owner='/root/bava_metzia',epoch=2,execution=dict(route='interactive_agent',agent_id='/root/bava_metzia',model_id=None),records=R,coverage=coverage,open_tails=state['open_tails'])
trial=runner.validate_apply(state,proposal,segments,meta)
trialrecords={r['id']:r for r in trial['records']}
assert all(runner.encoded(r)==runner.encoded(trialrecords[r['id']]) for r in state['records'])
assert runner.report(trial,segments)['completed_by_layer']==before['completed_by_layer']
assert not any(r.get('supersedes') for r in R)
dest=LANE/'keritot_cmp_typed_correction_proposal.json'
runner.immutable(dest,runner.encoded(proposal))
submit=runner.submit(P,dest,'/root/bava_metzia',2)
replay=runner.replay(P)
exportpath=P/'exports'/('cmp_typed_'+submit['snapshot_sha256'][:12])
runner.export(P,exportpath)
receipt=dict(status='PRODUCER_TYPED_CORRECTION_PENDING_INDEPENDENT_EXACT_RECHECK',run_id='run_20261125_01',owner='/root/bava_metzia',epoch=2,
 comparison_sha256=runner.sha(CMP.read_bytes()),comparison_verdict_unchanged='LIMITED_COMPARISON_REVIEW_NEEDED_NO_TRACTATE_ADMISSION',
 previous_snapshot_sha256=EXPECTED,snapshot_sha256=submit['snapshot_sha256'],proposal_sha256=submit['proposal_sha256'],proposal_path=dest.relative_to(ROOT).as_posix(),
 source_sha256=meta['source_sha256'],schema_sha256=meta['schema_sha256'],protocol_sha256=meta['protocol_sha256'],
 production_git_commit='15bba19d80273232b4554dfe507ceb37e97843a2',run_contract_sha256='6e6f3bb4c0095a47cb7e5b07b1e296e76dd7d67fdbea34995054354c914c5174',
 findings={'KER-CMP-001':dict(response='Added precise quoted-baraita and anonymous-challenge voice scopes; preserved composite.',records=[bu,ba,cu,ca]),
 'KER-CMP-002':dict(response='Added two atomic claim/position components and exception-to-prohibition qualification; existing proposition content was present, not newly discovered omitted content.',records=[pc,ec,pp,ep,qe]),
 'KER-CMP-003':dict(response='UNRESOLVED; both voice readings retained without chosen holder or qualification.',records=[lu,la]),
 'KER-CMP-004':dict(response='Reader-side anchor issue; no producer correction and no modification to reader files.',records=[])},
 original_record_count=len(state['records']),all_original_records_byte_equivalent=True,new_record_count=len(R),supersessions=0,coverage_unchanged=True,
 replay=replay,export_path=str(exportpath),export_manifest_sha256=runner.sha((exportpath/'manifest.json').read_bytes()),
 script_sha256=runner.sha(pathlib.Path(__file__).read_bytes()),next_ref='Keritot 4a:2',remaining_segments_per_pass=1111,
 independent_recheck_completed=False,ml_eligible=False,tractate_delivered=False,
 reproduce=['python -X utf8 research/bavli_production_v1/runner.py replay --job-dir '+P.as_posix(),
 'python -X utf8 research/bavli_production_v1/runner.py export --job-dir '+P.as_posix()+' --output NEW_EMPTY_EXTERNAL_DIRECTORY'])
rf=LANE/'keritot_cmp_typed_correction_receipt.json';runner.immutable(rf,runner.encoded(receipt))
print(json.dumps(dict(snapshot=submit['snapshot_sha256'],proposal=submit['proposal_sha256'],receipt=runner.sha(rf.read_bytes()),manifest=receipt['export_manifest_sha256'],new_records=len(R),replay=replay['replay_pass'],coverage=replay['completed_by_layer']),indent=2))
