"""Add conservative export gates to a hash-verified immutable v1 assembly.

This does not run extraction, change native records, or confer task eligibility.
"""
import argparse
import hashlib
import json
from pathlib import Path
import admission21 as admission


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')) + '\n').encode()


def safe(root, name):
    path = (root / name).resolve()
    require(not Path(name).is_absolute() and path.is_relative_to(root.resolve()), 'Unsafe path')
    return path


def verified_files(root):
    root = Path(root).resolve()
    manifest_raw = (root / 'OUTPUT_MANIFEST.json').read_bytes()
    manifest = json.loads(manifest_raw)
    files = {}
    for entry in manifest['files']:
        name = entry['path']
        require(name not in files and name != 'OUTPUT_MANIFEST.json', 'Duplicate/reserved manifest path')
        raw = safe(root, name).read_bytes()
        require(len(raw) == entry['bytes'] and sha(raw) == entry['sha256'], 'Artifact mismatch: ' + name)
        files[name] = raw
    streams = json.loads(files.get('JSONL_STREAMS.json', b'{"streams":[]}'))['streams']
    for stream in streams:
        require(stream['logical_path'] not in files, 'Duplicate logical stream')
        parts = []
        for part in stream['parts']:
            raw = files[part['path']]
            require(len(raw) == part['bytes'] and sha(raw) == part['sha256'], 'Part mismatch')
            parts.append(raw)
        raw = b''.join(parts)
        require(len(raw) == stream['bytes'] and sha(raw) == stream['sha256'], 'Logical stream mismatch')
        files[stream['logical_path']] = raw
    return manifest, manifest_raw, files


def rows(raw):
    return [json.loads(line) for line in raw.splitlines() if line.strip()]


def accounting(files):
    active = {}
    for name, raw in sorted(files.items()):
        if name.startswith('tables/') and name.endswith('.jsonl') and '.parts/' not in name:
            for record in rows(raw):
                key = record['corpus_key']
                require(key not in active, 'Duplicate active key')
                require(record['assembly_state'] == 'integrity_valid_partial_unqualified', 'Non-active table row')
                active[key] = record
    membership = set()
    count = 0
    seen_sugya = set()
    for entry in json.loads(files['per_sugya/INDEX.json']):
        require(entry['sugya_key'] not in seen_sugya, 'Duplicate sugya index key')
        seen_sugya.add(entry['sugya_key'])
        sugya = json.loads(files['per_sugya/' + entry['file']])
        require(sugya['sugya_key'] == entry['sugya_key'], 'Sugya index mismatch')
        for key in sugya['contextual_record_keys']:
            require(key in active, 'Non-active contextual member')
            require(active[key]['job_id'] == sugya['job_id'], 'Cross-job contextual member')
            membership.add(key)
            count += 1
    coordinates = rows(files['source_coordinates.jsonl'])
    coordinate_index = {(x['job_id'], x['id']): x for x in coordinates}
    require(len(coordinate_index) == len(coordinates), 'Duplicate source coordinate')
    pending = [dict(corpus_key=key, job_id=active[key]['job_id'], subject_type='producer_record',
                    snapshot_sha256=active[key]['snapshot_sha256'], record_sha256=active[key]['record_sha256'],
                    source_coordinates=[coordinate_index[(active[key]['job_id'], sid)] for sid in sorted({e['segment_id'] for e in active[key]['record']['evidence']})],
                    open_tail_association=None, open_tail_association_basis='No explicit record-to-tail binding supplied; not inferred from proximity',
                    reason='No retained structure interval overlaps record evidence; semantic context unresolved',
                    coverage_credit=0) for key in sorted(active.keys() - membership)]
    require(membership | {x['corpus_key'] for x in pending} == active.keys(), 'Accounting incomplete')
    return active, pending, dict(included_active=len(active), contextual_unique=len(membership),
        contextual_memberships=count, pending_context=len(pending), complete_accounting=True,
        coverage_credit_added=0, contextual_overlap_allowed=True)


KINDS = {'producer_error', 'reader_error', 'retained_uncertainty', 'optional_recommendation', 'bounded_correction_closure', 'withdrawn_finding', 'detector_candidate'}


def subject_registry(overlay, bundle_root, verified):
    """Resolve nonproducer subjects from verified evidence, never registry claims."""
    result = {}
    for item in overlay.get('subject_registry', []):
        subject_id = item['subject_id']
        require(subject_id not in result, 'Duplicate registered subject')
        require(item['subject_type'] in ('reader_record', 'source_span', 'open_tail'), 'Invalid registered subject type')
        ref = item['evidence']
        require(verified.get(ref['path']) == ref['sha256'], 'Unbound registered subject evidence')
        raw = safe(bundle_root, ref['path']).read_bytes()
        require(sha(raw) == ref['sha256'], 'Registered subject evidence changed')
        node = json.loads(raw)
        pointer = item['json_pointer']
        require(isinstance(pointer, str) and (pointer == '' or pointer.startswith('/')), 'Invalid subject JSON pointer')
        for token in pointer.split('/')[1:] if pointer else []:
            token = token.replace('~1', '/').replace('~0', '~')
            if isinstance(node, list):
                require(token.isdigit() and str(int(token)) == token and int(token) < len(node), 'Invalid subject array index')
                node = node[int(token)]
            else:
                require(isinstance(node, dict) and token in node, 'Subject pointer missing')
                node = node[token]
        require(isinstance(node, dict) and bool(node), 'Registered subject must be a nonempty object')
        require(sha(encoded(node)) == item['subject_sha256'], 'Registered subject content hash mismatch')
        if 'job_id' in node:
            require(node['job_id'] == item['job_id'], 'Registered subject job mismatch')
        result[subject_id] = dict(item, resolved_native_id=node.get('id', node.get('record_id')))
    return result


def restrictions(overlay, history, manifest_hash, subjects=None):
    require(overlay['format_version'] == '2.0', 'Overlay format mismatch')
    require(overlay['base_output_manifest_sha256'] == manifest_hash, 'Overlay targets another assembly')
    require(overlay['scope'] in ('partial_evidence_only', 'complete_for_admission'), 'Missing review scope')
    result, ids = [], set()
    for item in overlay['restrictions']:
        require(item['restriction_id'] not in ids, 'Duplicate restriction')
        ids.add(item['restriction_id'])
        require(item['kind'] in KINDS and isinstance(item['blocks_core_admission'], bool), 'Invalid restriction kind')
        require(bool(item['rationale']) and bool(item['evidence']), 'Missing restriction explanation/evidence')
        for field in ('finding_id', 'subject_type', 'job_id', 'native_record_id', 'scope', 'chronology_exposure',
                      'adjudication_precedence', 'disposition', 'task_consequence', 'originating_review_sha256'):
            require(field in item, 'Missing restriction provenance: ' + field)
        require(item['subject_type'] in ('producer_record', 'reader_record', 'source_span', 'open_tail'), 'Invalid subject type')
        record = history.get(item.get('corpus_key')) if item['subject_type'] == 'producer_record' else None
        matches = item['subject_type'] == 'producer_record' and record is not None and all(item.get(field) == record[field] for field in ('snapshot_sha256', 'record_sha256'))
        if item['subject_type'] != 'producer_record':
            subject = (subjects or {}).get(item.get('subject_id'))
            matches = subject is not None and all(item.get(field) == subject[field] for field in ('subject_type', 'job_id', 'subject_sha256'))
            if matches and subject['resolved_native_id'] is not None:
                require(item['native_record_id'] == subject['resolved_native_id'], 'Registered native subject mismatch')
            require(not item.get('corpus_key'), 'Nonproducer subject cannot masquerade as producer key')
            require(item['kind'] != 'bounded_correction_closure', 'Producer bounded closure requires producer subject')
        if record is not None:
            require(item['job_id'] == record['job_id'] and item['native_record_id'] == record['native_record_id'], 'Subject/key mismatch')
        require(item['state'] in ('open', 'closed', 'retained'), 'Invalid restriction state')
        require(not (item['kind'] == 'bounded_correction_closure' and item['state'] != 'closed'), 'Closure must be closed')
        result.append(dict(item, assembly_state=record['assembly_state'] if record else None,
                           binding_state='exact' if matches else 'unmatched_or_stale',
                           affected_admission_blocked=not matches or (item['blocks_core_admission'] and item['state'] != 'closed')))
    return result


def evidence_bundle(bundle, bundle_root):
    verified = {}
    for item in bundle.get('evidence_files', []):
        require(item['path'] not in verified, 'Duplicate evidence path')
        raw = safe(bundle_root, item['path']).read_bytes()
        require(sha(raw) == item['sha256'] and len(raw) == item['bytes'], 'Review evidence mismatch')
        verified[item['path']] = item['sha256']
    for item in bundle['restrictions']:
        for ref in item['evidence']:
            require(verified.get(ref['path']) == ref['sha256'], 'Unbound restriction evidence')
        require(item['originating_review_sha256'] in verified.values(), 'Unbound originating review')
    return verified



def admission_bundle(path, expected_sha256, manifest, manifest_hash, jobs, coords,
                     active, pending, restricted, overlay):
    """Explicit integrator-authorized bundle, never claimant-supplied trust roots."""
    if path is None:
        require(expected_sha256 is None, 'Admission hash without bundle')
        return [], None
    path = Path(path).resolve()
    raw = path.read_bytes()
    require(expected_sha256 and sha(raw) == expected_sha256, 'Admission bundle requires matching authority-supplied hash')
    bundle = json.loads(raw)
    require(bundle['format_version'] == '2.0' and bundle['base_output_manifest_sha256'] == manifest_hash,
            'Admission bundle base/version mismatch')
    require(overlay['scope'] == 'complete_for_admission', 'Partial review overlay cannot support admission')
    def artifact(ref):
        data = safe(path.parent, ref['path']).read_bytes()
        require(sha(data) == ref['sha256'], 'Admission input hash mismatch')
        return json.loads(data)
    accepted, seen = [], set()
    for item in bundle['jobs']:
        job = item['job_id']
        require(job in jobs and job not in seen, 'Unknown/duplicate admission job')
        seen.add(job)
        context, receipt, snapshot = artifact(item['context']), artifact(item['receipt']), artifact(item['snapshot'])
        require(context['job_id'] == job and context['snapshot_sha256'] == jobs[job]['snapshot_sha256'] == item['snapshot']['sha256'],
                'Admission snapshot/job differs from frozen base')
        require(context['coverage'] == snapshot['coverage'], 'Admission coverage differs from exact snapshot')
        require([ref['sha256'] for ref in context['proposal_refs']] == snapshot['proposals'],
                'Admission native proposal chain differs from frozen snapshot')
        require(context['source_manifest_sha256'] == manifest['source_manifest_sha256'] and
                context['contract_sha256'] == manifest['contract_sha256'], 'Admission contract/source manifest mismatch')
        source_coords = {x['id']: x for x in coords if x['job_id'] == job}
        require(set(context['source_segments']) == set(source_coords), 'Admission source coordinate set differs from base')
        require(all(sha(text.encode()) == source_coords[sid]['text_sha256'] for sid, text in context['source_segments'].items()),
                'Admission source text differs from pinned coordinates')
        job_records = {k: v for k, v in active.items() if v['job_id'] == job}
        require(context['record_hashes'] == {k: v['record_sha256'] for k, v in job_records.items()}, 'Admission record inventory differs from release')
        require(context['record_source_ids'] == {k: sorted({e['segment_id'] for e in v['record']['evidence']}) for k, v in job_records.items()},
                'Admission record source scope differs from release')
        require(set(context['pending_context_keys']) == {x['corpus_key'] for x in pending if x['job_id'] == job}, 'Admission pending inventory mismatch')
        require(not jobs[job].get('excluded_records', 0), 'Release-excluded records block tractate admission')
        require(not any(x['job_id'] == job and x['affected_admission_blocked'] for x in restricted), 'Applicable release restriction blocks admission')
        require(context['release_restriction_ids'] == sorted(x['restriction_id'] for x in restricted if x['job_id'] == job),
                'Admission restriction overlay inventory mismatch')
        job_restrictions = {x['restriction_id']: x for x in restricted if x['job_id'] == job}
        require({x['release_restriction_id'] for x in context['restrictions']} == set(job_restrictions),
                'Admission applicability ledger omits release restrictions')
        for row in context['restrictions']:
            release_row = job_restrictions[row['release_restriction_id']]
            require(row['release_restriction_sha256'] == sha(encoded(release_row)) and
                    row['subject_type'] == release_row['subject_type'] and row['finding_id'] == release_row['finding_id'],
                    'Admission applicability ledger does not bind exact release restriction')
        result = admission.validate_admission(receipt, context, safe(path.parent, item['evidence_root']))
        require(result['core_admitted'], 'Invalid admission receipt: ' + json.dumps(result['errors']))
        accepted.append(dict(job_id=job, context_sha256=item['context']['sha256'], receipt_sha256=item['receipt']['sha256'],
                             snapshot_sha256=context['snapshot_sha256'], result=result))
    return accepted, expected_sha256


def build(base_dir, overlay_path, output, admission_path=None, admission_sha256=None):
    manifest, manifest_raw, files = verified_files(base_dir)
    require(manifest['format_version'] in ('1.0', '1.1'), 'Expected pinned v1 base assembly')
    overlay_path, output = Path(overlay_path).resolve(), Path(output).resolve()
    require(not output.exists(), 'Successor output must be new')
    overlay_raw = overlay_path.read_bytes()
    overlay = json.loads(overlay_raw)
    evidence = evidence_bundle(overlay, overlay_path.parent)
    subjects = subject_registry(overlay, overlay_path.parent, evidence)
    history_rows = rows(files['history/records.jsonl'])
    history = {x['corpus_key']: x for x in history_rows}
    require(len(history) == len(history_rows), 'Duplicate native history key')
    active, pending, counts = accounting(files)
    require(set(active) == {key for key, item in history.items() if item['assembly_state'] == 'integrity_valid_partial_unqualified'}, 'Active/history set mismatch')
    excluded_rows = rows(files['exclusion_ledger.jsonl'])
    excluded_keys = {x['corpus_key'] for x in excluded_rows}
    require(len(excluded_rows) == len(excluded_keys), 'Duplicate exclusion key')
    require(excluded_keys == {key for key, item in history.items() if item['assembly_state'] == 'excluded'}, 'Exclusion/history mismatch')
    require(set(active) == {key for key, item in history.items() if item['record']['release_state'] == 'valid'} - excluded_keys, 'Native validity/release inclusion mismatch')
    for key, record in active.items():
        require(record == history[key], 'Active/history record mismatch')
        require(set(record['dependency_keys']) <= active.keys(), 'Active dependency excluded or missing')
    for record in history_rows:
        require(sha(encoded(record['record'])) == record['record_sha256'], 'Native record hash mismatch')
    restricted = restrictions(overlay, history, sha(manifest_raw), subjects)
    generated = {}
    def emit(name, value, lines=False):
        generated[name] = b''.join(encoded(x) for x in value) if lines else encoded(value)
    emit('pending_context.jsonl', pending, True)
    emit('EXPORT_ACCOUNTING.json', counts)
    emit('record_restrictions.jsonl', restricted, True)
    emit('views/subject_restrictions.jsonl', [x for x in restricted if x['subject_type'] != 'producer_record'], True)
    applicable = {}
    for item in restricted:
        if item['binding_state'] == 'exact':
            applicable.setdefault(item.get('corpus_key'), []).append(item)
    emit('views/active/record_review_status.jsonl', [dict(corpus_key=key,
        snapshot_sha256=active[key]['snapshot_sha256'], record_sha256=active[key]['record_sha256'],
        restrictions=applicable.get(key, []), review_scope=overlay['scope'],
        clearance_inferred=False, task_eligible=False) for key in sorted(active)], True)
    emit('views/unmatched_restrictions.jsonl', [x for x in restricted if x['binding_state'] != 'exact'], True)
    emit('RESTRICTION_OVERLAY.json', overlay)
    for item in overlay.get('evidence_files', []):
        generated['review_evidence/' + item['path']] = safe(overlay_path.parent, item['path']).read_bytes()
    for name in ('unresolved_ledger', 'entity_mentions', 'cross_link_proposals', 'qualification_ledger', 'exclusion_ledger'):
        values = rows(files[name + '.jsonl'])
        current, historical, unlinked = [], [], []
        for value in values:
            key = value.get('corpus_key', value.get('record_key'))
            if key is None:
                unlinked.append(dict(subject_type='open_tail' if value.get('kind') == 'open_tail' else 'unlinked_subject', original=value))
            else:
                require(key in history, 'Auxiliary unknown record')
                (current if key in active else historical).append(value)
        emit('views/active/' + name + '.jsonl', [dict(value, subject_type='producer_record',
             review_restrictions=applicable.get(value.get('corpus_key', value.get('record_key')), [])) for value in current], True)
        emit('views/history/' + name + '.jsonl', historical, True)
        emit('views/unlinked/' + name + '.jsonl', unlinked, True)
        require(len(current) + len(historical) + len(unlinked) == len(values), 'Auxiliary accounting mismatch')
    emit('views/active/unresolved_review_restrictions.jsonl', [x for x in restricted
        if x.get('corpus_key') in active and x['binding_state'] == 'exact' and x['state'] != 'closed'], True)
    coverage = json.loads(files['coverage_matrix.json'])
    coords = rows(files['source_coordinates.jsonl'])
    jobs = {x['job_id']: x for x in coverage}
    if overlay.get('admission_receipts'):
        raise ValueError('Admission trust context must be supplied in a separately hash-pinned authority bundle')
    admissions, bundle_hash = admission_bundle(admission_path, admission_sha256, manifest, sha(manifest_raw),
        jobs, coords, active, pending, restricted, overlay)
    emit('CORE_ADMISSIONS.json', dict(admissions=admissions, task_eligible_records=0, human_certified=False,
        non_admitted_jobs=sorted(set(jobs) - {x['job_id'] for x in admissions}),
        authority_bundle_sha256=bundle_hash, default='Not admitted; absence of restrictions is not clearance'))
    emit('PROSPECTIVE_GATE_POLICY.json', dict(format_version='2.0',
        reconciliation_requires=['valid exact-version dependency graph', 'independently dispositioned required findings',
                                'source-only freeze and exact-version comparison under declared policy'],
        compatibility='Additive derived views only; native records, source coverage, old releases and pinned runner unchanged',
        historical_auxiliary_locations='Original root ledgers retain all original states; views/active excludes superseded/excluded records',
        pending_context_coverage_credit=0, ml_eligibility_automatic=False))
    # Reuse physical artifacts byte-for-byte, including old logical-stream parts.
    physical = {entry['path']: files[entry['path']] for entry in manifest['files']}
    require(not (physical.keys() & generated.keys()), 'Successor file collision')
    physical.update(generated)
    result = dict(manifest, format_version='2.1', base_output_manifest_sha256=sha(manifest_raw),
        successor_code_sha256=sha(Path(__file__).read_bytes()), restriction_overlay_sha256=sha(overlay_raw),
        admission_gateway_code_sha256=sha(Path(admission.__file__).read_bytes()), admission_bundle_sha256=bundle_hash,
        full_tractates_admitted=len(admissions), task_eligible_records=0,
        export_accounting=counts, files=[dict(path=k, bytes=len(v), sha256=sha(v)) for k, v in sorted(physical.items())])
    physical['BASE_OUTPUT_MANIFEST.json'] = manifest_raw
    result['files'].append(dict(path='BASE_OUTPUT_MANIFEST.json', bytes=len(manifest_raw), sha256=sha(manifest_raw)))
    result['files'].sort(key=lambda x: x['path'])
    physical['OUTPUT_MANIFEST.json'] = encoded(result)
    output.mkdir(parents=True)
    for name, raw in sorted(physical.items()):
        target = safe(output, name)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', required=True)
    parser.add_argument('--overlay', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--admission-bundle', help='Optional integrator-authorized bundle; never claimant trust context')
    parser.add_argument('--admission-bundle-sha256', help='Expected bundle hash supplied by adoption authority')
    args = parser.parse_args()
    result = build(args.base, args.overlay, args.output, args.admission_bundle, args.admission_bundle_sha256)
    print(json.dumps({k: v for k, v in result.items() if k != 'files'}, sort_keys=True))
