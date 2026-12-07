from pathlib import Path
import sys,copy,datetime,collections
sys.path.insert(0,'C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1')
import runner as r
O=Path(__file__).resolve().parent;P=O.parent;J=P.parent/'bavli_bekhorot'
j,ss=r.load(J);base=r.current(J);old=r.read(P/'producer_r1/PROPOSAL.json');p=copy.deepcopy(old)
assert r.sha(r.encoded(base))=='e485048c56fd9c25e5c843aaa61f93f304785b0b6120f0822c721fdb1774f360'
review=P/'comparator/ADDENDUM_DELTA_REVIEW.json';assert r.sha(review.read_bytes())=='a3e9ce7ee3289e2cae3698d4d6f5c9ce3650148372855ff8f841ec8b34086e8c'
pre='beh.next20.20261202r1.';newpre='beh.next20.20261202r2.'
mapping={x['id']:x['id'].replace(pre,newpre,1) for x in old['records']}
by={s['ref']:s for s in ss.values()}
for n in [10,12]:
 s=by[f'Bekhorot 15b:{n}'];a=pre+f'c{n}ma';b=pre+f'c{n}mb'
 p['records'].append(dict(id=newpre+f'e{n}temporal',layer='edges',origin='source_paraphrase',evidence=[dict(segment_id=s['id'],start_char=0,end_char=len(s['text']),quote=s['text'])],links=[a,b],uncertainty=[],content=dict(source_id=a,target_id=b,relation='distinction',explicitness='source_explicit')))
for x in p['records']:
 x['id']=mapping.get(x['id'],x['id']);x['links']=[mapping.get(v,v) for v in x['links']]
 for k in ['claim_id','question_id','source_id','target_id']:
  if k in x['content']:x['content'][k]=mapping.get(x['content'][k],x['content'][k])
p['open_tails']=[mapping.get(v,v) for v in p['open_tails']]
obs=r.read(P/'producer_r1/PRODUCTION_OBSERVATIONS.json');obs['revision_after_independent_comparison']=str(review)
for c,o in zip(p['coverage'],obs['observations']):
 assert (c['segment_id'],c['layer'])==(o['segment_id'],o['layer'])
 ids=[x['id'] for x in p['records'] if x['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in x['evidence'])]
 c['record_ids']=ids;c['extraction_result']='records_found' if ids else 'none_found_after_pass'
 if ss[c['segment_id']]['ref'] in ['Bekhorot 15b:10','Bekhorot 15b:12']:
  c['rationale']='Source reread: misuse liability before redemption is contrasted explicitly with absence of liability after redemption within the same sanctity regime. Both endpoint claims and their temporal distinction are retained; offspring and redemption rules remain separate. Pass='+c['layer']+'. '+('Source-anchored records listed.' if ids else 'No additional record in this layer after source-specific recheck.')
 o['record_ids']=ids;o['observation']=c['rationale'];o['uncertainties']=[u for x in p['records'] if x['id'] in ids for u in x['uncertainty']]
result=r.validate_apply(base,p,ss,j)
assert r.sha(r.encoded(r.current(J)))==r.sha(r.encoded(base))
for name,data in [('PROPOSAL.json',p),('PRODUCTION_OBSERVATIONS.json',obs),('LINEAGE.json',dict(previous_proposal_sha256=r.sha(r.encoded(old)),record_id_mapping=mapping,new_record_ids=[newpre+'e10temporal',newpre+'e12temporal'],canonical_supersedes=[],semantic_changes=['AD01 temporal distinction 15b10','AD02 temporal distinction 15b12'],all_prior_uncertainties_preserved=True)),('DEPENDENCIES.json',dict(base_snapshot_sha256=r.sha(r.encoded(base)),same_proposal_links={x['id']:x['links'] for x in p['records'] if x['links']},open_tails=p['open_tails'])),('VALIDATION.json',dict(status='DETACHED_VALIDATE_APPLY_PASS',proposal_sha256=r.sha(r.encoded(p)),records=len(p['records']),records_by_layer=dict(collections.Counter(x['layer'] for x in p['records'])),coverage_cells=len(p['coverage']),zero_cells=sum(c['extraction_result']=='none_found_after_pass' for c in p['coverage']),base_unchanged=True,canonical_promotion=False,ml_eligible=False))]:r.immutable(O/name,r.encoded(data))
r.immutable(O/'FREEZE.json',r.encoded(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),phase='post-addendum-delta-correction',files={v.name:r.sha(v.read_bytes()) for v in O.glob('*') if v.is_file() and v.name!='FREEZE.json'})))
print(r.encoded(r.read(O/'VALIDATION.json')).decode());print('FREEZE',r.sha((O/'FREEZE.json').read_bytes()))
