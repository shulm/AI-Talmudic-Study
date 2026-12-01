from pathlib import Path
import json, hashlib, subprocess
O=Path(__file__).parent
P=Path('F:/Sefaria_QA/scholarly_repairs_20261201')
seen={}
def raw(p):
 p=Path(p); b=p.read_bytes(); seen[str(p)]={'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}; return b
def read(p): return json.loads(raw(p))
def sha(p): raw(p); return seen[str(Path(p))]['sha256']
pub=read(P/'promoted/PUBLICATION_BATCH.json'); bases=read(P/'promoted/PUBLICATION_BASELINES.json')
assert sha(P/'promoted/PUBLICATION_BATCH.json')=='648f22c344a7fd25dcd3d88648e6e961edb80f210570e0ed6233c64b9cecff68'
assert sha(P/'promoted/PROMOTION_BATCH.json')=='ce58ed938363f317e3aee61a8ca702df4e700cf1d6a7775d511596fbdcc3f18f'
results=[]
for v in pub:
 jid=v['job_id']; d=P/'promoted'/jid; orig=P/jid
 review=read(P/'independent'/(jid+'_REVIEW.json')); rp=read(orig/'repair_proposal.json'); p=read(d/'proposal.json'); chain=read(d/'CHAIN.json'); prep=read(orig/'PREPARATION_RECEIPT.json'); job=Path(prep['job'])
 checks={}
 batch=read(d/'INDEPENDENT_REVIEW.json'); entry=next(e for e in batch['entries'] if e['job']==jid)
 checks['published_review_batch_authenticates_exact_external_receipt']=entry['sha256']==sha(P/'independent'/entry['receipt']) and raw(d/'INDEPENDENT_REVIEW.json')==raw(P/'independent/INDEPENDENT_BATCH.json')
 for fn,key in [('repair_proposal.json','proposal_sha256'),('candidate_snapshot.json','candidate_snapshot_sha256'),('ADJUDICATION.json','adjudication_sha256'),('LINEAGE.json','lineage_sha256')]: checks['review_binding_'+fn]=sha(orig/fn)==review[key]
 checks['reviewed_records_coverage_and_all_nonowner_metadata_unchanged']={k:x for k,x in rp.items() if k not in ('owner','epoch','execution')}=={k:x for k,x in p.items() if k not in ('owner','epoch','execution')}
 checks['promoted_proposal_hash']=sha(d/'proposal.json')==v['promotion']['proposal_sha256']
 base=read(job/'snapshots'/(chain['base']+'.json')); successor=read(d/'successor_chain/snapshot.json')
 checks['base_hash']=sha(job/'snapshots'/(chain['base']+'.json'))==chain['base']==review['mechanical']['base_sha256']
 checks['successor_hash']=sha(d/'successor_chain/snapshot.json')==chain['snapshot_sha256']==v['promotion']['snapshot_sha256']
 checks['proposal_sequence']=successor['proposals']==base['proposals']+[v['promotion']['proposal_sha256']]==chain['proposal_hashes']
 checks['chain_proposal_hashes']=all(sha(d/'successor_chain/proposals'/(h+'.json'))==h for h in chain['proposal_hashes'])
 old={r['id']:r for r in base['records']}; new={r['id']:r for r in successor['records']}; replaced={r['supersedes'] for r in p['records'] if r.get('supersedes')}
 checks['all_repair_record_fields_in_successor']=all(all(new[r['id']].get(k)==x for k,x in r.items()) for r in p['records'])
 checks['old_records_preserved_except_superseded_state']=all(new[k]==dict(r,**({'release_state':'superseded'} if k in replaced else {})) for k,r in old.items())
 inv={r['id']:r for r in read(job/'source_inventory.json')}; jm=read(job/'JOB.json'); sm=read(job/'source_manifest.json'); sourceinfo=next(t for t in sm['tractates'] if t['title']==jm['tractate']); source=Path(jm['source_root'])/sourceinfo['source_path']; src=read(source)
 checks['source_hash']=sha(source)==p['source_sha256']==review['mechanical']['source_sha256']
 evidence=[]
 for r in p['records']:
  for e in r['evidence']:
   s=inv[e['segment_id']]; text=src['text'][s['source_index'][0]][s['source_index'][1]]
   evidence.append(dict(record_id=r['id'],ref=s['ref'],source_index=s['source_index'],start_char=e['start_char'],end_char=e['end_char'],quote=e['quote'],source_slice_matches=text[e['start_char']:e['end_char']]==e['quote']))
 checks['all_exact_source_slices']=all(e['source_slice_matches'] for e in evidence)
 work=Path(bases[v['lane']]['worktree']); manifest=read(work/v['package_path']/'MANIFEST.json'); checks['native_manifest_hash']=sha(work/v['package_path']/'MANIFEST.json')==v['manifest_sha256']
 gitchecks=[]
 for f in manifest['files']:
  native=work/v['package_path']/f['path']; b=raw(native); git=subprocess.check_output(['git','show',v['commit']+':'+v['package_path']+'/'+f['path']],cwd=work)
  gitchecks.append(hashlib.sha256(b).hexdigest()==f['sha256'] and b==git and (not (d/f['path']).exists() or b==raw(d/f['path'])))
 checks['native_package_manifest_and_pinned_git_blobs']=all(gitchecks)
 results.append(dict(job_id=jid,status='EXACT_BOUNDED_REVIEW_APPLICABLE' if all(checks.values()) else 'PENDING',checks=checks,publication=v,external_nonblind_semantic_review=review,adjudication=read(d/'ADJUDICATION.json'),lineage=read(d/'LINEAGE.json'),actual_repair_records=p['records'],source_evidence=evidence,source_version=jm,source_path=str(source),limitations=['External reviewer semantic verdict; this intake independently checks provenance and bytes only.','No whole-current-comparison certification, old restriction lift, full admission, ML eligibility, or new source/review/comparison credit.','29 Chagigah candidates unrelated.']))
out=dict(scope='delegated221: five exact published F03 corrections only',canonical_writes=0,replay_runs=0,full_admission=False,ml_eligible=False,new_source_credit=0,new_review_credit=0,jobs=results)
(O/'SCOPED_RECEIPT.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
seen[str(O/'SCOPED_RECEIPT.json')]={'sha256':hashlib.sha256((O/'SCOPED_RECEIPT.json').read_bytes()).hexdigest(),'bytes':(O/'SCOPED_RECEIPT.json').stat().st_size}
(O/'HASH_MANIFEST.json').write_text(json.dumps(seen,indent=2)+'\n',encoding='utf8')
print(json.dumps([{ 'job':r['job_id'],'status':r['status'],'failed':[k for k,v in r['checks'].items() if not v]} for r in results]))
