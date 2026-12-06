import pathlib,json,hashlib,copy,datetime,subprocess,sys
O=pathlib.Path(__file__).parent;H=lambda b:hashlib.sha256(b).hexdigest();load=lambda p:json.loads(pathlib.Path(p).read_text(encoding='utf-8'))
def save(n,v):
 p=O/n;b=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode();p.parent.mkdir(exist_ok=True,parents=True)
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
initial=load(O/'initial/proposal.json'); original={r['id']:r for r in initial['records']};work=copy.deepcopy(original);changes=[]
save('self_audit/initial_validation.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),result=json.loads(subprocess.check_output([sys.executable,str(O/'verify_only.py')],text=True))))
def change(rid,reason):
 changes.append(dict(original_id=rid,reason=reason));return work[rid]
r=change('ta062.d1.a','Separate the two explicitly alternative attribution candidates instead of encoding a combined name as one candidate.');r['content']['candidates']=['אבוה דרבי זירא','אושעיא בר זבדא'];r['content']['surface']='אבוה דרבי זירא ואמרי לה אושעיא בר זבדא'
r=change('ta062.o1.p','Identify the projected position holder without turning אמר לך into an independently attested direct utterance.');r['content']['holder_candidates']=['רב חמא בר גוריא'];r['content']['local_status']='dialectically projected tannaitic defense; no final resolution choosing eight versus sixteen'
for rid,boundary in [('ta062.s8','open_left'),('ta062.s9','closed'),('ta062.s11','open_right'),('ta062.context_structure_26b_13','open_both'),('ta062.context_structure_27b_5','open_left')]:
 change(rid,'Boundary self-audit distinguishes local unit onset or end from adjacent subject continuity.')['content']['boundary']=boundary
# Inherited transmission statements must have explicit evidence anchoring the named chain.
for key,anchor in [('c4','c3'),('k2','k1'),('k3','k1'),('k4','k1'),('t4','t3')]:
 for rid,r in list(work.items()):
  if rid.startswith('ta062.'+key+'.a'):
   z=change(rid,'Add original reporting-clause evidence and dependency for inherited transmission, rather than relying only on an unnamed continuation clause.')
   z['evidence']+=copy.deepcopy(original['ta062.'+anchor+'.u']['evidence']);z['links'].append('ta062.'+anchor+'.u')
# Cascade all typed and ordinary dependencies of replaced records. No old bytes are edited.
changed={rid for rid in work if work[rid]!=original[rid]}
def deps(r):
 c=r['content'];out=list(r['links'])
 if r['layer'] in ['claims','attributions']:out.append(c['scope'])
 if r['layer']=='positions':out += [c['claim_id']]+([c['question_id']] if c['question_id'] else [])
 if r['layer']=='edges':out += [c['source_id'],c['target_id']]
 return out
while True:
 more={rid for rid,r in work.items() if set(deps(r))&changed}-changed
 if not more:break
 for rid in more:changes.append(dict(original_id=rid,reason='Dependency-closure revision following a corrected record.'))
 changed |= more
mapping={rid:rid+'.r2' for rid in changed};new=[]
for rid in sorted(changed):
 r=work[rid];r['id']=mapping[rid];r['supersedes']=rid;r['links']=[mapping.get(x,x) for x in r['links']];c=r['content']
 for field in ['scope','claim_id','question_id','source_id','target_id']:
  if field in c:c[field]=mapping.get(c[field],c[field])
 new.append(r)
S={r['ref'].split(' ')[1]:r for r in load(O/'source_excerpt.json')}
def ev(ref,q):
 t=S[ref]['text'];a=t.index(q);return dict(segment_id=S[ref]['id'],start_char=a,end_char=a+len(q),quote=q)
new.append(dict(id='ta062.audit.g3.q',layer='questions',evidence=[ev('27a:3','ומה טעם תיקנו מעמדות')],content=dict(formulation='Why were maamadot instituted?',question_origin='explicit',conditions=[],answer_set_status='partial'),origin='source_paraphrase',uncertainty=[],links=['ta062.g3.u']))
new.append(dict(id='ta062.audit.h1.answer',layer='edges',evidence=[ev('27a:4','והיאך קרבנו של אדם קרב והוא אינו עומד על גביו')],content=dict(source_id='ta062.h1.c',target_id='ta062.audit.g3.q',relation='answer',explicitness='source_explicit'),origin='source_paraphrase',uncertainty=['Rhetorical owner-presence question supplies the rationale rather than a formally declarative answer.'],links=['ta062.h1.c','ta062.audit.g3.q']))
new.append(dict(id='ta062.audit.o1.holder',layer='attributions',evidence=original['ta062.o1.u']['evidence'],content=dict(surface='אמר לך רב חמא בר גוריא',role='position_holder',candidates=['רב חמא בר גוריא'],scope=mapping.get('ta062.o1.p','ta062.o1.p'),transmission_chain=[]),origin='source_paraphrase',uncertainty=['Projected response under אמר לך, not direct report of actual speech.'],links=[mapping.get('ta062.o1.p','ta062.o1.p')] ))
changes += [dict(new_id='ta062.audit.g3.q',reason='Omission self-audit found a second explicit question embedded in the reformulation: why maamadot were instituted.'),dict(new_id='ta062.audit.h1.answer',reason='Link the subsequent owner-presence rationale to that newly represented explicit question.'),dict(new_id='ta062.audit.o1.holder',reason='Give projected position-holder attribution its own typed scope, distinct from anonymous textual voice.')]
active={rid:r for rid,r in original.items() if rid not in changed};active.update({r['id']:r for r in new})
coverage=copy.deepcopy(initial['coverage'])
for c in coverage:
 c['record_ids']=[r['id'] for r in active.values() if r['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence'])]
 c['extraction_result']='records_found' if c['record_ids'] else 'none_found_after_pass'
 if c['segment_id']==S['27a:3']['id']:c['rationale']+=' Additive self-audit separately records the embedded explicit rationale question ומה טעם תיקנו מעמדות.'
 if c['segment_id']==S['27a:11']['id']:c['rationale']+=' Additive self-audit distinguishes anonymous projected voice from named projected holder Rav Hama bar Gurya.'
errata={k:copy.deepcopy(v) for k,v in initial.items() if k not in ['records','coverage','open_tails']};errata.update(records=new,coverage=coverage,open_tails=[r['id'] for r in active.values() if r['layer']=='structure' and r['content']['boundary']!='closed'])
save('self_audit/errata.json',errata)
save('self_audit/ledger.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),method='Source-only reread against initial unit inventory; no comparison material supplied.',changes=changes,failures_preserved=[dict(kind='initial semantic omissions/representation limitations',detail='Embedded rationale question missing as separate question; alternative candidates conflated; inherited-chain anchors and boundary flags improved. Initial mechanical validator nevertheless passed.')],remaining_uncertainties=['Alternative objector at 26b:17 remains unresolved.','מר explanations at 27a:6 are not assigned by name order; association links are editorial inference.','Eight versus sixteen historical accounts remain tannaitic alternatives after objection and defense.','27b:3 edition prints Genesis 15:2 for a quotation conventionally identified as 15:8; original text retained.','Meaningful granular choices and narrative reference resolution remain provisional AI judgments.']))
save('self_audit/omission_reread.json',[dict(ref='Taanit '+ref,source_sha256=row['text_sha256'],observations=next(x['observation'] for x in load(O/'initial/omission_inventory.json') if x['ref']=='Taanit '+ref),checked=['explicit and embedded questions','anonymous material','literal named voices versus position holders','transmission chain anchors','numerals and parallel accounts','negations and conditional scopes','proof quotations and their stated references','historical narrative and embedded dialogue','local objections, defenses, and continuations'],result='Additive corrections in ledger; remaining uncertainty preserved; no further independently identified omission left unrecorded in this reread.') for ref,row in S.items() if 'Taanit '+ref in load(O/'neutral_job.json')['core_refs']])
print(json.dumps(dict(revised=len(changed),added=3,active_records=len(active),errata_sha=H((O/'self_audit/errata.json').read_bytes()))))
