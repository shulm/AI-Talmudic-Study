"""FAST V2 pilot release 01 builder. Detached: reads canonical state, never writes to it.

  python build_release01.py build     # verify, reserve 60, release first 20, write packets
  python build_release01.py verify    # recompute the private sample from the private salt

Raw packets and PRIVATE_SELECTION.json stay outside Git. Only PUBLIC_MANIFEST.json,
RESERVATION.json and the engineering files are committable.
"""
import sys, json, hashlib, secrets, subprocess, datetime
from pathlib import Path
sys.dont_write_bytecode = True

O = Path('F:/Sefaria_QA/fast_v2_pilot_20261206')
R = O / 'release_01'
C = Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study')
RUN = C / 'research/bavli_dataset_runs'
JOB = Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_taanit')

POOL = (821, 880)          # 60 reserved, zero-based source ordinals
PACKETS = [(821, 840), (841, 860), (861, 880)]   # three adjacent 20-coordinate packets; only packet 1 is released
RELEASE = PACKETS[0]
CTX_BEFORE = (816, 820)    # read-only context for packet 1
CTX_AFTER = (841, 844)     # read-only context for packet 1
EDITION = 'Wikisource Talmud Bavli (CC-BY-SA), Hebrew; attribution required'
MARKERS = ['מיתיבי', 'ורמינהו', 'איבעיא', 'תא שמע', 'איפוך', 'לא קשיא', 'תסתיים', 'חד אמר', 'מאי', 'למה', '?']
N_RANDOM = 4
LEDGER_REVISION = 52
EXPECTED_SNAPSHOT = '749edd7a728490928c63230907962bc0feee924ec478d3323c850832fe0f320b'
EXPECTED_SOURCE = '02ca5882a085f5025ffa3b307c77c11f01fa23ef0e44cea44270eb776f06eead'
EXPECTED_OWNER = {'epoch': 3, 'owner': 'L04/taanit_resume_20261126'}
LAYERS = ['structure', 'utterances', 'claims', 'attributions', 'questions', 'positions', 'edges', 'reconciliation']


def enc(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def rng(a, b):
    return range(a, b + 1)


def rank(salt, sid):
    return sha((salt + ':' + sid).encode())


def select(salt, rows):
    """rows: list of released core rows (dicts with id, ordinal_zero_based, text)."""
    ordered = sorted(rows, key=lambda x: rank(salt, x['id']))
    rand = ordered[:N_RANDOM]
    rest = [x for x in rows if x['id'] not in {y['id'] for y in rand}]
    score = {x['id']: sum(x['text'].count(m) for m in MARKERS) for x in rest}
    hard = sorted(rest, key=lambda x: (-score[x['id']], x['ordinal_zero_based']))[0]
    return rand, hard, score


def git(*a):
    return subprocess.run(['git', '-C', str(C), *a], capture_output=True, text=True, check=True).stdout.strip()


def build():
    sys.path.insert(0, str(C / 'research/bavli_production_v1'))
    import runner as r
    # --- 1. coordinator pointer / ledger, read-only -------------------------------------------
    ptr = json.loads((RUN / 'ACTIVE_RUN.json').read_bytes())
    ledger_bytes = (RUN / 'run_20261125_01/ASSIGNMENT_LEDGER.json').read_bytes()
    ledger = json.loads(ledger_bytes)
    assert ptr['assignment_revision'] == LEDGER_REVISION and ledger['revision'] == LEDGER_REVISION
    head = git('rev-parse', 'HEAD')
    remote = git('ls-remote', 'origin', 'refs/heads/dataset/bavli-coordination-v1').split()[0]
    assert head == remote, ('coordinator checkout is not the remote head', head, remote)
    job = next(j for j in ledger['jobs'] if j['tractate'] == 'Taanit')
    assert job['owner'] == EXPECTED_OWNER['owner'] and job['epoch'] == EXPECTED_OWNER['epoch']
    assert job['source_sha256'] == EXPECTED_SOURCE and job['checkpoint']['snapshot_sha256'] == EXPECTED_SNAPSHOT
    assert set(job['completed_source_segments_by_layer'].values()) == {801}
    # --- 2. canonical job state, read-only ----------------------------------------------------
    j, ss = r.load(JOB)
    s = r.current(JOB)
    keys = list(ss)
    assert r.sha(r.encoded(s)) == EXPECTED_SNAPSHOT and j['source_sha256'] == EXPECTED_SOURCE
    assert r.read(JOB / 'OWNER.json') == EXPECTED_OWNER
    pool_ids = [keys[i] for i in rng(*POOL)]
    assert len(pool_ids) == 60
    touched = [x for x in s['coverage'] if x['segment_id'] in set(pool_ids)]
    assert not touched, 'pool coordinate already has coverage'
    assert set(r.report(s, ss)['completed_by_layer'].values()) == {801}

    def row(i):
        return dict(ss[keys[i]], ordinal_zero_based=i)
    # --- 3. disjointness against every authority/assignment that names Taanit ------------------
    auth = json.loads((RUN / 'run_20261125_01/releases/continuation_20261206/TAANIT065_DETACHED_AUTHORITY.json').read_bytes())
    a65 = [c['id'] for c in auth['core_coordinates']]
    assert a65 == [keys[i] for i in rng(801, 820)], 'TAANIT065 scope is not ordinals 801-820'
    assert not set(a65) & set(pool_ids)
    assert auth['next_unprocessed_after_scope'] == 'Taanit 28b:12' == row(821)['ref']
    others = []
    for p in (RUN / 'run_20261125_01').rglob('*.json'):
        if 'review_lead' in p.parts or 'review_plans' in p.parts or 'assignment_history' in p.parts:
            continue
        txt = p.read_text(encoding='utf8', errors='ignore')
        if any(i in txt for i in pool_ids):
            others.append(str(p.relative_to(C)))
    assert not others, others
    # prior local pilot packet must agree byte-for-byte per row
    old = json.loads((O / 'SOURCE_PACKET.json').read_bytes())
    for x in old['core']:
        y = row(x['ordinal_zero_based'])
        assert x['id'] == y['id'] and x['text'] == y['text'] and x['text_sha256'] == y['text_sha256']
    # --- 4. frozen review-plan intersection (informational) -----------------------------------
    plan = (RUN / 'run_20261125_01/review_plans/bavli_taanit.json').read_text(encoding='utf8')
    rel_rows = [row(i) for i in rng(*RELEASE)]
    plan_hits = [x['ref'] for x in rel_rows if '"' + x['ref'] + '"' in plan]
    # --- 5. ticket (content-derived, before any packet) ------------------------------------------
    coords = [{'ordinal': i, 'ref': row(i)['ref'], 'id': keys[i], 'text_sha256': row(i)['text_sha256']} for i in rng(*POOL)]
    ticket = 'FV2P-TAANIT-R01-' + sha(enc([LEDGER_REVISION, EXPECTED_SNAPSHOT, EXPECTED_SOURCE, coords]))[:12].upper()
    # --- 6. private selection for ALL three packets, fixed in advance ------------------------------
    salt = secrets.token_hex(32)
    sel = []
    for n, (lo, hi) in enumerate(PACKETS, 1):
        prow = [row(i) for i in rng(lo, hi)]
        rand, hard, score = select(salt, prow)
        sel.append({'packet': n, 'range': [lo, hi], 'released': n == 1,
                    'random_core': [{'id': x['id'], 'ref': x['ref'], 'ordinal': x['ordinal_zero_based']} for x in sorted(rand, key=lambda z: z['ordinal_zero_based'])],
                    'difficult_core': {'id': hard['id'], 'ref': hard['ref'], 'ordinal': hard['ordinal_zero_based'], 'marker_count': score[hard['id']]},
                    'marker_scores_remaining': {y['ref']: score[y['id']] for y in prow if y['id'] in score}})
    rel_rows = [row(i) for i in rng(*RELEASE)]
    plan_hits = [x['ref'] for x in rel_rows if '"' + x['ref'] + '"' in plan]
    private = {
        'status': 'PRIVATE_DO_NOT_COMMIT_DO_NOT_SHOW_PRODUCER', 'ticket_id': ticket,
        'salt_hex': salt, 'salt_sha256': sha(salt.encode()),
        'random_rule': f'per packet: rank core ids by sha256(salt + ":" + id); take first {N_RANDOM}',
        'difficult_rule': 'per packet, among the non-random core: highest literal marker count (markers in build_release01.py), ties lowest ordinal',
        'packets': sel, 'frozen_review_plan_intersection_of_packet1_refs': plan_hits,
        'prior_local_reader_design': 'earlier 18-case reading in assessment_reader/ is a different, superseded sampling design; unused, preserved',
    }
    R.mkdir(exist_ok=True)
    (R / 'PRIVATE_SELECTION.json').write_text(json.dumps(private, ensure_ascii=False, indent=1), encoding='utf8')
    p1 = sel[0]
    sample_ids = [x['id'] for x in p1['random_core']] + [p1['difficult_core']['id']]
    # --- 7. packets --------------------------------------------------------------------------------
    ctx_ids = list(rng(*CTX_BEFORE)) + list(rng(*CTX_AFTER))
    val_packet = {'format': 'fast-v2-release-packet-0.2', 'ticket_id': ticket, 'source_sha256': EXPECTED_SOURCE, 'core': rel_rows, 'context': [row(i) for i in ctx_ids], 'source_only': True}
    (R / 'VALIDATION_PACKET.json').write_bytes(enc(val_packet))

    def line(x, role):
        return json.dumps({'id': x['id'], 'role': role, 'ref': x['ref'], 'text': x['text']}, ensure_ascii=False)
    prows = sorted([(x['ordinal_zero_based'], line(x, 'CORE')) for x in rel_rows] + [(x['ordinal_zero_based'], line(x, 'CONTEXT')) for x in val_packet['context']])
    (R / 'PRODUCER_PACKET_FOR_GEMINI.md').write_text(producer_text(ticket, prows, [x['id'] for x in rel_rows]), encoding='utf8')
    sample_set = set(sample_ids)
    rrows = [line(row(i), 'CORE' if keys[i] in sample_set else 'CONTEXT') for i in rng(CTX_BEFORE[0], CTX_AFTER[1])]
    (R / 'REVIEWER_PACKET_NEUTRAL_SOURCE_ONLY.md').write_text(reviewer_text(rrows, len(sample_ids)), encoding='utf8')
    # --- 8. public-safe reservation + manifest -----------------------------------------------------
    reservation = {
        'format': 'fast-v2-pilot-reservation-0.2', 'ticket_id': ticket,
        'status': 'PROPOSED_PENDING_OWNER_CONFIRMATION_NOT_A_COORDINATOR_LEDGER_ENTRY',
        'base_commit': head, 'ledger_revision': LEDGER_REVISION, 'taanit_snapshot_sha256': EXPECTED_SNAPSHOT, 'taanit_owner': EXPECTED_OWNER,
        'source_edition': EDITION, 'source_sha256': EXPECTED_SOURCE,
        'assigned_elsewhere': {'scope': 'Taanit 28a:10 - 28b:11', 'ordinals': [801, 820], 'authority': 'TAANIT065_DETACHED_AUTHORITY.json', 'authorized_executor_if_adopted': auth['authorized_executor_if_adopted']},
        'reserved': {'first': row(POOL[0])['ref'], 'last': row(POOL[1])['ref'], 'ordinals': list(POOL), 'count': 60},
        'packets': [{'packet': n, 'ordinals': list(pr), 'first': row(pr[0])['ref'], 'last': row(pr[1])['ref'], 'state': 'release_ready' if n == 1 else 'held'} for n, pr in enumerate(PACKETS, 1)],
        'destination': 'private transfer to David only (local files); no provider upload performed by coordinator; no raw text in Git',
        'checks': {'pool_has_no_canonical_coverage': True, 'pool_disjoint_from_taanit065_core': True, 'no_other_authority_names_pool_ids': True, 'checkout_is_remote_head': True,
                   'owner_confirmation': 'MISSING: no live owner session for L04/taanit_resume_20261126 epoch 3 or /root'},
        'coordinates': [dict(c, state='release_ready' if c['ordinal'] <= RELEASE[1] else 'held') for c in coords],
    }
    (R / 'RESERVATION.json').write_bytes(enc(reservation))
    manifest = {
        'format': 'fast-v2-pilot-public-manifest-0.2', 'ticket_id': ticket, 'built_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'selection_salt_commitment_sha256': private['salt_sha256'],
        'selection_note': 'sample (4 random + 1 difficult per packet, 15 total) fixed in advance for all three packets; salt and identities withheld from public record until producer output is frozen',
        'files': {n: sha((R / n).read_bytes()) for n in ('PRODUCER_PACKET_FOR_GEMINI.md', 'REVIEWER_PACKET_NEUTRAL_SOURCE_ONLY.md', 'VALIDATION_PACKET.json', 'RESERVATION.json')},
    }
    (R / 'PUBLIC_MANIFEST.json').write_bytes(enc(manifest))
    print(json.dumps({'ticket': ticket, 'plan_hits': plan_hits, 'manifest': manifest}, ensure_ascii=False, indent=1))
    for x in sel:
        print('packet', x['packet'], [y['ref'] for y in x['random_core']], 'difficult', x['difficult_core']['ref'], x['difficult_core']['marker_count'])


def verify():
    p = json.loads((R / 'PRIVATE_SELECTION.json').read_bytes())
    assert sha(p['salt_hex'].encode()) == p['salt_sha256']
    ss = json.loads((O / 'SOURCE_PACKET.json').read_bytes())
    byo = {x['ordinal_zero_based']: x for x in ss['core']}
    for k in p['packets']:
        rows = [byo[i] for i in rng(*k['range'])]
        rand, hard, _ = select(p['salt_hex'], rows)
        assert [x['id'] for x in sorted(rand, key=lambda z: z['ordinal_zero_based'])] == [x['id'] for x in k['random_core']]
        assert hard['id'] == k['difficult_core']['id']
    print('selection for all three packets reproduced from salt: OK')


def producer_text(ticket, rows, core_ids):
    return f"""# Producer packet — ticket {ticket}

Source edition: {EDITION}. source_sha256: `{EXPECTED_SOURCE}`. Keep the ticket ID `{ticket}` in the filename or return message.

## Assignment
Core IDs ({len(core_ids)}), each a source row marked `"role":"CORE"`. Rows marked `"role":"CONTEXT"` are for understanding the argument; they may be cited as evidence but are never listed in `core_ids` and earn no count. Rows are in source order. Row text is exact; quote it exactly.

```jsonl
{chr(10).join(x[1] for x in rows)}
```

## Expected output
UTF-8 JSONL, one object per sugya or partial sugya, returned as a file or one code block, nothing else. Every CORE id appears in exactly one object's `core_ids`; an object's `core_ids` are contiguous CORE ids.

Object fields: `core_ids`, `title_he`, `summary_he`, `continues_from_previous`, `continues_into_next`, `questions`, `claims`, `positions`, `relations`, `uncertainties`.
- `title_he`, `summary_he`: brief Hebrew.
- `continues_from_previous`, `continues_into_next`: `{{"open": true|false, "note": "..."}}`. Mark open where the argument extends past the supplied rows.
- `questions`, `claims`, `positions`: lists of `{{"id": "<local id>", "text": "...", "reporting_speaker": "...", "transmitter": "...", "holder": "...", "conditions": [], "status": "...", "evidence": [{{"source_id": "<row id>", "quote": "<short exact quotation>"}}]}}`. Use `null` for a role the text does not give. Keep anonymous speakers anonymous.
- `relations`: list of `{{"id", "type", "from", "to", "open": false, "evidence": [{{"source_id", "quote"}}]}}`. `from`/`to` are local ids in the same object, or `null` with `"open": true` when the endpoint lies beyond the supplied rows.
- `uncertainties`: list of `{{"id", "text", "evidence": [...]}}` for unclear referents, anonymous speakers and unresolved readings.
- Use an empty list when the passage supports nothing in a category.
- Every `quote` must be an exact contiguous substring of that row's text. Do not guess offsets or compute hashes.
"""


def reviewer_text(rows, n_core):
    return f"""# Neutral source packet

Source edition: {EDITION}. source_sha256: `{EXPECTED_SOURCE}`.

Rows are in source order, one JSON object per line. The {n_core} rows marked `"role":"CORE"` are your assignment. Rows marked `"role":"CONTEXT"` are surrounding text for understanding the argument; they are not assigned. If the context is not enough to settle a speaker, question or continuation, name the adjacent reference you would need instead of guessing.

```jsonl
{chr(10).join(rows)}
```

## Expected output
Compact UTF-8 JSONL, one object per CORE row: `{{"source_id": "<core id>", "findings": [{{"kind": "question|claim|objection|response|condition|attribution|boundary", "text_he": "<concise Hebrew gloss>", "reporting_speaker": "...", "transmitter": "...", "holder": "...", "quote": "<short exact original phrase>"}}], "evidence": ["<exact quote>", ...], "uncertainties": ["..."]}}`. Use `null` for a role the text does not give. Quotes must be exact substrings of that row (or a cited context row, with its id in the quote's field `quote_source_id`).
"""


if __name__ == '__main__':
    {'build': build, 'verify': verify}[sys.argv[1]]()
