"""Bounded post-comparison repair. Comparator findings are explicit new exposure."""
import json, pathlib, hashlib, datetime, copy, collections
import jsonschema
O=pathlib.Path(__file__).parent; P=O.parent
C=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_production_v1')
N=pathlib.Path('F:/Sefaria_QA/resume_20261206/wave_queues/Megillah/block_01/NEUTRAL_SOURCE_JOB.json')
S=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json')
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def freeze(name,x):
    b=(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
    with (O/name).open('xb') as f:f.write(b)
    return sha(b)
before={p.name:sha(p.read_bytes()) for p in P.iterdir() if p.is_file()}
assert before['FIRST_READING.json']=='4abdeeb4ce281ad3291032fbd8b4e77cca19eadb9badba3a210fdd8fcbe01467'
assert before['FINAL_NATIVE_READING.json']=='6671c9de7d69a99e650e24a84811c35dae1789aca9ecab9db70bcfaa614b373c'
assert before['CORRECTION_001.json']=='e79037384cdb3a6003eb65b90874dd4a2587fd0828e2a857e75d00ae90dcc164'
assert sha(N.read_bytes())=='829a016aceb53e8be3db2597cb5803b0fd7212f15bcf823355f3f3f3985a5756'
assert sha(S.read_bytes())=='1867903e8e200a22b7931d936bfdd6cc2fb9fc032c425427cba695944650fd87'
assert sha((C/'schema.json').read_bytes())=='43638e2127e40eeb33124f5e884c980bcf8bd7a6a84ba37896b1c8f65cd7f7aa'
assert sha((C/'PROTOCOL.md').read_bytes())=='ee727cd4cb9f19f893a2d4f2232c7df0e9e323647d7336c6eae3edbc86b1ceb2'
n=read(N);s=read(S); rows={r['id']:r for r in n['core']+n['read_only_context']}; refs={r['ref']:r for r in rows.values()}
for ref in ['Megillah 11a:15','Megillah 11a:16','Megillah 11a:23','Megillah 11a:24','Megillah 11b:6']:
    r=refs[ref];i,j=r['source_index'];assert s['text'][i][j]==r['text']
b6=refs['Megillah 11b:6'];assert b6['text'][59:94]=='אמר רבא מאי כשבת לאחר שנתיישבה דעתו'
exposure=dict(actual_utc=utc(),phase='post_comparison_nonblind',new_exposure='Parent relayed two findings W1_R1 and W1_R2 from a distinct comparator, plus bounded Hanina/baraita proof-scope qualification. No producer artifact was accessed.',findings=['W1_R1: no marked speaker switch after Rav introduction at 11a:15; preserve named-continuation versus anonymous editorial voice alternatives.','W1_R2: Rava introduction immediately scopes מאי כשבת at 11b:6; distinguish prior unmarked verse juxtaposition.'],decision='Both findings accepted after original-source verification; no disagreement.',prior_history=before,session_id=None,cost_telemetry=None,telemetry_status='unknown',additional_core_credit=0,canonical_writes=False)
eh=freeze('EXPOSURE_ACK.json',exposure)
p=read(P/'FINAL_NATIVE_READING.json'); base={r['id']:r for r in p['records']}; modified={};why={}
suffix='.postcmp001'
def change(rid,reason):
    if rid not in modified:modified[rid]=copy.deepcopy(base[rid]);why[rid]=[]
    if reason not in why[rid]:why[rid].append(reason)
    return modified[rid]
scope_note='The text introduces Rav and gives no marked speaker switch before this explanation. Preserve Rav-attributed exposition continuation versus anonymous editorial expansion as alternatives; this does not authenticate Rav as historical speaker of every explanatory or proof clause.'
alternatives=['Rav-attributed exposition continuation','anonymous editorial exposition']
for key in ['head','kill','destroy']:
    for layer in ['u','c','a','p']:
        r=change('ind.m01.'+key+'.'+layer,'W1_R1 attribution-scope repair');r['uncertainty'].append(scope_note)
        if layer=='u':r['content']['textual_voice']='Rav-attributed exposition continuation OR anonymous editorial exposition';r['content']['composition']='uncertain'
        if layer=='a':r['content'].update(role='speaker',surface='אמר רב ... [unmarked explanatory continuation]',candidates=alternatives,transmission_chain=[]);r['origin']='editorial_inference'
        if layer=='p':r['content']['holder_candidates']=alternatives;r['origin']='editorial_inference'
# Qualify the proof composites narrowly; no new historical authority or source text.
proof_note='Attribution is textual exposition scope, not authenticated historical voice for each attached proof clause. The named/baraita introduction may scope its continuation; anonymous editorial proof expansion remains possible without a marked transition.'
for key in ['hanina_name','three','ahab_witness','ahab_inference','nebuchadnezzar_world','ahas_world']:
    for layer in ['u','c','a','p']:
        r=change('ind.m01.'+key+'.'+layer,'Bounded proof-composite attribution qualification');r['uncertainty'].append(proof_note)
        if layer=='u' and key=='hanina_name':r['content']['composition']='composite'
r=change('ind.m01.ahab_oaths.u','Baraita proof question scope qualification');r['uncertainty'].append(proof_note)
r=change('ind.m01.ahab_oaths.q','Baraita proof question scope qualification');r['uncertainty'].append(proof_note)
r=change('ind.m01.settled.u','W1_R2 immediately introduced Rava question');r['content']['textual_voice']='Rava (textually introduced question)'
r['uncertainty'].append('אמר רבא immediately introduces this question and answer; textual attribution does not independently authenticate a historical speech event.')
context_e=dict(segment_id=b6['id'],start_char=59,end_char=94,quote=b6['text'][59:94])
r['evidence'].append(context_e)
r=change('ind.m01.settled.q','W1_R2 explicitly scope the question to Rava');r['content']['formulation']='Rava asks: what does כשבת mean in this juxtaposition?';r['evidence'].append(copy.deepcopy(context_e));r['uncertainty'].append('Question is inside the immediate אמר רבא scope; the earlier unmarked וכתיב juxtaposition remains a separate utterance.')
# Revise all dependent links and typed foreign keys transitively, never leaving active
# records pointed at superseded IDs. Scope fields that are IDs count as dependencies.
def deps(r):
    x=list(r['links']);c=r['content']
    if r['layer']=='positions':x += [c['claim_id']]+([c['question_id']] if c['question_id'] else [])
    if r['layer']=='edges':x += [c['source_id'],c['target_id']]
    if r['layer']=='attributions' and c['scope'] in base:x.append(c['scope'])
    return x
while True:
    add=[rid for rid,r in base.items() if rid not in modified and any(d in modified for d in deps(r))]
    if not add:break
    for rid in add:change(rid,'Transitive dependency revision for active native links')
mapping={rid:rid+suffix for rid in modified}
revised=[]
for old,r in modified.items():
    r['id']=mapping[old];r['supersedes']=old;r['links']=[mapping.get(x,x) for x in r['links']];c=r['content']
    for key in ['claim_id','question_id','source_id','target_id','scope']:
        if isinstance(c.get(key),str):c[key]=mapping.get(c[key],c[key])
    revised.append(r)
attr=dict(id='ind.m01.settled.question_attribution.postcmp001',layer='attributions',evidence=[context_e],content=dict(surface='אמר רבא מאי כשבת',role='speaker',candidates=['Rava'],scope=mapping['ind.m01.settled.u'],transmission_chain=[]),origin='source_paraphrase',uncertainty=['The immediately named textual scope is preserved; historical authentication is not claimed.'],links=[mapping['ind.m01.settled.u'],mapping['ind.m01.settled.q']])
revised.append(attr)
qualifications={
'Megillah 11a:15':'W1_R1 post-comparison correction: Rav introduces the exposition; head/kill/destroy have no marked speaker switch. Retain Rav-attributed continuation versus anonymous editorial expansion, not exclusive anonymous voice and not authenticated historical Rav speech.',
'Megillah 11a:16':'Proof-composite qualification: Hanina is textually named, but scope of the attached verse proof does not authenticate every clause as his historical speech; editorial proof expansion remains possible.',
'Megillah 11a:23':'Proof-composite qualification: תנו רבנן introduces the list; scope of the Ahab proof and oath inference may continue the baraita exposition or be editorial expansion. Neither historical voice nor a precise boundary is authenticated.',
'Megillah 11a:24':'Proof-composite qualification: Nebuchadnezzar proof and Ahasuerus back-reference continue the baraita discussion without authenticating whether each clause is transmitted baraita or editorial proof.',
'Megillah 11b:6':'W1_R2 post-comparison correction: אמר רבא immediately scopes the atomic מאי כשבת question and its answer to Rava textually. The prior unmarked וכתיב verse juxtaposition remains separate; represented Ahasuerus thought remains distinct.'}
qual_by_sid={refs[k]['id']:v for k,v in qualifications.items()}
coverage=copy.deepcopy(p['coverage'])
for cell in coverage:
    cell['record_ids']=[mapping.get(x,x) for x in cell['record_ids']]
    if cell['segment_id']==b6['id'] and cell['layer'] in ['attributions','reconciliation']:cell['record_ids'].append(attr['id'])
    if cell['segment_id'] in qual_by_sid:
        # Replace the stale narrative, rather than appending to contradictory prose.
        cell['rationale']='Post-comparison '+cell['layer']+' pass over the existing core segment; no new core credit. '+qual_by_sid[cell['segment_id']]+' Retained native records: '+str(len(cell['record_ids']))+'.'
delta={k:copy.deepcopy(v) for k,v in p.items() if k not in ['records','coverage']};delta.update(records=revised,coverage=coverage)
dh=freeze('TYPED_CORRECTION.json',delta)
resolved=copy.deepcopy(p);resolved['records']=[copy.deepcopy(r) for rid,r in base.items() if rid not in mapping]+copy.deepcopy(revised);resolved['coverage']=coverage
for r in resolved['records']:r.pop('supersedes',None)
rh=freeze('CORRECTED_STANDALONE.json',resolved)
old_inventory=read(P/'OMISSION_INVENTORY.json');new_inventory=copy.deepcopy(old_inventory)
for item in new_inventory['core']:
    item['retained_record_ids']=[mapping.get(x,x) for x in item['retained_record_ids']]
    if item['ref']=='Megillah 11b:6':item['retained_record_ids'].append(attr['id'])
    if item['ref'] in qualifications:item['omission_review']=qualifications[item['ref']]
new_inventory['actual_utc']=utc();new_inventory['phase']='post_comparison_nonblind';new_inventory['additional_core_credit']=0
oh=freeze('CORRECTED_OMISSION_INVENTORY.json',new_inventory)
omh=freeze('OMISSION_NARRATIVE_DELTA.json',dict(actual_utc=utc(),phase='post_comparison_nonblind',changes=[dict(ref=item['ref'],old_narrative=item['omission_review'],new_narrative=qualifications[item['ref']]) for item in old_inventory['core'] if item['ref'] in qualifications],qualification_applied_to_all_eight_cells_per_affected_segment=True))
maph=freeze('OLD_NEW_MAPPING.json',dict(actual_utc=utc(),records=[dict(old=old,new=new,reasons=why[old]) for old,new in mapping.items()],new_records=[attr['id']],unchanged_introductory_juxtaposition_ids=['ind.m01.verse_tension.u','ind.m01.verse_tension.c','ind.m01.verse_tension.a','ind.m01.verse_tension.p'],first_independent_records=325,initial_self_review_revisions=14))

schema=jsonschema.Draft202012Validator(read(C/'schema.json'))
def validate_view(v):
    schema.validate(v);rr={r['id']:r for r in v['records']};assert len(rr)==len(v['records'])
    for r in rr.values():
        for e in r['evidence']:
            t=rows[e['segment_id']]['text'];assert 0<=e['start_char']<e['end_char']<=len(t);assert t[e['start_char']:e['end_char']]==e['quote']
        assert all(d in rr for d in deps(r))
        if r['layer']=='positions':
            c=r['content'];assert rr[c['claim_id']]['layer']=='claims';assert c['question_id'] is None or rr[c['question_id']]['layer']=='questions'
        if r['layer']=='edges':assert all(rr[r['content'][k]]['layer'] in ['claims','utterances','questions','positions'] for k in ['source_id','target_id'])
    assert len(v['coverage'])==160 and len({(c['segment_id'],c['layer']) for c in v['coverage']})==160
    assert {c['segment_id'] for c in v['coverage']}=={r['id'] for r in n['core']}
    for c in v['coverage']:
        assert c['rationale'].strip()
        for rid in c['record_ids']:
            assert rid in rr and (c['layer']=='reconciliation' or rr[rid]['layer']==c['layer'])
            assert any(e['segment_id']==c['segment_id'] for e in rr[rid]['evidence'])
    for row in n['core']:
        intervals=sorted((e['start_char'],e['end_char']) for r in rr.values() if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==row['id'])
        cursor=0
        for a,b in intervals:assert a==cursor;cursor=b
        assert cursor==len(row['text'])
    assert set(v['open_tails'])=={r['id'] for r in rr.values() if r['layer']=='structure' and r['content']['boundary']!='closed'}
def apply_chain(prior,delta):
    schema.validate(delta);active={r['id']:copy.deepcopy(r) for r in prior['records']};oldset=set(active);newids={r['id'] for r in delta['records']};superseded=set()
    assert not oldset.intersection(newids)
    for r in delta['records']:
        old=r.get('supersedes')
        if old:
            assert old in oldset and old not in superseded and active[old]['layer']==r['layer'];superseded.add(old)
    for old in superseded:del active[old]
    for r in delta['records']:
        r=copy.deepcopy(r);r.pop('supersedes',None);active[r['id']]=r
    v={k:copy.deepcopy(x) for k,x in delta.items() if k!='records'};v['records']=list(active.values());validate_view(v);return v
first=read(P/'FIRST_READING.json');validate_view(first)
second=apply_chain(first,read(P/'CORRECTION_001.json'))
def normalized(v):
    v=copy.deepcopy(v);v['records']=sorted(v['records'],key=lambda r:r['id']);return v
assert normalized(second)==normalized(p)
third=apply_chain(second,delta);assert normalized(third)==normalized(resolved);validate_view(resolved)
active={r['id']:r for r in resolved['records']}
for key in ['head','kill','destroy']:
    assert active[mapping['ind.m01.'+key+'.a']]['content']['candidates']==alternatives
    assert active[mapping['ind.m01.'+key+'.p']]['content']['holder_candidates']==alternatives
    assert all(active[mapping['ind.m01.'+key+'.'+layer]]['uncertainty'] for layer in ['u','c','a','p'])
assert 'Rava' in active[mapping['ind.m01.settled.u']]['content']['textual_voice']
for rid in ['ind.m01.verse_tension.'+k for k in ['u','c','a','p']]:assert active[rid]==base[rid]
for sid in qual_by_sid:assert len([c for c in coverage if c['segment_id']==sid and qual_by_sid[sid] in c['rationale']])==8
after={p.name:sha(p.read_bytes()) for p in P.iterdir() if p.is_file()};assert after==before
vh=freeze('VALIDATION.json',dict(actual_utc=utc(),phase='post_comparison_nonblind',native_chain_pass=True,standalone_pass=True,original_bytes_unchanged=True,checks=['original and neutral pins','original source coordinates including 11b6 59:94','schema for all three chain stages and standalone','immutable revision lineage with no stale active links','typed foreign keys and attribution scopes','literal evidence Unicode offsets','full primary structure partitions','unchanged 160 existing core cells and zero additional credit','all eight affected cell rationales qualified','corrected omission narrative','unmarked introductory verse juxtaposition byte-identical','chain final equals standalone'],first_independent_record_count=325,self_review_revisions=14,post_comparison_revisions=len(mapping),new_records=1,active_record_count=len(active),context_core_credit=0,additional_core_credit=0,scholarly_pass=False,comparator_recheck_status='pending',retroactive_independent_pass=False))
mh=freeze('MANIFEST.json',dict(actual_freeze_utc=utc(),phase='post_comparison_nonblind',files={'EXPOSURE_ACK.json':eh,'TYPED_CORRECTION.json':dh,'CORRECTED_STANDALONE.json':rh,'CORRECTED_OMISSION_INVENTORY.json':oh,'OMISSION_NARRATIVE_DELTA.json':omh,'OLD_NEW_MAPPING.json':maph,'VALIDATION.json':vh,'build_repair_v2.py':sha(pathlib.Path(__file__).read_bytes()),'build_repair.py':sha((O/'build_repair.py').read_bytes()),'FAILED_ATTEMPT_001.json':sha((O/'FAILED_ATTEMPT_001.json').read_bytes())},original_files=before,producer_artifacts_accessed=False,findings_exposure=['W1_R1','W1_R2','bounded Hanina/baraita proof-scope qualification'],canonical_writes=False,additional_core_credit=0,review_state='pending_same_comparator_narrow_recheck',ml_eligible=False,session_id=None,cost_telemetry=None,telemetry_status='unknown'))
print(json.dumps(dict(manifest_sha256=mh,standalone_sha256=rh,typed_correction_sha256=dh,validation_sha256=vh,post_comparison_revisions=len(mapping),active_records=len(active),completed_utc=utc())))
