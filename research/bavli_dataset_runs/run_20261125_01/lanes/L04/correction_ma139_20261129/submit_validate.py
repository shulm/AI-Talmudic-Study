import sys
from pathlib import Path
sys.path.insert(0,'C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1')
import runner as r
out=Path('F:/Sefaria_QA/makkot_correction_20261129');job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_makkot')
receipt=r.submit(job,out/'proposal.json','/root/makkot_correction_20261129',4);r.immutable(out/'submit_receipt.json',r.encoded(receipt));print('Submitted',receipt['snapshot_sha256'],flush=True)
replay=r.replay(job);r.immutable(out/'replay_receipt.json',r.encoded(replay));print('Full replay PASS',flush=True)
r.export(job,out/'export_a');r.export(job,out/'export_b')
def hashes(d):return {str(p.relative_to(d)).replace('\\','/'):r.sha(p.read_bytes()) for p in d.rglob('*') if p.is_file()}
assert hashes(out/'export_a')==hashes(out/'export_b');print('Deterministic exports PASS',flush=True)
s=r.current(job);r.immutable(out/'corrected_snapshot.json',r.encoded(s))
for h in s['proposals']:r.immutable(out/'ordered_proposals'/f'{h}.json',(job/'proposals'/f'{h}.json').read_bytes())
r.immutable(out/'validation_receipt.json',r.encoded(dict(actor='/root/makkot_correction_20261129',epoch=4,proposal_sha256=receipt['proposal_sha256'],snapshot_sha256=receipt['snapshot_sha256'],full_prefix_replay_pass=True,proposal_count=len(s['proposals']),export_byte_identity=True,export_files=len(hashes(out/'export_a')),completed_by_layer=replay['completed_by_layer'],no_source_advance=True,independent_recheck='PENDING',full_tractate_admission=False,ml_eligible=False,preserved_restrictions=['MA139-R1','MA139-U1','MA139-U2'])))
files=[dict(path=str(p.relative_to(out)).replace('\\','/'),bytes=p.stat().st_size,sha256=r.sha(p.read_bytes())) for p in sorted(out.rglob('*')) if p.is_file() and p.name!='MANIFEST.json']
r.immutable(out/'MANIFEST.json',r.encoded(dict(artifact_kind='bounded_correction_portable_delivery',files=files,source_corpus_included=False)))
print('Manifest',r.sha((out/'MANIFEST.json').read_bytes()),'files',len(files))
