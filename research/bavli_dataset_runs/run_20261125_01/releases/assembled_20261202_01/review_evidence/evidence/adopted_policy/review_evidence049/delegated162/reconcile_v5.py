import json,pathlib,hashlib
O=pathlib.Path(__file__).parent; B=O.parent
r=json.loads((O/'reading.json').read_text(encoding='utf-8')); e=json.loads((O/'exposure.json').read_text(encoding='utf-8'))
# Save the second draft immutably before final source-grounded refinements.
for name in ['reading','exposure']:
 q=O/(name+'.refined_pre_reconciliation.json'); assert not q.exists(); q.write_bytes((O/(name+'.json')).read_bytes())
records=r['records']; byid={x['id']:x for x in records}; counter=0; corrections=[]
def revise(old,content,reason):
 global counter
 counter+=1; n=dict(old); n['id']='r162.revision.'+str(counter); n['content']=content; n['supersedes']=old['id']; records.append(n); byid[n['id']]=n; corrections.append(dict(old_id=old['id'],new_id=n['id'],reason=reason));return n
for x in list(records):
 c=x['content']; full=x['evidence'][0]['segment_id']; text=x['evidence'][0]['quote']
 if x['layer']=='positions' and any('unidentified' in h for h in c['holder_candidates']):
  revise(x,dict(c,holder_candidates=['רב הונא','רב חסדא'],local_status='Alternative attributed to one of the named pair; exact assignment unresolved in reviewed source'),'Preserve the candidate set rather than a pseudo-name.')
 if x['layer']=='positions' and c['holder_candidates']==['רבי שמואל בר רב יצחק via רבי אסי via רב חיננא']:
  revise(x,dict(c,holder_candidates=['רבי שמואל בר רב יצחק']),'Separate ultimate holder from transmission chain.')
 if x['layer']=='claims' and full=='Tamid 31b:13' and text.startswith('כשהוא אומר'):
  revise(x,dict(c,proposition='The interpretation of שנים ליום as merely the daily obligation.',assertion_mode='rejected'),'Make the rejected hypothesis the proposition, avoiding a rejected assertion of rejection.')
 if x['layer']=='utterances' and full=='Tamid 30a:5':
  revise(x,dict(c,textual_voice='Mishnah reporting speech of הממונה',discourse_role='lot-allocation invitation and list of allotted tasks'),'Inherited overseer speech explicitly preserved across manually split units.')
# Add exact named transmission and quoted-authority surfaces, separately from the encompassing utterance.
raw=json.loads(pathlib.Path(json.loads((B/'jobs/bavli_tamid_census162.json').read_text())['source']['path']).read_bytes())
def text_at(ref):
 p,n=ref.split()[1].split(':');return raw['text'][2*int(p[:-1])-2+(p[-1]=='b')][int(n)-1]
def extra_attr(ref,surface,role,candidates,chain,linked):
 t=text_at(ref); a=t.index(surface); ident='r162.extra.attribution.'+str(len(records))
 records.append(dict(id=ident,layer='attributions',evidence=[dict(segment_id=ref,start_char=a,end_char=a+len(surface),quote=surface)],content=dict(surface=surface,role=role,candidates=candidates,scope=ref+' explicitly named source role',transmission_chain=chain),origin='literal',uncertainty=[],links=linked))
claim=next(x['id'] for x in records if x['layer']=='claims' and x['evidence'][0]['segment_id']=='Tamid 31b:11' and x['evidence'][0]['quote'].startswith('אמר רב חיננא'))
chain=['רב חיננא','רבי אסי','רבי שמואל בר רב יצחק']
for s,role in [('רב חיננא','transmitter'),('רבי אסי','transmitter'),('רבי שמואל בר רב יצחק','position_holder')]:extra_attr('Tamid 31b:11',s,role,[s],chain,[claim])
extra_attr('Tamid 30b:3','יחזקאל','quoted_authority',['יחזקאל'],[],[])
# Embedded rhetorical questions are represented separately without destroying the compound answer-bearing unit.
for ref,quote,answer_prefix in [('Tamid 29b:9','אלא מאי אית לך למימר','אלא מאי אית'),('Tamid 31b:13','הא מה אני מקיים שנים ליום','הא מה אני מקיים')]:
 t=text_at(ref);a=t.index(quote);qid='r162.extra.question.'+str(len(records)); ans=next(x for x in records if x['layer']=='claims' and x['evidence'][0]['segment_id']==ref and x['evidence'][0]['quote'].startswith(answer_prefix))
 evidence=[dict(segment_id=ref,start_char=a,end_char=a+len(quote),quote=quote)]
 records.append(dict(id=qid,layer='questions',evidence=evidence,content=dict(formulation=quote,question_origin='explicit',conditions=[],answer_set_status='partial'),origin='literal',uncertainty=[],links=[]))
 records.append(dict(id='r162.extra.edge.'+str(len(records)),layer='edges',evidence=ans['evidence'],content=dict(source_id=ans['id'],target_id=qid,relation='answer',explicitness='source_explicit'),origin='source_paraphrase',uncertainty=[],links=[ans['id'],qid]))
# Every core was rechecked by comparing original clauses to the independent unit list. Retained composite units are
# coherent ritual actions/list allocations or an explicit premise-and-proof, not omitted material.
replaced={x['supersedes'] for x in records if x.get('supersedes')}
for cov in r['coverage']:
 full=cov['segment_id'];layer=cov['layer'];ids=[x['id'] for x in records if x['id'] not in replaced and x['layer']==layer and any(v['segment_id']==full for v in x['evidence'])]
 cov.update(record_ids=ids,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass')
 if full in ['Tamid 30a:4','Tamid 30b:12'] and layer!='structure':cov.update(extraction_result='not_applicable',rationale='Chapter closing formula and markup, no independent semantic assertion/question/argument.')
 elif layer=='structure':cov['rationale']='Exact full original Unicode segment primary partition, including markup and whitespace; source-segment granularity, not assertion of independent sugya boundaries.'
 elif layer=='reconciliation':cov['rationale']='Second source-only omission pass completed against original and own units: split independent lottery tasks/chambers, added embedded questions and named transmission roles, preserved compass inconsistency, repeated song occurrence, anonymous alternatives and conditions. Completion means this bounded AI pass, not guaranteed scholarly exhaustion.'
 elif ids:cov['rationale']='Completed bounded source-only pass for this layer. Coherent multi-part procedural actions/list groups and supporting proofs may remain compound; all independently identified material retained with literal evidence and uncertainty.'
 else:cov['rationale']='Completed source-only pass found no independent '+layer+' record in this segment; no invented question or relation was required for descriptive ritual prose.'
r['open_tails']=[x for x in r['open_tails'] if not x.startswith('Composite ritual')]
r['open_tails'].append('Core semantic passes completed provisionally at stated clause granularity; not a claim that every possible finer proposition or complete external context is exhausted.')
e['status']='AI provisional source-only reading with completed bounded core passes; no production comparison, promotion, ownership, replay, eligibility or human certification'
e['limitations']=['Completion is bounded core pass completion, not a guarantee of exhaustive atomization or full-context review.','Context refs are separately recorded and not added to core denominators.','owner/epoch are schema envelope placeholders, not production ownership.']
e['correction_events']=corrections
e['drafts_preserved']=['reading.initial.json','exposure.initial.json','reading.refined_pre_reconciliation.json','exposure.refined_pre_reconciliation.json']
e['reconciliation_notes']=['Refined all independently identified omissions from original: 29b:5 explicit question, 30a:5 separate allocated tasks, 30a:6 separate carried allocations, 30a:9 separate chamber identities, embedded rhetorical questions at 29b:9 and 31b:13.','Named holder/reporters corrected separately at 31b:11; hypothetical alternatives and unresolved compass text remain explicit.','This is still an AI reader, not independent production comparison or human certification.']
(O/'reading.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');(O/'exposure.json').write_text(json.dumps(e,ensure_ascii=False,indent=2),encoding='utf-8')
print('Final provisional records',len(records),'additive corrections',len(corrections))
