import json,hashlib,subprocess,datetime
from pathlib import Path
O=Path(__file__).resolve().parent;W=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study');H='f0cb91b50cb1a4b7e9779c0098cd84733613ad91';L='research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126';S='21a16722597dace6bd37fc6a9b58d4a827278526c9bcf644f8f8ec131befec59';P=L+'/packages/bava_batra/'+S;bindings={}
def sha(b):return hashlib.sha256(b).hexdigest()
def rd(p):return json.loads(Path(p).read_text('utf8'))
def blob(p):
 b=subprocess.check_output(['git','show',H+':'+p]);bindings[p]=sha(b);return b
def save(n,x):
 with (O/n).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
assert sha((O/'MANIFEST.json').read_bytes())=='79ecb5c99d248d06c3a3c281bdb6689d9bfbf075247270b638233fa570537b43'
for n,h in rd(O/'MANIFEST.json')['files'].items():assert sha((O/n).read_bytes())==h
pr=rd(O/'REMOTE_PR29.json');assert pr['head_sha']==H and pr['draft'] and pr['state']=='open' and pr['merged'] is False
pb=blob(P+'/PACKAGE.json');assert sha(pb)=='c676a91995b40878dc07b86f1f6fadaf4a641417d4e27bfc3a0936150c4fd174';package=json.loads(pb)
assert package['snapshot_sha256']==S and package['owner']==dict(owner='L04/bava_batra_resume_20261126',epoch=3) and not package['human_certified'] and not package['ml_eligible'] and not package['tractate_delivered']
for n,h in package['files'].items():assert sha(blob(P+'/'+n))==h
tree=subprocess.check_output(['git','ls-tree','-r','--name-only',H,'--',P],text=True).splitlines();assert set(tree)=={P+'/'+n for n in package['files']}|{P+'/PACKAGE.json'}
cpb=blob(L+'/LANE_CHECKPOINT_019.json');assert sha(cpb)=='6f3dedfa204ae07db19f31cedf47e4e39db6b6dbf27b328d97dbbfc649364230';cp=json.loads(cpb)
assert cp['completed_unique_segments']==3459 and cp['complete_tractates']==cp['eligible_tractates']==0
actual=rd(O/'audit.json');assert cp['bb039_actual']['sha256']=='fa1da78b970a09a86dd6d82ef9c97c2689919dee3bff8c2eaf4e554f65e84184'
changed=subprocess.check_output(['git','diff-tree','--no-commit-id','--name-only','-r',H],text=True).splitlines();assert len(changed)==278
assert not any('/packages/' in x and not x.startswith(P+'/') for x in changed)
assert not any('/taan it/' in x or '/taanit/detached_20261203_062/' in x or '/nedarim/detached_20261203_073/' in x for x in changed)
bb=[p for p in changed if '/bava_batra/' in p or '/audit/BB' in p]
for p in bb:assert blob(p)==(W/p).read_bytes(),p
# Bind all frozen original453/458/source451 evidence copies to originals by byte hash.
for folder,copy in [('delegated451_source_intake','BB040_SOURCE_INTAKE451_20261203_054'),('delegated453_intake','BB040_COMPARISON_INTAKE453_20261203_050'),('delegated458_intake','BB041_REPAIR_INTAKE458_20261203_058')]:
 mf=rd(O.parent/folder/'MANIFEST.json')
 assert blob(L+'/audit/'+copy+'/MANIFEST.json')==(O.parent/folder/'MANIFEST.json').read_bytes()
 for n,h in mf['files'].items():assert sha(blob(L+'/audit/'+copy+'/'+n))==h
oldpins=rd(O/'INPUT_HASHES.json');inherited=actual['inherited_BB_qualification_artifacts_dereferenced'];inherited_checked=[]
for row in inherited:
 p=Path(row['path'])
 try:rel=p.relative_to(W).as_posix()
 except ValueError:continue
 assert sha(blob(rel))==row['sha256'];inherited_checked.append(rel)
for p,h in oldpins.items():
 path=Path(p)
 try:rel=path.relative_to(W).as_posix()
 except ValueError:continue
 if '/detached_20261203_041/' in rel or '/detached_20261203_040/' in rel:assert sha(blob(rel))==h
job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_bava_batra')
for n,h in package['files'].items():
 if n.startswith('job/'):assert sha((job/n[4:]).read_bytes())==h
assert package['replay']['snapshot_sha256']==S and set(package['replay']['completed_by_layer'].values())=={357}
out=dict(kind='delegated462_additive_exact_BB039_publication_audit',status='PASS_ACTUAL_AND_EXACT_PUBLICATION_WITH_BB_QUALIFICATIONS',at=datetime.datetime.now(datetime.timezone.utc).isoformat(),preliminary_manifest_sha256=sha((O/'MANIFEST.json').read_bytes()),head=H,pr=dict(url=pr['url'],draft=pr['draft'],state=pr['state'],merged=pr['merged'],head_sha=pr['head_sha']),package_sha256=sha(pb),package_payload_members=len(package['files']),package_total_members=len(tree),checkpoint_sha256=sha(cpb),checkpoint_lane_claims=dict(completed=3459,delivered=0,eligible=0,scope='Header verified, other tractate packages not audited here'),commit_changed_files=278,bb_changed_files_checked=len(bb),other_production_packages_added=False,TA062_ND073_production_excluded=True,prior_ND_audit_material_present_but_not_certified_here=True,inherited_BB_git_artifacts_checked=inherited_checked,actual_binding='Exact committed job/proposals/snapshot/source/owner and export hashes bind prior own full41 replay and357 count.',scope='Bava Batra package and associated frozen evidence only. Other PR packages are outside this audit.',restrictions=dict(original_REWORK=True,bounded_same_comparator_P01_P02_P03_only=True,G01_G02_G03_U01_retained=True,reader451_limits=actual['source451_reader_limits'],comparison453_limits=actual['original453_limits'],repair458_limits=actual['repair458_limits'],historical_prose_scopes_and_checker_failures_retained=True,whole_history_typed_or_semantic_certification=False),pr_body_audit462_pending_label='Historical at captured head; this additive audit does not edit PR body or retrospectively rewrite checkpoint.',source_credit=0,comparison_credit=0,admission=False,canonical_writes=0,publication_writes=0)
save('PUBLICATION.additive.json',out);save('PUBLICATION_GIT_BINDINGS.json',bindings);save('PUBLICATION_MANIFEST.json',dict(preliminary_manifest_sha256=sha((O/'MANIFEST.json').read_bytes()),files={n:sha((O/n).read_bytes()) for n in ['publication.py','PUBLICATION.additive.json','PUBLICATION_GIT_BINDINGS.json','REMOTE_PR29.json']}))
print(json.dumps(dict(status=out['status'],package_members=len(tree),git_bindings=len(bindings),publication_manifest=sha((O/'PUBLICATION_MANIFEST.json').read_bytes()))))
