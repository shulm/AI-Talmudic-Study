import json,hashlib,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parent;V=Path('F:/Sefaria_QA/horayot_cycle6_20261202/v2');G=Path('F:/Sefaria_QA/worktrees/bavli-l05-production-20261126');rel='research/bavli_dataset_runs/run_20261125_01/lanes/L05/horayot_cycle6_20261203_v2_865dcf79';P=G/rel;commit='eaad937bbfcc7e43b842f0703d600a0855dbe4d8'
def rd(p):return json.loads(p.read_text('utf8'))
def sha(b):return hashlib.sha256(b).hexdigest()
def h(p):return sha(p.read_bytes())
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
assert h(O/'MANIFEST_PRELIMINARY.json')=='5ef6165d562d0164aeed957b73e958049ef830c929ee74bb47aadec4d9ca6661'
for n,v in rd(O/'MANIFEST_PRELIMINARY.json')['files'].items():assert h(O/n)==v
receipt=rd(V/'promoted/PUBLICATION_RECEIPT.json');assert receipt['commit']==commit and receipt['package']==rel
assert h(P/'PUBLICATION_MANIFEST.json')==receipt['manifest_sha256']=='fbbccc027799a9be10877f7b582c34bd3cd5a4f409b2b71571f5836334ea3849';manifest=rd(P/'PUBLICATION_MANIFEST.json');members=manifest.get('files',manifest);assert len(members)==138
allfiles={f.relative_to(P).as_posix() for f in P.rglob('*') if f.is_file()};assert allfiles==set(members)|{'PUBLICATION_MANIFEST.json'};verified={}
for n in sorted(allfiles):
 b=(P/n).read_bytes();assert subprocess.check_output(['git','-C',str(G),'show',commit+':'+rel+'/'+n])==b
 if n in members:assert sha(b)==members[n]
 verified[n]=sha(b)
remote=subprocess.check_output(['git','-C',str(G),'ls-remote','origin','refs/heads/dataset/bavli-l05-production-20261126','refs/pull/28/head']).decode();assert len(remote.splitlines())==2 and all(x.split()[0]==commit for x in remote.splitlines())
pr=json.loads(subprocess.check_output(['gh','pr','view','28','--repo','shulm/AI-Talmudic-Study','--json','headRefOid,isDraft,state,mergedAt,url']));assert pr['headRefOid']==commit and pr['isDraft'] and pr['state']=='OPEN' and pr['mergedAt'] is None
for d in ['delegated362_comparison','delegated365_recheck']:
 for f in (R/d).iterdir():
  if f.is_file():assert f.read_bytes()==(P/'review'/d/f.name).read_bytes()
assert (P/'review/PAUSE_CHECKPOINT_INITIAL.json').read_bytes()==(R/'delegated349_source/PAUSE_CHECKPOINT_INITIAL.json').read_bytes()
assert (P/'review/SOURCE_DISPATCH_AUTHORITY_ERRATUM_352.json').read_bytes()==(R/'SOURCE_DISPATCH_AUTHORITY_ERRATUM_352.json').read_bytes()
for f in (P/'historical_v1').rglob('*'):
 if f.is_file():assert f.read_bytes()==(V.parent/f.relative_to(P/'historical_v1')).read_bytes()
for f in V.iterdir():
 if f.is_file() and (P/f.name).exists():assert f.read_bytes()==(P/f.name).read_bytes()
for f in (V/'promoted/export_1').rglob('*'):
 if f.is_file():assert f.read_bytes()==(P/'export'/f.relative_to(V/'promoted/export_1')).read_bytes()
assert h(P/'export/manifest.json')=='8ea0c50799550a73d673ee89729a72f30d6a65eefedda871de559470e5318d9f'
for n in ['AUTHORIZATION.json','ACTUAL_RECEIPT.json','SUBMISSION.json','IDEMPOTENCY.json','REPLAY.json','EXPORT_CHECK.json']:assert (P/n).read_bytes()==(V/'promoted'/n).read_bytes()
auth=rd(P/'AUTHORIZATION.json');q=rd(P/'review/delegated365_recheck/VERDICT.json');assert auth['bounded_recheck']==q;assert q['all362_qualifications_preserved']==rd(P/'review/delegated362_comparison/VERDICT.json')['qualifications'];assert q['mandatory_inherited_qualifications']==rd(P/'INHERITED_QUALIFICATION_INSTRUCTIONS.json')
assert 'grouped claim content remains unchanged and non-atomic' in q['repair'];assert 'only its utterance-composition requirement is now discharged' in q['qualification_interpretation']
J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L05/bavli_horayot');assert rd(J/'CURRENT.json')['snapshot_sha256']==q['candidate_sha256'];assert rd(J/'OWNER.json')==auth['owner'];assert '/root/horayot_repair_20261203 acting under preserved assignment owner' in auth['authorized_executor']
save('PUBLICATION_CHECKS_FINAL.json',dict(status='PASS_EXACT_QUALIFIED_PUBLICATION',receipt=receipt,receipt_sha256=h(V/'promoted/PUBLICATION_RECEIPT.json'),git_commit=commit,remote_refs=remote,pr=pr,package_files=139,manifested_files=138,verified_git_blobs=verified,exact362_365_and_inherited_qualifications=True,grouped_claim_non_atomic_preserved=True,original_error_and349_chronology_preserved=True,executor_delegation_verified=True,preliminary_bytes_unchanged=True,new_source_credit=0,canonical_mutations=0))
save('VERDICT_FINAL.json',dict(verdict='ACTUAL_SUCCESSOR_AND_QUALIFIED_PUBLICATION_VERIFIED',snapshot_sha256=q['candidate_sha256'],proposal_sha256=q['proposal_sha256'],commit=commit,pr=pr,all_layer_intersection=301,preliminary_manifest_sha256=h(O/'MANIFEST_PRELIMINARY.json'),qualification_scope='All362-U and inherited287/305/331/345 restrictions remain binding; only362-R1utterance composition discharged, grouped claim remains non-atomic;349premature/pause/prospective-resume history retained.',new_source_credit=0,canonical_mutations=0,ml_eligible=False,admission=False))
for n,v in rd(O/'MANIFEST_PRELIMINARY.json')['files'].items():assert h(O/n)==v
save('MANIFEST_FINAL.json',dict(kind='immutable_delegated374_additive_final',preliminary_manifest_sha256=h(O/'MANIFEST_PRELIMINARY.json'),files={n:h(O/n) for n in ['check_publication.py','PUBLICATION_CHECKS_FINAL.json','VERDICT_FINAL.json']}))
print('FINAL',h(O/'MANIFEST_FINAL.json'));print('VERDICT',h(O/'VERDICT_FINAL.json'))
