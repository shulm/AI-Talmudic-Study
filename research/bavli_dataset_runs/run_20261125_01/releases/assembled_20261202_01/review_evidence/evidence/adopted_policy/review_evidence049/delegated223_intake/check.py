from pathlib import Path
import hashlib,json,re
O=Path(__file__).parent; R=O.parent; seen={}; checks=[]
def sha(p):
 p=Path(p); b=p.read_bytes(); h=hashlib.sha256(b).hexdigest(); seen[str(p)]={'sha256':h,'bytes':len(b)}; return h
def read(p): sha(p); return json.loads(Path(p).read_text(encoding='utf8'))
def ck(n,v): checks.append({'check':n,'pass':bool(v)})
def manifest(d,n):
 m=read(d/n)
 for p,h in m['files'].items(): ck('manifest '+str(d/p),sha(d/p)==h)
manifest(R/'delegated218','hash_manifest.json'); manifest(R/'delegated204','freeze_manifest.json')
v=read(R/'delegated218/verdict.json'); pre=read(R/'delegated218/presemantic_validation.json')
for p in pre['pins']: ck('original comparison pin '+p['path'],sha(p['path'])==p['sha256'])
sm=read(R/'delegated204/source_manifest.json')
for p in sm['inputs']: ck('reader source input '+p['path'],sha(p['path'])==p['sha256'])
ck('original reader job204 binding',sha(R/'jobs/bavli_horayot_next204.json')==sm['job_sha256'])
job=read(R/'jobs/bavli_horayot_next204.json'); refs=job['core_refs']; comp=read(R/'delegated218/per_ref_comparison.json'); inp=read(R/'delegated218/comparison_inputs.json'); reader=read(R/'delegated204/reading.v2.json'); active=read(R/'delegated204/ACTIVE.json')
ck('exact20 ref sets',len(refs)==len(set(refs))==20 and set(refs)=={x['ref'] for x in comp['reviews']}=={x['ref'] for x in inp}==set(pre['core_refs']))
plan=read(R/'frozen_plans/bavli_horayot.json'); planrefs={s['ref'] for b in plan['review_blocks'] for s in b['spans']}
ck('19 plan members and exact outside-plan core',len(set(refs)&planrefs)==19 and set(refs)-planrefs=={'Horayot 6b:10'})
layers={'structure','utterances','claims','attributions','positions','questions','edges','reconciliation'}
cells=[(x['ref'],l['layer']) for x in comp['reviews'] for l in x['layers']]
ck('160 unique eight-layer cells',len(cells)==len(set(cells))==160 and set(cells)=={(r,l) for r in refs for l in layers})
src=read(sm['inputs'][0]['path']); text={}
for i,page in enumerate(src['text']):
 for j,t in enumerate(page): text[f'Horayot {i//2+1}{"a" if i%2==0 else "b"}:{j+1}']=t
snapshotpath=next(p['path'] for p in pre['pins'] if p['sha256']==v['snapshot_sha256']); snapshot=read(snapshotpath)
pr={r['id']:r for r in snapshot['records']}; rr={r['id']:r for r in reader['records']}; aid=set(active['active_record_ids']); sid={}
for x in inp:
 for c in x['coverage']: sid[c['segment_id']]=x['ref']
def evok(e):
 ref=sid.get(e.get('segment_id'),e.get('segment_id',e.get('ref')))
 return ref in text and text[ref][e['start_char']:e['end_char']]==e['quote']
ck('source-only effective reader binding',sha(R/'delegated204/reading.v2.json')==v['reader_sha256'])
ck('all reader source offsets',all(evok(e) for r in rr.values() for e in r['evidence']))
ck('all comparison input source and records',all(x['text']==text[x['ref']] and all(r==rr[r['id']] and r['id'] in aid for r in x['reader']) and all(r==pr[r['id']] for r in x['producer']) for x in inp))
ck('all compared producer source offsets',all(evok(e) for x in inp for r in x['producer'] for e in r['evidence']))
ck('review full-source quotes',all(evok(x['source']) and hashlib.sha256(x['source']['quote'].encode()).hexdigest()==x['source_sha256_utf8'] for x in comp['reviews']))
ck('per-layer IDs exist with matching layers',all(all(i in rr and rr[i]['layer']==l['layer'] and i in aid for i in l['reader_record_ids']) and all(i in pr and pr[i]['layer']==l['layer'] for i in l['producer_record_ids']) for x in comp['reviews'] for l in x['layers']))
align=comp['independent_claim_alignment']; claimids={i for i in aid if rr[i]['layer']=='claims'}
ck('53 unique reader claim alignment entries',len(align)==len({a['reader_claim_id'] for a in align})==53 and {a['reader_claim_id'] for a in align}==claimids)
ck('alignment IDs and exact evidence',all(a['reader_evidence']==rr[a['reader_claim_id']]['evidence'] and all(i in pr for i in a['producer_record_ids']) and all(e in [e for i in a['producer_record_ids'] for e in pr[i]['evidence']] for e in a['producer_evidence']) for a in align))
old1=read(R/'comparisons/horayot_batch001_exact_version.json')['compared_core_refs']; old2=[x['ref'] for x in read(R/'delegated184/per_ref_comparison.json')['reviews']]; read(R/'COMPLETED_REVIEW_INTAKE_192.json')
old=set(old1)|set(old2); overlap=old&set(refs)
ck('prior accepted50 unique ref union',len(old1)==30 and len(old2)==20 and len(old)==50)
ck('positive no duplicate comparison credit',not overlap)
manifest(R/'delegated204','freeze_manifest.json')
ok=all(x['pass'] for x in checks)
out={'status':'PASS_TECHNICAL_INTAKE_ONLY' if ok else 'PENDING_TECHNICAL_FAILURE','checks':checks,'independently_checked':'File hashes, job/source bindings, exact ref/cell sets, IDs, evidence bytes and source offsets, claim-alignment inventory, old50/new20 disjointness. No semantic adjudication or replay.','delegated_claims_only':{'verdict':v['verdict'],'mechanical_replay_claim':v['mechanical_integrity'],'semantic_findings':'Retained from delegated218; not independently reread or certified.'},'prior50_refs':sorted(old),'new20_refs':refs,'overlap':sorted(overlap),'comparison_credit_recommendation':20 if ok else 0,'credit_awarded_here':0,'reported_global_comparison_proposed':[1387,1407] if ok else None,'mapped_global_comparison_proposed':[1381,1401] if ok else None,'historical_unmapped_unchanged':6,'source_credit_unchanged':2525,'global_starting_totals':'Parent-supplied baseline; this intake checks proposed increment, not global census.','cohort':'source-first targeted continuation; 19 original-plan / 1 outside (Horayot 6b:10); not a new probability draw','full_admission':False,'ml_eligible':False,'canonical_writes':0,'source_new_credit':0,'frozen_artifacts_modified':False}
(O/'RECEIPT.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8'); sha(O/'RECEIPT.json'); sha(O/'check.py')
(O/'HASH_MANIFEST.json').write_text(json.dumps(seen,indent=2)+'\n',encoding='utf8')
print(json.dumps({'status':out['status'],'failed':[x for x in checks if not x['pass']],'receipt_sha256':sha(O/'RECEIPT.json'),'manifest_sha256':sha(O/'HASH_MANIFEST.json')}))
