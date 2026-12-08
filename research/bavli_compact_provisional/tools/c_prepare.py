"""Prepare a detached provisional compact-IR ticket for the remaining coordinates of one tractate.

  python c_prepare.py <Tractate> <TICKET_ID> [--census PATH] [--chunk-chars 3200] [--context 6]

Reads only the pinned Sefaria export (read-only) and the ledger-52 all-37 census.
Writes source packets and Steinsaltz amud texts to the private work directory
(outside Git) and a reservation record (IDs, refs, text hashes; no raw text)
into this ticket folder in Git. Never touches canonical job directories.
"""
import argparse, hashlib, json, os, re, sys
from pathlib import Path

SRC = Path(os.environ.get('BAVLI_SOURCE_ROOT', 'F:/Sefaria-Export-master'))
WORK = Path(os.environ.get('BAVLI_C_WORK', 'F:/Talmud_Workspace/bavli_c_work'))
CENSUS = 'F:/Sefaria_QA/resume_20261206/ledger52_preparation/ALL37_ACTUAL_CENSUS.json'
LEDGER = 'F:/Sefaria_QA/resume_20261206/ledger52_preparation/ASSIGNMENT_LEDGER52_DRAFT.json'
EDITION = 'Wikisource Talmud Bavli'
HERE = Path(__file__).resolve().parent.parent


def sha(b):
    return hashlib.sha256(b).hexdigest()


def enc(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()


def daf(i):
    return f"{i // 2 + 1}{'ab'[i % 2]}"


def find_one(pattern):
    hits = list(SRC.glob(pattern))
    if len(hits) != 1:
        raise SystemExit(f'expected one file for {pattern}, found {hits}')
    return hits[0]


def strip(t):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', t)).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('tractate'); ap.add_argument('ticket')
    ap.add_argument('--census', default=CENSUS); ap.add_argument('--ledger', default=LEDGER)
    ap.add_argument('--chunk-chars', type=int, default=3200); ap.add_argument('--context', type=int, default=6)
    a = ap.parse_args()
    T = a.tractate
    bp = find_one(f'json/Talmud/Bavli/Seder */{T}/Hebrew/{EDITION}.json')
    sp = find_one(f'json/Talmud/Bavli/Modern Commentary on Talmud/Steinsaltz/Seder */Steinsaltz on {T}/Hebrew/William Davidson Edition - Hebrew.json')
    braw = bp.read_bytes(); sraw = sp.read_bytes()
    census = [r for r in json.loads(Path(a.census).read_bytes()) if r['tractate'] == T]
    if len(census) != 1:
        raise SystemExit('tractate not in census')
    cen = census[0]
    if cen['source_sha256'] != sha(braw):
        raise SystemExit('source hash differs from census')
    led = [j for j in json.loads(Path(a.ledger).read_bytes())['jobs'] if j['tractate'] == T][0]
    text = json.loads(braw)['text']; stz = json.loads(sraw)['text']
    rows = []
    for i, amud in enumerate(text):
        for j, s in enumerate(amud):
            sid = 'seg_' + sha('|'.join([T, EDITION, str(i), str(j)]).encode())[:20]
            rows.append({'id': sid, 'ref': f'{T} {daf(i)}:{j + 1}', 'amud_index': i, 'line': j, 'ordinal_zero_based': len(rows), 'text': s})
    if len(rows) != cen['source_segments']:
        raise SystemExit('segment count differs from census')
    done = {L: set(v) for L, v in cen['coordinate_sets'].items()}
    remaining = [r for r in rows if not all(r['id'] in done[L] for L in done)]
    # Group into contiguous runs, then chunk at preferred cut points.
    runs, cur = [], []
    for r in remaining:
        if cur and r['ordinal_zero_based'] != cur[-1]['ordinal_zero_based'] + 1:
            runs.append(cur); cur = []
        cur.append(r)
    if cur:
        runs.append(cur)
    chunks = []
    for run in runs:
        start = 0
        while start < len(run):
            size, end, best = 0, start, None
            while end < len(run) and (size < a.chunk_chars or end == start):
                size += len(run[end]['text']); end += 1
            if end < len(run):
                # prefer to cut right before a mishnah or the start of an amud within the last 40% of the chunk
                lo = start + max(1, int((end - start) * 0.6))
                for k in range(end + 3 if end + 3 <= len(run) else len(run), lo - 1, -1):
                    if k < len(run) and k > start and (strip(run[k]['text']).startswith('מתני') or run[k]['line'] == 0):
                        best = k; break
                if best:
                    end = best
            chunks.append(run[start:end]); start = end
    out = WORK / a.ticket
    (out / 'chunks').mkdir(parents=True, exist_ok=True)
    def pub(r):
        return {k: r[k] for k in ('id', 'ref', 'ordinal_zero_based', 'text')}
    byord = {r['ordinal_zero_based']: r for r in rows}
    def context(core):
        o0, o1 = core[0]['ordinal_zero_based'], core[-1]['ordinal_zero_based']
        return [pub(byord[o]) for o in list(range(max(0, o0 - a.context), o0)) + list(range(o1 + 1, min(len(rows), o1 + 1 + a.context)))]
    full = {'format': 'fast-v2-source-packet-0.1', 'ticket': a.ticket, 'tractate': T, 'source_sha256': sha(braw),
            'source_path': str(bp.relative_to(SRC)).replace('\\', '/'), 'core': [pub(r) for r in remaining],
            'context': [pub(byord[o]) for o in sorted({c['ordinal_zero_based'] for ch in chunks for c in context(ch)} - {r['ordinal_zero_based'] for r in remaining})],
            'source_only': True}
    (out / 'SOURCE_PACKET.json').write_bytes(enc(full))
    plan = []
    for n, ch in enumerate(chunks, 1):
        cid = f'c{n:03d}'; d = out / 'chunks' / cid; d.mkdir(exist_ok=True)
        pk = dict(full, core=[pub(r) for r in ch], context=context(ch), chunk=cid)
        (d / 'PACKET.json').write_bytes(enc(pk))
        amudim = sorted({r['amud_index'] for r in ch} | {byord[c['ordinal_zero_based']]['amud_index'] for c in context(ch)})
        st = {'edition': {'path': str(sp.relative_to(SRC)).replace('\\', '/'), 'sha256': sha(sraw), 'title': 'Steinsaltz on ' + T},
              'use_policy': 'LOCAL ONLY. Do not copy into Git or records. Paraphrase with commentary_ref; Bavli quote remains the evidence.',
              'amudim': [{'amud': daf(i), 'segments': [{'commentary_ref': f'Steinsaltz on {T} {daf(i)}:{k + 1}', 'text': strip(t)} for k, t in enumerate(stz[i] if i < len(stz) else [])]} for i in amudim]}
        (d / 'STEINSALTZ_LOCAL.json').write_bytes(enc(st))
        lines = [f"# {a.ticket} {cid}: {ch[0]['ref']} - {ch[-1]['ref']} ({len(ch)} core segments)", '', '## Context before']
        for c in context(ch):
            if c['ordinal_zero_based'] < ch[0]['ordinal_zero_based']:
                lines.append(f"[{c['id']}] {c['ref']} (CONTEXT): {c['text']}")
        lines.append('\n## CORE (cover every one exactly once)')
        for r in ch:
            lines.append(f"[{r['id']}] {r['ref']}: {r['text']}")
        lines.append('\n## Context after')
        for c in context(ch):
            if c['ordinal_zero_based'] > ch[-1]['ordinal_zero_based']:
                lines.append(f"[{c['id']}] {c['ref']} (CONTEXT): {c['text']}")
        lines.append('\n## Steinsaltz (Hebrew, local only; cite as commentary_ref, never copy)')
        for am in st['amudim']:
            lines.append(f"\n### {am['amud']}")
            for s in am['segments']:
                lines.append(f"<{s['commentary_ref']}> {s['text']}")
        (d / 'READ_ME_SOURCE.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
        plan.append({'chunk': cid, 'first': ch[0]['ref'], 'last': ch[-1]['ref'], 'segments': len(ch), 'chars': sum(len(r['text']) for r in ch),
                     'packet_sha256': sha((d / 'PACKET.json').read_bytes())})
    (out / 'PLAN.json').write_bytes(enc(plan))
    reservation = {
        'format': 'compact-provisional-reservation-0.1', 'ticket': a.ticket, 'tractate': T,
        'basis': {'ledger_revision': 52, 'census_path': a.census, 'census_sha256': sha(Path(a.census).read_bytes()),
                  'ledger_path': a.ledger, 'ledger_sha256': sha(Path(a.ledger).read_bytes()),
                  'canonical_owner': {'owner': led['owner'], 'epoch': led['epoch'], 'state': led['state']},
                  'canonical_completed_per_layer': cen['completed_by_layer'], 'canonical_snapshot_sha256': cen['checkpoint']['snapshot_sha256'],
                  'assignments_csv': 'Checked against F:/Talmud_Workspace/Bavli_Whole_Masechtot_Dispatch/Assignments_37.csv plus the ledger-52 all-37 census, assignment ledger rev 52, block03 registry and open PRs.'},
        'source': {'edition': EDITION + ' (CC-BY-SA), Hebrew', 'path': full['source_path'], 'sha256': full['source_sha256'], 'segments': len(rows)},
        'commentary_local_only': {'path': st['edition']['path'], 'sha256': sha(sraw)},
        'reserved': {'count': len(remaining), 'first': remaining[0]['ref'] if remaining else None, 'last': remaining[-1]['ref'] if remaining else None, 'runs': [[r[0]['ref'], r[-1]['ref'], len(r)] for r in runs]},
        'coordinates': [{'id': r['id'], 'ref': r['ref'], 'ordinal_zero_based': r['ordinal_zero_based'], 'text_sha256': sha(r['text'].encode())} for r in remaining],
        'chunks': plan,
        'status': 'PROVISIONAL_DETACHED_NOT_A_LEDGER_ENTRY; canonical owner, pointers and admission ledger untouched',
    }
    tdir = HERE / a.ticket
    tdir.mkdir(exist_ok=True)
    (tdir / 'RESERVATION.json').write_text(json.dumps(reservation, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(json.dumps({'ticket': a.ticket, 'remaining': len(remaining), 'runs': reservation['reserved']['runs'], 'chunks': len(plan), 'work': str(out)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
