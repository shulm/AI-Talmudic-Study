import json,hashlib,importlib.util
from pathlib import Path
O=Path(__file__).resolve().parent; R=O.parent
P=Path('F:/Sefaria_QA/audit_followup_promotions_20261201/bavli_tamid'); N=Path('F:/Sefaria_QA/tamid203_repair_20261201/rebound'); J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_tamid'); T=Path('F:/Sefaria_QA/worktrees/bavli-l04-production/research/bavli_production_v1/runner.py')
expected='55c5fe4bf5d2964648757971d5c798edec902a2637b5a4e0cdb5f2dcf67b8f4f'; ph='5fd3efbf33bd95450052c6fe3716d0897b74ccd1144ee0b2df5378ae389b6715'; base='13f03ad8af8ed3056ea3517a84a1a487cfd5a017e96dbc9b5fc9abb295946fe3'
def rd(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def h(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x): (O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
for d,pin in [('delegated220','8b51fcdaa9fd1ccce787b8b497474c64c63816d86d8518e59d47131d83b17492'),('delegated220_rebind','7c0242e4ab0a8cb1392d7cf10bce24f80a75eb8cba9e8473ba32bfd0b2935bf9')]:
 assert h(R/d/'MANIFEST.json')==pin
 for f in rd(R/d/'MANIFEST.json')['files']: assert h(R/d/f['path'])==f['sha256']
assert h(T)=='b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0'
contract=T.parent.parent/'bavli_dataset_runs/run_20261125_01/RUN_CONTRACT.json'; assert h(contract)=='6e6f3bb4c0095a47cb7e5b07b1e296e76dd7d67fdbea34995054354c914c5174'
auth=rd(P/'AUTHORIZATION.json'); binding=next(x for x in auth['jobs'] if x['job_id']=='bavli_tamid')
assert auth['authority']=='GLOBAL_COORDINATOR /root'
assert binding['base_snapshot_sha256']==base and binding['expected_snapshot_sha256']==expected and binding['proposal_sha256']==ph
assert binding['new_owner']==dict(owner='/root/audit_intake_20261201',epoch=4)
assert binding['previous_owner']==dict(owner='/root/export_repair_20261130',epoch=3)
assert binding['independent_rebind_review_sha256']==h(R/'delegated220_rebind/IDENTITY_RECEIPT.json')
assert (P/'INDEPENDENT_REVIEW.json').read_bytes()==(R/'delegated220/VERDICT.json').read_bytes()
assert (P/'INDEPENDENT_REBIND_REVIEW.json').read_bytes()==(R/'delegated220_rebind/IDENTITY_RECEIPT.json').read_bytes()
assert rd(J/'CURRENT.json')==dict(snapshot_sha256=expected) and rd(J/'OWNER.json')==binding['new_owner']
assert h(P/'proposal.json')==h(N/'proposal.json')==h(J/'proposals'/f'{ph}.json')==ph
assert h(P/'successor_chain/snapshot.json')==h(N/'candidate.json')==h(J/'snapshots'/f'{expected}.json')==expected
spec=importlib.util.spec_from_file_location('pinned_runner',T); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
j,segments=m.load(J); actual=rd(P/'successor_chain/snapshot.json'); s=m.empty(); assert len(actual['proposals'])==19 and actual['proposals'][-1]==ph
assert set(x.stem for x in (P/'successor_chain/proposals').glob('*.json'))==set(actual['proposals'])
for i,qh in enumerate(actual['proposals']):
 p=P/'successor_chain/proposals'/f'{qh}.json'; assert h(p)==qh and h(J/'proposals'/f'{qh}.json')==qh
 prior=s['proposals']; s=m.validate_apply(s,rd(p),segments,j); s['proposals']=prior+[qh]
 if i==17: assert m.sha(m.encoded(s))==base
assert m.encoded(s)==m.encoded(actual) and m.sha(m.encoded(s))==expected
# Verify delivered exports directly; no producer export or lock writer is invoked.
def inventory(d): return {p.relative_to(d).as_posix():h(p) for p in d.rglob('*') if p.is_file()}
ei=inventory(P/'export_1'); assert ei==inventory(P/'export_2')
for d in [P/'export_1',P/'export_2']:
 receipt=rd(d/'manifest.json'); assert receipt['snapshot_sha256']==expected
 for f,v in receipt['files'].items(): assert h(d/f)==v
 for layer in m.LAYERS[:-1]: assert (d/f'{layer}.jsonl').read_bytes()==b''.join(m.encoded(r) for r in s['records'] if r['layer']==layer)
 assert (d/'coverage.json').read_bytes()==m.encoded(s['coverage'])
 qualification=rd(d/'qualification.json'); assert qualification['snapshot_sha256']==expected and qualification['ml_eligible']==False and qualification['review_state']=='unreviewed'
 for file in (d/'per_sugya').glob('*.json'):
  view=rd(file); structure=view['structure']; scopes={e['segment_id'] for e in structure['evidence']}
  assert view['records']==[r for r in s['records'] if r['release_state']=='valid' and any(e['segment_id'] in scopes for e in r['evidence'])]
assert all(r['ml_eligible']==False for r in s['records']) and s['ml_eligible']==False and s['review_state']=='unreviewed'
for name in ['SUBMISSION.json','REPLAY.json','IDEMPOTENCY.json','PROMOTION_RECEIPT.json']:
 assert rd(P/name)['snapshot_sha256']==expected
assert rd(P/'IDEMPOTENCY.json')['idempotent']==True
assert rd(J/'CURRENT.json')==dict(snapshot_sha256=expected) and rd(J/'OWNER.json')==binding['new_owner']
save('ACTUAL_SUCCESSOR_RECEIPT.json',dict(status='PASS_ACTUAL_BOUNDED_SUCCESSOR_CONFIRMED',scope='Only reviewed203-P1 repair and metadata rebind; not whole-tractate admission',snapshot_sha256=expected,base_snapshot_sha256=base,proposal_sha256=ph,actual_owner=rd(J/'OWNER.json'),authority_document_sha256=h(P/'AUTHORIZATION.json'),authority_scope=binding,authority_limitation='Checks observed coordinator authorization document and its exact bindings, corroborated by assigned coordinator task; not cryptographic human identity authentication.',historical_review_artifacts_unchanged=True,actual_proposal_identical_to_independently_reviewed_rebind=True,actual_snapshot_identical_to_reviewed_rebound_candidate=True,accepted_proposal_count=19,proposal_chain=actual['proposals'],read_only_full_chain_replay=True,base_reproduced_after_first18=True,exact_successor_reproduced=True,canonical_pointer_checked=True,canonical_proposal_and_snapshot_files_checked=True,export_files=len(ei),exports_byte_identical=True,export_semantic_layers_coverage_and_per_sugya_checked_against_replayed_snapshot=True,idempotency='Saved receipt checked and accepted proposal already present; no submit command rerun because this check is read-only.',semantic_conclusion='203-P1 remedy previously independently reviewed in220 is now present in the exact authorized actual successor; no remaining defect in this bounded edge repair.',preserved_restrictions=['Original203 base verdict remains immutable','203 reader corrections and terse-source uncertainty remain','Abbreviated Yoma/UYoma uncertainty unchanged; no parallel reconstruction','Other177 review and whole-tractate admission remain separate','All records and snapshot remain unreviewed/ML-ineligible under runner state; bounded independent repair check does not override policy','No new source/comparison credit or human certification'],remaining_limitations=['Publication is running separately and was not verified here','No admission gates or task eligibility run','No independent rerun of mutating idempotent-submit command'],canonical_writes=0,new_source_credit=0,new_comparison_credit=0,admission=False,ml_eligible=False,inputs={str(p):h(p) for p in [P/'AUTHORIZATION.json',P/'INDEPENDENT_REVIEW.json',P/'INDEPENDENT_REBIND_REVIEW.json',P/'PROMOTION_RECEIPT.json',P/'SUBMISSION.json',P/'REPLAY.json',P/'IDEMPOTENCY.json',P/'EXPORT_CHECK.json',P/'proposal.json',P/'successor_chain/snapshot.json',J/'CURRENT.json',J/'OWNER.json',T,contract]}))
publication=P.parent/'PUBLICATION_BATCH.json'
assert h(publication)=='310c7fbb24ac34e1083cba65cc3d34f42df82e7d7d80d6cbd2c736fd303af0d0'
pb=next(x for x in rd(publication) if x['job_id']=='bavli_tamid')
assert pb['commit']=='d03ab216b2c5072db4f200e82e868f69e542d7d4' and pb['manifest_sha256']=='a0829fdc8de85347e8b00253ed81fba129f8c2aff355ca55352a2454f133f4ae'
assert pb['promotion']['snapshot_sha256']==expected and pb['promotion']['proposal_sha256']==ph
save('PUBLICATION_BINDING_OBSERVATION.json',dict(status='LOCAL_PUBLICATION_RECEIPT_HASH_AND_BINDING_VERIFIED',publication_batch_sha256=h(publication),tamid_publication_entry=pb,independently_checked=['Exact local publication batch hash','Tamid commit and manifest bindings match coordinator supplied pins','Publication entry binds the actual independently replayed snapshot and proposal'],not_independently_checked=['Remote GitHub commit or blobs','PR22 draft/unmerged status','Remote manifest bytes'],note='all_git_blobs_exact and manifest_remote_bytes_verified are publisher claims in the observed receipt, not checks repeated by this reviewer. No additional admission or credit.'))
save('MANIFEST.json',dict(files=[dict(path=p.name,sha256=h(p),bytes=p.stat().st_size) for p in sorted(O.iterdir()) if p.is_file() and p.name!='MANIFEST.json']))
print(json.dumps(dict(status='PASS_ACTUAL_BOUNDED_SUCCESSOR_CONFIRMED',receipt_sha256=h(O/'ACTUAL_SUCCESSOR_RECEIPT.json'),manifest_sha256=h(O/'MANIFEST.json'))))
