import json,hashlib,sys,datetime
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent
D=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/nedarim_next20c_20261206')
OLD=O.parent/'delegated486_source_intake'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(n,x):(O/n).open('xb').write((json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode())
checks=[]
def check(n,b):
 checks.append(dict(check=n,passed=bool(b)));assert b,n
check('comparison entry hash',sha(D/'MANIFEST.json')=='40e64f91bc1230e12539a4361869f9ace950b6d70aef113cc2f79eb2b443f12c')
man=read(D/'MANIFEST.json');check('15 members',len(man['files'])==15)
for n,h in man['files'].items():check('comparison member '+n,sha(D/n)==h)
mech=read(D/'MECHANICAL_CHECKS.json')
for p,h in mech['bindings'].items():check('pin '+p,sha(p)==h)
paths=[Path(p) for p in mech['bindings']]
P=next(p.parent for p in paths if p.name=='FREEZE_075.json');R=next(p.parent for p in paths if p.name=='FINAL_MANIFEST.json')
ip=read(R/'initial.native.json');add=read(R/'additive.native.json');pp=read(P/'proposal_075.json')
allr={r['id']:r for r in ip['records']+add['records']};sup={r['supersedes'] for r in add['records'] if r.get('supersedes')};active={k:v for k,v in allr.items() if k not in sup}
records=read(D/'RECORDS_COMPARED.json');pro={r['id']:r for r in records['producer']};reader={r['id']:r for r in records['reader_active']}
check('producer records exact original proposal',records['producer']==pp['records'])
check('reader active exact frozen initial/additive records',reader==active)
check('reader superseded IDs preserved',set(records['reader_superseded_ids'])==sup)
maps=read(D/'CLAIM_MAPS.json');pmap=maps['producer_to_reader'];rmap=maps['reader_to_producer']
check('producer 60 claims exactly once',len(pmap)==60 and {x['producer_id'] for x in pmap}=={k for k,v in pro.items() if v['layer']=='claims'})
check('reader 69 claims exactly once',len(rmap)==69 and {x['reader_id'] for x in rmap}=={k for k,v in reader.items() if v['layer']=='claims'})
for x in pmap:
 assert x['producer_record']==pro[x['producer_id']]
 assert x['reader_ids'] and all(k in reader for k in x['reader_ids'])
 assert x['reader_records']==[reader[k] for k in x['reader_ids']]
for x in rmap:
 assert x['reader_record']==reader[x['reader_id']] and all(k in pro for k in x['producer_ids'])
check('map embedded records and bidirectional endpoint existence',True)
coords=read(OLD/'source_coordinates_additive.json')['coordinates'];core={x['id'] for x in coords if x['role']=='core'}
contextonly=[x for x in rmap if not x['producer_ids']]
check('six unmapped reader claims are context-only',len(contextonly)==6 and all(not any(e['segment_id'] in core for e in reader[x['reader_id']]['evidence']) for x in contextonly))
sourcepath=next(p for p in paths if p.name=='Wikisource Talmud Bavli.json');src=read(sourcepath);byid={};byref={}
for i,pg in enumerate(src['text']):
 for k,t in enumerate(pg):
  sid='seg_'+hashlib.sha256('|'.join(['Nedarim',src['versionTitle'],str(i),str(k)]).encode()).hexdigest()[:20];ref=f'Nedarim {i//2+1}{"a" if i%2==0 else "b"}:{k+1}'
  byid[sid]=t;byref[ref]=t
for r in list(pro.values())+list(reader.values()):
 for e in r['evidence']:assert byid[e['segment_id']][e['start_char']:e['end_char']]==e['quote']
check('all compared evidence offsets match original',True)
cells=read(D/'CELL_AUDIT_160.json');layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
check('160 exact cells',len(cells)==160 and {(x['segment_id'],x['layer']) for x in cells}=={(sid,l) for sid in core for l in layers})
for c in cells:
 assert c['source_text']==byid[c['segment_id']]==byref[c['ref']]
 assert c['source_reread'] and c['layer_audit'] and c['uncertainty']
 for rs,key in [(pro,'producer_ids'),(reader,'reader_ids')]:assert set(c[key])=={r['id'] for r in rs.values() if r['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence'])}
check('cell exact source and record inventories with assertion presence',True)
findings=read(D/'FINDINGS.json')
for f in findings:
 for rid in f.get('record_ids',[]):assert rid in allr or rid in pro
 for e in f.get('evidence',[]):assert e['quote'] in byref[e['ref']]
check('finding record IDs and quoted source references',True)
hist=read(D/'HISTORY_AND_FAILURES.json')
check('reader self-audit preserved',hist['reader_precomparison_self_audit']==read(R/'self_audit.json'))
check('reader failures preserved',hist['reader_original_failures']==read(R/'QA_SUMMARY.json')['failures'])
check('producer attempts preserved',hist['producer_original_attempts']==read(P/'ORIGINAL_ATTEMPTS.json'))
check('supplemental checker failures retained',len(hist['comparator_failures'])==2 and 'reconciliation' in hist['comparator_failures'][0]['failure'])
check('486 manifest still unchanged',sha(OLD/'MANIFEST.json')=='bc1d70908b3e1ad87974cc5bb7e6607b8b8f5d7450dc38988a7bd909726e14e0')
for n,h in read(OLD/'MANIFEST.json')['files'].items():check('486 preserved '+n,sha(OLD/n)==h)
check('486 separate failure receipt preserved',sha(OLD/'EXECUTION_RECEIPT.json')=='bae3de866952fabace1fb51eb4916f37bc17d89973d6383bdbea5a3aef72e5cd')
save('OWN_TECHNICAL_CHECKS.json',dict(status='PASS_NONBLIND_TECHNICAL_ONLY',checks=checks,semantic_credit=0,admission=False,ml_eligible=False,scope='20 core / 160 cells; 60 producer and 69 reader claims including six context-only',qualification='Own checks establish mechanical inventory and evidence fidelity, not truth of comparator semantic judgments. Bidirectional inventories may link claims to other node types; no forced one-to-one semantic equivalence.',utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
save('COMPARATOR_ATTRIBUTED.json',dict(attribution='Comparator assertions only; no fresh semantic adjudication by intake487',findings=findings,omission_audit=read(D/'SOURCE_OMISSION_AUDIT.json'),answer_uncertainty=read(D/'ANSWER_INVENTORY_UNCERTAINTY.json'),history_and_failures=hist,verdict=man['verdict'],chronology_qualification='Declared exposure timestamps are not authenticated full runtime telemetry.',inherited486_execution_receipt=read(OLD/'EXECUTION_RECEIPT.json')))
save('source_coordinates_additive.json',dict(semantic_credit=0,nonblind=True,purpose='Parent dedup; same occurrence coordinates as preserved486, no additional reading',coordinates=coords))
print(json.dumps(dict(status='PASS',checks=len(checks))))
