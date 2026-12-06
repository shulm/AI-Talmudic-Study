"""Bounded nonblind P01/P02 additive repair; no canonical writes."""
from pathlib import Path
import sys,json,copy
ROOT=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study')
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'))
import runner as r
OUT=Path(__file__).resolve().parent
OLD=OUT.parent/'detached_20261203_060'
CMP=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/taanit_next20b_20261203')
JOB=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_taanit')
BASE='4c9cce30eaac35e3d9c1c0e185f7f43823b955b289934edb34efb2ca3984d678'
CAND='1f25e583a1cc7f601cc776fc17cbf798572fcdcd87f5c3022ca9e03d0a866024'
assert r.sha((CMP/'FINAL_MANIFEST.json').read_bytes())=='395fb3ee0bef9611ecfa0d94c4cd622a1f100f14ba719ce46310cbc7dfae714a'
assert r.sha((CMP/'FINDINGS.json').read_bytes())=='5a4f8bcc33d1a14ccfa0cacb0c022a56574f2e210e5b3b1f69c8f4ac89dd911b'
manifest=r.read(OLD/'PACKAGE_MANIFEST.json')
for name,h in manifest['files'].items():assert r.sha((OLD/name).read_bytes())==h,name
j,ss=r.load(JOB);base=r.current(JOB)
assert r.sha(r.encoded(base))==BASE
assert r.read(JOB/'OWNER.json')==dict(owner='L04/taanit_resume_20261126',epoch=3)
original=r.read(OLD/'proposal.json');prior=r.validate_apply(base,original,ss,j);prior['proposals']=base['proposals']+[r.sha((OLD/'proposal.json').read_bytes())]
assert r.sha(r.encoded(prior))==CAND
assert r.encoded(prior)==(OLD/'detached_snapshot.json').read_bytes()
P={k:j[k] for k in ['schema_version','tractate','source_sha256','schema_sha256','protocol_sha256']}
P.update(owner='L04/taanit_resume_20261126',epoch=3,execution=dict(route='interactive_agent',agent_id='/root/ta060_writer',model_id=None),records=[],coverage=[],open_tails=prior['open_tails'])
ix={s['ref']:s for s in ss.values()}
def ev(ref,quote):
 s=ix['Taanit '+ref];assert s['text'].count(quote)==1
 a=s['text'].index(quote);return dict(segment_id=s['id'],start_char=a,end_char=a+len(quote),quote=quote)
def edge(key,a,b,relation,evidence,scope):
 ident='ta.det061.'+key
 P['records'].append(dict(id=ident,layer='edges',evidence=evidence,content=dict(source_id=a,target_id=b,relation=relation,explicitness='source_explicit'),origin='source_paraphrase',links=[a,b],uncertainty=[scope]))
 return ident
friday=edge('reading.friday.qualifies','ta.det060.reading.friday','ta.det060.reading.times','qualification',[ev('26a:8','ערב שבת במנחה לא היו נכנסין מפני כבוד השבת')],'Scope: Friday Mincha entry for maamad reading only. The separate Sabbath-honor support edge and unresolved oral-reading syntax remain unchanged.')
meir=ev('26b:9','שחרית ומוסף מנחה ונעילה כולן יש בהן נשיאת כפים דברי ר"מ')
yehuda=ev('26b:9','מנחה ונעילה אין בהן נשיאת כפים')
yosi_mincha=ev('26b:9','מנחה אין בה נשיאת כפים')
yosi_neila=ev('26b:9','רבי יוסי אומר נעילה יש בה נשיאת כפים')
dispute=ev('26b:10','במאי קמיפלגי')
my=edge('blessing.yehuda.meir','ta.det060.baraita.yehuda.afternoon','ta.det060.baraita.meir','distinction',[meir,yehuda,dispute],'Scope: Mincha and Neila on the listed fast occasions; Yehuda disallows both while Meir allows both. No claim of disagreement at Shacharit or Musaf.')
mi=edge('blessing.yosi.meir','ta.det058.context.yosi','ta.det060.baraita.meir','distinction',[meir,yosi_mincha,dispute],'Scope: Mincha only; Yosi disallows it and Meir allows it. Yosi agrees with Meir at Neila. No Yosi Shacharit/Musaf contrast asserted.')
yi=edge('blessing.yosi.yehuda','ta.det058.context.yosi','ta.det060.baraita.yehuda.afternoon','distinction',[yehuda,yosi_neila,dispute],'Scope: Neila only; Yosi allows it and Yehuda disallows it. Both disallow Mincha. No Yosi Shacharit/Musaf contrast asserted.')
active={x['id']:x for x in prior['records'] if x['release_state']=='valid'}
allrows=list(active.values())+P['records']
for ref in ['26a:8','26b:9','26b:10']:
 sid=ix['Taanit '+ref]['id']
 for layer in ['edges','reconciliation']:
  old=next(x for x in prior['coverage'] if x['segment_id']==sid and x['layer']==layer)
  cv={k:copy.deepcopy(old[k]) for k in ['segment_id','layer','extraction_state','extraction_result','record_ids','rationale']}
  if layer=='edges':
   cv['record_ids']=[x['id'] for x in allrows if x['layer']=='edges' and any(e['segment_id']==sid for e in x['evidence'])];cv['extraction_result']='records_found'
  cv['rationale']+=' Nonblind repair061 source reread: '+('P01 adds explicit Friday-Mincha qualification of the general reading claim; original reason edge retained.' if ref=='26a:8' else 'P02 adds three contrary-outcome distinctions, scoped Meir/Yehuda Mincha+Neila, Meir/Yosi Mincha, Yehuda/Yosi Neila;26b10 explicitly asks the ground of the dispute. No Yosi Shacharit/Musaf dispute or final-ruling override inferred.')+' No new core or context credit.'
  P['coverage'].append(cv)
assert len(P['records'])==4 and len(P['coverage'])==6
state=r.validate_apply(prior,P,ss,j);state['proposals']=prior['proposals']+[r.sha(r.encoded(P))]
assert set(r.report(state,ss)['completed_by_layer'].values())=={761}
assert set(r.report(state,ss)['next_unprocessed_by_layer'].values())=={'Taanit 26b:14'}
for cv in P['coverage']:
 if cv['layer']=='edges':assert set(cv['record_ids'])=={x['id'] for x in allrows if x['layer']=='edges' and any(e['segment_id']==cv['segment_id'] for e in x['evidence'])}
assert all(active[x['content'][key]]['layer']=='claims' for x in P['records'] for key in ['source_id','target_id'])
assert r.read(JOB/'CURRENT.json')['snapshot_sha256']==BASE
# Original candidate records and unrelated coverage are unchanged, including inherited failures.
newmap={x['id']:x for x in state['records']}
assert all(newmap[x['id']]==x for x in prior['records'])
exceptions=r.read(CMP/'SCOPE_EXCEPTIONS.json');assert len(exceptions)==4
for x in exceptions:assert newmap[x['id']]['content']['scope']==x['scope']
disposition=dict(status='PRODUCER_TARGETED_REPAIR_PENDING_SAME_COMPARATOR_RECHECK',start_at_utc='2026-12-03T20:29:24+00:00',comparison_manifest_sha256=r.sha((CMP/'FINAL_MANIFEST.json').read_bytes()),findings_sha256=r.sha((CMP/'FINDINGS.json').read_bytes()),original060_candidate_sha256=CAND,repair_sha256=r.sha(r.encoded(P)),candidate061_sha256=r.sha(r.encoded(state)),findings=[dict(id='P01',disposition='accepted graph omission; additive qualification',new_ids=[friday],refs=['Taanit26a:8']),dict(id='P02',disposition='accepted graph omission; three scoped outcome distinctions',new_ids=[my,mi,yi],refs=['Taanit26b:9','Taanit26b:10'])],scope_notes={x['id']:x['uncertainty'] for x in P['records']},preserved_findings=['U01 immersion attribution remains unresolved, excluded from categorical scholar-choice use','R01 reader explanatory-voice omission remains separate; reader untouched','R02 reader status-target conflation remains separate; reader untouched','All G01/G02/G03 granularity and C01 context limits retained'],inherited_scope_failures=exceptions,original060_dependency_scope='Comparator PASS491 retained; not a whole-history clean-scope claim',inherited_qualifications_sha256=r.sha((OLD/'INHERITED_QUALIFICATIONS.json').read_bytes()),original_package_sha256=r.sha((OLD/'PACKAGE_MANIFEST.json').read_bytes()),preserve='Original060 freeze and prefreeze failure, all prior initial readings and errors,405engineering-only publication status; no review or admission inferred from repair',validation='Native base→060→061 ordered apply PASS; exact original quotes, typed endpoints, reverse coverage, unchanged prior records and open tails; native accepted-history replay already pinned in060, not newly claimed here',new_core_credit=0,core_segments=20,core_cells=160,updated_existing_cells=6,completed_each_pass=761,canonical_completed_each_pass=741,canonical_writes=False,ml_eligible=False,admission=False)
outputs={'repair061.json':r.encoded(P),'detached061_snapshot.json':r.encoded(state),'DISPOSITION.json':r.encoded(disposition)}
if '--verify-only' in sys.argv:
 for name,b in outputs.items():assert (OUT/name).read_bytes()==b,name
 f=r.read(OUT/'FREEZE.json');assert f['author_sha256']==r.sha(Path(__file__).read_bytes())
 for name,b in outputs.items():assert f['artifacts'][name]==r.sha(b)
 print(json.dumps(dict(status='VERIFY_ONLY_PASS_NO_WRITES',repair_sha256=disposition['repair_sha256'],candidate_sha256=disposition['candidate061_sha256'],new_core_credit=0,canonical_unchanged=True)))
else:
 from datetime import datetime,timezone
 for name,b in outputs.items():r.immutable(OUT/name,b)
 f=dict(status='DETACHED061_REPAIR_FROZEN_PENDING_RECHECK',frozen_at_utc=datetime.now(timezone.utc).isoformat(),author_sha256=r.sha(Path(__file__).read_bytes()),artifacts={name:r.sha(b) for name,b in outputs.items()},parent060_candidate_sha256=CAND,canonical_base_sha256=BASE,new_core_credit=0,canonical_writes=False,ml_eligible=False,admission=False)
 r.immutable(OUT/'FREEZE.json',r.encoded(f));print(json.dumps(f))
