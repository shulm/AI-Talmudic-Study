import json,pathlib,hashlib,copy,datetime
O=pathlib.Path(__file__).resolve().parent
p=json.loads((O/'READING.initial.json').read_text()); base={r['id']:r for r in p['records']};new=[];ledger=[]
JP=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/TA_NEXT20_READINESS_20261203_018/NEUTRAL_JOB.json');j=json.loads(JP.read_text());d=json.loads(pathlib.Path(j['source']['path']).read_text(encoding='utf-8-sig'))
refs={x['ref']:x for x in j['source_coordinate_manifest']}
for i in [13,14]:
 ref=f'Taanit 26b:{i+1}';sid='seg_'+hashlib.sha256(f'Taanit|Wikisource Talmud Bavli|51|{i}'.encode()).hexdigest()[:20];refs[ref]=dict(id=sid,source_index=[51,i])
def E(ref,q=None):
 r=refs['Taanit '+ref];i,k=r['source_index'];t=d['text'][i][k];q=t if q is None else q;a=t.index(q);return dict(segment_id=r['id'],start_char=a,end_char=a+len(q),quote=q)
def add(key,layer,evidence,content,links=[],origin='source_paraphrase',unc=[],supersedes=None):
 rid='ta060.ind.audit.'+key
 assert rid not in base and rid not in {r['id'] for r in new}
 new.append(dict(id=rid,layer=layer,evidence=evidence,content=content,origin=origin,uncertainty=unc,links=links,supersedes=supersedes));return rid
def event(k,typ,refs,old,newids,reason):ledger.append(dict(id='ta060.audit.event.'+k,category=typ,source_refs=refs,original_ids=old,additive_ids=newids,reason=reason,comparison_exposure=False))
def claim(k,ref,q,prop,holder,role='anonymous',cond=[]):
 e=[E(ref,q)];c=add('c.'+k,'claims',e,dict(proposition=prop,conditions=cond,scope='Taanit '+ref,assertion_mode='asserted'))
 u=add('u.'+k,'utterances',e,dict(textual_voice=holder,discourse_role='atomic expansion of frozen composite',composition='atomic'),[c])
 a=add('a.'+k,'attributions',e,dict(surface=holder,role=role,candidates=[] if role=='anonymous' else [holder],scope=c,transmission_chain=[]),[c,u])
 po=add('p.'+k,'positions',e,dict(holder_candidates=[] if role=='anonymous' else [holder],claim_id=c,question_id=None,conditions=cond,local_status='asserted within quoted source; no later adjudication'),[c,a]);return c,[c,u,a,po]
def edge(k,ref,q,s,t,rel,explicit=True):return add('e.'+k,'edges',[E(ref,q)],dict(source_id=s,target_id=t,relation=rel,explicitness='source_explicit' if explicit else 'editorial_reconstruction'),[s,t],origin='source_paraphrase' if explicit else 'editorial_inference')
# Reread each exact original core, including markup and complete segment; not generated claims alone.
readnotes={}
for r in j['source_coordinate_manifest']:
 i,k=r['source_index'];t=d['text'][i][k];assert hashlib.sha256(t.encode()).hexdigest()==r['text_sha256']
 readnotes[r['ref']]=dict(source_text_sha256=r['text_sha256'],reread_entire_original_segment=True,checks=['literal/source offset','anonymous and narrative content','holder/transmitter separation','conditions and negation','question utterance','relations','continuation/status','zero-cell rationale'])
# Explicit interrogatives need utterance and voice records, not only questions-layer rows.
for q in [r for r in p['records'] if r['layer']=='questions']:
 key=q['id'].removeprefix('ta060.ind.q.');voice='anonymous Mishnah' if key=='b5.speech' else 'anonymous Gemara'
 unc=['The daily-Mincha question is embedded in the Gemara explanation of Rabbi Meir, not independently attributed as his historical speech.'] if key=='b10.daily' else []
 u=add('u.question.'+key,'utterances',copy.deepcopy(q['evidence']),dict(textual_voice=voice,discourse_role='explicit interrogative; quotation-frame question' if key=='b5.speech' else 'explicit Gemara interrogative',composition='atomic'),[q['id']],unc=unc)
 a=add('a.question.'+key,'attributions',copy.deepcopy(q['evidence']),dict(surface=voice,role='anonymous',candidates=[],scope=u,transmission_chain=[]),[u,q['id']],unc=unc)
 event('question.'+key,'omitted_layer_material',[next(ref for ref,v in refs.items() if v['id']==q['evidence'][0]['segment_id'])],[q['id']],[u,a],'Question record existed; add explicit utterance and anonymous textual voice; no new invented question.')
# Middle transmitter/quoted authority for sages clauses in Nachman -> Rabba bar Avuha report.
for k in ['yes','no']:
 target='ta060.ind.c.b8.sages.'+k
 a=add('a.b8.rabba.'+k,'attributions',[E('26b:8','א"ר נחמן אמר רבה בר אבוה')],dict(surface='רבה בר אבוה',role='quoted_authority',candidates=['רבה בר אבוה'],scope=target,transmission_chain=['רב נחמן','רבה בר אבוה']),[target])
 event('rabba.'+k,'nested_authority_expansion',['Taanit 26b:8'],[target],[a],'Chain existed; make middle reporting authority explicit without replacing collective position holder or Rav Nachman transmitter.')
# Split the two evaluations in one biblical phrase as additive atomic children.
for k,q,prop in [('charm','שקר החן','The quoted verse calls charm deceptive.'),('beauty','והבל היופי','The quoted verse calls beauty vain.')]:
 c,rr=claim('b5.'+k,'26b:5',q,prop,'משלי לא, ל','quoted_authority')
 rr.append(edge('b5.'+k,'26b:5',q,c,'ta060.ind.c.b5.vanity','qualification'))
 event('atomic.'+k,'atomic_expansion',['Taanit 26b:5'],['ta060.ind.c.b5.vanity'],rr,'Frozen parent retains full quoted pair; child states one evaluation. Do not count parent and children as independent unique topics.')
# Decompose procedural qualifications in context, no core credit.
for k,q,prop,parent,cond in [('no_public','מידרש לא דרשינן','One does not teach the minhag publicly.','minhag','מנהג'),('instruct','אורויי מורינן','One does instruct according to the minhag.','minhag','מנהג'),('no_instruct','אורויי לא מורינן','For nahagu one does not issue instructions.','nahagu','נהגו'),('stands','ואי עביד עביד','For nahagu, if one acts accordingly, the act stands.','nahagu','נהגו'),('no_reverse','ולא מהדרינן ליה','For nahagu, one does not reverse the act.','nahagu','נהגו')]:
 c,rr=claim('ctx14.'+k,'26b:14',q,prop,'anonymous Gemara',cond=[cond+' formulation'])
 rr.append(edge('ctx14.'+k,'26b:14',q,c,'ta060.ind.c.ctx14.'+parent,'qualification'))
 event('atomic.'+k,'context_atomic_expansion',['Taanit 26b:14'],['ta060.ind.c.ctx14.'+parent],rr,'Procedure already present in composite; separate constituent without added core coverage.')
# Supported relations missed in initial pass.
for k,ref,q,s,t,rel,explicit,reason in [
 ('a8.friday','26a:8','ערב שבת במנחה לא היו נכנסין מפני כבוד השבת','ta060.ind.c.a8.friday','ta060.ind.c.a8.times','qualification',True,'Friday Mincha is an explicit exception to entering for oral reading.'),
 ('b9.meir.yehuda','26b:10','במאי קמיפלגי','ta060.ind.c.b9.meir','ta060.ind.c.b9.yehuda.no','distinction',True,'The text explicitly calls it a disagreement; preserve contrary Mincha/Neila outcomes.'),
 ('b9.yehuda.yosi','26b:10','במאי קמיפלגי','ta060.ind.c.b9.yehuda.no','ta060.ind.c.b9.yosi.yes','distinction',True,'Yose allows Neila against Yehuda’s bar; do not assign daily early-service claims to Yose.'),
 ('b9.meir.yosi','26b:10','במאי קמיפלגי','ta060.ind.c.b9.meir','ta060.ind.c.b9.yosi.no','distinction',True,'Meir allows Mincha while Yose bars it.'),
 ('b3.change','26b:3','רבן שמעון בן גמליאל אומר ישנה','ta060.ind.c.b3.change','ta060.ind.c.b3.two','distinction',False,'Editorially mark adjacent alternative formulation; exact practical content of ישנה remains unresolved.')]:
 eid=edge(k,ref,q,s,t,rel,explicit);event(k,'relation_omission',['Taanit '+ref],[s,t],[eid],reason)
# Repair asymmetry: correction segment is a continuation of prior original teaching.
old='ta060.ind.s.26a.10';r=copy.deepcopy(base[old]);r['content']['boundary']='open_left';r['uncertainty']=['Incoming correction/retraction depends on 26a:9; own clauses terminate here.']
nid=add('s.26a.10.v2','structure',r['evidence'],r['content'],r['links'],r['origin'],r['uncertainty'],old)
eold='ta060.ind.e.continuation.26a.9.26a.10';er=copy.deepcopy(base[eold]);er['content']['target_id']=nid;er['links']=[er['content']['source_id'],nid]
enid=add('e.continuation.26a.9.26a.10.v2','edges',er['evidence'],er['content'],er['links'],er['origin'],er['uncertainty'],eold)
event('boundary.a10','boundary_correction',['Taanit 26a:9','Taanit 26a:10'],[old,eold],[nid,enid],'Initial receiving structure incorrectly marked closed despite incoming continuation; revision preserves original and updates dependent edge.')
# All active coverage is explicitly rebuilt in additive proposal, retaining substantive source observations.
sup={r['supersedes'] for r in new if r['supersedes']};active=[r for r in p['records'] if r['id'] not in sup]+new
coverage=copy.deepcopy(p['coverage'])
for c in coverage:
 layer=c['layer'];sid=c['segment_id']
 if layer!='reconciliation':
  c['record_ids']=[r['id'] for r in active if r['layer']==layer and any(e['segment_id']==sid for e in r['evidence'])]
  c['extraction_result']='records_found' if c['record_ids'] else 'none_found_after_pass'
  if layer=='edges' and sid==refs['Taanit 26a:8']['id']: c['rationale']='Additive reread found the explicit Friday-Mincha exception to entering for oral reading; initial zero-edge observation corrected. Other source conditions and ambiguity retained.'
  else:c['rationale']+=' Additive full-source reread completed; coverage enumerates all active records, with initial observations retained except explicit audit corrections.'
 else:
  c['rationale']+=' Additive audit reread: tested interrogatives as utterances, transmission middle authorities, compound wording, explicit contrasts and incoming boundaries; findings in SELF_AUDIT.001.json. All exact cores reread; context never increases denominator.'
err={k:copy.deepcopy(v) for k,v in p.items() if k not in ['records','coverage','open_tails']};err.update(records=new,coverage=coverage,open_tails=[r['id'] for r in active if r['layer']=='structure' and r['content']['boundary']!='closed'])
def write(n,x):
 with (O/n).open('x',encoding='utf-8',newline='\n') as f:json.dump(x,f,ensure_ascii=False,sort_keys=True,indent=2);f.write('\n')
write('ERRATA.001.json',err)
write('SELF_AUDIT.001.json',dict(actual_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),initial_reading_sha256=hashlib.sha256((O/'READING.initial.json').read_bytes()).hexdigest(),events=ledger,source_reread=readnotes,remaining_uncertainties=['26a:8 attachment of service labels','26b:1 image-erection subject not independently identified','26b:3 precise ישנה and Thursday calendar/meal constraints left at Mishnah surface','Later chapter elaborations of Mishnah not fully reviewed; no full-sugya certification','26b:6 interpretation attribution remains anonymous within Mishnah continuation'],review_type='independent-source-only self-audit; not producer comparison; not human certification',mapping_policy='Stable initial IDs; additive child claims preserve composite parents and are not extra unique-topic counts. Two explicit supersessions for structure and its dependent continuation edge.'))
write('ID_MAPPING.001.json',dict(initial_to_active={r['id']:next((n['id'] for n in new if n['supersedes']==r['id']),r['id']) for r in p['records']},added_ids=[r['id'] for r in new if not r['supersedes']],events=[e['id'] for e in ledger]))
write('FREEZE.final.json',dict(actual_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={n:hashlib.sha256((O/n).read_bytes()).hexdigest() for n in ['PLAN.initial.json','AUTHOR.initial.py','READING.initial.json','OMISSION_INVENTORY.initial.json','FREEZE.initial.json','FAILURE.001.json','VALIDATION.initial.txt','AUTHOR.audit001.py','ERRATA.001.json','SELF_AUDIT.001.json','ID_MAPPING.001.json','verify_only.py']},source_only=True,no_canonical_write=True,core_segments=20,core_cells=160))
print(json.dumps(dict(additive_records=len(new),supersessions=len(sup),audit_events=len(ledger),errata_sha256=hashlib.sha256((O/'ERRATA.001.json').read_bytes()).hexdigest())))
