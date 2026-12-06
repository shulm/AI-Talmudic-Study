import pathlib,json,hashlib,datetime,collections,re
O=pathlib.Path(__file__).parent
C=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/taanit_next20c_20261203')
R=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_taanit_next20c_20261203')
L=lambda p:json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
H=lambda p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
pins=[]
def pin(p,h):
 assert H(p)==h,str(p); pins.append(dict(path=str(p),sha256=h))
def save(n,x):
 with (O/n).open('x',encoding='utf-8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
pin(C/'FINAL_MANIFEST.json','3ee55c6b6e8097b1d7011b26e103811bdd40b6336a988c286717c543976272a4')
pin(C/'POST_FREEZE_VERIFY_RECEIPT.json','dfc53c378f351635ad982b6859a15e38182a5529546c2de00f9aef440a57a5ff')
M=L(C/'FINAL_MANIFEST.json');assert len(M['files'])==15
for n,h in M['files'].items():pin(C/n,h)
bindings=L(C/'INPUT_BINDINGS.json')
for n,h in bindings.items():pin(n,h)
P=next(pathlib.Path(n).parent for n in bindings if n.endswith('proposal.json'))
for n,h in L(R/'FINAL_MANIFEST.json')['files'].items():pin(R/n,h)
for n,h in L(P/'PACKAGE_MANIFEST.json')['files'].items():pin(P/n,h)
for n,h in L(P/'FREEZE.json')['artifacts'].items():pin(P/n,h)
for n,h in L(C/'UPSTREAM_HISTORY_BINDINGS.json').items():pin(n,h)
qual=L(P/'INHERITED_QUALIFICATIONS.json')
for x in qual['records']:pin(x['path'],x['sha256'])
J=L(R/'neutral_job.json');pin(J['source']['path'],J['source']['sha256'])
D=L(J['source']['path']);segments={}
for i,page in enumerate(D['text']):
 for k,t in enumerate(page):
  sid='seg_'+hashlib.sha256(f'Taanit|{D["versionTitle"]}|{i}|{k}'.encode()).hexdigest()[:20];segments[sid]=dict(text=t,ref=f'Taanit {i//2+1}{"a" if i%2==0 else "b"}:{k+1}')
states=[L(P/'detached_snapshot.json'),L(R/'final/replayed_state.json')];A,B=[{x['id']:x for x in st['records'] if x['release_state']=='valid'} for st in states]
core={s['id']:s['ref'] for s in J['source_coordinate_manifest']}
for records in [A,B]:
 for x in records.values():
  for e in x['evidence']:assert segments[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
cells=L(C/'CELL_MATRIX.json');assert len(cells)==160 and {(c['segment_id'],c['layer']) for c in cells}=={(s,l) for s in core for l in J['required_layers']}
zero_counts=collections.Counter()
for c in cells:
 assert c['ref']==core[c['segment_id']] and c['observation'].strip() and c['zero_disposition'].strip()
 for label,records in [('producer',A),('reader',B)]:
  expected={x['id']:x for x in records.values() if x['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in x['evidence'])}
  assert {x['id']:x for x in c[label+'_records']}==expected
  cov=c[label+'_coverage'];assert set(cov['record_ids'])==set(expected) and cov['extraction_state']=='completed' and cov['rationale'].strip()
  if not expected:zero_counts[label]+=1
maps=L(C/'CLAIM_MAP.json');pcs={x['id'] for x in A.values() if x['layer']=='claims' and any(e['segment_id'] in core for e in x['evidence'])};rcs={x['id'] for x in B.values() if x['layer']=='claims' and any(e['segment_id'] in core for e in x['evidence'])}
assert len(pcs)==57 and len(rcs)==65
assert len(maps['producer_to_reader'])==57 and {x['producer_id'] for x in maps['producer_to_reader']}==pcs
assert len(maps['reader_to_producer'])==65 and {x['reader_id'] for x in maps['reader_to_producer']}==rcs
forward={x['reader_id']:set(x['producer_ids']) for x in maps['reader_to_producer']}
for x in maps['reader_to_producer']:
 assert x['evidence']==B[x['reader_id']]['evidence'] and x['reader_content']==B[x['reader_id']]['content']
 assert x['producer_content']==[A[k]['content'] for k in x['producer_ids']]
for x in maps['producer_to_reader']:
 assert x['evidence']==A[x['producer_id']]['evidence'];assert set(x['reader_ids'])=={rid for rid,ps in forward.items() if x['producer_id'] in ps}
seed={x['id'] for x in L(P/'proposal.json')['records']}|{x['id'] for x in A.values() if any(e['segment_id'] in core for e in x['evidence'])};closure=set(seed)
while True:
 old=len(closure)
 for k in list(closure):closure.update(A[k]['links'])
 if old==len(closure):break
bad=[x['id'] for x in A.values() if x['layer']=='attributions' and (x['content']['scope'] not in A or A[x['content']['scope']]['layer'] not in ['utterances','claims','positions','questions'])]
assert len(closure)==366 and len(bad)==4 and not closure.intersection(bad)
for k in closure:
 x=A[k];c=x['content'];deps=[]
 if x['layer']=='attributions':deps=[c['scope']]
 if x['layer']=='positions':deps=[c['claim_id']]+([c['question_id']] if c['question_id'] else [])
 if x['layer']=='edges':deps=[c['source_id'],c['target_id']]
 assert set(deps)<=set(x['links']) and all(d in A for d in x['links'])
chron=L(C/'CHRONOLOGY.json');dt=lambda s:datetime.datetime.fromisoformat(s.replace('Z','+00:00'))
assert dt(L(P/'FREEZE.json')['frozen_at_utc'])<dt(chron['actual_start_utc'])
assert dt(L(R/'FINAL_MANIFEST.json')['frozen_utc'])<dt(chron['actual_start_utc'])<dt(M['frozen_utc'])<dt(L(C/'POST_FREEZE_VERIFY_RECEIPT.json')['checked_utc'])
source_read=L(C/'SOURCE_READ_RECEIPT.json');refdata={v['ref']:v['text'] for v in segments.values()}
for x in source_read['fully_read']:assert hashlib.sha256(refdata[x['ref']].encode()).hexdigest()==x['text_sha256']
findings=L(C/'FINDINGS.json');assert {f['id'] for f in findings}=={'G01','G02','G03','G04','G05','U01','U02','U03','P00','R00','S00'}
save('inputhashes.json',pins)
save('audit.json',dict(status='PASS_BOUNDED_TECHNICAL_INTAKE_ONLY',mode='Explicitly NONBLIND following immutable intake457; no semantic rerun',scope='Taanit 26b:14–27b:4 exact20/160cells',packet_file_count=17,own_checks=['pins and preserved source/reader bytes','all source quote offsets','exact160 cell membership and zero rationale presence','57producer65reader exhaustive maps, referenced records and inverse relationships','366 closure and four inherited exceptions','timestamp ordering and source receipt hashes'],zero_cells=dict(zero_counts),inherited_attribution_exceptions=bad,findings_preserved=findings,chronology_preserved=chron,own_failures=[dict(kind='read-only inspection encoding failure',detail='Initial Python inspection omitted UTF-8 and raised UnicodeDecodeError under cp1252; reran with -X utf8 and explicit UTF-8. No input writes.')],qualification_text='TA062 bounded exact-version NONBLIND comparison remains AI provisional: all20 core segments and160cells are technically represented; comparator reports no confirmed remaining substantive defect in this window, which this technical intake does not independently adjudicate. Retain G01–G05, U01–U03, inherited named/anonymous composite ruling scope at Taanit26b:15, all prior producer/reader/shared errors and corrections, and four malformed inherited attribution scopes outside the366-record local closure. The prose claim-scope alarm was retracted after schema inspection, not counted as a defect. No whole-tractate or whole-history semantic/typed-scope PASS, admission, ML eligibility, human certification, canonical write or new credit follows.',inherited_qualification_text=qual['restrictions'],accounting=dict(parent_attributed_baseline='1941 mapped +6 historical =1947 comparison; recipe453 reconstructs1921 then453BB20→1941; source3056 unchanged',own_global_reconstruction=False,new_credit=0,own_unique_effort='Undetermined until parent global deduplication; no increment recommended before dedup'),limits=['No substantive source reread or semantic adjudication.','Source full-read and semantic observations are attributed comparator claims; hashes/coordinates checked mechanically.','All original freezes preserved.']))
print(json.dumps(dict(status='PASS',cells=160,producer_claims=57,reader_claims=65,closure=366,exceptions=bad,zero_cells=dict(zero_counts))))
