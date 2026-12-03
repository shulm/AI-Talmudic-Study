import json,hashlib,subprocess
from pathlib import Path
O=Path(__file__).resolve().parent;W=Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study');P=W/'research/bavli_dataset_runs/run_20261125_01/lanes/L06/megillah_cycle2_promotion_20261203';E=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06/megillah_cycle2_detached_20261202/promotion_20261203');H=lambda b:hashlib.sha256(b).hexdigest();pins={}
def rd(p):return json.loads(Path(p).read_text(encoding='utf8'))
def pin(p,h):
 p=Path(p);assert H(p.read_bytes())==h,str(p);pins[str(p)]=h
pin(O/'PRELIMINARY_MANIFEST.json','ccdc94d92d18234c6a8805c99cbf7da03a279bdc44e8540e64e0b81f47139ec3')
for f,h in rd(O/'PRELIMINARY_MANIFEST.json').items():pin(O/f,h)
pin(P/'PACKAGE_MANIFEST.json','16fdcf41371ab79ea1da4d51134927199e83493667ef4eda5e0e79eeec95d97d');m=rd(P/'PACKAGE_MANIFEST.json');assert len(m['files'])==240
head='0f5bfe5386e8ea3bf040c5b3e79b02f41c6ef944';members={x['path']:x['sha256'] for x in m['files']};members['PACKAGE_MANIFEST.json']=pins[str(P/'PACKAGE_MANIFEST.json')]
for f,h in members.items():
 pin(P/f,h);assert H(subprocess.check_output(['git','-C',str(W),'show',head+':'+(P/f).relative_to(W).as_posix()]))==h
remote=subprocess.check_output(['git','-C',str(W),'ls-remote','origin','refs/heads/codex/bavli-l06-production-20261126']).decode().strip();assert remote.split()[0]==head
pr=json.loads(subprocess.check_output(['gh','pr','view','24','--repo','shulm/AI-Talmudic-Study','--json','headRefOid,headRefName,isDraft,state,mergedAt,body,url']));assert pr['headRefOid']==head and pr['isDraft'] and pr['state']=='OPEN' and pr['mergedAt'] is None
for phrase in ['C2_R1','R1–R3/D1–D7','zero dispositions','direction conventions','repeated occurrences','no core credit','duplicate-David-ID','No tractate is complete, admitted, or ML eligible']:assert phrase in pr['body'],phrase
receipt=rd(E/'receipt_manifest.json');assert len(receipt['files'])==132
for f,h in receipt['files'].items():pin(E/f,h)
# Every frozen actual receipt member occurs byte-identically in the package.
for f,h in receipt['files'].items():assert h in members.values(),f
checks=rd(O/'checks.json');auth=rd(P/'authorization/MEGILLAH_CYCLE2_PROMOTION_AUTHORIZATION_013.json');assert auth==checks['authority'];assert checks['actual_snapshot_sha256']=='1f9256cc6f62dfc2ec2dbe14eaf44e0ed34b69de33a496e692b6d713e631f2a5';assert set(checks['coverage']['completed_by_layer'].values())=={360}
# All original exact review and source inputs previously verified remain unchanged.
for f,h in rd(O/'INPUT_HASHES.json').items():pin(f,h)
verdict=rd(P/'comparison/BOUNDED_VERDICT.json');assert verdict==auth['mandatory_bounded_verdict']
result={'status':'PASS_ACTUAL_SUCCESSOR_AND_DRAFT_PUBLICATION_BOUNDED','preliminary_manifest_sha256':pins[str(O/'PRELIMINARY_MANIFEST.json')],'package_manifest_sha256':pins[str(P/'PACKAGE_MANIFEST.json')],'package_members':240,'git_blobs':241,'actual_receipt_entries':132,'two_export_files_each':63,'actual_snapshot_sha256':checks['actual_snapshot_sha256'],'completed_each_pass':360,'remote_branch':remote,'pull_request':pr,'mandatory_bounded_verdict_exact':True,'source_and_review_input_bindings_reverified':True,'source_credit':0,'comparison_credit':0,'admission':False,'canonical_writes':False,'limits':['Preliminary31chain native replay/export checks retained byte-identical; not repeated for publication.','PR body still says371 pending; this additive receipt supplies independent confirmation without editing PR.','C2_R1 and inherited R1-R3/D1-D7, zero/edge-direction/context-occurrence differences and invalid original duplicate IDs preserved.','No semantic reread, unrestricted agreement, admission or eligibility change.']}
(O/'FINAL_CHECKS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8');(O/'FINAL_INPUT_HASHES.json').write_text(json.dumps(pins,indent=2)+'\n',encoding='utf8');print(result['status'])
