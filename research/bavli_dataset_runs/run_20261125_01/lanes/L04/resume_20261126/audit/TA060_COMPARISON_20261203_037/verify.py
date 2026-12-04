from pathlib import Path
import json,hashlib,subprocess,sys
O=Path(__file__).resolve().parent
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def h(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check():
 manifest=read(O/'FINAL_MANIFEST.json')
 for n,v in manifest['files'].items():assert h(O/n)==v,n
 for p,v in read(O/'ASSIGNMENT_PINS.json').items():assert h(p)==v,p
 for p,v in read(O/'INTEGRITY.json')['pins'].items():assert h(p)==v,p
 for side in ['producer','reader']:
  for x in read(O/'PRESERVED_FAILURES.json')[side].values():assert h(x['path'])==x['sha256']
 for n in ['compare.py','semantic.py']:
  result=subprocess.run([sys.executable,'-X','utf8',str(O/n),'--verify-only'],capture_output=True,text=True,encoding='utf-8')
  assert result.returncode==0,(n,result.stdout,result.stderr)
 matrix=read(O/'MATRIX.assessed.json');assert len(matrix)==160
 assert len({(x['segment_id'],x['layer']) for x in matrix})==160
 assert all(x['source_assessment'] and x['zero_disposition'] for x in matrix)
 strict=set(read(O/'STRICT_SCOPE_IDS.json'));exceptions=read(O/'SCOPE_EXCEPTIONS.json')
 assert len(strict)==491 and len(exceptions)==4
 assert all(x['inherited'] and x['id'] not in strict for x in exceptions)
 for n,v in manifest['files'].items():assert h(O/n)==v,n
 return dict(status='PASS_FROZEN_COMPARISON_VERIFY_ONLY',core_cells=160,native_accepted_base_proposals=61,producer_candidate_completed_each_pass=761,canonical_completed_each_pass=741,full_history_supplemental_scope='FOUR_INHERITED_EXCEPTIONS',current_dependency_scope='PASS491',canonical_writes=False,ml_eligible=False)
if __name__=='__main__':print(json.dumps(check(),sort_keys=True))
