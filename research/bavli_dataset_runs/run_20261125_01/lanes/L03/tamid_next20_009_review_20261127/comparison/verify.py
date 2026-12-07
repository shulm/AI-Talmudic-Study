import sys,json
from pathlib import Path
OUT=Path(__file__).parent;ROOT=OUT
while not (ROOT/'research/bavli_production_v1/runner.py').exists():ROOT=ROOT.parent
sys.path.insert(0,str(ROOT/'research/bavli_production_v1'));import runner
read=lambda p:json.loads(p.read_text(encoding='utf-8'));sha=runner.sha
J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_tamid');P=OUT.parent.parent/'tamid/bounded_009_20261127';HEAD='80dcb20e83ab15a11e69d2320ed884f4956bfb73bdef8dd7db782c5e51863a9f';PH='597c7b95936b9584acd758e7a5ffd66218c6742aec2157e46401d579053b799e'
prep=read(OUT.parent/'SOURCE_READING.json');assert sha((OUT.parent/'SOURCE_READING.json').read_bytes())=='ea34b6946b947eec910b15933ee83b34a7ad60ba032a794655a37f75b5912d03'
assert sha((P/'PROPOSAL.json').read_bytes())==PH;assert sha((P/'MANIFEST.json').read_bytes())=='9b987463a44af713db47f59a5964247b3978e122ac4cf09555f1d42d457539a3'
for n,h in read(P/'MANIFEST.json')['files'].items():assert sha((P/n).read_bytes())==h
job,segs=runner.load(J);assert job['source_sha256']==prep['source_sha256']
for f in prep['findings']:
 for e in f['evidence']:
  s=segs[e['segment_id']];assert s['ref']==f['ref'] and s['source_index']==f['source_index'];assert s['text'][e['start_char']:e['end_char']]==e['quote']
head=read(J/'snapshots'/f'{HEAD}.json');assert sha((J/'snapshots'/f'{HEAD}.json').read_bytes())==HEAD
s=runner.empty()
for h in head['proposals']:
 b=(J/'proposals'/f'{h}.json').read_bytes();assert sha(b)==h
 prev=s['proposals'];s=runner.validate_apply(s,json.loads(b),segs,job);s['proposals']=prev+[h]
assert runner.encoded(s)==runner.encoded(head)
p=read(P/'PROPOSAL.json');assert len(p['records'])==250;revised={r['supersedes'] for r in p['records'] if 'supersedes' in r};assert len(revised)==1
rows={r['id']:r for r in head['records']};active={k for k,r in rows.items() if r['release_state']=='valid'}
def strings(v):
 if isinstance(v,str):yield v
 elif isinstance(v,list):
  for x in v:yield from strings(x)
 elif isinstance(v,dict):
  for x in v.values():yield from strings(x)
assert not [(k,x) for k in active for x in strings([rows[k]['content'],rows[k].get('links',[])]) if x in rows and x not in active]
report=runner.report(head,segs);assert report['completed_by_layer']=={k:150 for k in runner.LAYERS}
ep=Path('F:/Sefaria_QA/bavli_l03_exports_20261127/tamid_009');em=read(ep/'manifest.json')
for n,h in em['files'].items():assert sha((ep/n).read_bytes())==h
names=['tam009.slaughter tam009.receive', 'tam009.ne_corner tam009.ne_blood tam009.sw_blood', 'tam009.remainder', 'tam009.no_break tam009.pierce tam009.hang', 'tam009.skin_down', 'tam009.head_cut', 'tam009.lowerlegs', 'tam009.finish_skin tam009.heart', 'tam009.forelegs', 'tam009.rightleg tam009.testicles', 'tam009.open', 'tam009.fat_head', 'tam009.innards_handoff', 'tam009.stomach_place tam009.stomach_extent', 'tam009.innards_three tam009.innards_marble', 'tam009.lung_liver tam009.liver_finger tam009.not_move', 'tam009.chest', 'tam009.rightside_cut tam009.spine_avoid', 'tam009.rightside_give tam009.right_liver', 'tam009.neck_ribs', 'tam009.neck_give tam009.neck_trachea tam009.neck_heart tam009.neck_lung', 'tam009.left_upper tam009.left_lower tam009.matching_side tam009.rib_summary', 'tam009.left_give tam009.left_spine tam009.left_spleen', 'tam009.left_larger tam009.right_called_large', 'tam009.tail_give tam009.tail_fat tam009.tail_liverfinger tam009.tail_kidneys', 'tam009.leftleg_give tam009.line', 'tam009.first_pair tam009.head_right tam009.snout tam009.horns', 'tam009.cut_upper tam009.fat_cover', 'tam009.leg_left_hand tam009.first_skin', 'tam009.second tam009.second_right tam009.second_left tam009.second_skin', 'tam009.third tam009.tail_right tam009.tail_fingers tam009.third_organs', 'tam009.third_left tam009.third_skin', 'tam009.fourth tam009.chest_right tam009.neck_left tam009.neck_fingers', 'tam009.fifth tam009.fifth_right tam009.fifth_left tam009.fifth_skin', 'tam009.sixth tam009.sixth_legs', 'tam009.seventh tam009.eighth tam009.ninth', 'tam009.ramp tam009.salt tam009.descend', 'tam008.context.hand_foot', 'tam008.context.binding_why tam008.context.pair tam008.context.dignity tam008.context.custom', 'tam008.context.difference tam008.context.silk tam008.context.gold', 'tam009.thirteen', 'tam009.eight_marble tam009.eight_use', 'tam009.ramp_two tam009.ramp_marble tam009.ramp_silver tam009.ramp_limbs tam009.ramp_vessels', 'tam009.vestibule_two tam009.vestibule_silver tam009.vestibule_gold tam009.bread_in tam009.bread_out', 'tam009.ascend tam009.bread_direction', 'tam009.inner_gold tam009.bread_always', 'tam008.context.marble_q tam008.context.heat tam008.context.heat_chain', 'tam008.context.morning_lemma tam008.context.location_q tam008.context.day tam008.context.hisda', 'tam008.context.baraita_day tam008.context.day_alt tam008.context.obligation', 'tam008.context.morning tam008.context.afternoon']
assert len(names)==len(prep['findings'])==50
mapping=[]
for f,ns in zip(prep['findings'],names):
 ids=ns.split();assert all(k in active for k in ids),(f['id'],ids)
 mapping.append({'reader_id':f['id'],'scope':f['scope'],'producer_ids':ids,'disposition':'represented_with_stated_lexical_limits'})
base=read(J/'snapshots'/(read(P/'RECEIPT.json')['parent_snapshot']+'.json'))
for rr in base['records']:
 expected=dict(rr)
 if rr['id'] in revised:expected['release_state']='superseded'
 assert rows[rr['id']]==expected
out={'verdict':'ACCEPT_BOUNDED_WITH_LIMITATIONS','snapshot_sha256':HEAD,'proposal_sha256':PH,'source_reading_sha256':sha((OUT.parent/'SOURCE_READING.json').read_bytes()),'producer_manifest_sha256':sha((P/'MANIFEST.json').read_bytes()),'export_manifest_sha256':sha((ep/'manifest.json').read_bytes()),'reviewer':'/root/rosh_hashanah','method':prep['exposure']+' Exact comparison after initial freeze.','scope':prep['scope'],'mapping':mapping,'core_findings':46,'context_findings':4,'required_repairs':[],'semantic_checks':['Blood corners/directions and southern remainder distinct.','Dissection sequence, assigned recipients, attached organs, laterality and washing minimum/location preserved.','Nine carriers with hand/item orientations, ramp/salting/Shema destination preserved.','Huna/Hisda reasons unassigned; silk/gold alternatives not used to guess named speakers.','Thirteen tables decomposed by material/location/function; incoming silver/outgoing gold grounded in sanctity principle.','Heating report chain and printed contradictory morning lemma retained without normalization.'],'checks':{'exact_replay':True,'source_offsets_indices':True,'prior_records_preserved':True,'active_dependencies':True,'primary_partition_validation':True,'export_files':True},'records':250,'superseded':1,'completed_by_layer':report['completed_by_layer'],'limits':['Only20cores accepted;4context findings uncounted.','Anatomical anaphora ולא היה מזיזה ממקומה and rib-summary syntax retained literally with uncertainty, not certified anatomical reconstruction.','Morning northeast lemma conflicts with northwest Mishnah/baraita; no silent correction.','Prior context and earlier comparator exposure disclosed; no new random/fresh blind cohort.','No whole-tractate acceptance or demanding-task eligibility.'],'ml_eligible':False,'all_demanding_tasks':False,'eligible_records':0,'tractate_acceptance':False,'fresh_blind_cohort_credit':0,'random_cohort_credit':0,'resume':'Next31b11; reuse prior context through31b14, preserve contradiction and source uncertainty;57 original segments remain each layer.'}
runner.immutable(OUT/'VERDICT.json',runner.encoded(out));runner.immutable(OUT/'REPLAY.json',runner.encoded({'snapshot_sha256':HEAD,'replay_pass':True,**report}));m={f.name:sha(f.read_bytes()) for f in OUT.iterdir() if f.is_file() and f.name!='MANIFEST.json'};runner.immutable(OUT/'MANIFEST.json',runner.encoded(m));print(json.dumps({'verdict':m['VERDICT.json'],'manifest':sha((OUT/'MANIFEST.json').read_bytes())}))
