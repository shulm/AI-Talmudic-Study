from pathlib import Path
import sys,datetime,copy,collections
R=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');sys.path.insert(0,str(R/'research/bavli_production_v1'));import runner as r
O=Path(__file__).resolve().parent;P=O.parent;J=P.parent/'bavli_bekhorot';S=P/'producer'
start=datetime.datetime.now(datetime.timezone.utc).isoformat();j,ss=r.load(J);base=r.current(J);assert r.sha(r.encoded(base))=='828260a47861d9bb84191d75f0a98f458fdd696c6b881dd7deed8711ccb9077b';r.authorize(J,'/root/l01_bekhorot',2)
finding=P/'comparator/FINDINGS.json';assert r.sha(finding.read_bytes())=='843d00ea3f330b58987a07a9b1c37d3bf40980806fb5da0f415ecfdefc56c2e7'
freeze=r.read(S/'FREEZE.json');assert all(r.sha((S/k).read_bytes())==v for k,v in freeze['files'].items())
old=r.read(S/'PROPOSAL.json');p=copy.deepcopy(old);records=p['records'];pre='beh.roll2.20261206.';newpre='beh.roll2.20261206r1.';by={x['ref'].split(' ')[1]:x for x in ss.values()};ix={x['id'][len(pre):]:x for x in records};changes={}
def mark(k,why):changes[k]=why
def ev(ref):
 s=by[ref];return dict(segment_id=s['id'],start_char=0,end_char=len(s['text']),quote=s['text'])
def add(k,layer,refs,content,links=[],unc=[],origin='source_paraphrase'):
 if isinstance(refs,str):refs=[refs]
 x=dict(id=pre+k,layer=layer,evidence=[ev(z) for z in refs],content=content,origin=origin,uncertainty=unc,links=[pre+z for z in links]);records.append(x);ix[k]=x
def cl(k,refs,text,holder,mode,conditions,status,why):
 add(k,'claims',refs,dict(proposition=text,conditions=conditions,scope='Local source continuation; context earns no coverage',assertion_mode=mode))
 add(k+'.p','positions',refs,dict(holder_candidates=[holder],claim_id=pre+k,question_id=None,conditions=conditions,local_status=status),[k]);mark(k,why);mark(k+'.p',why)
def edge(k,refs,a,b,rel,why):
 add(k,'edges',refs,dict(source_id=pre+a,target_id=pre+b,relation=rel,explicitness='source_explicit'),[a,b]);mark(k,why)
def retarget(k,a,b,rel,why):
 ix[k]['content'].update(source_id=pre+a,target_id=pre+b,relation=rel);ix[k]['links']=[pre+a,pre+b];mark(k,why)
# F02: retained Eliezer doctrine versus failed proof about sages.
ix['c9_1.p']['content']['local_status']='Proposed explanation retains Eliezer human precision and inclusive nearest doctrine; continuation rejects its use to settle the sages question, not these Eliezer doctrines.';mark('c9_1.p','F02 restrict rejected scope to inference about sages')
cl('r1_sages_inference',['17b:7','17b:8','18a:1'],'Eliezer requiring two heifers establishes that the sages permit exact human measurement.','Anonymous proof proposal','rejected',['Attempt to resolve the sages human precision question from Eliezer teaching'],'Inference rejected because Eliezer follows Yose the Galilean; his own human precision doctrine retained','F02 explicit rejected inference endpoint')
ix['c10_1']['content']['proposition']='The inference from Rabbi Eliezer to the sages human-precision position is denied; Eliezer instead follows Rabbi Yose the Galilean as continued in18a1.';ix['c10_1']['content']['assertion_mode']='reconciled';mark('c10_1','F02 accepted denial report, not rejected denial')
ix['c10_1.p']['content']['local_status']='Accepted restriction of proof scope; Eliezer human exactness and inclusive-nearest doctrine are not negated.';mark('c10_1.p','F02 accepted proof-scope qualification')
retarget('e17','c10_1','r1_sages_inference','objection','F02 objection targets inference about sages')
retarget('e19','c11_1','r1_sages_inference','correction','F02 Eliezer follows Yose; corrective evidence targets sages inference')
ix['u10']['content']['discourse_role']='Accepted denial of inference from Eliezer to sages; explanation continues in18a1.';mark('u10','F02 align utterance polarity and scope')
# F03: explicit rejected antecedent; preserve the valid conditional implication.
cl('r1_equal_division','18a:9','משמנין ביניהן means that the priest and owner divide the value equally.','Hypothetical interpretation tested by Rabbi Yohanan','rejected',['Interpretation of Akiva while both animals live'],'Rejected by Akiva burden-of-proof rule after one dies; conditional implication itself retained','F03 separate rejected interpretation from valid conditional')
retarget('e37','c19_1','r1_equal_division','objection','F03 contrary cited outcome targets equal-division interpretation, not conditional validity')
edge('r1_conditional_test','18a:9','c19_2','r1_equal_division','objection','F03 reductio conditional tests and undermines antecedent with cited contrary outcome')
ix['c19_2.p']['content']['local_status']='Valid counterfactual implication; antecedent equal-division interpretation is rejected by the cited burden-of-proof result.';mark('c19_2.p','F03 make conditional and antecedent statuses explicit')
# F07: second explicit interrogative act at the same occurrence.
add('r1_qmeaning','questions','18a:9',dict(formulation='Rather, what does משמנין mean?',question_origin='explicit',conditions=['Equal-division interpretation has failed'],answer_set_status='partial'));mark('r1_qmeaning','F07 explicit אלא מאי משמנין')
edge('r1_meaning_answer','18a:9','c19_3','r1_qmeaning','answer','F07 thinner-animal explanation answers explicit interpretation question')
# F01: actual context outcome and rejected generalization are separate claims.
cl('r1_maaser','18b:3','Rav Pappa says all agree, including Rabbi Meir, that a doubtful animal tithe is exempt from priestly gifts.','Rav Pappa reporting Rabbi Meir agreement','asserted',['Doubtful animal tithe, unlike doubtful firstborn'],'Accepted continuation limit; priest two-sided claim applies to doubtful firstborn','F01 retain Meir doubtful-tithe exemption')
cl('r1_maaser_reason','18b:3','Meir liability for gifts in a doubtful firstborn rests on the priest two-sided claim, which does not apply to doubtful tithe.','Anonymous explanation of Rav Pappa statement','asserted',['Comparison of doubtful firstborn and doubtful animal tithe'],'Accepted distinction explaining the exemption','F01 source-grounded reason and scope')
cl('r1_forgetting','18b:4','Meir requires gifts to prevent the law of priestly gifts being forgotten and would therefore also require gifts for doubtful tithe.','Hypothetical alternative rationale','rejected',['Proposed expansion of Meir liability to doubtful tithe'],'מהו דתימא alternative excluded by Rav Pappa קא משמע לן; no rejection of the accepted denial report','F01 retain rejected forgetting-of-gifts rationale')
cl('r1_alternate_reading',['18b:5','18b:6'],'Meir could require gifts even for doubtful tithe, while the Mishnah emphasizes counterparts in priest hands only to exhibit Yose stronger exemption.','Hypothetical reinterpretation of Mishnah scope','rejected',['Attempt to preserve broader Meir liability despite Mishnah formulation'],'Rejected by Rav Pappa teaching; this proposal is not final scope','F01 retain18b6 rejected defense of broadened liability')
add('r1_pappa','attributions','18b:3',dict(surface='רב פפא',role='speaker',candidates=['Rav Pappa'],scope='Reports agreement including Meir concerning doubtful animal tithe; not Meir own direct speech',transmission_chain=[]));mark('r1_pappa','F01 explicit Rav Pappa attribution')
edge('r1_maaser_limit',['18b:3','18a:10'],'r1_maaser','c20_3','qualification','F01 contextual limit on two-sided claim')
edge('r1_maaser_limit2',['18b:3','17b:1'],'r1_maaser','c3_1','qualification','F01 limit on Meir gift liability')
edge('r1_maaser_support','18b:3','r1_maaser_reason','r1_maaser','support','F01 reason for exemption')
edge('r1_forgetting_reject',['18b:3','18b:4'],'r1_maaser','r1_forgetting','correction','F01 teaching excludes hypothetical broader rationale')
edge('r1_alternate_reject',['18b:3','18b:6'],'r1_maaser','r1_alternate_reading','correction','F01 teaching excludes broader hypothetical reading')
# Only detached prior IDs are rebased. No supersedes points at unaccepted records.
for x in records:
 x['id']=x['id'].replace(pre,newpre)
 x['links']=[z.replace(pre,newpre) for z in x['links']]
 for key in ['claim_id','question_id','source_id','target_id']:
  if isinstance(x['content'].get(key),str):x['content'][key]=x['content'][key].replace(pre,newpre)
p['open_tails']=[z.replace(pre,newpre) for z in p['open_tails']]
observations=[]
for c in p['coverage']:
 c['record_ids']=[x['id'] for x in records if x['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in x['evidence'])]
 c['extraction_result']='records_found' if c['record_ids'] else 'none_found_after_pass'
 ref=ss[c['segment_id']]['ref'];extras=[]
 if ref in ['Bekhorot 17b:7','Bekhorot 17b:8','Bekhorot 18a:1']:extras.append('F02 reread: denial concerns inference about sages only; Eliezer human precision retained. Accepted denial report and rejected inference separate.')
 if ref=='Bekhorot 18a:9':extras.append('F03/F07 reread: conditional remains valid; contrary outcome rejects equal-division antecedent. Explicit אלא מאי question separately represented and answered.')
 if ref in ['Bekhorot 17b:1','Bekhorot 18a:10']:extras.append('F01 reread18b3–6: Meir exempts doubtful tithe; forgetting-of-gifts and broader-liability alternate remain rejected hypotheses, with Rav Pappa attribution. No context coverage.')
 c['rationale']+=' Postcomparison r1: '+' '.join(extras) if extras else ' Postcomparison r1 retains original source-based pass rationale.'
 observations.append(dict(ref=ref,layer=c['layer'],record_ids=c['record_ids'],observation=c['rationale'],evidence=ev(ref.split(' ')[1])))
try:result=r.validate_apply(base,p,ss,j)
except Exception as e:r.immutable(O/'FAILURE.json',r.encoded(dict(error=repr(e),proposal=p)));raise
assert len(p['coverage'])==160;assert all(v==621 for v in r.report(result,ss)['completed_by_layer'].values());assert r.sha(r.encoded(r.current(J)))==r.sha(r.encoded(base))
lineage=[];oldix={x['id'][len(pre):]:x for x in old['records']}
for x in records:
 k=x['id'][len(newpre):];orig=oldix.get(k); normalized=copy.deepcopy(x)
 normalized['id']=normalized['id'].replace(newpre,pre);normalized['links']=[z.replace(newpre,pre) for z in normalized['links']]
 for key in ['claim_id','question_id','source_id','target_id']:
  if isinstance(normalized['content'].get(key),str):normalized['content'][key]=normalized['content'][key].replace(newpre,pre)
 fields=[key for key in normalized if orig is None or normalized[key]!=orig.get(key)]
 lineage.append(dict(prior_id=orig['id'] if orig else None,revised_id=x['id'],status='added' if orig is None else 'modified' if fields else 'unchanged_content_new_detached_id',changed_fields=fields,reason=changes.get(k,'Stable content; detached version ID remap only'),before=orig if fields else None,after=x if fields else None,evidence_changed=orig is None or normalized['evidence']!=orig['evidence'],uncertainty_changed=orig is None or normalized['uncertainty']!=orig['uncertainty']))
end=datetime.datetime.now(datetime.timezone.utc).isoformat()
for name,data in [('PROPOSAL.json',p),('PRODUCTION_OBSERVATIONS.json',dict(observations=observations,core_count=20,coverage_cells=160,context_credit=0,postcomparison=True)),('LINEAGE.json',dict(original_proposal_sha256=freeze['proposal_sha256'],records=lineage,findings_adjudication={f:'Accepted on cited source reread; implemented' for f in ['F01','F02','F03','F07']},supersedes_policy='Prior proposal is detached/unaccepted; lineage external, no invalid native supersedes links')),('EXPOSURE.json',dict(findings_sha256=r.sha(finding.read_bytes()),reader_direct_artifacts_seen=False,comparator_findings_seen=True,comparison_discloses_reader_summaries=True,prior_exposure=r.read(S/'LINEAGE_EXPOSURE.json'),source_reread=['17b7–18a1','18a9–10','18b3–6'],qualification=False)),('VALIDATION.json',dict(status='DETACHED_VALIDATE_APPLY_PASS',base_snapshot_sha256=r.sha(r.encoded(base)),source_sha256=j['source_sha256'],records=len(records),counts=dict(collections.Counter(x['layer'] for x in records)),coverage_cells=160,completed_by_layer=r.report(result,ss)['completed_by_layer'],base_unchanged=True,canonical_submit=False,pre_append_hash=r.sha(r.encoded(result)))),('TIMING.json',dict(script_start_utc=start,freeze_utc=end,source_adjudication_preceded_script=True,session_id=None)),('FAILURES.json',dict(revision_failures=[],original_failure_file_sha256=freeze['files']['FAILURES.json'],original_failures_preserved=True))]:r.immutable(O/name,r.encoded(data))
files={f.name:r.sha(f.read_bytes()) for f in sorted(O.iterdir()) if f.is_file() and f.name!='FREEZE.json'};r.immutable(O/'FREEZE.json',r.encoded(dict(frozen_utc=end,files=files,proposal_sha256=files['PROPOSAL.json'],base_snapshot_sha256=r.sha(r.encoded(base)),postcomparison=True,canonical_submit=False)))
print('PASS',len(records),files['PROPOSAL.json'])
