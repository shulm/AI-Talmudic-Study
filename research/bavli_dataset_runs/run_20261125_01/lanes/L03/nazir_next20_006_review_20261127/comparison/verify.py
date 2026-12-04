import sys,json
from pathlib import Path
OUT=Path(__file__).parent;ROOT=OUT
while not (ROOT/'research/bavli_production_v1/runner.py').exists():ROOT=ROOT.parent
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'));import runner
read=lambda p:json.loads(p.read_text(encoding='utf-8'));sha=runner.sha
J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_nazir');P=OUT.parent.parent/'nazir/bounded_006_20261127';HEAD='14cfbbf5c198d0c1f35306dd5e66b29ba4555d5a091b8ac1ea6fb79c70abc85f';PH='c1cc4dd9f647e1b79b44e0854314e860ba49e5a804fb67430ce447b2da1791e2'
prep=read(OUT.parent/'SOURCE_READING.json');assert sha((OUT.parent/'SOURCE_READING.json').read_bytes())=='7225941f8b6348e10cd9ac993a0add3310f44d2c9ffe7d508f046b5673a9cf92'
assert sha((P/'VALIDATION_REVISED_PROPOSAL.json').read_bytes())==PH
assert sha((P/'RECEIPT.json').read_bytes())=='d28334f0c41fea93a9420dae6f181616803ef511381cd161e9e8b5818962a6b3'
assert sha((P/'MANIFEST.json').read_bytes())=='dfd3c4bdc0f033b9f572369342bdd0c8ddbbc0c10874082a15fab47a97b8762e'
for n,h in read(P/'MANIFEST.json').items():assert sha((P/n).read_bytes())==h
receipt=read(P/'RECEIPT.json');job,segs=runner.load(J);assert job['source_sha256']==prep['source_sha256'];runner.authorize(J,'/root/lead_l01_l03',1)
for f in prep['findings']:
 for e in f['evidence']:
  s=segs[e['segment_id']];assert s['ref']==f['ref'] and s['source_index']==f['source_index'];assert s['text'][e['start_char']:e['end_char']]==e['quote']
head=read(J/'snapshots'/f'{HEAD}.json');assert sha((J/'snapshots'/f'{HEAD}.json').read_bytes())==HEAD
s=runner.empty()
for h in head['proposals']:
 b=(J/'proposals'/f'{h}.json').read_bytes();assert sha(b)==h
 prev=s['proposals'];s=runner.validate_apply(s,json.loads(b),segs,job);s['proposals']=prev+[h]
assert runner.encoded(s)==runner.encoded(head)
p=read(P/'VALIDATION_REVISED_PROPOSAL.json');assert len(p['records'])==209;revised={r['supersedes'] for r in p['records'] if 'supersedes' in r};assert len(revised)==1
rows={r['id']:r for r in head['records']};active={k for k,r in rows.items() if r['release_state']=='valid'};base=read(J/'snapshots'/(receipt['parent_snapshot']+'.json'))
for r in base['records']:
 expected=dict(r)
 if r['id'] in revised:expected['release_state']='superseded'
 assert rows[r['id']]==expected

def strings(v):
 if isinstance(v,str):yield v
 elif isinstance(v,list):
  for x in v:yield from strings(x)
 elif isinstance(v,dict):
  for x in v.values():yield from strings(x)
assert not [(k,x) for k in active for x in strings([rows[k]['content'],rows[k].get('links',[])]) if x in rows and x not in active]
report=runner.report(head,segs);assert report['completed_by_layer']=={k:110 for k in runner.LAYERS}
ep=J/'exports/bounded_006_20261127';em=read(ep/'manifest.json')
for n,h in em['files'].items():assert sha((ep/n).read_bytes())==h

names=['naz005.context.thirty_days naz005.context.no_months_filter', 'naz005.context.yamim_yamimah naz005.context.same_form', 'naz005.context.forms_objection naz005.context.return_arrive naz005.context.yishmael', 'naz005.context.no_match naz005.context.match_preferred', 'naz005.context.interval_distribution', 'naz006.nehorai_reason naz005.context.priest_weight', 'naz005.context.weekly_difference', 'naz005.context.brothers_festival naz005.context.absalom_no_festival', 'naz005.context.brothers_morning naz005.context.absalom_evening', 'naz005.context.forty_years naz005.context.forty_since_request', 'naz005.context.samuel_tenth', 'naz006.thirty_mishnah', 'naz006.duration_source naz006.matna_thirty', 'naz006.padda_twenty_nine', 'naz006.matna_count_q', 'naz006.matna_exegesis', 'naz006.commanded_wine', 'naz006.vow_on_vow', 'naz006.padda_count_basis', 'naz006.thirty_quote naz006.padda_mishnah_q', 'naz006.padda_shaving_day naz006.padda_offering_day naz006.padda_mishnah_label', 'naz006.day31_shaving naz006.padda_day31_q', 'naz006.day30_valid', 'naz006.padda_complete_first', 'naz006.matna_day30_q naz006.matna_partial_day', 'naz006.context.explicit30_invalid naz006.context.complete30', 'naz006.context.two_first31 naz006.context.two_second61', 'naz006.context.padda_pair_q', 'naz006.context.two_first30 naz006.context.two_second60 naz006.context.pair_complete', 'naz006.context.matna_pair_q naz006.context.day30_both', 'naz006.context.partial_novelty naz006.context.single_only_hyp naz006.context.two_partial', 'naz006.context.day59_valid naz006.context.thirty_counted naz006.context.padda59_q', 'naz006.context.padda_relies', 'naz006.context.impure30_all naz006.context.padda_impure_q', 'naz006.context.eliezer_seven naz006.context.eliezer_all_q', 'naz006.context.eliezer_partial_hyp', 'naz006.context.hundred_all naz006.context.hundred_eliezer30 naz006.context.hundred_seven_q naz006.context.hundred_all_q', 'naz006.context.no_partial naz006.context.rl_completion_rule', 'naz006.context.tannaim_q', 'naz006.context.days_two_hyp naz006.context.yoshiyah_hair', 'naz006.context.yonatan_complete', 'naz006.context.alignment_q naz006.context.matna_alignment_hyp naz006.context.padda_alignment_hyp', 'naz006.context.matna_all30 naz006.context.yoshiyah_until naz006.context.yonatan_until', 'naz006.context.week_q naz006.context.week_no_deficit', 'naz006.context.year_q naz006.context.months_year naz006.context.not_days_year']
assert len(names)==len(prep['findings'])==45
mapping=[]
for f,ns in zip(prep['findings'],names):
 ids=ns.split();assert all(k in active for k in ids),(f['id'],ids)
 mapping.append({'reader_id':f['id'],'scope':f['scope'],'producer_ids':ids,'disposition':'represented'})
out={'verdict':'ACCEPT_BOUNDED_WITH_LIMITATIONS','snapshot_sha256':HEAD,'proposal_sha256':PH,'source_reading_sha256':sha((OUT.parent/'SOURCE_READING.json').read_bytes()),'producer_manifest_sha256':sha((P/'MANIFEST.json').read_bytes()),'export_manifest_sha256':sha((ep/'manifest.json').read_bytes()),'reviewer':'/root/rosh_hashanah','method':prep['exposure']+' Exact comparison after initial freeze.','scope':prep['scope'],'mapping':mapping,'core_findings':25,'context_findings':20,'required_repairs':[],'semantic_checks':['Nine prior interval context cores reused; alternate distribution and conditional matching-word preference retained.','Rav Matna numerical30 versus Bar Padda occurrence29 distinct; count claim source-reported, not independently recounted corpus.','Mishnah label30 includes shaving/offering day in Pada account; complete-days and after-the-fact validity separate.','Matna partial-day explanation qualified by explicit complete-days case, not globally negated by later Eliezer discussion.','Two-term schedules, day59, impurity30/hundred and local Eliezer explanation differentiated.','Proposed Yoshiyah/Yonatan alignment remains challenged; Matna alternative does not establish Pada acceptance.'],'checks':{'full_exact_replay':True,'source_offsets_indices':True,'prior_records_preserved':True,'active_dependencies':True,'exports':True,'primary_partitions':True},'records':209,'superseded':1,'completed_by_layer':report['completed_by_layer'],'limits':['Only20core accepted;20context findings not additional coverage certification.','5b1 rhetorical count challenge represented as attributed argumentative claim; no confirmed comparable answer set inferred from it.','Wine of commandment referent and precise interval distribution remain unresolved.','Reported Torah occurrence count is not an independently validated lexical count.','Prior nine context core labels exposed; no fresh/random cohort or whole-tractate acceptance.'],'ml_eligible':False,'all_demanding_tasks':False,'eligible_records':0,'tractate_acceptance':False,'fresh_blind_cohort_credit':0,'random_cohort_credit':0,'resume':'Next5b7 original[9,6],1189segments remain each pass; reuse context through7a1, preserve open duration unit and interpretation scopes. Coordinator controls next wave.'}
runner.immutable(OUT/'VERDICT.json',runner.encoded(out));runner.immutable(OUT/'REPLAY.json',runner.encoded({'snapshot_sha256':HEAD,'replay_pass':True,**report}));m={f.name:sha(f.read_bytes()) for f in OUT.iterdir() if f.is_file() and f.name!='MANIFEST.json'};runner.immutable(OUT/'MANIFEST.json',runner.encoded(m));print(json.dumps({'verdict':m['VERDICT.json'],'manifest':sha((OUT/'MANIFEST.json').read_bytes())}))
