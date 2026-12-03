import json,hashlib,sys,importlib.util,copy
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
P=Path(r'C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/avodah_zarah/detached_20261203_023')
D=Path(r'F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_avodah_zarah_next20_20261203')
ROOT=next(p for p in P.parents if (p/'research/bavli_production_v1/runner.py').exists())
JOB=Path(r'F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_avodah_zarah')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_bytes())
def enc(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
def save(n,x):
 b=enc(x);p=OUT/n
 if p.exists():assert p.read_bytes()==b,n
 else:p.write_bytes(b)
pins={str(P/'FREEZE.json'):'1a6eee558f94f4c9f1b04c1d0c10405da21ebc6ae0af3abfc809f7ac45e3eb42',str(P/'proposal.json'):'a86f0cbfe5244784ba2e742e834722c426939766524d2cd3a95e421a52ff3abe',str(P/'candidate.json'):'54cada10aff7d03261fb24a6205dc9fc66b65bdb174d3f7c743cd04297089797',str(D/'initial_reading.json'):'b81a9844a41e2d7d14486595421d0d62753f5db18b21bf929a47af73e3ac88be',str(D/'self_audit_reading.json'):'63c843e66eb59cf62b0f11347901e4b0ce5fba206b1e68ac03f743322175a069'}
for base,n in [(P,'FREEZE.json'),(D,'FREEZE.json'),(D,'SELF_AUDIT_FREEZE.json'),(D,'COMPLETION_RECEIPT.json')]:
 for f,h in read(base/n)['files'].items():pins[str(base/f)]=h
receipt=read(P/'RECEIPT.json')
for f,h in receipt['production_files'].items():pins[str(ROOT/f)]=h
for f,h in pins.items():assert sha(f)==h,f
spec=importlib.util.spec_from_file_location('native',ROOT/'research/bavli_production_v1/runner.py');R=importlib.util.module_from_spec(spec);spec.loader.exec_module(R)
j,ss=R.load(JOB);base=R.current(JOB);assert R.sha(R.encoded(base))==receipt['base_snapshot_sha256']
before={n:sha(JOB/n) for n in ['CURRENT.json','OWNER.json']}
p=read(P/'proposal.json');initial=read(D/'initial_reading.json');audit=read(D/'self_audit_reading.json')
replay=R.empty()
for h in base['proposals']:
 f=JOB/'proposals'/f'{h}.json';assert sha(f)==h
 prev=replay['proposals'];replay=R.validate_apply(replay,read(f),ss,j);replay['proposals']=prev+[h]
assert R.encoded(replay)==R.encoded(base)
c=R.validate_apply(copy.deepcopy(replay),p,ss,j);c['proposals']=base['proposals']+[sha(P/'proposal.json')]
assert R.encoded(c)==(P/'candidate.json').read_bytes()
for d in [initial,audit]:R.validate_apply(R.empty(),d,ss,d)
core=read(P/'AUTHORIZATION_025.json')['core_coordinates'];ids={x['id'] for x in core};keys={(x['id'],l) for x in core for l in R.LAYERS}
for d in [p,initial,audit]:
 assert len(d['coverage'])==160 and {(x['segment_id'],x['layer']) for x in d['coverage']}==keys
 byid={x['id']:x for x in d['records']};assert len(byid)==len(d['records'])
 for x in d['records']:
  ct=x['content']
  if x['layer']=='attributions':assert ct['scope'] in x['links'] and byid[ct['scope']]['layer'] in ['claims','questions','utterances','positions']
  if x['layer']=='positions':assert ct['claim_id'] in x['links'] and (not ct['question_id'] or ct['question_id'] in x['links'])
  if x['layer']=='edges':assert ct['source_id'] in x['links'] and ct['target_id'] in x['links']
  for e in x['evidence']:
   if e['segment_id'] in ids:assert x['id'] in next(v for v in d['coverage'] if v['segment_id']==e['segment_id'] and v['layer']==x['layer'])['record_ids']
assert all(v==195 for v in R.report(base,ss)['completed_by_layer'].values());assert all(v==215 for v in R.report(c,ss)['completed_by_layer'].values())
assert before=={n:sha(JOB/n) for n in before}
notes=[
'Catalogue, burning/absence and private day/person restrictions preserved; scope of Meir remains qualified.',
'Two calendar intervals preserved; mnemonic support explicitness differs, not a legal proof.',
'Producer has observation in utterance but not standalone narrative claim; fear and eight-day response preserved.',
'Both festive periods and opposing intentions preserved; additive reader splits previously combined intentions.',
'Both creation premises and comparative-shortness answer preserved; reader lacks separate objection edge to seasonal account.',
'First sunset/dawn narrative preserved separately from annual episode; reader separates Eve action; producer marks fear asserted but locally corrected.',
'Both preserve Yehuda transmitter/Shmuel holder and Nahman answer; producer lacks separate Psalm proof claim/edge.',
'Both preserve Matna question and named opposing answers; no Rav/Shmuel dispute manufactured.',
'Both preserve baraita support; producer more explicitly paraphrases even Rome itself.',
'Before/after and personal restriction preserved; additive reader splits timing clauses; combined producer is granularity difference.',
'Producer separates Rav Ashi speaker from quoted Mishnah; reader quotation edge is present but quoted-authority attribution absent.',
'Both preserve day/person exclusion and local confirmation; reader lacks separate day-explanation qualification relation.',
'Both retain own food/drink/servant, figurative sacrifice comparison, and verse support.',
'Producer separately captures counterfactual shorter verse; reader gives conclusion and rhetorical question but no distinct counterfactual claim/support.',
'All thirty-day and subsequent wedding-reason branches preserved; reader adds explicit branch distinction edges.',
'Both preserve Pappa own twelve-month answer versus Pappa transmitting Rava preparatory start.',
'Both preserve visit, thanks, withdrawal/no eating, and important-person distinction; no new maximum invented.',
'Both preserve Yehuda/Shmuel chain and Yosef two-accession solution; reader lacks separate baraita proposition (present as question).',
'Both preserve thirty-two failures and reciprocal pact; producer lacks explicit Dimi transmission link to treaty; national deixis remains contextual.',
'Both preserve Roman proposal, question and Greek answer; open continuation remains beyond core.'
]
matrix=[]
for row,note in zip(core,notes):
 for layer in R.LAYERS:
  z={'ref':row['ref'],'segment_id':row['id'],'layer':layer,'source_text_sha256':row['text_sha256'],'source_based_comparison_note':note}
  for label,d in [('producer',p),('reader_initial',initial),('reader_additive',audit)]:
   cv=next(x for x in d['coverage'] if x['segment_id']==row['id'] and x['layer']==layer)
   z[label]={'coverage':cv,'records':[x for x in d['records'] if x['id'] in cv['record_ids']]}
  matrix.append(z)
save('INITIAL_EVIDENCE_MATRIX.json',{'scope':'NONBLIND separate comparator; all three frozen versions retained','cells':matrix,'core_segments':20,'core_cells':160,'context_credit':0})
save('VALIDATION.json',{'status':'PASS','pins':pins,'native_base_replayed_proposals':len(base['proposals']),'base_sha256':R.sha(R.encoded(base)),'candidate_sha256':R.sha(R.encoded(c)),'canonical_completed_per_layer':195,'candidate_completed_per_layer':215,'reader_initial_native':True,'reader_additive_native':True,'exact_core_cells':160,'canonical_pointers_unchanged':before,'limits':'Mechanical replay and evidence integrity only; no scholarly certification, admission or canonical write.'})
print('PASS: hashes, full native base+proposal replay, candidate bytes, both reader native validations,160cells, canonical195/candidate215.')
