import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,'research/bavli_integration_release_v2_1');from test_admission import AdmissionTests
results=[]
def run(name,change,positive=False):
 f=AdmissionTests();f.records_found_tail=True;f.setUp()
 try:
  change(f);r=f.result();assert r['core_admitted']==positive,(name,r);assert not r['ml_eligible'] and not r['human_certified'];results.append({'name':name,'core_admitted_synthetic':r['core_admitted'],'errors':r['errors'],'review':r['review']})
 finally:f.doCleanups()
def obs(f,fn):
 ref=f.receipt['omission_evidence'];ledger=json.loads((f.root/ref['path']).read_bytes());row=next(x for x in ledger['cells'] if x['segment_id']=='s2' and x['layer']=='reconciliation');o=json.loads((f.root/row['source_pass_evidence']['path']).read_bytes());fn(o);row['source_pass_evidence']=f.save('independent_mutation_observation',o);f.receipt['omission_evidence']=f.save('independent_mutation_ledger',ledger)
run('wrong_source_hash',lambda f:obs(f,lambda o:o.update(source_sha256='wrong')))
run('stale_snapshot',lambda f:obs(f,lambda o:o.update(snapshot_sha256='old')))
run('stale_coverage_cell',lambda f:obs(f,lambda o:o.update(coverage_cell_sha256='old')))
run('wrong_source_span',lambda f:obs(f,lambda o:o['observations'][0]['source_spans'][0].update(quote='not the source')))
run('reconciliation_records_inventory_missing',lambda f:obs(f,lambda o:o.update(checked_record_hashes={})))
run('missing_one_preceding_layer',lambda f:obs(f,lambda o:o.update(checked_layers=o['checked_layers'][:-1])))
run('unbound_uncertainty',lambda f:obs(f,lambda o:(o.update(pass_disposition='complete_with_supported_uncertainty'),o['observations'][0].update(disposition='retained_uncertainty',finding_ids=['foreign-finding']))))
def latest(f):
 a=json.loads((f.root/f.ctx['proposal_refs'][0]['path']).read_bytes());a['synthetic_note']='Later accepted write of same cells';f.ctx['proposal_refs'].append(f.save('synthetic_later_proposal',a))
run('stale_origin_after_later_proposal',latest)
def represented(f):
 obs(f,lambda o:o['observations'][0].update(assessment='Synthetic fixture: explicit statement represented by exact source-scoped record; not a scholarly claim.',disposition='represented',record_hashes={'r2':'synthetic-record-hash'}))
run('positive_source_feature_exact_record_and_full_inventory',represented,True)
result={'scope':'Independent selected mutations of synthetic fixture; no actual admissions. Trusted context setup remains fixture-only, not an actual production authority receipt.','checks':results,'admission21_sha256':hashlib.sha256(Path('research/bavli_integration_release_v2_1/admission21.py').read_bytes()).hexdigest()};Path('F:/Sefaria_QA/admission21_independent_adversarial_20261130.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result,indent=2))
