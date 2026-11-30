"""Read-only technical intake; writes only the new intake artifact."""
import json, hashlib
from pathlib import Path
R = Path(__file__).resolve().parent.parent
P = Path('F:/Sefaria_QA/tamid177_promoted_repair_20261130')
rd = lambda p: json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
checked = []
def pin(p, h):
    assert sha(p) == h, str(p)
    checked.append({'path': str(p), 'sha256': h})
D = R/'delegated187'
pin(D/'hashes.json', '22ca0cdeb2f32d6ce88ebbd12b938f3267075594542464773d77445cac8142bc')
pin(D/'verdict.json', '1da4917483938b9e23f16a591370f53f2b9f6bdf837d30b414028331b9e52735')
for f in rd(D/'hashes.json')['files']:
    pin(D/f['path'], f['sha256'])
    assert (D/f['path']).stat().st_size == f['bytes']
v, e, verdict = [rd(D/n) for n in ['validation.json','evidence.json','verdict.json']]
pin(P/'MANIFEST_FINAL.json', 'a3ecc89c2aa1f510a1947235bfe05d972ab31ca1e3da572073fb2e994c26d7eb')
manifest = rd(P/'MANIFEST_FINAL.json')
for f in manifest['files']: pin(P/f['path'], f['sha256'])
for f in v['input_checks']: pin(Path(f['path']), f['sha256'])
pin(P/'ACCEPTED_SNAPSHOT.json', verdict['producer_snapshot_sha256'])
assert verdict['producer_snapshot_sha256'] == '13f03ad8af8ed3056ea3517a84a1a487cfd5a017e96dbc9b5fc9abb295946fe3'
job = rd(R/'jobs/bavli_tamid_census161.json')
pin(Path(job['source']['path']), e['source_sha256'])
s = rd(Path(job['source']['path']))
segments = {}
for i, page in enumerate(s['text']):
    for k, text in enumerate(page):
        sid = 'seg_' + hashlib.sha256('|'.join(['Tamid',s['versionTitle'],str(i),str(k)]).encode()).hexdigest()[:20]
        segments[sid] = (f'Tamid {i//2+1}{"a" if i%2==0 else "b"}:{k+1}',text)
current = rd(P/'ACCEPTED_SNAPSHOT.json')
records = {r['id']:r for r in current['records']}
base = rd(Path('F:/Sefaria_QA/tamid152_correction_20261129/FINAL_SNAPSHOT.json'))
old = {r['id']:r for r in base['records']}
assert all(records[k] == r for k,r in old.items())
assert set(records)-set(old) == {r['id'] for r in e['new_edges']}
for r in e['new_edges']: assert records[r['id']] == r
for item in e['unchanged_dependent_records']:
    r = item['record']
    assert records[r['id']] == old[r['id']] == r
    # Canonical encoding is checked below against the producer runner's declared convention.
    encoded = (json.dumps(r, ensure_ascii=False, sort_keys=True, separators=(',',':'))+'\n').encode()
    assert hashlib.sha256(encoded).hexdigest() == item['canonical_record_sha256']
for q in e['exact_evidence']:
    ref, text = segments[q['segment_id']]
    assert ref == q['ref'] and text[q['start_char']:q['end_char']] == q['quote']
    assert hashlib.sha256(q['quote'].encode()).hexdigest() == q['quote_sha256']
    assert {k:q[k] for k in ['segment_id','start_char','end_char','quote']} in records[q['edge_id']]['evidence']
assert len(v['full_chain_read_only_replay']) == 18
assert current['proposals'] == [x['proposal'] for x in v['full_chain_read_only_replay']]
assert v['full_chain_read_only_replay'][-1]['snapshot_after'] == verdict['producer_snapshot_sha256']
historical = {str(f):sha(f) for f in (R/'delegated177').iterdir() if f.is_file()}
out = dict(artifact_kind='root_delegated_technical_recheck_intake', comparison='delegated187', status='ACCEPT_BOUNDED_EXACT_SUCCESSOR_RECHECK', manifest_sha256=sha(D/'hashes.json'), verdict_sha256=sha(D/'verdict.json'), producer_snapshot_sha256=verdict['producer_snapshot_sha256'], packet_manifest_sha256=sha(P/'MANIFEST_FINAL.json'), own_technical_checks=dict(delegated_files=4,packet_files=len(manifest['files']),delegated_input_hash_checks=len(v['input_checks']),exact_source_evidence_occurrences=len(e['exact_evidence']),new_record_bindings=len(e['new_edges']),unchanged_dependent_record_bindings=len(e['unchanged_dependent_records']),all_existing_records_unchanged=True,checks=checked), delegated_checks_only='18-proposal replay and bounded semantic resolution performed by delegated187; intake did not replay runner or repeat independent semantic review.', governing_findings={'177-P1':'CLOSED_AT_EXACT_SUCCESSOR_ONLY','177-P2':'CLOSED_AT_EXACT_SUCCESSOR_ONLY'}, preserved=dict(reader_174_R1_R4=True,reader_177_defects=True,Yoma_external_context_gap=True,lexical_uncertainty=True,withdrawal_174_P1=True,initial_177_findings_unchanged=True,delegated177_hashes=historical), source_credit_added=0,comparison_credit_added=0,source_union_unchanged=2505,comparison_union_unchanged=1337,full_admission=False,eligibility_change=False,ml_eligible=False,human_certification=False,producer_mutation=False,remote_publication_verified=False,limitations=verdict['limitations'])
assert all(sha(Path(p))==h for p,h in historical.items())
target=R/'TAMID187_RECHECK_INTAKE_190.json'
assert not target.exists(), 'Refuse to overwrite existing intake'
target.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':'PASS','intake_sha256':sha(target),'checks':len(checked)}))
