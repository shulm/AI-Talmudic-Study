import json,pathlib,hashlib,datetime
O=pathlib.Path(r'F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_nedarim_next20b_20261203')
read=lambda n:json.loads((O/n).read_text(encoding='utf-8-sig'))
p=read('INITIAL_READING.json'); old={r['id']:r for r in p['records']};R=[];ledger=[]
def save(n,x):
 f=O/n;assert not f.exists();b=(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode();f.write_bytes(b);return hashlib.sha256(b).hexdigest()
def new(r):
 assert r['id'] not in old and r['id'] not in {x['id'] for x in R};R.append(r);return r['id']
def clone(rid,newid,**kw):
 r=json.loads(json.dumps(old[rid]));r.update(id=newid,supersedes=rid);r.update(kw);return new(r)
def evidence(rid,q):
 for e in old[rid]['evidence']:
  if q in e['quote']:
   a=e['start_char']+e['quote'].index(q);return [dict(segment_id=e['segment_id'],start_char=a,end_char=a+len(q),quote=q)]
 raise ValueError(q)
def add(rid,layer,e,c,links,unc=None,origin='source_paraphrase'):
 return new(dict(id=rid,layer=layer,evidence=e,content=c,origin=origin,uncertainty=unc or [],links=links))
def attr(rid,e,surface,target,role='position_holder'):
 return add(rid,'attributions',e,dict(surface=surface,role=role,candidates=[] if surface.startswith('Anonymous') else [surface],scope=target,transmission_chain=[]),[target])
# 1. Recover actor/holder attribution for narrated rabbinic rulings, rather than only narrator attribution.
for stem,holder in [('k04','ר"ע'),('k09','רבי עקיבא'),('i11',"ר' ישמעאל")]:
 target='nd073.'+stem+'.c';e=old[target]['evidence'];attr('nd073.audit.'+stem+'.holder',e,holder,target)
 add('nd073.audit.'+stem+'.position','positions',e,dict(holder_candidates=[holder],claim_id=target,question_id=None,conditions=['Reported ruling in this particular incident.'],local_status='Narrated local ruling; not generalized beyond the incident'),[target])
ledger.append(dict(id='SA01',refs=['Nedarim 65b:5','Nedarim 66a:13'],category='omission: named holders of narrative rulings',initial='Narrator attribution preserved but named deciding authority was not separately typed for all narrated rulings.',repair='Add Akiva/Ishmael holder attributions and local positions; leave narrator records intact.',status='corrected_additively'))
# 2. Preserve abbreviated Gemara lemmata as quotation utterances, separate from ensuing questions.
for stem,ref,text,target in [('wine','66a:9',"קונם יין שאני טועם וכו'",'nd073.v10.c'),('onion','66a:10',"קונם בצל שאני טועם שהבצל וכו'",'nd073.v14.c')]:
 # Primary structure retains complete original segment, so recover exact lemma coordinates there.
 sid=next(c['segment_id'] for c in p['coverage'] if c['layer']=='questions' and any(old[x]['content'].get('conditions')==['The quoted '+('wine' if stem=='wine' else 'onion')+' vow.'] for x in c['record_ids']))
 se=next(e for r in p['records'] if r['layer']=='structure' for e in r['evidence'] if e['segment_id']==sid);a=se['quote'].index(text);e=[dict(segment_id=sid,start_char=a,end_char=a+len(text),quote=text)]
 u=add('nd073.audit.'+stem+'.lemma','utterances',e,dict(textual_voice='Anonymous Gemara',discourse_role='abbreviated Mishnah lemma',composition='atomic'),[],['The source abbreviation is retained; omitted wording is not reconstructed.'])
 attr('nd073.audit.'+stem+'.lemma.a',e,'Anonymous Gemara',u,role='anonymous')
 add('nd073.audit.'+stem+'.quotation','edges',e,dict(source_id=u,target_id=target,relation='quotation',explicitness='source_explicit'),[u,target])
ledger.append(dict(id='SA02',refs=['Nedarim 66a:9','Nedarim 66a:10'],category='omission: abbreviated quotation voice',initial='Question/answer captured; prefatory lemmata present only in primary structure evidence.',repair='Add two exact abbreviated quotation utterances, scoped anonymous attribution and quotation edges.',status='corrected_additively'))
# 3. Make the two propositions of Ishmael’s social explanation atomic, with dependent-revision closure.
base='nd073.i13';ue=old[base+'.u']['evidence'];uc=dict(old[base+'.u']['content'],composition='composite')
u=clone(base+'.u','nd073.audit.i13.u',content=uc)
e1=evidence(base+'.c','בנות ישראל נאות הן');e2=evidence(base+'.c','אלא שהעניות מנוולתן')
c1=dict(old[base+'.c']['content'],proposition='Rabbi Ishmael said that the daughters of Israel are beautiful.')
c=clone(base+'.c','nd073.audit.i13.beauty',evidence=e1,content=c1,links=[u])
a=dict(old[base+'.a']['content'],scope=c);clone(base+'.a','nd073.audit.i13.beauty.a',evidence=e1,content=a,links=[c])
c2=add('nd073.audit.i13.poverty','claims',e2,dict(proposition='Rabbi Ishmael attributes their disfigurement to poverty.',conditions=[],scope='Nedarim 66a:14',assertion_mode='asserted'),[u]);attr('nd073.audit.i13.poverty.a',e2,"ר' ישמעאל",c2,role='speaker')
add('nd073.audit.i13.qualification','edges',e2,dict(source_id=c2,target_id=c,relation='qualification',explicitness='source_explicit'),[c2,c])
ledger.append(dict(id='SA03',refs=['Nedarim 66a:14'],category='granularity: two asserted propositions',initial='Single claim and atomic utterance combined beauty and poverty propositions.',repair='Supersede utterance with composite classification, split claims and revise dependent attribution; add qualification edge.',status='corrected_additively'))
# 4. The rhetorical good-variety questions also assert the useful property; retain this without confusing question with vow release.
for stem,quote,prop in [('v11','והלא המיושן יפה למעיים','Aged wine is beneficial for the intestines.'),('v15','הלא הכופרי יפה ללב','Kofri onion is beneficial for the heart.')]:
 q='nd073.'+stem+'.q';e=evidence(q,quote);claim=add('nd073.audit.'+stem+'.premise','claims',e,dict(proposition=prop,conditions=['Premise asserted through rhetorical objection in the model opening.'],scope=old[q]['content']['conditions'][0],assertion_mode='asserted'),['nd073.'+stem+'.u'],['An asserted premise of rhetorical speech, not medical advice independently endorsed by this review.'])
 attr('nd073.audit.'+stem+'.premise.a',e,'Anonymous interlocutors',claim,role='anonymous')
 add('nd073.audit.'+stem+'.premise.edge','edges',e,dict(source_id=claim,target_id=q,relation='support',explicitness='source_explicit'),[claim,q])
ledger.append(dict(id='SA04',refs=['Nedarim 66a:6'],category='omission: asserted premises in rhetorical questions',initial='Rhetorical questions retained but beneficial-property propositions were not separately represented as claims.',repair='Add exact source-based premises with anonymous scoped attribution and relation to questions.',status='corrected_additively'))
# 5. Preserve literal narrative transmission markers for the tannaitic tooth report and its gold-tooth continuation.
for stem in ['i21','i22']:
 target='nd073.'+stem+'.c';attr('nd073.audit.'+stem+'.reporter',old[target]['evidence'],'Anonymous Gemara reporting תנא',target,role='transmitter')
ledger.append(dict(id='SA05',refs=['Nedarim 66b:1'],category='omission: narrative transmission role',initial='Tannaitic report voice retained, but report introduction was not separately typed as transmission.',repair='Add anonymous transmitter records scoped to both narrative details; no named tanna invented.',status='corrected_additively'))
# 6. Split the financial inheritance report into its three explicit propositions and close every dependent link.
base='nd073.k05';u=clone(base+'.u','nd073.audit.k05.u',content=dict(old[base+'.u']['content'],composition='composite'))
parts=[('estate',"ח' מאות דינרין הניח אבא",'The vower says his father left eight hundred dinars.'),('brother',"נטל אחי ד' מאות",'The vower says his brother took four hundred dinars.'),('self',"ואני ד' מאות",'The vower says he took four hundred dinars.')]
for ix,(tag,quote,prop) in enumerate(parts):
 e=evidence(base+'.c',quote);cc=dict(old[base+'.c']['content'],proposition=prop)
 if ix==0:
  c=clone(base+'.c','nd073.audit.k05.'+tag,evidence=e,content=cc,links=[u]);clone(base+'.a','nd073.audit.k05.'+tag+'.a',evidence=e,content=dict(old[base+'.a']['content'],scope=c),links=[c])
 else:
  c=add('nd073.audit.k05.'+tag,'claims',e,cc,[u]);attr('nd073.audit.k05.'+tag+'.a',e,'Unnamed vower',c,role='speaker')
ledger.append(dict(id='SA06',refs=['Nedarim 65b:5'],category='granularity: financial narrative propositions',initial='Estate total and two shares combined in one claim.',repair='Split into estate, brother share and vower share; preserve a composite speech unit and close attribution dependencies.',status='corrected_additively'))
# Build full replacement coverage from active graph, including new records; prior coverage remains recoverable in initial bytes.
superseded={r['supersedes'] for r in R if r.get('supersedes')};active=[r for r in p['records'] if r['id'] not in superseded]+R
coverage=[]
for c in p['coverage']:
 cc=dict(c);ids=[r['id'] for r in active if r['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence'])]
 cc['record_ids']=ids;cc['extraction_result']='records_found' if ids else 'none_found_after_pass'
 cc['rationale']+=' Additive self-audit reread checked narrative decision holders, quoted lemmata, atomic propositions, rhetorical premises and narrative transmission; SA01–SA06 preserve all detected omissions/granularity corrections without changing initial bytes.'
 coverage.append(cc)
patch={k:v for k,v in p.items() if k not in ['records','coverage']};patch['records']=R;patch['coverage']=coverage
h=save('ADDITIVE_SELF_AUDIT.json',patch)
save('SELF_AUDIT_LEDGER.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),initial_sha256=hashlib.sha256((O/'INITIAL_READING.json').read_bytes()).hexdigest(),additive_sha256=h,events=ledger,all_original_judgments_preserved=True,production_comparison='not performed; source-only scope',mechanical_initial_failures=[],semantic_initial_defects_preserved=6,remaining_uncertainties=['Benefit-direction wording of 65b:5 preserved without imposing extra direction.','Parenthetical middle-person case preserved as printed.','Cited oath liability framework not expanded beyond text.','Ishmael view exists within source-attested חסורי מחסרא reconstruction.','Abbreviated quotations are not expanded.'],omission_audit='Reread all 20 core segments against original source and checked each named and anonymous speech/narrative clause, conditions, textual transitions and cross-daf continuation. Context not credited.'))
print(json.dumps(dict(additive_sha256=h,new_records=len(R),superseded=len(superseded),active_records=len(active))))
