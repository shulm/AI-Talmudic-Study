import json,hashlib
from pathlib import Path
O=Path(__file__).resolve().parent; R=O.parent
P=Path('F:/Sefaria_QA/tamid203_repair_20261201'); N=P/'rebound'; J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_tamid')
def rd(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def h(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x): (O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
assert h(R/'delegated220/MANIFEST.json')=='8b51fcdaa9fd1ccce787b8b497474c64c63816d86d8518e59d47131d83b17492'
for f in rd(R/'delegated220/MANIFEST.json')['files']: assert h(R/'delegated220'/f['path'])==f['sha256']
assert h(P/'repair_proposal.json')=='a7db38ad94bde3e02c38ee13522ba74bbd3ae2fbc37cb44291c413dcad5b7258'
assert h(P/'candidate_snapshot.json')=='7b1834f6f2b54feea37e5680f5e396999e3ade229db844e96f99920c72df4db3'
before=rd(P/'repair_proposal.json'); after=rd(N/'proposal.json'); bc=rd(P/'candidate_snapshot.json'); ac=rd(N/'candidate.json'); declaration=rd(N/'REBIND.json')
assert before.keys()==after.keys()
changes=[k for k in before if before[k]!=after[k]]
assert set(changes)=={'owner','epoch'}
assert after['owner']=='/root/audit_intake_20261201' and after['epoch']==4
assert before['owner']=='/root/export_repair_20261130' and before['epoch']==3
assert before['execution']==after['execution'] and before['records']==after['records'] and before['coverage']==after['coverage']
assert bc.keys()==ac.keys()
candidate_changes=[k for k in bc if bc[k]!=ac[k]]; assert candidate_changes==['proposals']
assert bc['proposals'][:-1]==ac['proposals'][:-1]
assert bc['proposals'][-1]==h(P/'repair_proposal.json') and ac['proposals'][-1]==h(N/'proposal.json')
assert len(ac['proposals'])==19
assert h(N/'proposal.json')==declaration['proposal_sha256']=='5fd3efbf33bd95450052c6fe3716d0897b74ccd1144ee0b2df5378ae389b6715'
assert h(N/'candidate.json')==declaration['expected_snapshot_sha256']=='55c5fe4bf5d2964648757971d5c798edec902a2637b5a4e0cdb5f2dcf67b8f4f'
save('IDENTITY_RECEIPT.json',dict(status='PASS_EXACT_METADATA_ONLY_REBIND',scope='Additive identity check only; frozen220 unchanged',verified_inputs={str(p):h(p) for p in [P/'repair_proposal.json',P/'candidate_snapshot.json',N/'proposal.json',N/'candidate.json',N/'REBIND.json',R/'delegated220/MANIFEST.json']},proposal_changed_fields={k:dict(before=before[k],after=after[k]) for k in changes},all_other_proposal_fields_identical=True,execution_provenance_identical=True,semantic_records_identical=True,coverage_identical=True,all_nonproposal_candidate_fields_identical=True,candidate_changed_fields=candidate_changes,candidate_proposal_prefix_identical=True,proposal_count=19,canonical_current_observed=rd(J/'CURRENT.json'),canonical_owner_observed=rd(J/'OWNER.json'),canonical_writes=0,promotion_authorization=False,new_semantic_review=False,new_source_credit=0,new_comparison_credit=0,admission=False,remaining_requirement='Actual submitted successor still requires authorized owner handoff, accepted proposal identity and independent full-chain confirmation. This receipt does not authorize promotion or certify that any handoff occurred.'))
save('MANIFEST.json',dict(files=[dict(path=p.name,sha256=h(p),bytes=p.stat().st_size) for p in sorted(O.iterdir()) if p.is_file() and p.name!='MANIFEST.json']))
print(json.dumps(dict(receipt_sha256=h(O/'IDENTITY_RECEIPT.json'),manifest_sha256=h(O/'MANIFEST.json'),status='PASS_EXACT_METADATA_ONLY_REBIND',current=rd(J/'CURRENT.json'),owner=rd(J/'OWNER.json'))))
