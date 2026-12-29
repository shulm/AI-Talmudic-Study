"""Read-only reconciliation of local01. Run with python -B from repository root."""
from base import B, O, R, W, digest, key, pins, read, save, sha
from collections import defaultdict
from pathlib import Path
import sqlite3

out = O.parent / 'identity01'
review = read(O/'review.json')
integrity = read(O/'integrity.json')
if not __debug__:
    raise RuntimeError("Assertions required")
assert pins == integrity['pins']
assert sha((B/'inputs52.json').read_bytes().replace(b'\r\n', b'\n')) == pins['input_manifest_sha256']
tables = read(R/'RELEASE.json')['tables']
hashes = {n: digest(R/'jsonl'/(n+'.jsonl')) for n in sorted(tables)}
assert hashes == integrity['tables'] and len(hashes) == 41
assert sha(''.join(f'{n}:{h}\n' for n,h in hashes.items()).encode()) == pins['release_content_sha256']
for p in integrity['source_files'].values():
    assert digest(Path(integrity['source'])/p['relative_path']) == p['source_sha256']
db = R/'bavli_v1.sqlite'
assert digest(db) == integrity['sqlite_bytes_sha256']
sql = sqlite3.connect(db.as_uri()+'?mode=ro', uri=True).execute
for f,h in {**review['locks'], **read(O/'grades.json')['locks'],
            'labels.json':review['labels'], 'menus.json':review['menus']}.items():
    assert digest(W/f) == h
for f,h in read(O/'VERIFICATION.json')['sha256'].items():
    assert sha((O/f).read_bytes().replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')) == h, f

pool = read(O/'priority.json')
audit = read(O/'audit.json')['risk']
readers = [{x['id']: x for b in range(2) for x in read(W/f'read{r}{b}.json')} for r in 'AB']
assert all(set(r)==set(range(87)) for r in readers)
# Registry and direct segment links are candidate evidence only.
aliases = defaultdict(set)
for name, pid in sql('select surface,person_id from person_aliases where person_id is not null union select canonical_name,person_id from persons'):
    aliases[name].add(pid)
aliases['המנונא'].update(aliases['רב המנונא'])
index = {x['id']:x for x in review['reference']}
links = {'רבי מאיר':'M1', 'רבי יהודה':'M2'}
cases, total = [], 0
for j, a, b, state in review['decisions']:
    packet = W/f'batch{j//80}'/f'{j:03}.txt'
    assert digest(packet) == audit[str(j)]['packet']
    if not (a or b):
        continue
    seen = defaultdict(list)
    for reader,r in zip('AB',readers):
        if r[j]['exclude']:
            continue
        for p in r[j]['positions']:
            name = p['holder']
            ref = p['evidence_ref']
            assert any(ref in line and p['quote'] in line for line in packet.read_text(encoding='utf8').splitlines())
            total += 1
            native = sorted({(pid,role) for pid,role in sql("""select distinct person_id,role
              from attributions a join record_evidence e using(revision_id)
              join source_segments s using(segment_id) where s.ref=? and a.version_status='effective'""",
              (ref,)) if pid in aliases[name]})
            seen[name].append(dict(reader=reader,ref=ref,anchor=sha(p['quote'].encode()),
                chain=list(map(key,p['chain'])),reporter=key(p['reporter']) if p['reporter'] else None,
                native_role_candidates=native))
    holders = []
    for name, evidence in sorted(seen.items()):
        if j in index:
            assert len(evidence)==2 and evidence[0]['chain']==evidence[1]['chain']
            assert evidence[0]['chain'][-1]==key(name)
            assert any(x['person']==key(name) and x['quote_sha']==evidence[0]['anchor']
                       for x in index[j]['positions'])
        scoped = links[name] if j in (28,29) else None
        holders.append(dict(alias_hash=key(name),registry_candidates=sorted(aliases[name]),
            evidence=evidence,study_id=scoped,
            disposition='paired_mishnah_inference' if scoped else
            ('unresolved' if j in index else 'family_excluded')))
    cases.append(dict(packet=j,group=pool[j]['group'],prior=state,holders=holders))
assert total == 107 and len(cases)==25
assert sum(len(x['holders']) for x in cases if x['packet'] in index)==25
save(out/'holders.json',dict(namespace='pilot55.identity01',human_validated=False,
    production_admitted=False,reference_origin='independent_ai_source_review',
    prior_commit='5c01c723975430b528508d58bfe9f5ad0813897f',
    additional_cases=len(cases),cumulative_cases=25+len(cases),cases=cases))

# Producer exposures outside or already excluded from the study frame.
exposed = {}
for tract,refs in [('Chullin',[f'85a:{n}' for n in range(9,22)]+[f'85b:{n}' for n in range(1,10)]),
                   ('Bekhorot',[f'44a:{n}' for n in range(13,24)]+['44b:1'])]:
    for ref in refs:
        address = tract+' '+ref
        groups = sorted({g for g, in sql("""select group_id from source_segments
          join occurrence_spans using(segment_id) join group_memberships using(occurrence_id)
          where ref=? and group_type='leakage'""",(address,))})
        exposed[address] = groups
assert not {g for gs in exposed.values() for g in gs}.intersection(x['group'] for x in pool)
save(out/'exposure.json',dict(producer_review_pending=exposed,selected=[x['group'] for x in pool],
    prior_and_J1='local01/exposure.json',extra=review['extra_public_groups']))
print(total,len(cases),len(exposed))
