import json,hashlib,ast
from pathlib import Path
O=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/bava_batra_next20c_20261203/recheck043')
D=Path('C:/Users/David/Documents/ChatGPT/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/review_lead_20261126/delegated481_repair_intake')
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
f=read(O/'FREEZE.json');assert sha(O/'FREEZE.json')=='d7283a988387557d68bda4f831c854cea7a4781ad511670c43c4fa566376bbab'
members=[dict(file=k,expected=h,actual=sha(O/k),match=sha(O/k)==h) for k,h in f['files'].items()];assert len(members)==9 and all(x['match'] for x in members)
tree=ast.parse((O.parent/'verify_only.py').read_text(encoding='utf-8'))
P=None
for node in tree.body:
 if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='P' for t in node.targets):P=Path(ast.literal_eval(node.value.args[0]))
assert P is not None
assert sha(P/'DELIVERY_MANIFEST_043.json')=='eac5d97e9642156fbc04062bc10020167af5cea61abc6deb3678900e99f8001c'
prodchecks=[]
for name in ['FREEZE_043.json','DELIVERY_MANIFEST_043.json']:
 for k,h in read(P/name)['files'].items():
  actual=sha(P/k);assert actual==h;prodchecks.append(dict(manifest=name,file=k,sha256=actual))
old=read(P/'DETACHED_SNAPSHOT_042.json');new=read(P/'DETACHED_SNAPSHOT_043.json');p=read(P/'REPAIR_PROPOSAL_043.json');olds={r['id']:r for r in old['records']};news={r['id']:r for r in new['records']}
revs={r['supersedes']:r['id'] for r in p['records'] if r.get('supersedes')};adds=[r['id'] for r in p['records'] if not r.get('supersedes')]
assert len(revs)==48 and len(adds)==22 and len(p['records'])==70
assert set(news)-set(olds)=={r['id'] for r in p['records']}
for i,r in olds.items():
 expected=dict(r)
 if i in revs:expected['release_state']='superseded'
 assert news[i]==expected
revision_fields=[]
for before,after in revs.items():
 a=olds[before];b=news[after]
 revision_fields.append(dict(before=before,after=after,layer=b['layer'],changed_fields={k:dict(before=a.get(k),after=b.get(k)) for k in set(a)|set(b) if a.get(k)!=b.get(k)}))
oldcov={(c['segment_id'],c['layer']):c for c in old['coverage']};newcov={(c['segment_id'],c['layer']):c for c in new['coverage']}
changes=[]
for key,c in newcov.items():
 prior=oldcov.get(key)
 if prior!=c:changes.append(dict(segment_id=key[0],layer=key[1],changed_fields=[k for k in set(prior or {})|set(c) if (prior or {}).get(k)!=c.get(k)],record_inventory_changed=(prior or {}).get('record_ids')!=c.get('record_ids')))
assert len(p['coverage'])==160 and len(newcov)==len(oldcov)
assert all((c['segment_id'],c['layer']) in {(x['segment_id'],x['layer']) for x in p['coverage']} for c in changes)
cross=read(O/'CLAIM_CROSSWALK_043.json');assert len({i for row in cross for i in row['producer_claim_ids']})==71;assert len({i for row in cross for i in row['reader_claim_ids']})==89
report=dict(status='NONBLIND_TECHNICAL_REPAIR_INTAKE_PENDING_REPLAY',freeze_sha256=sha(O/'FREEZE.json'),members_including_freeze=10,members=members,producer_path_resolved_from_pinned_original_verifier=str(P),producer_delivery_sha256=sha(P/'DELIVERY_MANIFEST_043.json'),producer_member_checks=prodchecks,precise_delta=dict(records=70,revisions=48,additions=22,addition_ids=adds,revision_fields=revision_fields,coverage_changes=changes,coverage_added=0,old_records_unchanged_except_superseded_release_state=True),claim_crosswalk=dict(producer=71,reader=89),attributed_comparator_report=read(O/'RECHECK_REPORT.json'),preserved_history=read(O/'PRESERVED_HISTORY.json'),comparator_checker_failure=read(O/'PREFREEZE_CHECKER_FAILURE001.json'),semantic_limit='Comparator conclusions attributed, no new semantic adjudication. F01 unresolved qualified, F02 gloss qualified, F03 four occurrences not unique propositions, F04 typed/inferred roles, F05-F08 retained. SA8 historical selfaudit semantic defect remains preserved despite mechanical PASS.',no_global_dedup=True,credits=0,admission=False,canonical_writes=0,publication=False,ml_eligible=False)
(D/'intake_attempt01.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(members=10,records=70,revisions=48,additions=22,coverage_changed=len(changes),coverage_inventory_changed=sum(c['record_inventory_changed'] for c in changes),producer_claims=71,reader_claims=89)))
