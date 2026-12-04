import sys,json
from pathlib import Path
OUT=Path(__file__).parent;ROOT=OUT
while not (ROOT/'research/bavli_production_v1/runner.py').exists():ROOT=ROOT.parent
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'));import runner
read=lambda p:json.loads(p.read_text(encoding='utf-8'));sha=runner.sha
J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_yevamot');P=OUT.parent.parent/'yevamot/bounded014_20261127';HEAD='594954a6c1ba3993a2939285347c4f384e20eafdece9ddefeb635ad941b27013';PH='eae9822531aaf78ccaa02d82936fc8d4decd13dfe5ce42305052ca631a449005'
prep=read(OUT.parent/'SOURCE_READING.json');assert sha((OUT.parent/'SOURCE_READING.json').read_bytes())=='0bfb9868e3099aca396394d8bc7472bbe0fcf7a0721da0236363c52f1d597576'
assert sha((P/'VALIDATION_REVISED_002_PROPOSAL.json').read_bytes())==PH
assert sha((P/'RECEIPT.json').read_bytes())=='3fbe97a56640d54f25ef86eb6dec0621935cf641659a391ccb678230a7587e5a'
assert sha((P/'MANIFEST.json').read_bytes())=='afa1d61dc91ac8f3f3b66dc166b05fdeb7a3cdb51ec2b213c2cf722542ed8f2f'
for n,h in read(P/'MANIFEST.json').items():assert sha((P/n).read_bytes())==h
receipt=read(P/'RECEIPT.json');job,segs=runner.load(J);assert job['source_sha256']==prep['source_sha256'];runner.authorize(J,'L03/yevamot',2)
for f in prep['findings']:
 for e in f['evidence']:
  s=segs[e['segment_id']];assert s['ref']==f['ref'] and s['source_index']==f['source_index'];assert s['text'][e['start_char']:e['end_char']]==e['quote']
head=read(J/'snapshots'/f'{HEAD}.json');assert sha((J/'snapshots'/f'{HEAD}.json').read_bytes())==HEAD
s=runner.empty()
for h in head['proposals']:
 b=(J/'proposals'/f'{h}.json').read_bytes();assert sha(b)==h
 prev=s['proposals'];s=runner.validate_apply(s,json.loads(b),segs,job);s['proposals']=prev+[h]
assert runner.encoded(s)==runner.encoded(head)
p=read(P/'VALIDATION_REVISED_002_PROPOSAL.json');assert len(p['records'])==193;revised={r['supersedes'] for r in p['records'] if 'supersedes' in r};assert len(revised)==1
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
report=runner.report(head,segs);assert report['completed_by_layer']=={k:278 for k in runner.LAYERS}
ep=J/'exports/bounded014_20261127';em=read(ep/'manifest.json')
for n,h in em['files'].items():assert sha((ep/n).read_bytes())==h
names=['yev013.context.sotah_impurity', 'yev013.context.shimon_intercourse', 'yev013.context.shimon_chalitzah', 'yev013.context.torah_scope yev013.context.rabbinic_countercase', 'yev013.context.hisda_reason yev013.context.rabbinic_model', 'yev013.context.doubt_home', 'yev013.context.doubt_terumah', 'yev013.context.doubt_chalitzah', 'yev013.context.doubt_no_yibbum', 'yev013.context.certain_scope yev013.context.doubt_countercase', 'yev013.context.doubt_impurity_q', 'yev013.context.doubt_impurity_q', 'yev013.context.yosi_married', 'yev013.context.yosi_betrothed yev013.context.yosi_chain', 'yev013.context.yosi_married', 'yev013.context.sages_married yev013.context.sages_betrothed', 'yev013.context.sages_seclusion', 'yev013.context.seclusion_euphemism yev014.why_secluded', 'yev013.context.impurity_extra', 'yev013.context.additional_negative', 'yev013.context.yosi_no_this_negative', 'yev013.context.marriage_words', 'yev014.cowife_question yev014.yehuda_asks', 'yev014.v1.yosi_cowife yev014.v1.yosi_impurity', 'yev014.v1.children_excluded yev014.v1.cowife_included', 'yev014.v1.sages_question yev014.v1.plain_meaning', 'yev014.v1.removed', 'yev014.v2.sages_settled', 'yev014.v2.yosi_question yev014.v2.cowife_exclusion', 'yev014.v2.children_exclusion yev014.v2.cowife_inclusion', 'yev014.baraita.prefer_ineligible_chalitzah', 'yev014.baraita.prefer_eligible_yibbum', 'yev014.eligibility_q yev014.general_eligibility_hyp yev014.general_impact_q', 'yev014.local_eligibility_hyp yev014.returned_divorcee_identification yev014.cowife_yibbum_proof', 'yev014.general_eligibility_restored', 'yev014.context.water_principle', 'yev014.context.both_chalitzah_quote yev014.context.both_q yev014.context.either_chalitzah', 'yev014.context.repair_q yev014.context.she_chalitzah yev014.context.cowife_chalitzah yev014.context.cowife_yibbum', 'yev014.context.hiyya_v1 yev014.context.yohanan_v1_q yev014.context.ami_ask_herself', 'yev014.context.yohanan_herself_settled yev014.context.yohanan_af yev014.context.cowife_af_q', 'yev014.context.nahman_variant yev014.context.yohanan_v2_q yev014.context.cowife_settled yev014.context.herself_af_q', 'yev014.context.repeat_chalitzah yev014.context.repeat_yibbum yev014.context.repeat_eligibility_q', 'yev014.context.repeat_local_hyp yev014.context.repeat_identity_hyp yev014.context.repeat_cowife_proof', 'yev014.context.repeat_general yev014.context.repeat_water', 'yev014.context.repeat_both yev014.context.repeat_either yev014.context.repeat_she yev014.context.repeat_cochal yev014.context.repeat_coyib']
assert len(names)==len(prep['findings'])==45
mapping=[]
for f,ns in zip(prep['findings'],names):
 ids=ns.split();assert all(k in active for k in ids),(f['id'],ids)
 mapping.append({'reader_id':f['id'],'scope':f['scope'],'producer_ids':ids,'disposition':'represented'})
out={'verdict':'ACCEPT_BOUNDED_WITH_LIMITATIONS','snapshot_sha256':HEAD,'proposal_sha256':PH,'source_reading_sha256':sha((OUT.parent/'SOURCE_READING.json').read_bytes()),'producer_manifest_sha256':sha((P/'MANIFEST.json').read_bytes()),'export_manifest_sha256':sha((ep/'manifest.json').read_bytes()),'reviewer':'/root/rosh_hashanah','method':prep['exposure']+' Comparison after initial freeze.','scope':prep['scope'],'mapping':mapping,'core_findings':35,'context_findings':10,'required_repairs':[],'semantic_checks':['Rav Torah/certain sotah scope distinguished from rabbinic/doubtful countercases; seclusion euphemism not universal equivalence.','Yose ben Kiper report preserves marriage/betrothal conditions and specific negative-commandment scope.','Two versions reverse whose view is questioned; co-wife versus offspring exclusions remain conditional alternatives.','Personal eligibility/returned-divorcee proof explicitly rejected; general eligibility restored with Yosef rationale.','Later Yohanan alternative reports and repeated proof attempts remain separate occurrences; no artificial conclusive outcome.'],'checks':{'full_exact_replay':True,'source_offsets_indices':True,'prior_records_preserved':True,'live_dependencies':True,'exports':True,'primary_partitions':True},'records':193,'superseded':1,'completed_by_layer':report['completed_by_layer'],'limits':['Only20core accepted;10context findings not additional coverage.','Source answer sets remain partial; no model-task qualification.','Prior eleven context core labels exposed and disclosed; no fresh blind/random cohort.','Anonymous attribution frames use descriptive metadata with empty person candidates; no person identity inferred from those labels.'],'ml_eligible':False,'all_demanding_tasks':False,'eligible_records':0,'tractate_acceptance':False,'fresh_blind_cohort_credit':0,'random_cohort_credit':0,'resume':'Next11b16; reuse context through12a4 with repeated occurrences and alternative corrections preserved. Coordinator controls next wave.'}
runner.immutable(OUT/'VERDICT.json',runner.encoded(out));runner.immutable(OUT/'REPLAY.json',runner.encoded({'snapshot_sha256':HEAD,'replay_pass':True,**report}));m={f.name:sha(f.read_bytes()) for f in OUT.iterdir() if f.is_file() and f.name!='MANIFEST.json'};runner.immutable(OUT/'MANIFEST.json',runner.encoded(m));print(json.dumps({'verdict':m['VERDICT.json'],'manifest':sha((OUT/'MANIFEST.json').read_bytes())}))
