import json, pathlib, hashlib, datetime, msvcrt, copy
import build_reader as b
D=pathlib.Path(__file__).parent
with (D/'reader_write.lock').open('a+b') as lock:
 lock.seek(0); lock.write(b'0');lock.flush();lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_LOCK,1)
 try:
  first=json.loads((D/'FIRST_READING.json').read_text(encoding='utf-8'))
  final=copy.deepcopy(first)
  additions=[]
  for key,quote,voice,role in [('invite','אמר להם אמרו אתם','Rabbi Shimon bar Yohai','invitation to students to answer'),('request','אמרו לו אמור אתה','students of Rabbi Shimon bar Yohai','request for teacher’s alternative answer')]:
   rid='r_u_control_'+key
   additions.append(dict(id=rid,layer='utterances',evidence=[b.ev('12a:9',quote)],content=dict(textual_voice=voice,discourse_role=role,composition='atomic'),origin='source_paraphrase',uncertainty=[],links=[]))
   additions.append(dict(id='r_a_control_'+key,layer='attributions',evidence=[b.ev('12a:9',quote)],content=dict(surface='אמר להם' if key=='invite' else 'אמרו לו',role='speaker' if key=='invite' else 'collective',candidates=[voice],scope=rid,transmission_chain=[]),origin='source_paraphrase',uncertainty=[],links=[rid]))
  final['records'].extend(additions)
  for cell in final['coverage']:
   if cell['segment_id']==b.S['12a:9']['id']:
    cell['record_ids'].extend(r['id'] for r in additions if r['layer']==cell['layer'])
    if cell['layer']=='reconciliation': cell['rationale']='Students’ answer, geographic objection, Rashbi’s answer, invitation to students and reciprocal request all retained. Dialogue control utterances added in source-only self-correction after first freeze.'
  import jsonschema
  schema=json.load(open('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_production_v1/schema.json',encoding='utf-8-sig'))
  jsonschema.validate(final,schema)
  ids={r['id'] for r in final['records']};assert len(ids)==len(final['records'])
  assert len(final['coverage'])==160
  for r in final['records']:
   assert all(i in ids for i in r['links'])
   for v in r['evidence']:
    t=next(x['text'] for x in b.S.values() if x['id']==v['segment_id'])
    assert t[v['start_char']:v['end_char']]==v['quote']
  for s in b.P['core']:
   spans=sorted((v['start_char'],v['end_char']) for r in final['records'] if r['layer']=='structure' and r['content']['primary'] for v in r['evidence'] if v['segment_id']==s['id'])
   assert spans==[(0,len(s['text']))]
  changes=dict(actual_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),type='additive_source_only_self_correction',producer_exposure=False,first_reading_sha256=hashlib.sha256((D/'FIRST_READING.json').read_bytes()).hexdigest(),added_records=additions,reason='First omission pass recorded control speech but omitted its native utterance/attribution records. Added four records; original records unchanged.',superseded_records=[],omissions_and_qualifications={s['ref']:b.omissions[s['ref'].split(' ')[1]] for s in b.P['core']},unresolved_alternatives=final['open_tails'],not_claimed=['Independent review completed','Canonical promotion','Full tractate coverage','Historical truth of aggadic narration','Named attribution of anonymous Rav/Shmuel alternatives'])
  files={name:b.save(name,obj) for name,obj in [('SELF_CORRECTIONS.json',changes),('FINAL_NATIVE.json',final)]}
  first_hash=hashlib.sha256((D/'FIRST_READING.json').read_bytes()).hexdigest()
  frozen=json.loads((D/'FIRST_FREEZE_MANIFEST.json').read_text(encoding='utf-8'))
  assert first_hash==frozen['first_reading_sha256']
  inputs=json.loads((D/'START_ACK.json').read_text(encoding='utf-8-sig'))['inputs']
  for x in inputs: assert hashlib.sha256(pathlib.Path(x['path']).read_bytes()).hexdigest()==x['sha256']
  manifest=dict(actual_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=files,first_reading_sha256=first_hash,first_freeze_manifest_sha256=hashlib.sha256((D/'FIRST_FREEZE_MANIFEST.json').read_bytes()).hexdigest(),records=len(final['records']),core_segments=20,coverage_cells=160,context_credit=0,all_eight_layers_passed=True,source_only=True,producer_exposure=False,session_id=None,token_usage=None,cost=None,checks=['schema','evidence code-point offsets','primary structure full nonoverlapping partition','unique IDs and resolved links','all input hashes unchanged','first reading unchanged'],qualification='AI provisional, unreviewed, ineligible for ML; historical handoff exposure remains disclosed in START_ACK',mutation_note='Final additions and final freeze made under OS advisory lock. Earlier preparation and first-freeze writes were not lock-wrapped; no canonical or shared job mutation occurred.')
  h=b.save('FINAL_MANIFEST.json',manifest)
  print(json.dumps(dict(files=files,final_manifest_sha256=h,utc=manifest['actual_utc'],records=len(final['records'])),ensure_ascii=False))
 finally:
  lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
