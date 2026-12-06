"""Local checks for returned worker files. Read-only; never edits the file or canonical data.

  python validate_candidate.py producer VALIDATION_PACKET.json candidate.jsonl
  python validate_candidate.py reader   VALIDATION_PACKET.json reading.jsonl SAMPLE_IDS.json

Reports: parseability, coordinate coverage, exact-evidence matches (unique / ambiguous / absent),
local graph endpoints, duplicate rows and ids. Ambiguous matches are listed, not rejected.
"""
import sys, json, hashlib
from pathlib import Path


def sha(b):
    return hashlib.sha256(b).hexdigest()


def load_lines(path):
    raw = Path(path).read_bytes()
    out, bad = [], []
    for n, ln in enumerate(raw.decode('utf-8').splitlines(), 1):
        if not ln.strip() or ln.strip().startswith('```'):
            continue
        try:
            out.append((n, json.loads(ln)))
        except ValueError as e:
            bad.append({'line': n, 'error': str(e)})
    return raw, out, bad


def check_quote(src, sid, quote, where, rep):
    if sid not in src:
        rep['unknown_source_ids'].append({'at': where, 'source_id': sid})
        return
    if not isinstance(quote, str) or not quote:
        rep['empty_quotes'].append({'at': where})
        return
    c = src[sid].count(quote)
    k = 'unique' if c == 1 else ('absent' if c == 0 else 'ambiguous')
    rep['evidence'][k] += 1
    if k != 'unique':
        rep['evidence_' + k].append({'at': where, 'source_id': sid, 'quote': quote, 'matches': c})


def producer(pk, rows):
    src = {x['id']: x['text'] for x in pk['core'] + pk['context']}
    core = [x['id'] for x in pk['core']]
    ctx = {x['id'] for x in pk['context']}
    rep = {'evidence': {'unique': 0, 'ambiguous': 0, 'absent': 0}, 'evidence_ambiguous': [], 'evidence_absent': [], 'unknown_source_ids': [], 'empty_quotes': [],
           'dangling_endpoints': [], 'duplicate_ids': [], 'missing_fields': [], 'context_in_core_ids': [], 'noncontiguous': []}
    seen, seen_lines = [], set()
    for n, o in rows:
        key = json.dumps(o, sort_keys=True, ensure_ascii=False)
        if key in seen_lines:
            rep['duplicate_ids'].append({'line': n, 'duplicate_row': True})
        seen_lines.add(key)
        for f in ('core_ids', 'title_he', 'summary_he', 'continues_from_previous', 'continues_into_next', 'questions', 'claims', 'positions', 'relations', 'uncertainties'):
            if f not in o:
                rep['missing_fields'].append({'line': n, 'field': f})
        ids = o.get('core_ids', [])
        seen += ids
        rep['context_in_core_ids'] += [{'line': n, 'id': i} for i in ids if i in ctx]
        pos = sorted(core.index(i) for i in ids if i in core)
        if pos and pos != list(range(pos[0], pos[0] + len(pos))):
            rep['noncontiguous'].append({'line': n})
        local = set()
        for cat in ('questions', 'claims', 'positions', 'uncertainties', 'relations'):
            for it in o.get(cat, []):
                if it.get('id') in local:
                    rep['duplicate_ids'].append({'line': n, 'id': it.get('id')})
                local.add(it.get('id'))
                for e in it.get('evidence', []):
                    check_quote(src, e.get('source_id'), e.get('quote'), f'line {n} {cat}/{it.get("id")}', rep)
                if cat != 'uncertainties' and cat != 'relations' and not it.get('evidence'):
                    rep['missing_fields'].append({'line': n, 'field': f'{cat}/{it.get("id")}/evidence'})
        for it in o.get('relations', []):
            for end in ('from', 'to'):
                v = it.get(end)
                if v is None:
                    if not it.get('open'):
                        rep['dangling_endpoints'].append({'line': n, 'relation': it.get('id'), 'end': end, 'reason': 'null endpoint not marked open'})
                elif v not in local:
                    rep['dangling_endpoints'].append({'line': n, 'relation': it.get('id'), 'end': end, 'target': v})
    dup = sorted({i for i in seen if seen.count(i) > 1})
    rep['coverage'] = {'core': len(core), 'covered': len(set(seen) & set(core)), 'missing': [i for i in core if i not in seen], 'duplicated': dup, 'unknown': sorted(set(seen) - set(core) - ctx)}
    return rep


def reader(pk, rows, sample):
    src = {x['id']: x['text'] for x in pk['core'] + pk['context']}
    rep = {'evidence': {'unique': 0, 'ambiguous': 0, 'absent': 0}, 'evidence_ambiguous': [], 'evidence_absent': [], 'unknown_source_ids': [], 'empty_quotes': [], 'duplicate_ids': [], 'missing_fields': []}
    got = []
    for n, o in rows:
        got.append(o.get('source_id'))
        for f in ('source_id', 'findings', 'evidence', 'uncertainties'):
            if f not in o:
                rep['missing_fields'].append({'line': n, 'field': f})
        for q in o.get('evidence', []):
            check_quote(src, o.get('source_id'), q, f'line {n} evidence', rep)
        for f in o.get('findings', []):
            check_quote(src, f.get('quote_source_id', o.get('source_id')), f.get('quote'), f'line {n} finding', rep)
    rep['coverage'] = {'sample': len(sample), 'covered': len(set(got) & set(sample)), 'missing': [i for i in sample if i not in got],
                       'duplicated': sorted({i for i in got if got.count(i) > 1}), 'unexpected': sorted(set(got) - set(sample))}
    return rep


if __name__ == '__main__':
    mode, pkp, fp = sys.argv[1:4]
    pk = json.loads(Path(pkp).read_bytes())
    raw, rows, bad = load_lines(fp)
    rep = producer(pk, rows) if mode == 'producer' else reader(pk, rows, json.loads(Path(sys.argv[4]).read_bytes()))
    rep = dict(file_sha256=sha(raw), lines_parsed=len(rows), unparseable_lines=bad, **rep)
    print(json.dumps(rep, ensure_ascii=False, indent=1))
