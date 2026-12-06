import json,hashlib,datetime,copy
from pathlib import Path
O=Path(__file__).parent
P=json.loads((O/'INITIAL_READING.json').read_text(encoding='utf-8')); A=[]
def add(id,layer,ref,q,c,links=[]):
 s=next(r for r in P['records'] if r['id']=='s.'+ref);e=copy.deepcopy(s['evidence'][0]);t=e['quote'];a=t.index(q);e.update(start_char=a,end_char=a+len(q),quote=q)
 A.append(dict(id=id,layer=layer,evidence=[e],content=c,origin='source_paraphrase',uncertainty=[],links=links))
for id,ref,q,p,h in [('firmament','27b:10','תלתא פסוקי הוו','The firmament section contains three verses.','anonymous'),('fivecount','27b:10',"ה' פסוקי הויין",'The creation section contains five verses.','anonymous'),('startminimum','27b:14','לפי שאין מתחילין בפרשה פחות משלשה פסוקין','One does not begin a section with fewer than three verses.','יש אומרים'),('distinction','27b:15','שאני התם','That cited baraita case differs; reason completes at 28a:1.','anonymous'),('hallellemma','28a:4','כל יום שיש בו הלל אין בו מעמד','The cited mishnah says a day with Hallel has no maamad; the original 26a:9 specifies morning.','mishnah lemma')]:
 cid='add.c.'+id
 add(cid,'claims',ref,q,dict(proposition=p,conditions=['morning maamad per 26a:9'] if id=='hallellemma' else [],scope='Taanit '+ref,assertion_mode='asserted'))
 add(cid+'.u','utterances',ref,q,dict(textual_voice=h,discourse_role='source assertion or quoted lemma',composition='atomic'))
 add(cid+'.a','attributions',ref,q,dict(surface=h,role='anonymous' if h=='anonymous' else 'position_holder',candidates=[] if h=='anonymous' else [h],scope=cid,transmission_chain=[]),[cid])
 add(cid+'.p','positions',ref,q,dict(holder_candidates=[] if h=='anonymous' else [h],claim_id=cid,question_id=None,conditions=['morning maamad per 26a:9'] if id=='hallellemma' else [],local_status='source assertion within local discussion'),[cid])
for id,ref,q,src,tgt,rel in [('five','27b:10',"ה' פסוקי הויין",'add.c.fivecount','q.five','support'),('min','27b:10',"הקורא בתורה אל יפחות מג' פסוקים",'c.minimum','q.five','support'),('start','27b:14','לפי שאין מתחילין בפרשה פחות משלשה פסוקין','add.c.startminimum','c.bar.three','support'),('room','27b:15','שאני התם','c.room','add.c.distinction','support')]:add('add.e.'+id,'edges',ref,q,dict(source_id=src,target_id=tgt,relation=rel,explicitness='source_explicit'),[src,tgt])
# Explicit named transmitter for the opening report, evidence in fully reviewed original context.
source=Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Taanit/Hebrew/Wikisource Talmud Bavli.json');D=json.loads(source.read_text(encoding='utf-8-sig'));t=D['text'][53][2];q='א"ר יעקב בר אחא אמר רב אסי';a=t.index(q);sid='seg_'+hashlib.sha256('Taanit|Wikisource Talmud Bavli|53|2'.encode()).hexdigest()[:20]
for name,role in [('R. Yaakov bar Aha','transmitter'),('Rav Asi','quoted_authority')]:
 A.append(dict(id='add.context.'+('reporter' if role=='transmitter' else 'authority'),layer='attributions',evidence=[dict(segment_id=sid,start_char=a,end_char=a+len(q),quote=q)],content=dict(surface=name,role=role,candidates=[name],scope='c.recite',transmission_chain=['R. Yaakov bar Aha','Rav Asi']),origin='source_paraphrase',uncertainty=[],links=['c.recite','c.forgive']))
for r in A:
 P['records'].append(r)
 for c in P['coverage']:
  if c['layer']==r['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence']):c['record_ids'].append(r['id']);c['extraction_result']='records_found';c['rationale']+=' Additive omission reread supplied '+r['id']+'.'
for c in P['coverage']:
 if c['layer']=='reconciliation':c['rationale']+=' Additive self-audit checked numeral premises, embedded rationale, answer fragment, quoted lemma and context transmission; findings preserved in SELF_AUDIT.json.'
def save(n,x):
 b=(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode();p=O/n
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
save('ADDITIONS.json',A);save('FINAL_READING.json',P)
save('SELF_AUDIT.json',dict(initial_preserved=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),added_records=len(A),findings=[dict(type='omission',refs=['27b:10','27b:14','27b:15','28a:4'],detail='Initial compound/question evidence contained numeric premises, third-verse reason, answer fragment and Hallel lemma but did not independently represent all as claims. Added atomic claims, utterances, attribution, positions and relations.'),dict(type='attribution_evidence',refs=['27b:3','27b:5'],detail='Added context-only exact evidence for R. Yaakov bar Aha as transmitter and Rav Asi as quoted authority; dialogue voices remain Abraham and God.')],unresolved=[dict(ref='28a:4',layer='claims',detail='Deictic הללו terms are not expanded as fully certain referents; cited mishnah context and reversal reviewed.'),dict(ref='27b:14',layer='claims',detail='Bracketed printed wording [ביחיד ואם] retained without source emendation.')],continuation_checks=['27b:15 / 28a:1 is one answer; no retraction of Rav or Shmuel.','26a:10 reversal is context-only and retained in exposure log.','28a:9 continues through identity / parallel concealment / moral close at 28a:10–12; no core expansion.'],certification=False))
print('additions',len(A),'final records',len(P['records']))
