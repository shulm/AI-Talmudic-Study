import sys,collections
from pathlib import Path
sys.path.insert(0,'C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1');import runner as r
ext=Path(__file__).parent;repo=Path('C:/Users/David/.codex/worktrees/bavli-l03-production/AI Talmudic Study');out=repo/'research/bavli_dataset_runs/run_20261125_01/lanes/L03/arakhin/bounded_012_20261206';out.mkdir(parents=True,exist_ok=True);job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_arakhin')
snapshot='0ad54ac316e3b6118658b9a97f6f7f3a767000a11a6af710ca3f3d0dec00106b';assert r.sha(r.encoded(r.current(job)))==snapshot
assert r.sha((ext/'promoted_v4/PROMOTION_RECEIPT.json').read_bytes())=='b90134a6a93a1973fe6f1edf30767603ae57bb7101f09c072731bfa8a19e1a9d'
omitted=[]
def cp(f,d):r.immutable(out/d,f.read_bytes())
for f in sorted(ext.rglob('*')):
 if not f.is_file():continue
 rel=f.relative_to(ext);reason=None
 if any(x in ['__pycache__','.git'] for x in rel.parts) or f.name=='.lock':reason='cache or lock'
 elif any(x in ['detached_job','detached_replay_job'] for x in rel.parts):reason='detached replica omitted; accepted proposals published separately; native full source excluded'
 elif f.name=='source_inventory.json':reason='full native source inventory excluded'
 elif any(x in ['exports','exports_a','exports_b','export_b'] for x in rel.parts):reason='duplicate or historical exports; exact verification receipts/manifests retained and final export_a published'
 if reason:omitted.append(dict(path=rel.as_posix(),sha256=r.sha(f.read_bytes()),reason=reason));continue
 cp(f,rel.as_posix())
for n in ['JOB.json','OWNER.json','CURRENT.json']:cp(job/n,'canonical_metadata/'+n)
for ph in r.current(job)['proposals']:cp(job/'proposals'/f'{ph}.json','accepted_history/'+ph+'.json')
# The neutral packet is bounded source context, not a native corpus copy.
for n in ['NEUTRAL_SOURCE_JOB.json','WORKER_TICKET.json']:cp(ext.parent/n,'dispatch/'+n)
cp(Path(__file__),'package_publication.py')
r.immutable(out/'OMITTED_EXTERNAL_ARTIFACTS.json',r.encoded(dict(entries=omitted,reason='Portable package excludes full source inventories, locks/caches and redundant detached/export replicas. Historical manifests retain original external scope. No proposal, candidate, observations, repair finding, reader evidence or review receipt omitted.')))
readme='''Arakhin bounded block 012, 2026-12-06

Exact final producer_v4 proposal21fa38b30f2a5d435369274c46d2df5d3a5abb891be5ef7c496e54613161581f was promoted by the sole canonical writer. Successor0ad54ac316e3b6118658b9a97f6f7f3a767000a11a6af710ca3f3d0dec00106b reaches230/1183 in each of eight layers;953 remain. This is not a complete tractate delivery. New cores210–229 are Arakhin7a19–7b17;160 new cells and16 inherited updates. Original array coordinates retained, including original empty pages0/1.

producer_v1–v4 preserve initial proposals, candidates, typed observations and freezes. V2 applies four bounded semantic repairs; V3 corrects typed prose but retains contradictory coverage rationale; V4 fixes actual rationale and regenerates all bindings. V2/V3 share proposal/candidate bytes. Only V4 was submitted. Independent source reader freeze, distinct nonblind comparison, original repairs, unsuccessful V3 recheck and final V4 recheck are retained. Exposure statements are declarations, not telemetry. Unknown agent hours remain null. Publication preparation occurred after promotion, allowing copying the previously isolated reader/review evidence.

promoted_v4/PROMOTION_RECEIPT.json binds actual submission, idempotency, full15-proposal replay and paired exports. Final canonical export_a is included. Independent actual successor/publication audit was pending when the receipt was written; this package makes no audit claim. No admission, ML eligibility, human certification or completeness proof. All earlier restrictions,15 historical repair records and uncertainty survive. Own-hair/wig alternatives, short Nahman/full bar Yitzhak naming and parenthetical(לא) remain qualified. The new valuation unit remains open-right at the authorized core boundary; continuation was read through240 and next Mishnah241 without extra credit.

PUBLICATION_MANIFEST.json binds every portable file except itself. Historical manifests bind original external packages and may list omitted replicas; OMITTED_EXTERNAL_ARTIFACTS.json records exclusions and hashes. Accepted history includes all15 proposal bytes; no full native corpus, source_inventory, caches or locks is published. Native source must be independently available and hash-verified at the JOB-pinned path.

Replay in the coordinator checkout using pinned runner SHA b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0:
python research/bavli_production_v1/runner.py replay --job-dir F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_arakhin

Verify current owner L03/arakhin epoch3, CURRENT successor hash above and source SHA1a25d9524ec1d35eee64749794e158a24bfa10177bc9c6db56b4fca6adbc9ed4 before resuming. Saved prepromotion verifiers intentionally reject the now-advanced canonical base; do not rerun them against the promoted job as if prepromotion. Reconstruct detached replay only with verified native source and exact accepted_history in canonical order from producer_v4/CANDIDATE.json.proposals. Do not submit intermediate versions. Next unprocessed coordinate230 is Arakhin7b18; later queues require explicit activation binding the actual promoted checkpoint. This package authorizes no next block. Draft remains unmerged; packaging agent performed no git commit or push.
'''
r.immutable(out/'README.md',readme.encode('utf-8'))
files={f.relative_to(out).as_posix():r.sha(f.read_bytes()) for f in sorted(out.rglob('*')) if f.is_file() and f.name!='PUBLICATION_MANIFEST.json'}
r.immutable(out/'PUBLICATION_MANIFEST.json',r.encoded(dict(snapshot_sha256=snapshot,proposal_sha256='21fa38b30f2a5d435369274c46d2df5d3a5abb891be5ef7c496e54613161581f',files=files,file_count_excluding_manifest=len(files),admission=False,ml_eligible=False)))
for path,h in files.items():assert r.sha((out/path).read_bytes())==h
assert not any(f.name in ['source_inventory.json','.lock'] or '__pycache__' in f.parts for f in out.rglob('*'))
print('FILES',len(files)+1,'MANIFEST',r.sha((out/'PUBLICATION_MANIFEST.json').read_bytes()),'OMITTED',len(omitted),'BYTES',sum(f.stat().st_size for f in out.rglob('*') if f.is_file()))
