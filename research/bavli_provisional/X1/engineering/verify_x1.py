"""Read-only verifier; reconstructs bounded packets from pinned canonical source.
Usage: python verify_x1.py --job PATH_TO_EXISTING_CANONICAL_SHEVUOT_JOB
No canonical writes or inference of extraction completion.
"""
import argparse,pathlib,json,hashlib,sys,tempfile
P=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'engineering'));import compact
sys.path.insert(0,str(P.parents[1]/'bavli_production_v1'));import runner
ap=argparse.ArgumentParser();ap.add_argument('--job',required=True);args=ap.parse_args()
j,src=runner.load(pathlib.Path(args.job));checkpoint=json.loads((P/'CHECKPOINT.json').read_bytes())
assert j['source_sha256']==checkpoint['source_sha256']
seen=set();count=0;unlinked=[]
for b in checkpoint['batches']:
 d=P/'Shevuot'/b['batch'];ir=json.loads((d/'IR.json').read_bytes());ids=set(b['ids']);assert not seen&ids;seen|=ids
 ordered=list(src);lo=ordered.index(b['ids'][0]);hi=ordered.index(b['ids'][-1]);assert ordered[lo:hi+1]==b['ids']
 assert set(b['context_ids'])==set(ordered[max(0,lo-1):lo]+ordered[hi+1:hi+2])
 packet={'source_sha256':j['source_sha256'],'core':[src[i] for i in b['ids']],'context':[src[i] for i in b['context_ids']]}
 result=compact.validate(ir,packet);count+=len(result['B']['atoms'])
 m=json.loads((d/'output/manifest.json').read_bytes())
 assert compact.sha(compact.enc(packet))==m['packet_sha256'],'source packet reconstruction mismatch'
 for f,h in m['files'].items():assert hashlib.sha256((d/'output'/f).read_bytes()).hexdigest()==h,(b['batch'],f)
 assert compact.sha(compact.enc(ir))==b['ir_sha256']
 assert compact.enc(result['B']['atoms'])==(d/'output/atoms.json').read_bytes()
 assert compact.enc(result['B']['coverage'])==(d/'output/coverage.json').read_bytes()
 for u in ir['units']:
  targets={r['target'] for a in u['atoms'] for r in a['relations']}
  for a in u['atoms']:
   if a['kind']=='question' and a['id'] not in targets:unlinked.append((u['id'],a['id'],a['status']))
assert len(seen)==checkpoint['new_provisional_coordinates'] and count==checkpoint['records']
canonical=runner.current(pathlib.Path(args.job));existing={x['segment_id'] for x in canonical['coverage'] if x['extraction_state']=='completed'}
assert not existing&seen,'canonical overlap requires reconciliation'
assert len(src)==checkpoint['source_total'] and len(existing)==checkpoint['canonical_existing']
assert len(set(src)-existing-seen)==checkpoint['remaining_coordinates']
print(json.dumps({'status':'PASS','coordinates':len(seen),'records':count,'source_hash_verified':j['source_sha256'],'atoms_and_coverage_replay':'byte-identical','unlinked_questions_with_explicit_disposition':unlinked,'semantic_review':'not certified'}))
