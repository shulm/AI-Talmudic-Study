import sys,copy,json
from pathlib import Path
repo=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study')
sys.path.insert(0,str(repo/'research/bavli_production_v1'))
import runner as r
out=Path('F:/Sefaria_QA/makkot_correction_20261129'); job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_makkot')
j,segs=r.load(job); s=r.current(job); base=r.sha(r.encoded(s)); assert base=='e333dd7cc2439e0580d6bb28174c5fe73d28f413663b508fdfbdbf2b5d6345fd'
ledger=r.read(repo/'research/bavli_dataset_runs/run_20261125_01/ASSIGNMENT_LEDGER.json'); owner='/root/makkot_correction_20261129'
a=next(x for x in ledger['jobs'] if x['job_id']=='bavli_makkot');assert a['owner']==owner and a['epoch']==4
old={x['id']:x for x in s['records']}; byref={x['ref']:x for x in segs.values()}
def ev(ref,quote):
 x=byref[ref];start=x['text'].index(quote);return dict(segment_id=x['id'],start_char=start,end_char=start+len(quote),quote=quote)
def bare(x):return {k:copy.deepcopy(v) for k,v in x.items() if k not in ['release_state','review_state','ml_eligible']}
records=[]; mapping={}
fixes=[('ma.r010.actor.a','רב פפא','speaker','הורג ורובע יצילו','Speaker carried from Rav Pappa questioning Abaye at Makkot 6a:5 through 6a:6–7; name is not repeated in this clause.'),('ma.r010.ravaparties.a','רבא','speaker','רבא','Rava identified through the narrative arrival and reply frame; this is attribution by context, not a new explicit אמר רבא formula.'),('ma.r010.shmuel.a','רב יהודה','transmitter','רב יהודה','Rav Yehuda transmits Shmuel; he is not identified here as the holder of Shmuel\'s ruling.'),('ma.r011.rav.a','רב זוטרא בר טוביא','transmitter','רב זוטרא בר טוביא','Rav Zutra bar Tuvia transmits Rav; do not replace Rav with his transmitter or infer a Rav–Shmuel dispute.')]
for oid,name,role,surface,note in fixes:
 x=bare(old[oid]);x['id']=oid+'.ma139fix';x['supersedes']=oid;mapping[oid]=x['id'];x['content'].update(candidates=[name],role=role,surface=surface);x['uncertainty'].append(note)
 if oid=='ma.r010.actor.a':x['evidence'].append(ev('Makkot 6a:5','אמר ליה רב פפא לאביי'))
 records.append(x)
for oid,name in [('ma.r010.shmuel.a','שמואל'),('ma.r011.rav.a','רב')]:
 x=bare(old[oid]);x['id']=oid+'.ma139authority';x['content'].update(candidates=[name],role='quoted_authority',surface=name);x['uncertainty']=['Quoted authority distinguished from the named transmitter; existing transmission chain and source occurrence retained.'];records.append(x)
for suffix,rel,src,evid in [('pappa.objection','objection','ma.r011.pappaq.q',old['ma.r011.pappaq.q']['evidence']),('sexual.qualification','qualification','ma.r011.sexual.c',old['ma.r011.sexual.answer']['evidence'])]:
 records.append(dict(id='ma.ma139fix.'+suffix,layer='edges',evidence=copy.deepcopy(evid),origin='source_paraphrase',uncertainty=['MA139-U1 explanatory scope of the intercourse case remains qualified; this edge asserts only the explicit local restriction.'] if rel=='qualification' else [],links=[src,'ma.r011.success.c'],content=dict(relation=rel,source_id=src,target_id='ma.r011.success.c',explicitness='source_explicit')))
# Explicit dependency closure: revisions of any active records referring to replaced attributions.
while True:
 added=False
 for x in s['records']:
  if x['release_state']!='valid' or x['id'] in mapping:continue
  deps=x['links']+[x['content'].get(k) for k in ['claim_id','question_id','source_id','target_id']]
  if any(d in mapping for d in deps if d):
   y=bare(x);y['id']=x['id']+'.ma139fix';y['supersedes']=x['id'];mapping[x['id']]=y['id'];records.append(y);added=True
 if not added:break
for x in records:
 x['links']=[mapping.get(d,d) for d in x['links']]
 for k in ['claim_id','question_id','source_id','target_id']:
  if k in x['content']:x['content'][k]=mapping.get(x['content'][k],x['content'][k])
coverage=[]
for c in s['coverage']:
 relevant=[x['id'] for x in records if (c['layer']==x['layer'] or c['layer']=='reconciliation') and any(e['segment_id']==c['segment_id'] for e in x['evidence'])]
 if relevant or any(i in mapping for i in c['record_ids']):
  z={k:copy.deepcopy(v) for k,v in c.items() if k!='proposal_execution'};z['record_ids']=list(dict.fromkeys([mapping.get(i,i) for i in c['record_ids']]+relevant));z['extraction_result']='records_found' if z['record_ids'] else c['extraction_result'];z['rationale']+=' Bounded MA139 E1/E2/A1 source recheck and immutable attribution/edge correction; R1/U1/U2 remain restricted, no full-sugya review claim.';coverage.append(z)
p=dict(schema_version=r.VERSION,tractate=j['tractate'],owner=owner,epoch=4,**{k:j[k] for k in ['source_sha256','schema_sha256','protocol_sha256']},execution=dict(route='interactive_agent',agent_id=owner,model_id=None),records=records,coverage=coverage,open_tails=s['open_tails'])
new=r.validate_apply(s,p,segs,j); assert r.report(new,segs)['completed_by_layer']==r.report(s,segs)['completed_by_layer']; assert all(v==253 for v in r.report(new,segs)['completed_by_layer'].values())
r.immutable(out/'proposal.json',r.encoded(p));r.immutable(out/'base_snapshot.json',r.encoded(s))
r.immutable(out/'preflight.json',r.encoded(dict(base_sha256=base,proposal_sha256=r.sha(r.encoded(p)),new_records=len(records),supersessions=mapping,coverage_cells_updated=len(coverage),schema_source_graph_pass=True,restrictions=['MA139-R1 reader status error unchanged','MA139-U1 explanatory inference unresolved','MA139-U2 endpoint scope unresolved'],full_tractate_review=False,ml_eligible=False)))
print((out/'preflight.json').read_text())
