import json,hashlib,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;V=Path('F:/Sefaria_QA/horayot_cycle5_20261202/v2');G=Path('F:/Sefaria_QA/worktrees/bavli-l05-production-20261126');rel='research/bavli_dataset_runs/run_20261125_01/lanes/L05/horayot_cycle5_20261202_v2_56ff0691';P=G/rel;commit='577168712accb3df53c9d5a303bfdac4d8c8063d'
def rd(p):return json.loads(p.read_text('utf8'))
def sha(b):return hashlib.sha256(b).hexdigest()
def h(p):return sha(p.read_bytes())
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
assert h(O/'MANIFEST_PRELIMINARY.json')=='b653000f73b3ead3acd46f7600425ddb1063dfb6b30b7ae2b1623e737f17e8e0'
for n,v in rd(O/'MANIFEST_PRELIMINARY.json')['files'].items():assert h(O/n)==v
receipt=rd(V/'promoted/PUBLICATION_RECEIPT.json');assert receipt['commit']==commit
manifest=rd(P/'PUBLICATION_MANIFEST.json');assert h(P/'PUBLICATION_MANIFEST.json')==receipt['publication_manifest_sha256']=='d79bb936ecef5741e7d72eef96586f5fc6258d3b9c7cd68ecae2cdde2a0a3bd8';assert len(manifest['files'])==101
allfiles={f.relative_to(P).as_posix() for f in P.rglob('*') if f.is_file()};assert allfiles==set(manifest['files'])|{'PUBLICATION_MANIFEST.json'}
verified={}
for n in sorted(allfiles):
 b=(P/n).read_bytes();gitb=subprocess.check_output(['git','-C',str(G),'show',commit+':'+rel+'/'+n]);assert b==gitb
 if n in manifest['files']:assert sha(b)==manifest['files'][n]
 verified[n]=sha(b)
remote=subprocess.check_output(['git','-C',str(G),'ls-remote','origin','refs/heads/dataset/bavli-l05-production-20261126','refs/pull/28/head']).decode();assert len(remote.splitlines())==2 and all(line.split()[0]==commit for line in remote.splitlines())
pr=json.loads(subprocess.check_output(['gh','pr','view','28','--repo','shulm/AI-Talmudic-Study','--json','headRefOid,isDraft,state,mergedAt,url']));assert pr['headRefOid']==commit and pr['isDraft'] and pr['state']=='OPEN' and pr['mergedAt'] is None
q=rd(P/'QUALIFICATION_INSTRUCTIONS.json');assert h(P/'QUALIFICATION_INSTRUCTIONS.json')==receipt['mandatory_qualification_sha256'];assert q['restrictions331']==rd(R/'delegated331_comparison/VERDICT.json')['qualifications'];assert q['mandatory345_zero_cell_addendum']==rd(R/'delegated345_zero_addendum/VERDICT.json')
for n in [287,305]:assert q['inherited287_305'][str(n)]==rd(V/f'INHERITED_REVIEW{n}_QUALIFICATIONS.json')
assert q['source_reader_omission_count']==5 and q['source_reader_zero_certification'] is False and q['blind_agreement'] is False and q['ml_eligible'] is False
binding=rd(P/'REVIEW_BINDING_RECEIPT.json');assert h(P/'REVIEW_BINDING_RECEIPT.json')==receipt['review_binding_sha256']
for n in [338,345]:
 d=R/('delegated338_recheck' if n==338 else 'delegated345_zero_addendum');assert binding[f'review{n}_manifest_sha256']==h(d/'MANIFEST.json');assert binding[f'review{n}_verdict_sha256']==h(d/'VERDICT.json')
assert h(P/'export/manifest.json')==receipt['export_manifest_sha256']=='9e754acf96d1e6112024694e3e1b920d6b70f7fefd53a7b1970c8efa4de249fe'
for f in (V/'promoted/export_1').rglob('*'):
 if f.is_file():assert f.read_bytes()==(P/'export'/f.relative_to(V/'promoted/export_1')).read_bytes()
for n in ['AUTHORIZATION.json','SUBMISSION.json','IDEMPOTENCY.json','REPLAY.json','EXPORT_CHECK.json']:assert (P/n).read_bytes()==(V/'promoted'/n).read_bytes()
for n in ['proposal.json','PREPARATION_RECEIPT.json','source_pass_observations.json','EXACT_DIFF.json','dependency_closure.json','COVERAGE_OBSERVATION_DELTA.json']:assert (P/n).read_bytes()==(V/n).read_bytes()
for n in ['proposal.json','findings.json','PREPARATION_RECEIPT.json','source_pass_observations.json']:assert (P/('historical_wrong_occurrence_v1_'+n)).read_bytes()==(V.parent/n).read_bytes()
assert h(P/'SUBMISSION.json')==receipt['submission_receipt_sha256'];J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot');assert rd(J/'CURRENT.json')['snapshot_sha256']==receipt['snapshot_sha256'];assert rd(J/'OWNER.json')['epoch']==3
save('PUBLICATION_CHECKS_FINAL.json',dict(status='PASS_EXACT_PUBLICATION',receipt=receipt,receipt_sha256=h(V/'promoted/PUBLICATION_RECEIPT.json'),git_commit=commit,remote_refs=remote,pr=pr,all_package_blobs_verified=verified,package_files=102,manifested_files=101,exact_qualifications_verified=True,original_error_and_five_reader_omissions_preserved=True,preliminary_bytes_unchanged=True,canonical_mutations=0,new_source_credit=0))
save('VERDICT_FINAL.json',dict(verdict='ACTUAL_SUCCESSOR_AND_QUALIFIED_PUBLICATION_VERIFIED',actual_snapshot_sha256=receipt['snapshot_sha256'],commit=commit,pr=pr,all_layer_intersection=281,review_qualification='All331 restrictions, six inherited287/305 qualifications and345 bounded-parallel-support restriction/five reader-zero omissions retained exactly.',preliminary_manifest_sha256=h(O/'MANIFEST_PRELIMINARY.json'),new_source_credit=0,canonical_mutations=0,ml_eligible=False,admission=False,human_certification=False))
for n,v in rd(O/'MANIFEST_PRELIMINARY.json')['files'].items():assert h(O/n)==v
save('MANIFEST_FINAL.json',dict(kind='immutable_delegated347_additive_final_publication',preliminary_manifest_sha256=h(O/'MANIFEST_PRELIMINARY.json'),files={n:h(O/n) for n in ['check_publication.py','PUBLICATION_CHECKS_FINAL.json','VERDICT_FINAL.json']}))
print('FINAL',h(O/'MANIFEST_FINAL.json'));print('VERDICT',h(O/'VERDICT_FINAL.json'))
