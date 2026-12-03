import json,hashlib
from pathlib import Path
O=Path(__file__).parent
def enc(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def rd(n):return json.loads((O/n).read_text(encoding='utf-8'))
def save(n,x):
 b=enc(x);p=O/n
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
base=rd('READING.initial.json'); rows=rd('SOURCE_SCOPE.initial.json')['core'];new=[];ledger=[]
def evidence(i,q):
 t=rows[i]['text'];a=t.index(q);return dict(segment_id=rows[i]['id'],start_char=a,end_char=a+len(q),quote=q)
def add(i,layer,key,content,q,links=(),unc=(),origin='source_paraphrase'):
 rid=f'nd71.audit.{i+1:02}.{layer}.{key}';new.append(dict(id=rid,layer=layer,evidence=[evidence(i,q)],content=content,origin=origin,uncertainty=list(unc),links=list(links)));return rid
def quoted(i,key,holder,q,prop):
 u=add(i,'utterances',key,dict(textual_voice=holder,discourse_role='quoted prior interpretation',composition='atomic'),q)
 c=add(i,'claims',key,dict(proposition=prop,conditions=[],scope=rows[i]['ref'],assertion_mode='asserted'),q,[u])
 add(i,'attributions',key,dict(surface=holder,role='quoted_authority',candidates=[holder],scope=c,transmission_chain=[]),q,[u,c])
 return c
quoted(7,'rava','רבא','לרבא דאמר אם כן אין נדרים נשאלין לחכם','Rava is quoted as interpreting the consequence as no consulting a sage.')
quoted(17,'huna','רב הונא','לרב הונא דאמר נעשה כתולה נדרו בדבר','Rav Huna is quoted as treating the vow as conditional on the stated matter.')
quoted(17,'yohanan','רבי יוחנן',"לר' יוחנן דאמר כבר מת וכבר עשה תשובה",'Rabbi Yohanan is quoted as reading already dead or already repented.')
ledger.append(dict(category='omission',refs=['Nedarim 64b:3','Nedarim 65b:1'],finding='Initial reading represented earlier attributed interpretations but omitted distinct repeated quoted-authority occurrences in these segments.',repair='Added three quoted utterance/claim/attribution clusters; did not treat repeats as new unique positions.'))
for i,key,q,role in [
 (2,'vow','קונם שאני נהנה לאיש פלוני','hypothetical vower declaration'),
 (2,'regret','אילו הייתי יודע שהוא נעשה סופר או שהיה משיא את בנו בקרוב לא הייתי נודר','hypothetical vower counterfactual regret'),
 (3,'vow','קונם לבית זה שאני נכנס','hypothetical vower declaration'),
 (3,'regret','אילו הייתי יודע שהוא נעשה בית הכנסת לא הייתי נודר','hypothetical vower counterfactual regret'),
 (15,'marriage','קונם שאני נושא את פלונית שאביה רע','hypothetical vower declaration'),
 (15,'entry','קונם לבית זה שאני נכנס שהכלב רע בתוכו או שהנחש בתוכו','hypothetical vower declaration'),
 (17,'mistake','קונם שאיני נושא לפלונית כעורה והרי היא נאה שחורה והרי היא לבנה קצרה והרי היא ארוכה','quoted teaching with hypothetical vower and factual corrections'),
 (18,'regret','אילו הייתי יודע שהוא כן לא הייתי נודר','hypothetical vower counterfactual regret')]:
  u=add(i,'utterances',key,dict(textual_voice='hypothetical vower within teaching',discourse_role=role,composition='composite' if i==17 else 'atomic'),q)
  add(i,'attributions',key,dict(surface='hypothetical vower',role='anonymous',candidates=[],scope=u,transmission_chain=[]),q,[u],unc=['Embedded anonymous voice, not a new named authority.'])
ledger.append(dict(category='granularity_omission',refs=[rows[i]['ref'] for i in [2,3,15,17,18]],finding='Initial atomic claims preserved examples but did not separately inventory embedded hypothetical vower utterances.',repair='Added source-anchored utterances and anonymous scoped attribution without duplicating general doctrinal claims.'))
for i,key,a,b,rel,q in [
 (1,'consequence','nd71.02.claims.novows','nd71.02.claims.divine','objection','אם כן אין נדרים'),
 (2,'example_scribe','nd71.03.claims.scribe','nd71.03.claims.allow','support','כיצד אמר קונם שאני נהנה לאיש פלוני ונעשה סופר'),
 (2,'example_marriage','nd71.03.claims.marry','nd71.03.claims.allow','support','או שהיה משיא את בנו'),
 (3,'example_house','nd71.04.claims.house','nd71.03.claims.allow','support','ונעשה בית הכנסת'),
 (15,'example_father','nd71.16.claims.fatherdeath','nd71.16.claims.category','support','אמרו לו מת או שעשה תשובה'),
 (15,'example_dog','nd71.16.claims.dog','nd71.16.claims.category','support','אמרו לו מת הכלב או שנהרג הנחש')]:
  add(i,'edges',key,dict(source_id=a,target_id=b,relation=rel,explicitness='editorial_reconstruction' if i==1 else 'source_explicit'),q,[a,b],unc=['No resolution of voice attachment follows from this objection relation.'] if i==1 else [],origin='editorial_inference' if i==1 else 'source_paraphrase')
ledger.append(dict(category='argument_inventory',refs=['Nedarim 64a:2-4','Nedarim 65a:5'],finding='Initial graph omitted some example-to-rule links and the conditional no-vows response.',repair='Added example support relations and a cautiously reconstructed objection relation, retaining uncertain speaker attachment.'))
# A complete refreshed matrix is additive to existing state and keeps all original evidence coverage.
coverage=[]
for c in base['coverage']:
 c=dict(c);ids=list(c['record_ids'])
 ids.extend(r['id'] for r in new if (r['layer']==c['layer'] or c['layer']=='reconciliation') and any(e['segment_id']==c['segment_id'] for e in r['evidence']))
 c['record_ids']=ids;c['extraction_result']='records_found' if ids else 'none_found_after_pass'
 if ids!=base['coverage'][len(coverage)]['record_ids']:c['rationale']+=' Additive self-audit: repeated quotation/embedded voice/example relation omissions repaired; initial preserved.'
 coverage.append(c)
p={k:v for k,v in base.items() if k not in ['records','coverage']};p['records']=new;p['coverage']=coverage
save('ERRATA.additive.json',p)
save('SELF_AUDIT.json',dict(initial_frozen_before_audit=True,producer_exposure=False,source_reread_all_20=True,findings=ledger,remaining_limits=['Full-segment evidence supports some atomic paraphrases; evidence is exact but not uniformly minimal.','Anonymous response in 65a:3 and 65b:3 not identified by name.','אם כן אין נדרים voice attachment in Mishnah remains uncertain.','קשיא against Rabbi Yohanan remains unresolved; no forced ruling.','Conditions in original mistake teaching differ from temporal-change examples; no external commentary used.','No complete-tractate, probability accuracy, practical-halakhic or human certification claim.'],initial_validation='passed; no failed validation artifacts at this stage',source_boundaries='All six local units closed within core; 65b:4 new Mishnah checked as boundary context only.',added_records=len(new)))
print(json.dumps(dict(added_records=len(new),errata_sha256=hashlib.sha256((O/'ERRATA.additive.json').read_bytes()).hexdigest())))
