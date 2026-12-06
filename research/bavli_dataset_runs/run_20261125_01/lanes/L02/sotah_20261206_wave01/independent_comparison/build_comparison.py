import json, hashlib, pathlib, sys, datetime
R=pathlib.Path(__file__).parent.parent
O=R/'independent_comparison'
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):
    with (O/n).open('x',encoding='utf-8',newline='\n') as f: json.dump(x,f,ensure_ascii=False,indent=2); f.write('\n')
P=read(R/'producer/candidate_epoch4.json'); F=read(R/'independent_reader/independent_findings.json'); S=read(R/'SOURCE_PACKET.json'); B=read(R/'producer/exact_cell_observations.json')
source=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Nashim/Sotah/Hebrew/Wikisource Talmud Bavli.json')
assert sha(source)==S['source_sha256']
raw=read(source)['text']; lookup={x['id']:x for x in S['context']}; refs={x['ref']:x for x in S['context']}
for x in S['context']:
    i,j=x['source_index']; assert raw[i][j]==x['text']; assert hashlib.sha256(x['text'].encode()).hexdigest()==x['text_sha256']
checked=0
def check(e):
    global checked
    t=lookup[e['segment_id']]['text']; assert t[e['start_char']:e['end_char']]==e['quote']; checked+=1
for x in P['records']:
    for e in x['evidence']: check(e)
for x in B['cells']:
    for e in x['evidence']: check(e)
    for f in x['findings']:
        for e in f['evidence']: check(e)
for x in F['cells']:
    for e in x['literal_evidence']: check(e)
for e in F['context_literal_evidence']: check(e)
layers=['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']
expected={(x['id'],l) for x in S['cores'] for l in layers}
pc={(x['segment_id'],x['layer']):x for x in P['coverage']}; fc={(x['segment_id'],x['layer']):x for x in F['cells']}
assert len(expected)==len(pc)==len(fc)==160 and set(pc)==set(fc)==expected
def ev(ref,q=None):
    x=refs[ref]; t=x['text']; q=t if q is None else q; a=t.index(q)
    return dict(ref=ref,segment_id=x['id'],start_char=a,end_char=a+len(q),quote=q)
notes=[
'Count and journey/city distinction preserved, including bodily-needs rationale; Rav Yehuda transmits Rav. Proposed corroboration rejected next core, not Rav rule.',
'Witness rationale answers proposed proof; no rejection of Rav doctrine. No fresh question.',
'Scholars inference and Rav proper/licentious distinction with even ten and incident retained. Reader incident-voice wording is not gold: incident remains within transmitted Rav citation; no contrary speaker introduced.',
'Warning competence differs from witnesses in7a5; rejects proof and leaves Rav rule intact.',
'Judah initial kal-vahomer distinct from final verse. Rhetorical conclusion has inferential force; questions-zero consistency noted D02.',
'Rabbis reverse severity rationale; both trust polarities preserved; not the future-permission objection.',
'Explicit contradiction and multi-speaker baraita correctly separated; anonymous first tanna Torah permission and rabbinic escort condition retained.',
'Yosei independently named, not merged with Judah. Repeated kal-vahomer is a distinct occurrence; D02 consistency caveat.',
'Future-permission distinction and verse retained, but explicit rhetorical challenge omitted in question layer: D01.',
'Judah scriptural basis retained; no assumption of agreement on rabbinic escorts.',
'Initial argument, refutation and subsequent scripture retained in order; contextual Judah identification disclosed; no retraction of trust conclusion.',
'Question and rabbinic distinction retained. Direction reconstructed from7a3/10/13, not anonymous name order.',
'New Mishnah boundary and both court/intimidation procedures retained.7b5 before/after erasure is required interpretation context; no unconditional final anti-drinking rule warranted.',
'Four influences retained as composite exhortation, not findings of causation about woman.',
'Sacred-name appeal and further address distinct;7b6–12 specify aggadah/confession context, not invented vulgar speech.',
'Confession condition, exact שוברת and departure retained.7b14 Abaye emendation rejected by Rava; no silent tearing substitution.',
'Purity assertion condition and nested gate location plus three procedures retained.8a3 list nonexhaustive; later movement explanation is context only.',
'Separate chest/hair beauty exceptions, baseline actions and qualifications preserved.8a13 רבה distinct from8a14 רבא; later resolution does not invert holders.',
'Cross-folio jewelry evidence complete.8b4 clothing qualification expressly in producer uncertainty: no absolute black-color final rule.',
'Removal list/purpose and subsequent rope placement preserved.8b6–7 purpose supports substitute inference but not an explicit substitute ruling;7b2 still continues Mishnah.'
]
discrepancies=[dict(id='D01',severity='requires_revision',ref='Sotah 7a:12',layers=['questions','reconciliation'],producer='none_found_after_pass; generic rationale says no separate explicit question',reader=fc[(refs['Sotah 7a:12']['id'],'questions')]['observation'],evidence=[ev('Sotah 7a:12','לא אם אמרת בנדה שכן יש לה היתר תאמר בסוטה שאין לה היתר')],judgment='Explicit rhetorical challenge to applying the analogy. Preserving its propositional answer in c18 and objection in e18 does not make the questions pass empty. Add a sourced rhetorical challenge question with dependent links/coverage, or a specifically reviewed schema-based adjudication; generic zero is insufficient.',records=['sot.r1.c18','sot.r1.e18'],reader_is_gold=False),dict(id='D02',severity='nonblocking_consistency_observation',refs=['Sotah 7a:8','Sotah 7a:11'],layers=['questions'],evidence=[ev('Sotah 7a:8'),ev('Sotah 7a:11')],judgment='לא כל שכן/לא כ"ש are rhetorical inferential conclusions. Both reader and producer treat them as arguments rather than standalone questions; semantic argument content is retained. No independent substantive omission asserted, but revised zero rationale should explicitly distinguish these inferential conclusions from7a12 rebuttal challenge.',reader_is_gold=False),dict(id='D03',severity='resolved_representation_difference',refs=['Sotah 7a:4','Sotah 7b:1'],layers=['structure'],evidence=[ev('Sotah 7a:3'),ev('Sotah 7b:2')],judgment='Reader open_tails=[] concerns completed contextual reading, not canonical structure closure. Producer open_left/open_right correctly preserves inherited start and continuing Mishnah. Do not replace producer structural tails with reader list.'),dict(id='D04',severity='resolved_context_qualification',refs=['Sotah 7a:16','Sotah 7a:19','Sotah 7a:22','Sotah 7b:1'],layers=['positions','reconciliation'],evidence=[ev('Sotah 7b:5'),ev('Sotah 7b:14'),ev('Sotah 8b:4'),ev('Sotah 8b:7')],judgment='Producer observations and uncertainty preserve later interpretive constraints; context statements are not extra completed cores. Retain these dependencies in any export; core paraphrases alone do not certify final halakhic conclusions.')]
save('INITIAL_DISCREPANCIES.json',dict(comparator='/root/sotah_cycle6_comparator_ready',mode='NONBLIND_AFTER_BOTH_FREEZES',discrepancies=discrepancies))
cells=[]
for i,c in enumerate(S['cores']):
    for l in layers:
        k=(c['id'],l); issue=c['ref']=='Sotah 7a:12' and l in ['questions','reconciliation']
        cells.append(dict(segment_id=c['id'],ref=c['ref'],layer=l,status='REQUIRES_REVISION' if issue else 'REVIEWED_WITH_RESTRICTIONS',producer_record_ids=pc[k]['record_ids'],producer_result=pc[k]['extraction_result'],reader_observation=fc[k]['observation'],comparator_source_judgment=notes[i],literal_evidence=[ev(c['ref'])],discrepancy_ids=['D01'] if issue else (['D02'] if c['ref'] in ['Sotah 7a:8','Sotah 7a:11'] and l=='questions' else [])))
save('COMPARISON.json',dict(comparator='/root/sotah_cycle6_comparator_ready',model_id=None,mode='NONBLIND',all_20_cores_160_cells=True,cells=cells,source_checked_against_original=True,literal_evidence_instances_checked=checked,context_read='Sotah7a3–8b11; complete relevant continuations for these cores',extra_core_credit=0,reader_not_gold=True))
save('VERIFICATION.json',dict(source_sha256=sha(source),literal_evidence_instances_checked=checked,unique_cells=160,pure_validate_apply_replay='PASS: producer verification helper inspected and executed from pinned worktree; full14-proposal base replay and candidate reproduced predicted snapshot; no r.replay called',unchanged_base_records=2053,canonical_writes=False,tool_failures=['Initial record display assumed type key; corrected to content/layer, no mutation','Initial runtime relative path absent in main checkout; coordinator supplied producer worktree; successful readonly replay there'],canonical_promotion=False))
save('VERDICT.json',dict(status='REQUIRES_REVISION',candidate_sha256=sha(R/'producer/candidate_epoch4.json'),reader_findings_sha256=sha(R/'independent_reader/independent_findings.json'),blocking_discrepancies=['D01'],reviewed_cores=20,reviewed_cells=160,qualification=False,ml_eligible=False,canonical_promotion_authorized=False,restrictions=['AI provisional; no human or exhaustive scholarly certification','Nonblind comparator received both immutable freezes before opening outputs; reader is independent evidence, not gold','Only exact reviewed candidate version; revisions require fresh freeze and review of dependencies','Producer post-freeze extra context exposure and native endpoint failure/repair preserved; this review does not erase them','Continuation reading receives zero successor core credit; preserve contextual qualifications and open structural boundaries','No successor activation or canonical promotion performed'],agent_id='/root/sotah_cycle6_comparator_ready',model_id=None,token_usage=None,cost=None,first_semantic_action_utc=None,freeze_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
files={p.name:sha(p) for p in O.iterdir() if p.is_file()}
save('FINAL_FREEZE.json',dict(agent_id='/root/sotah_cycle6_comparator_ready',mode='NONBLIND',immutable_policy='Exclusive-create outputs; corrections require additive files/new freeze, originals preserved.',input_hashes={str(p.relative_to(R)):sha(p) for p in [R/'producer/candidate_epoch4.json',R/'producer/DRAFT_RECEIPT.json',R/'producer/exact_cell_observations.json',R/'producer/dependency_inventory.json',R/'producer/verification/CONTINUITY_PROVENANCE.json',R/'independent_reader/FINAL_FREEZE.json',R/'independent_reader/independent_findings.json']},files=files))
print(json.dumps({'manifest':sha(O/'FINAL_FREEZE.json'),'verdict':sha(O/'VERDICT.json'),'status':'REQUIRES_REVISION','literal_checks':checked}))
