"""Build an additive partial restriction overlay from exact attributed evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

def sha(b): return hashlib.sha256(b).hexdigest()
def enc(v): return (json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(',', ':'))+'\n').encode()

def build(base, output):
    here = Path(__file__).resolve().parent
    run = here.parent.parent
    reviews = run/'review_lead_20261126'
    output.mkdir(parents=True, exist_ok=False)
    overlay = json.loads((here/'overlay_old_input/OVERLAY.json').read_bytes())
    overlay['base_output_manifest_sha256'] = sha((base/'OUTPUT_MANIFEST.json').read_bytes())
    overlay['evidence_files'] = []
    overlay['subject_registry'] = []
    evidence = {}
    def add(path, name):
        raw = path.read_bytes()
        target = output/name
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists(): assert target.read_bytes() == raw
        else: target.write_bytes(raw)
        entry = dict(path=name, sha256=sha(raw), bytes=len(raw))
        if name not in evidence: overlay['evidence_files'].append(entry)
        evidence[name] = entry
        return dict(path=name, sha256=entry['sha256'])
    add(here/'DEFECT_REGISTER.json', 'evidence/DEFECT_REGISTER.json')
    manifest_path = reviews/'delegated164/EVIDENCE_MANIFEST.json'
    tm = json.loads(manifest_path.read_bytes())
    tmref = add(manifest_path, 'evidence/tamid164/EVIDENCE_MANIFEST.json')
    for path, digest in tm['input_files'].items():
        src = Path(path)
        assert sha(src.read_bytes()) == digest
        add(src, 'evidence/tamid164/inputs/'+digest+'.json')
    reader = json.loads((reviews/'delegated145/reading_r2.json').read_bytes())
    reader_digest = sha((reviews/'delegated145/reading_r2.json').read_bytes())
    reader_ref = dict(path='evidence/tamid164/inputs/'+reader_digest+'.json', sha256=reader_digest)
    def locate(value, target, pointer=''):
        if isinstance(value, dict):
            if value.get('id') == target: return pointer, value
            for key, child in value.items():
                result = locate(child, target, pointer+'/'+key.replace('~','~0').replace('/','~1'))
                if result: return result
        if isinstance(value, list):
            for i, child in enumerate(value):
                result = locate(child, target, pointer+'/'+str(i))
                if result: return result
        return None
    registered = set()
    for finding in tm['bindings']:
        for n, binding in enumerate(finding['records']):
            is_reader = binding['subject_type'] == 'reader'
            status = finding['effective_status']
            kind = ('reader_error' if is_reader and status == 'reader_error_only' else
                    'retained_uncertainty' if is_reader else
                    'bounded_correction_closure' if status in ('bounded_resolved','producer_bounded_resolved_reader_scope_caveat_retained') else
                    'optional_recommendation' if status == 'optional_enhancement' else
                    'retained_uncertainty')
            item = dict(restriction_id=f"TAMID164-{finding['finding']}-{n}", finding_id=finding['finding'],
                subject_type='reader_record' if is_reader else 'producer_record', job_id='bavli_tamid',
                native_record_id=binding['native_id'], snapshot_sha256=tm['producer_snapshot_sha256'],
                record_sha256=binding['record_canonical_sha256'], kind=kind, blocks_core_admission=False,
                state='closed' if kind=='bounded_correction_closure' else 'retained',
                rationale=finding['historical_initial_assessment'], scope=dict(source_spans=binding['source_spans'],fields=binding['fields_of_interest'],scope=binding['scope']),
                chronology_exposure=dict(exposure=finding['exposure'],chronology=finding['chronology']),
                adjudication_precedence=finding['adjudication_precedence'],disposition=status,
                task_consequence=finding['task_consequence'],originating_review_sha256=tmref['sha256'],evidence=[tmref])
            if is_reader:
                subject_id='tamid145-r2:'+binding['native_id']
                pointer, node = locate(reader,binding['native_id'])
                assert sha(enc(node)) == binding['record_canonical_sha256']
                if subject_id not in registered:
                    overlay['subject_registry'].append(dict(subject_id=subject_id,subject_type='reader_record',job_id='bavli_tamid',evidence=reader_ref,json_pointer=pointer,subject_sha256=sha(enc(node))))
                    registered.add(subject_id)
                item.update(subject_id=subject_id,subject_sha256=sha(enc(node)))
            else: item['corpus_key']=json.dumps(['bavli_tamid',binding['native_id']],separators=(',',':'))
            overlay['restrictions'].append(item)
    # Retained Makkot uncertainties are exact current-version subjects, not new closures.
    verdict_path=reviews/'delegated147/verdict.json'
    verdict=json.loads(verdict_path.read_bytes()); ref=add(verdict_path,'evidence/makkot147/verdict.json')
    snap=run/'integration_20261130_01/jobs/bavli_makkot/snapshot.json'
    snapshot=json.loads(snap.read_bytes());records={r['id']:r for r in snapshot['records']}
    for finding in verdict['preserved_restrictions']:
        if finding['id'] not in ('MA139-U1','MA139-U2'): continue
        for n,native in enumerate(finding['producer_ids']):
            record=records[native]
            overlay['restrictions'].append(dict(restriction_id=f"MA147-{finding['id']}-{n}",finding_id=finding['id'],subject_type='producer_record',job_id='bavli_makkot',native_record_id=native,corpus_key=json.dumps(['bavli_makkot',native],separators=(',',':')),snapshot_sha256=sha(snap.read_bytes()),record_sha256=sha(enc(record)),kind='retained_uncertainty',blocks_core_admission=True,state='retained',rationale=finding['finding'],scope=dict(source_spans=finding['evidence'],fields=['origin','uncertainty','content.scope','content.explicitness']),chronology_exposure=dict(mode='NONBLIND_RECHECK',source_only_credit=0),adjudication_precedence=dict(initial_preserved=True,current_scope='MA147 retained restriction'),disposition=finding['action'],task_consequence='Affected scope unqualified pending label/endpoint clarification; no blanket rejection of supported source rule',originating_review_sha256=ref['sha256'],evidence=[ref]))
    overlay['limits']=['Partial evidence overlay: November30 diagnostic cohort, exact Tamid164 bindings, retained Makkot U1/U2. Other historical review artifacts remain preserved; no complete-for-admission certification.', 'Reader errors are typed reader subjects, not producer defects. Hash-bound attributed receipts are not cryptographic or human signatures.']
    (output/'OVERLAY.json').write_bytes(enc(overlay))
    print(json.dumps(dict(restrictions=len(overlay['restrictions']),reader_subjects=len(registered),overlay_sha256=sha(enc(overlay)))))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();build(a.base,a.output)
