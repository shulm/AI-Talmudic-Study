"""Additive technical intake only; never executes reader scripts."""
import collections, hashlib, json, pathlib, subprocess, sys
import jsonschema
R = pathlib.Path(__file__).resolve().parent.parent
B = R/'delegated161'
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
files=[]
def pin(p,h):
    actual=sha(p)
    assert actual==h, str(p)
    files.append(dict(path=str(p),sha256=actual))
freeze=read(B/'freeze_manifest.json')
pin(B/'freeze_manifest.json','eaef6a9ed7d59852d94c5a018834caec28c2e341a8668ca999bf96ff9c467b2b')
for name,h in freeze['artifacts'].items(): pin(B/name,h)
jp=R/'jobs/bavli_tamid_census161.json'; j=read(jp)
vr=read(B/'validation_receipt.json'); e=read(B/'exposure.json'); r=read(B/'reading.json')
pin(jp,vr['job_sha256'])
deps=[j['source'],j['original_source_schema'],j['frozen_plan']]+j['common_documents']
assert len(deps)==6
for d in deps: pin(pathlib.Path(d['path']),d['sha256'])
assert e['job_sha256']==sha(jp)
for d in e['read_dependencies']: assert sha(pathlib.Path(d['path']))==d['sha256']
for key,d in [('source_sha256',j['source']),('protocol_sha256',j['common_documents'][0]),('schema_sha256',j['common_documents'][1])]: assert r[key]==vr[key]==d['sha256']
schema=read(pathlib.Path(j['common_documents'][1]['path']))
jsonschema.Draft202012Validator(schema).validate(r)
s=read(pathlib.Path(j['source']['path']))
def source(ref):
    page,n=ref.removeprefix('Tamid ').split(':')
    return s['text'][(int(page[:-1])-1)*2+(page[-1]=='b')][int(n)-1]
spans=0; refs=set(); ids={x['id']:x for x in r['records']}
assert len(ids)==len(r['records'])
for x in r['records']:
    for z in x['evidence']:
        t=source(z['segment_id']); a=z['start_char']; b=z['end_char']
        assert 0<=a<b<=len(t) and t[a:b]==z['quote'],x['id']
        refs.add(z['segment_id']); spans+=1
core=set(j['core_refs']); core_spans=[]
for block in j['selected_blocks']:
    for sp in block['spans']:
        t=s['text'][sp['page_index']][sp['segment_index']]; a,b=sp['offsets_codepoints']
        assert source(sp['ref'])==t and hashlib.sha256(t[a:b].encode()).hexdigest()==sp['span_sha256_utf8']
        core_spans.append(sp['ref'])
assert set(core_spans)==core and len(core_spans)==len(core)==70
assert set(e['core_refs'])==core and core<=refs
assert refs-core==set(e['annotated_context_refs'])
for ref in refs:
    intervals=sorted((z['start_char'],z['end_char']) for x in r['records'] if x['layer']=='structure' and x['content']['primary'] for z in x['evidence'] if z['segment_id']==ref)
    pos=0
    for a,b in intervals: assert a==pos; pos=b
    assert pos==len(source(ref))
    rows=[c for c in r['coverage'] if c['segment_id']==ref]
    assert len(rows)==len({c['layer'] for c in rows})==8
    for c in rows:
        assert c['extraction_state']!='completed' or c['record_ids'] or c['rationale']
        for ident in c['record_ids']:
            assert ids[ident]['layer']==c['layer'] and any(z['segment_id']==ref for z in ids[ident]['evidence'])
checker=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/check_reader_graph.py')
out=subprocess.run([sys.executable,'-X','utf8',str(checker),str(B/'reading.json')],capture_output=True,text=True,check=True)
graph=json.loads(out.stdout); assert graph['status']=='PASS'
intersection=read(R/'TAMID_PLAN_INTERSECTION_163.json')
prior=set(intersection['completed_reading_refs']); missing=set(intersection['missing_reading_refs'])
other=set(read(R/'delegated162/exposure.json')['core_refs'])
assert len(prior)==67 and len(missing)==140 and len(other)==70
assert core<=missing and not core&prior and not core&other and core|other==missing
previous=read(R/'TAMID162_READING_INTAKE_173.json')
assert previous['source_reading_union_after']==2415 and previous['comparison_union_unchanged']==1177 and previous['tamid_planned_reading_union_after']==137
for f in files: assert sha(pathlib.Path(f['path']))==f['sha256']
receipt=dict(artifact_kind='root_delegated_technical_source_only_reading_intake',status='PASS',reader='/root/reader_tamid161',technical_intake_agent='/root/intake_tamid175',effective_reading_sha256=sha(B/'reading.json'),freeze_sha256=sha(B/'freeze_manifest.json'),root_checks=dict(frozen_artifact_hashes=len(freeze['artifacts']),freeze_hash=True,job_hash=True,sourcepins=len(deps),schema='PASS',records=len(r['records']),exact_source_spans=spans,core_span_hashes=len(core_spans),annotated_refs=len(refs),primary_partitions='PASS',coverage_rows=len(r['coverage']),supplementary_graph=graph,prior67overlap=len(core&prior),delegated162core70overlap=len(core&other),planned_missing_membership=len(core&missing),core161_union_core162_equals_missing140=True),layer_counts=dict(collections.Counter(x['layer'] for x in r['records'])),reader_reported_validation=vr,correction_history_preserved=read(B/'correction_history.json'),open_tails_preserved=r['open_tails'],scope='Technical intake of frozen evidence only. No reader mutating script executed and no new semantic or omission pass performed. Reader manual-pass claims are retained as reported, not independently certified.',limitations=['No producer comparison or scholarly accuracy certification.','External Yoma abbreviated context remains unread and unresolved.','Structural coverage is not full-context completeness.','Source-only blindness is reader-declared; technical intake does not reconstruct historical access.'],context_full_review_credit=0,new_reading_credit=70,planned_probability_credit=70,comparison_credit=0,source_reading_union_before=2415,source_reading_union_after=2485,tamid_planned_reading_union_before=137,tamid_planned_reading_union_after=207,tamid_missing_plan_readings=0,comparison_union_unchanged=1177,full_admission=False,eligibility_change=False,ml_eligible=False,human_certification=False,files=files,supplementary_checker=dict(path=str(checker),sha256=sha(checker)),prior_intake_binding=dict(path=str(R/'TAMID162_READING_INTAKE_173.json'),sha256=sha(R/'TAMID162_READING_INTAKE_173.json')),intersection_binding=dict(path=str(R/'TAMID_PLAN_INTERSECTION_163.json'),sha256=sha(R/'TAMID_PLAN_INTERSECTION_163.json')))
p=R/'TAMID161_READING_INTAKE_175.json'
assert not p.exists()
p.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps(dict(path=str(p),sha256=sha(p),checks=receipt['root_checks']),ensure_ascii=True))
