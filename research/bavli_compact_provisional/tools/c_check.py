"""Check one chunk IR (or a merged ticket IR) before acceptance. Read-only.

  python c_check.py <PACKET.json> <IR.json> [--steinsaltz STEINSALTZ_LOCAL.json] [--prefix c001_]

Runs the FAST V2 compact validator (tools/compact.py, unchanged) and the assignment rules:
 - every question is linked to an answer (relation/edge of type answers|resolves|refutes from
   another atom of the unit) or carries an explicit open status (open*, unresolved*, teiku*);
 - utterance and attribution atoms name their speaker(s) in roles, each with a surface form;
 - commentary-origin atoms cite an existing Steinsaltz segment and do not copy commentary text;
 - unit ids carry the chunk prefix so merged tickets stay collision-free.
Prints a JSON report; exit 1 on any error.
"""
import argparse, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from compact import validate  # noqa: E402

ANSWER_TYPES = {'answers', 'resolves', 'refutes', 'rejects', 'answers_partially', 'resolves_by_distinction'}
OPEN_PREFIX = ('open', 'unresolved', 'teiku', 'left_open', 'unanswered')
SPEAKER_ROLES = {'speaker', 'transmitter', 'quoted_authority', 'holder', 'anonymous', 'questioner', 'answerer',
                 'stam', 'tanna', 'narrator', 'addressee', 'holder_or_quoted_speaker', 'anonymous_alternative'}


def load(p):
    return json.loads(Path(p).read_bytes())


def run(packet, ir, stz=None, prefix=None):
    errors, warnings = [], []
    try:
        res = validate(ir, packet)
    except Exception as e:  # compact raises ValueError on first defect
        return {'errors': [f'compact: {e}'], 'warnings': [], 'ok': False}
    stz_refs, stz_texts = set(), []
    if stz:
        for am in stz['amudim']:
            for s in am['segments']:
                stz_refs.add(s['commentary_ref']); stz_texts.append(s['text'])
    counts = {}
    for u in ir['units']:
        uid = u['id']
        if prefix and not uid.startswith(prefix):
            errors.append(f'{uid}: unit id must start with {prefix}')
        atoms = {a['id']: a for a in u['atoms']}
        answered = set()
        for a in u['atoms']:
            counts[a['kind']] = counts.get(a['kind'], 0) + 1
            for r in a.get('relations', []):
                if r.get('type') in ANSWER_TYPES:
                    answered.add(r['target'])
            if a['kind'] == 'edge' and a.get('relation') in ANSWER_TYPES:
                answered.add(a.get('to'))
        for a in u['atoms']:
            where = f"{uid}/{a['id']}"
            if a['kind'] == 'question':
                st = str(a.get('status', ''))
                if a['id'] not in answered and not st.startswith(OPEN_PREFIX):
                    errors.append(f'{where}: question neither linked to an answer nor marked open (status={st})')
                if a['id'] in answered and st.startswith(OPEN_PREFIX):
                    warnings.append(f'{where}: question marked open but also has an answer link')
            if a['kind'] in ('utterance', 'attribution'):
                roles = [r for r in a.get('roles', []) if isinstance(r, dict)]
                if not roles or not all(r.get('role') and r.get('surface') for r in roles):
                    errors.append(f'{where}: {a["kind"]} needs roles with role and surface (speaker by clause)')
                elif not any(r.get('role') in SPEAKER_ROLES for r in roles):
                    warnings.append(f'{where}: no recognised speaker role among {[r.get("role") for r in roles]}')
            if a['origin'] == 'commentary_attributed':
                cr = a.get('commentary_ref')
                if stz is not None and cr not in stz_refs:
                    errors.append(f'{where}: commentary_ref {cr!r} not found in local Steinsaltz amudim')
            if stz_texts:
                blob = ' '.join([a.get('text', '')] + [json.dumps(a.get('roles', []), ensure_ascii=False), json.dumps(a.get('conditions', []), ensure_ascii=False)])
                for t in stz_texts:
                    for k in range(0, max(0, len(t) - 40), 20):
                        if t[k:k + 40] in blob:
                            errors.append(f'{where}: copies >=40 chars of Steinsaltz text; paraphrase instead'); break
                    else:
                        continue
                    break
        for f in ('title_he', 'summary_he'):
            if stz_texts:
                for t in stz_texts:
                    if any(t[k:k + 40] in u[f] for k in range(0, max(0, len(t) - 40), 20)):
                        errors.append(f'{uid}: {f} copies Steinsaltz text'); break
        for L, p in u['passes'].items():
            if p['state'] != 'completed':
                warnings.append(f'{uid}: pass {L} is {p["state"]}/{p["result"]}')
            elif p['result'] == 'none_found_after_pass' and len(p['rationale'].strip()) < 25:
                errors.append(f'{uid}: zero-result {L} pass needs a substantive rationale')
    cov = {}
    for c in res['B']['coverage']:
        k = (c['layer'], c['declared_state'], c['declared_result'])
        cov[' / '.join(k)] = cov.get(' / '.join(k), 0) + 1
    return {'ok': not errors, 'errors': errors, 'warnings': warnings, 'units': len(ir['units']), 'atoms': len(res['B']['atoms']),
            'atom_kinds': counts, 'core_segments': res['A']['source_coordinates'], 'coverage_rows': cov}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('packet'); ap.add_argument('ir'); ap.add_argument('--steinsaltz'); ap.add_argument('--prefix')
    a = ap.parse_args()
    rep = run(load(a.packet), load(a.ir), load(a.steinsaltz) if a.steinsaltz else None, a.prefix)
    sys.stdout.reconfigure(encoding='utf-8')
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    sys.exit(0 if rep['ok'] else 1)
