import sys,copy
from pathlib import Path
sys.path.insert(0,'C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1');import runner as r
root=Path(__file__).parent;v3=root/'producer_v3';out=root/'producer_v4';out.mkdir(exist_ok=True);job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_arakhin');base=r.current(job);j,src=r.load(job);pins=r.read(v3/'PINS.json');assert r.sha(r.encoded(base))==pins['base_snapshot_sha256'];p=r.read(v3/'INITIAL_PROPOSAL.json');o=r.read(v3/'PRODUCER_SOURCE_OBSERVATIONS.json');om={x['ordinal']:x for x in o['core_observations']}
om[217]['layers']['structure']='Rav wig specification followed by anonymous no-declaration inference.'
om[219]['layers']['structure']='Named Rava opening with parenthetical variant followed by anonymous configuration clarification.'
om[219]['layers']['claims']='Anonymous continuation places the inquiry in a wig hanging on a peg; named opening and uncertain attribution scope retained.'
om[227]['layers']['structure']='New Mishnah minimum/maximum, explicit כיצד elaborative question and two enrichment examples.'
byid={x['segment_id']:x for x in o['core_observations']};changes=[]
for c in p['coverage']:
 n=byid.get(c['segment_id'])
 if n and n['ordinal'] in [217,219,225,227]:
  previous=c['rationale'];c['rationale']=n['layers'][c['layer']]+' Context202–241; core210–229 only. Producer-safe bounded repair.'
  if previous!=c['rationale']:changes.append(dict(ordinal=n['ordinal'],layer=c['layer'],before=previous,after=c['rationale']))
assert len(changes)>0
for c in p['coverage']:
 n=byid.get(c['segment_id'])
 if n and n['ordinal']==227 and c['layer']=='questions':assert 'No explicit question' not in c['rationale'] and 'כיצד' in c['rationale']
 if n and n['ordinal']==217:assert 'Rav himself' not in c['rationale']
 if n and n['ordinal']==219:assert 'Rava configuration distinction' not in c['rationale']
r.immutable(out/'INITIAL_PROPOSAL.json',r.encoded(p));c=r.validate_apply(base,p,src,j);ph=r.sha(r.encoded(p));c['proposals']=base['proposals']+[ph];r.immutable(out/'CANDIDATE.json',r.encoded(c));pins.update(proposal_sha256=ph,candidate_sha256=r.sha(r.encoded(c)),prior_v3_proposal_sha256=r.sha((v3/'INITIAL_PROPOSAL.json').read_bytes()));r.immutable(out/'PINS.json',r.encoded(pins));r.immutable(out/'PRODUCER_SOURCE_OBSERVATIONS.json',r.encoded(o));r.immutable(out/'AUTHORIZATION.json',(v3/'AUTHORIZATION.json').read_bytes());r.immutable(out/'SEMANTIC_REPAIR_LOG.json',(v3/'REPAIR_LOG.json').read_bytes());r.immutable(out/'COVERAGE_RATIONALE_REPAIR_LOG.json',r.encoded(dict(reason='V3 typed notes corrected but actual coverage rationales retained stale assertions; v4 fixes proposal coverage and rebuilds all bindings',prior_versions_preserved=['v1','v2','v3'],changes=changes,all_affected_rationales_inspected=True,records_unchanged=p['records']==r.read(v3/'INITIAL_PROPOSAL.json')['records'],independent_reader_outputs_seen=False,canonical_submission=False)))
(out/'verify_package.py').write_text((v3/'verify_package.py').read_text().replace('/producer_v3','/producer_v4'),encoding='utf-8');print(ph,pins['candidate_sha256'])
