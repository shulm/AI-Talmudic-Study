import json,copy,hashlib,datetime
from pathlib import Path
D=Path(__file__).resolve().parent
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def save(n,x):
 b=(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode();(D/n).open('xb').write(b);return hashlib.sha256(b).hexdigest()
p=read(D/'initial.native.json');old={r['id']:r for r in p['records']};new=[];mapping={};issues=[]
def issue(ref,what,action,ids):issues.append(dict(ref=ref,finding=what,action=action,initial_record_ids=ids,source_only_self_audit=True))
def evidence(ref,quote):
 # Locate evidence in the immutable partition, retaining raw Unicode offsets.
 for r in p['records']:
  if r['layer']=='structure':
   for e in r['evidence']:
    sid=e['segment_id']
    if sid==ref:
     a=e['quote'].index(quote);return [dict(segment_id=sid,start_char=a,end_char=a+len(quote),quote=quote)]
 raise ValueError(ref)
job=read(r'C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit/ND_NEXT20_READINESS_20261206_077/NEUTRAL_JOB.json')
refs={x['ref'].split()[1]:x['id'] for x in job['source_coordinate_manifest']}
# Context sid available in existing records.
for r in p['records']:
 if r['layer']=='claims' and r['content']['scope'] not in refs:refs[r['content']['scope']]=r['evidence'][0]['segment_id']
def add(a,layer,ref,quote,c,links,unc=[],origin='source_paraphrase'):
 rid='ind77.audit.'+a;new.append(dict(id=rid,layer=layer,evidence=evidence(refs[ref],quote),content=c,origin=origin,uncertainty=unc,links=links));return rid
for a,ref,q,form,target in [('father_rhetoric','67b:3','שלא במקום ארוס מיבעיא','Without an arus, would the father’s power require teaching?','ind77.alone.fatherlogic.c'),('arus_rhetoric','67b:5','שלא במקום אב מיבעיא','Without the father, would the husband’s sole power require teaching?','ind77.alone.aruslogic.c'),('partnership_rhetoric','67b:8','אלא לאו משום שותפותיה דאב','Is it not because of the father’s partnership?','ind77.context.partnership.c')]:
 add(a,'questions',ref,q,dict(formulation=form,question_origin='explicit',conditions=['Read with preceding a fortiori/annulment argument.'],answer_set_status='partial'),[target])
 issue(ref,'Rhetorical question preserved as claim/argument initially but not independently indexed as a question.','Add explicit rhetorical question without changing original record.',[target])
# Quoted Torah rule is distinct from Rabbi Yehuda’s application.
c=add('torah_rule','claims','66b:2','אמרה תורה  שמי שנכתב בקדושה ימחה על המים המאררים בספק',dict(proposition='Torah permits the sacred Name’s erasure on the bitter waters even in uncertainty, in the marital-peace comparison.',conditions=['Sotah uncertainty.','Purpose of peace between husband and wife in Rabbi Yehuda’s comparison.'],scope='66b:2',assertion_mode='asserted'),['ind77.taste.reason.u'])
add('torah_authority','attributions','66b:2','אמרה תורה',dict(surface='תורה',role='quoted_authority',candidates=['תורה'],scope=c,transmission_chain=['ר\' יהודה']),[c],unc=['Rabbi Yehuda cites Torah; no extra human transmitter inferred.'])
add('torah_analogy','edges','66b:2','ואני על אחת כמה וכמה',dict(source_id='ind77.taste.reason.c',target_id=c,relation='analogy',explicitness='source_explicit'),['ind77.taste.reason.c',c])
issue('66b:2','Quoted Torah premise was included in the combined a fortiori claim but lacked a distinct quoted-authority record.','Add premise, quoted-authority scope and analogy.',['ind77.taste.reason.c'])
# Narrow overconfident paraphrase of an elliptical source. Retire all dependent records via native revisions.
r=copy.deepcopy(old['ind77.derive.implicit.c']);r['id']+='.r2';r['supersedes']='ind77.derive.implicit.c';r['content']['proposition']='The anonymous rhetorical rebuttal says the result is inferred automatically; the omitted object is not expanded in this short source sentence.';r['content']['assertion_mode']='unresolved';r['uncertainty']=['The relation is to the preceding both-marriage/prior-vow argument. Whether the unstated object is the prior-vow restriction or the betrothal interpretation is not settled here; initial narrower paraphrase is withdrawn.'];new.append(r);mapping[r['supersedes']]=r['id']
issue('67b:1','Initial paraphrase supplied the elliptical object too confidently.','Supersede claim with unresolved literal-bound paraphrase and revise dependent position/edge; retain original.',['ind77.derive.implicit.c'])
# Correct an inferred relation direction: prior-vow distinction supports inference about arus, not vice versa.
r=copy.deepcopy(old['ind77.e.context.infer']);r['id']+='.r2';r['supersedes']='ind77.e.context.infer';r['content']['source_id']='ind77.context.prior.c';r['content']['target_id']='ind77.context.arusprior.c';r['links']=[r['content']['source_id'],r['content']['target_id']];r['uncertainty']=['Editorial inference from contrasted verses; not an independent practical ruling.'];new.append(r);mapping[r['supersedes']]=r['id']
issue('67b:7','Initial editorial support edge direction did not match premise-to-inference direction.','Reverse edge direction in an explicit superseding revision.',['ind77.e.context.infer'])
# Preserve named attributed holder in the position record as well as attribution.
r=copy.deepcopy(old['ind77.context.ravause.p']);r['id']+='.r2';r['supersedes']='ind77.context.ravause.p';r['content']['holder_candidates']=['רבא'];r['content']['local_status']='Position assigned by anonymous discussion to רבא, exact source spelling; not harmonized with רבה.';new.append(r);mapping[r['supersedes']]=r['id']
issue('68a:2','Initial attribution named רבא but position holder candidates were empty.','Revise position holder; anonymous expositor remains distinct.',['ind77.context.ravause.p','ind77.context.rava.holder'])
# Separate subclauses of rejected asymmetric hypothesis, without erasing its compound utterance.
for a,q,prop in [('father_depends','אב ליבעי ארוס','Under the rejected hypothesis father requires the arus.'),('arus_independent','וארוס לחודיה מיפר','Under the rejected hypothesis arus annuls independently.')]:
 c=add(a,'claims','67b:4',q,dict(proposition=prop,conditions=['Betrothed maiden; hypothesis rejected through 67b:5–8.'],scope='67b:4',assertion_mode='rejected'),['ind77.alone.arus.u'])
 add(a+'_position','positions','67b:4',q,dict(holder_candidates=[],claim_id=c,question_id='ind77.alone.arus.q',conditions=['Hypothetical asymmetric dependency.'],local_status='Rejected anonymous proposal, not an enduring named position.'),[c,'ind77.alone.arus.q'])
issue('67b:4','Asymmetric alternative contains two independently useful clauses in one initial claim.','Add atomic clause claims/positions, keep compound source utterance.',['ind77.alone.arus.c'])
# Add explicit answering links for the a fortiori redundancy questions.
for a,ref,quote,s,t in [('fatheranswer','67b:3','השתא י"ל במקום ארוס מיפר אב לחודיה שלא במקום ארוס מיבעיא','ind77.alone.fatherlogic.c','ind77.alone.fatherverse.q'),('arusanswer','67b:5','ק"ו  ומה במקום אב ארוס מיפר לחודיה שלא במקום אב מיבעיא','ind77.alone.aruslogic.c','ind77.alone.marriageverse.q')]:
 add(a,'edges',ref,quote,dict(source_id=s,target_id=t,relation='support',explicitness='source_explicit'),[s,t])
# Cascade immutable revisions over all graph dependencies.
while True:
 changed=False
 for oid,r0 in old.items():
  if oid in mapping:continue
  deps=r0['links']+[r0['content'].get(k) for k in ['claim_id','question_id','source_id','target_id','scope'] if isinstance(r0['content'].get(k),str)]
  if any(x in mapping for x in deps):
   r=copy.deepcopy(r0);r['id']=oid+'.r2';r['supersedes']=oid;r['links']=[mapping.get(x,x) for x in r['links']]
   for k in ['claim_id','question_id','source_id','target_id','scope']:
    if isinstance(r['content'].get(k),str):r['content'][k]=mapping.get(r['content'][k],r['content'][k])
   if oid=='ind77.derive.implicit.p':r['content']['local_status']='Unresolved elliptical referent; narrowed after self-audit.';r['uncertainty']=new[ next(i for i,x in enumerate(new) if x['id']=='ind77.derive.implicit.c.r2')]['uncertainty']
   new.append(r);mapping[oid]=r['id'];changed=True
 if not changed:break
active={k:v for k,v in old.items() if k not in mapping};active.update({r['id']:r for r in new})
a=copy.deepcopy(p);a['records']=new
for cov in a['coverage']:
 cov['record_ids']=[r['id'] for r in active.values() if (r['layer']==cov['layer'] or cov['layer']=='reconciliation') and any(e['segment_id']==cov['segment_id'] for e in r['evidence'])]
 cov['extraction_result']='records_found' if cov['record_ids'] else 'none_found_after_pass'
 cov['rationale']+=' Additive self-audit reread checked original source again; immutable corrections/additions are recorded in self_audit.json. All original dispositions remain preserved.'
 if cov['segment_id']==refs['67b:1']:cov['rationale']+=' Correction: precise elliptical referent remains unresolved; the initial confident expansion is withdrawn.'
save('additive.native.json',a)
save('self_audit.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),method='After INITIAL_FREEZE, reread every core source string and 67b:6–68a:2 continuation directly; no producer exposure.',findings=issues,revision_map=mapping,additional_records=len(new),remaining_uncertainty=['67b:1 elliptical referent unresolved.','68a:2 לאידך דרבא not expanded.','רבה/רבא spelling variation preserved.','Dialect glosses and precise בבת אחת mechanics not imported.'],source_omission_inventory='Initial 160 source-based cell observations preserved; additive questions/quoted authority/atomic clauses repair detected omissions. This does not certify scholarly completeness.'))
print(json.dumps(dict(new_records=len(new),revised_records=len(mapping),active_records=len(active)),indent=2))
