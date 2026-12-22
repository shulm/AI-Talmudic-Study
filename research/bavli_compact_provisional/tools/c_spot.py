"""Source-first spot check at tractate completion.

  python c_spot.py select  <TICKET> [--n N] [--seed S]   # fixed sample before reading outputs
  python c_spot.py reveal  <TICKET>                     # after the source-only reading is frozen
  python c_spot.py finish  <TICKET> <findings.json>     # validates findings and writes SPOT_CHECK.json

The reviewer first reads SPOT_SOURCE.md (Bavli + context only) and freezes a reading file.
Only then does `reveal` write SPOT_PRODUCED.json (the produced atoms for the sample).
Findings: {"reading_sha256", "items":[{"source_id","verdict":"supported|minor_issue|error",
"issues":[{"type","atom","note","quote"}]}]}. Quotes must be exact Bavli substrings.
"""
import argparse, datetime, hashlib, json, os, random, re, sys
from pathlib import Path

WORK = Path(os.environ.get('BAVLI_C_WORK', 'F:/Talmud_Workspace/bavli_c_work'))
HERE = Path(__file__).resolve().parent.parent
MARKERS = ['מיתיבי', 'ורמינהו', 'איבעיא', 'תא שמע', 'איתיביה', 'לא קשיא', 'תיובתא', 'חד אמר', 'איכא דאמרי', 'מאי טעמא', 'תיקו', 'בעי']
ISSUE_TYPES = {'speaker', 'attribution', 'question_link', 'missing_clause', 'misreading', 'commentary_label', 'boundary', 'ruling', 'other'}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def load(p):
    return json.loads(Path(p).read_bytes())


def dump(p, x):
    Path(p).write_text(json.dumps(x, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


def select(a):
    full = load(WORK / a.ticket / 'SOURCE_PACKET.json')
    core = full['core']
    n = a.n or max(8, min(30, round(len(core) * 0.05)))
    rnd = random.Random(f'{a.ticket}|{a.seed}')
    k_rand = n - n // 3
    systematic = sorted(rnd.sample(range(len(core)), k_rand))
    rest = [i for i in range(len(core)) if i not in systematic]
    score = lambda i: sum(core[i]['text'].count(m) for m in MARKERS)
    hard = sorted(rest, key=lambda i: (-score(i), i))[:n - k_rand]
    pick = sorted(systematic + hard)
    sample = {'ticket': a.ticket, 'seed': a.seed, 'rule': f'{k_rand} seeded-random + {n - k_rand} highest dialectical-marker counts; fixed before outputs are read',
              'markers': MARKERS, 'selected': [{'source_id': core[i]['id'], 'ref': core[i]['ref'], 'kind': 'random' if i in systematic else 'difficult'} for i in pick],
              'selected_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')}
    dump(HERE / a.ticket / 'SPOT_SAMPLE.json', sample)
    rows = {r['ordinal_zero_based']: r for r in full['core'] + full['context']}
    lines = [f'# Source-first spot check {a.ticket}: {len(pick)} target segments', 'Read each TARGET with its neighbours. Context lines are for orientation only.', '']
    for i in pick:
        o = core[i]['ordinal_zero_based']
        lines.append(f"## TARGET {core[i]['ref']} [{core[i]['id']}]")
        for k in (o - 2, o - 1):
            if k in rows: lines.append(f"  (before) {rows[k]['ref']}: {rows[k]['text']}")
        lines.append(f"  >>> {core[i]['text']}")
        for k in (o + 1, o + 2):
            if k in rows: lines.append(f"  (after) {rows[k]['ref']}: {rows[k]['text']}")
        lines.append('')
    (WORK / a.ticket / 'SPOT_SOURCE.md').write_text('\n'.join(lines), encoding='utf-8')
    print(json.dumps({'sample': len(pick), 'refs': [s['ref'] for s in sample['selected']]}, ensure_ascii=False))


def reveal(a):
    rd = WORK / a.ticket / 'SPOT_READING.json'
    if not rd.exists():
        raise SystemExit('freeze SPOT_READING.json first')
    frz = {'reading_sha256': sha(rd.read_bytes()), 'frozen_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')}
    dump(WORK / a.ticket / 'SPOT_FREEZE.json', frz)
    sample = load(HERE / a.ticket / 'SPOT_SAMPLE.json')
    ids = {s['source_id'] for s in sample['selected']}
    out = []
    for f in sorted((HERE / a.ticket / 'chunks').glob('*.json')):
        for u in load(f)['units']:
            if ids & set(u['source_ids']):
                atoms = [x for x in u['atoms'] if any(e['source_id'] in ids for e in x['evidence'])]
                out.append({'unit': u['id'], 'title_he': u['title_he'], 'summary_he': u['summary_he'], 'source_ids': u['source_ids'],
                            'targets': sorted(ids & set(u['source_ids'])), 'atoms_citing_targets': atoms,
                            'linked_atoms': [x for x in u['atoms'] if x not in atoms and any(r.get('target') in {y['id'] for y in atoms} for r in x.get('relations', []))]})
    dump(WORK / a.ticket / 'SPOT_PRODUCED.json', {'freeze': frz, 'units': out})
    print(json.dumps(frz))


def finish(a):
    full = load(WORK / a.ticket / 'SOURCE_PACKET.json')
    txt = {r['id']: r['text'] for r in full['core'] + full['context']}
    sample = load(HERE / a.ticket / 'SPOT_SAMPLE.json'); frz = load(WORK / a.ticket / 'SPOT_FREEZE.json')
    fd = load(a.findings)
    errs = []
    if fd.get('reading_sha256') != frz['reading_sha256']:
        errs.append('reading hash does not match freeze')
    want = [s['source_id'] for s in sample['selected']]
    got = [i['source_id'] for i in fd['items']]
    if sorted(want) != sorted(got):
        errs.append(f'items must cover the sample exactly: missing {set(want) - set(got)} extra {set(got) - set(want)}')
    tally = {'supported': 0, 'minor_issue': 0, 'error': 0}; types = {}
    for it in fd['items']:
        if it['verdict'] not in tally:
            errs.append(f"{it['source_id']}: bad verdict"); continue
        tally[it['verdict']] += 1
        for iss in it.get('issues', []):
            if iss.get('type') not in ISSUE_TYPES: errs.append(f"{it['source_id']}: bad issue type {iss.get('type')}")
            types[iss.get('type')] = types.get(iss.get('type'), 0) + 1
            q = iss.get('quote')
            if q and txt.get(it['source_id'], '').count(q) < 1:
                errs.append(f"{it['source_id']}: issue quote not in source")
    if errs:
        print(json.dumps(errs, ensure_ascii=False, indent=1)); sys.exit(1)
    res = {'ticket': a.ticket, 'sample': sample, 'freeze': frz, 'findings_sha256': sha(Path(a.findings).read_bytes()),
           'tally': tally, 'issue_types': types, 'items': fd['items'], 'reviewer': fd.get('reviewer'),
           'limits': 'Sample only; one AI reviewer; supported means consistent with the Bavli on source-first reading, not certified.'}
    dump(HERE / a.ticket / 'SPOT_CHECK.json', res)
    print(json.dumps({'tally': tally, 'issue_types': types}, ensure_ascii=False))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('select'); p.add_argument('ticket'); p.add_argument('--n', type=int); p.add_argument('--seed', default='20261208')
    p = sp.add_parser('reveal'); p.add_argument('ticket')
    p = sp.add_parser('finish'); p.add_argument('ticket'); p.add_argument('findings')
    a = ap.parse_args()
    {'select': select, 'reveal': reveal, 'finish': finish}[a.cmd](a)
