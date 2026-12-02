from pathlib import Path
import json,hashlib,sys,copy
O=Path(__file__).parent; R=O.parent; D=Path('F:/Sefaria_QA/readiness_20261202/L02_sotah/detached'); V=D/'v2'; J=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L02/bavli_sotah'); hashes={}; checks=[]
def sha(p):
 p=Path(p); b=p.read_bytes(); h=hashlib.sha256(b).hexdigest(); hashes[str(p)]={'sha256':h,'bytes':len(b)}; return h
def read(p): sha(p); return json.loads(Path(p).read_text(encoding='utf8'))
def ck(n,v): checks.append({'check':n,'passed':bool(v)})
pins={D/'candidate_epoch4.json':'60d30253b079530a5b9d4c05872ccadfc70350be487b23b5b7ddaee782faaeba',V/'candidate_epoch4_v2.json':'d2746eeb2c6ae55306a25bde2952c2bf6f7363291857f1892d1dc2b7b1d3b1fb',V/'predicted_snapshot_v2.json':'36781cf8ec855d72533217ef3d2acb10468c855c84a3eb48ad4781d4f36cfd96',V/'V2_RECEIPT.json':'fa9623b51337532adf3ff5b25e23843192414777698edda539fdcffe5dc2220e'}
for p,h in pins.items(): ck('supplied pin '+str(p),sha(p)==h)
receipt=read(V/'V2_RECEIPT.json')
for f,h in receipt['files'].items(): ck('v2 receipt file '+f,sha(V/f)==h)
for d,n in [(R/'delegated233_comparison','hash_manifest.json'),(R/'delegated228_source','immutable_manifest.json'),(R/'delegated228_source_correction','immutable_manifest.v2.json')]:
 for f,h in read(d/n)['files'].items(): ck('original preserved '+str(d/f),sha(d/f)==h)
old=read(D/'candidate_epoch4.json'); p=read(V/'candidate_epoch4_v2.json'); pred=read(V/'predicted_snapshot_v2.json'); lineage=read(V/'draft_lineage.json'); findings=read(R/'delegated233_comparison/findings.json')
runnerdir=Path('C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study/research/bavli_production_v1')
for n in ['runner.py','schema.json','PROTOCOL.md']: sha(runnerdir/n)
sys.path.insert(0,str(runnerdir)); import runner as run
before={str(f):sha(f) for f in J.rglob('*') if f.is_file()}
j,segments=run.load(J)
sha(J/'JOB.json'); sha(J/'source_manifest.json'); sha(J/'source_inventory.json')
sourceinfo=next(t for t in read(J/'source_manifest.json')['tractates'] if t['title']=='Sotah'); sourcepath=Path(j['source_root'])/sourceinfo['source_path']; ck('original source hash',sha(sourcepath)==p['source_sha256']==sourceinfo['source_sha256'])
basehash=receipt['base_snapshot_sha256']; base=read(J/'snapshots'/(basehash+'.json')); ck('base exact hash',sha(J/'snapshots'/(basehash+'.json'))==basehash)
state=run.empty(); replay=[]
for h in base['proposals']:
 fp=J/'proposals'/(h+'.json'); q=read(fp); ck('historical proposal '+h,sha(fp)==h); prev=state['proposals']; state=run.validate_apply(state,q,segments,j); state['proposals']=prev+[h]; replay.append(h)
ck('full base replay exact',run.encoded(state)==run.encoded(base))
state=run.validate_apply(state,p,segments,j); state['proposals']=base['proposals']+[sha(V/'candidate_epoch4_v2.json')]
ck('base plus v2 exact predicted bytes',run.encoded(state)==(V/'predicted_snapshot_v2.json').read_bytes())
ck('owner epoch and other metadata unchanged',p['owner']==old['owner']=='/root/sanhedrin' and p['epoch']==old['epoch']==4 and {k:v for k,v in old.items() if k not in ('records','coverage')}=={k:v for k,v in p.items() if k not in ('records','coverage')})
a={x['id']:x for x in old['records']}; b={x['id']:x for x in p['records']}; replacements=lineage['changed_draft_ids']; additions=lineage['new_additions']; unchanged=set(a)&set(b)
ck('exact12 replacements12 additions226 unchanged',len(replacements)==12 and len(additions)==12 and len(unchanged)==226 and len(b)==250 and set(a)-set(b)==set(replacements) and set(b)-set(a)==set(replacements.values())|set(additions) and all(a[i]==b[i] for i in unchanged))
ck('draft replacement no invalid native supersession',all(not x.get('supersedes') for x in p['records']))
dependencies=[]
for x in b.values():
 deps=list(x['links'])+[x['content'].get(k) for k in ['source_id','target_id','claim_id','question_id','scope']]
 if any(d in replacements for d in deps if isinstance(d,str)): dependencies.append(x['id'])
ck('no stale v1 dependencies',not dependencies)
ca={(x['segment_id'],x['layer']):x for x in old['coverage']}; cb={(x['segment_id'],x['layer']):x for x in p['coverage']}
ck('exact160 same coordinates',len(ca)==len(cb)==160 and set(ca)==set(cb))
changedcells=[{'ref':segments[k[0]]['ref'],'layer':k[1],'before':ca[k],'after':cb[k]} for k in ca if ca[k]!=cb[k]]
allowedrefs={f'Sotah 4a:{i}' for i in [14,15,16,17,18,19,21]}|{'Sotah 4b:1','Sotah 4b:9','Sotah 4b:10','Sotah 4b:11'}
typed_changedcells=[x for x in changedcells if {k:v for k,v in x['before'].items() if k!='rationale'}!={k:v for k,v in x['after'].items() if k!='rationale'}]
ck('all typed changed cells within four findings',all(x['ref'] in allowedrefs for x in typed_changedcells))
ck('rationale original text preserved with append only',all(x['after']['rationale'].startswith(x['before']['rationale']) for x in changedcells))
ck('all changed cells dependency closure explained',all((set(x['before']['record_ids'])-set(x['after']['record_ids'])<=set(replacements)) and (set(x['after']['record_ids'])-set(x['before']['record_ids'])<=set(replacements.values())|set(additions)) for x in changedcells))
evidence=[]
for i in list(replacements.values())+additions:
 for e in b[i]['evidence']:
  s=segments[e['segment_id']]; evidence.append(dict(record_id=i,ref=s['ref'],source_index=s['source_index'],**e)); ck('changed record exact evidence '+i,s['text'][e['start_char']:e['end_char']]==e['quote'])
context=[dict(ref=s['ref'],source_index=s['source_index'],text=s['text'],text_sha256=s['text_sha256']) for s in segments.values() if s['source_index'][0] in [6,7,8]]
oldpred=read(D/'predicted_snapshot_epoch4.json'); ck('v1 predicted original pin',sha(D/'predicted_snapshot_epoch4.json')=='e69f207023d306971e66164028545b8b4edef045998982a1236c802e56144122')
after={str(f):sha(f) for f in J.rglob('*') if f.is_file()}; ck('canonical job files byte-identical',before==after)
for fp,h in pins.items(): ck('input pin after replay '+str(fp),sha(fp)==h)
semantic=[
 {'finding':'S233-P01','verdict':'PASS_BOUNDED','record_ids':[replacements['sot.d1202.'+x] for x in ['q15','q19','q20','uq15','aq15','e15','uq19','aq19','uq20','aq20','e20a','e20b']], 'source_refs':['Sotah 4a:19','Sotah 4a:21','Sotah 4b:1'],'assessment':'Source explicitly measures weaver-thread tying and reaching into a basket to take a loaf. Revised question formulations supply those certain activities. q20 links to q19 and quotes both source occurrences; first three and last two alternative pairs remain distinct with no selection. The two unresolved_outcome edges preserve the single concluding תיקו across both question components. Rav Ashi attribution for the continuation is contextual, not a fresh named utterance in4b:1.','retained_uncertainty':'Object of far/near and referents of fresh/old and other adjectives remain unresolved; no inferred physical detail added. This accepts the original context-omission finding but not a demand to resolve those referents.'},
 {'finding':'S233-P02','verdict':'PASS_BOUNDED','record_ids':['sot.d1202.v2.'+x for x in ['quoted_eliezer','quoted_joshua','quoted_ben_azzai','quoted_akiva','quoted_judah','akiva_relative']],'source_refs':[f'Sotah 4a:{i}' for i in range(14,19)],'assessment':'Six added quoted_authority rows bind the five named report comparisons plus Akiva as the prior view addressed in Judah ben Beteira reconciliation. c02/c04/c07/c09/c12 report pairs of measures; c13 remains anonymous interpretation of the reply relative to Akiva. All original anonymous narration and reconciliation rows are byte-identical. Explicit רבי אליעזר in4a:11 supports the4a:14 expansion; it does not resolve the distinct ר"א בן ירמיה in4a:19.','retained_uncertainty':'Quoted-authority is a scoped report/embedded-view role, not personal authorship of anonymous harmonization. No new independent doctrinal occurrence or transmission chain inferred.'},
 {'finding':'S233-P03','verdict':'PASS_BOUNDED','record_ids':['sot.d1202.v2.torah_warrant_'+x for x in ['u','c','a','p','support']],'source_refs':['Sotah 4b:8','Sotah 4b:9'],'assessment':'דכתיב בה introduces the Torah-value scriptural explanation inside the אלא אמר רבא replacement interpretation. The new claim makes that warrant separately addressable and its support edge targets c41. The original even-if-he-studied-Torah condition, two wording objections and replacement conclusion remain unchanged. The inner-sanctuary/high-priest comparison explains יקרה rather than creating a practical rule.','retained_uncertainty':'Rava is the governing explicit discourse attribution; the internal explanatory clause is not independently named speech. Accept within-discourse attribution, not a general claim that all embedded explanatory text is verbatim Rava. Original omission was atomic graph granularity, not absent literal content.'},
 {'finding':'S233-P04','verdict':'PASS_BOUNDED','record_ids':['sot.d1202.v2.own_transmitted_distinction'],'source_refs':['Sotah 4b:10','Sotah 4b:11','Sotah 4b:12','Sotah 4b:13'],'assessment':'משום ר"ש בן יוחי contrasted with ורבי יוחנן דידיה אמר directly supports a distinction between c42 transmission and c44 own saying. The edge quotes both cues and preserves original holders, transmission and independent scriptural supports. Following alternative aggadic comparisons do not turn this into a demonstrated dispute or retraction.','retained_uncertainty':'Distinction is discourse/source attribution, not logical incompatibility, halakhic disagreement or supersession.'}
]
out={'status':'PASS_NONBLIND_BOUNDED_CANDIDATE_REPAIR_RECHECK' if all(x['passed'] for x in checks) else 'PENDING_TECHNICAL_EXCEPTION','reviewer':'/root/f03_scope221','review_mode':'Independent NONBLIND semantic source recheck after prior technical241; exposed to233 findings and v2 before source reading.','source_context_actually_read':'Original Wikisource Talmud Bavli Sotah4a:1–5a:21; affected passages and earlier/later interpretive context read in full. No commentary or alternate textual witnesses consulted.','semantic_assessments':semantic,'technical_checks':checks,'read_only_replay':{'historical_proposals':replay,'candidate_proposal':sha(V/'candidate_epoch4_v2.json'),'base':basehash,'predicted_snapshot':sha(V/'predicted_snapshot_v2.json'),'method':'Imported pinned runner; only load, empty, validate_apply, encoded called. No submit/export/promote/lock or producer script executed.'},'exact_delta':{'renamed_draft_records':replacements,'new_records':additions,'unchanged_records':sorted(unchanged),'all_changed_records':[{'old_id':i,'before':a[i],'after':b[z]} for i,z in replacements.items()],'all_added_records':[b[i] for i in additions],'changed_coverage_cells':changedcells},'source_evidence':evidence,'source_context':context,'original_findings':[f for f in findings['findings'] if f['id'].startswith('S233-P')],'reader_limitations_retained':[f for f in findings['findings'] if f['id'] in ['S233-R02','S233-R03']],'scope_limits':['Only four exact233 repair requests closed at this candidate version; not a new full20 or tractate completeness review.','233 original verdict/history remains immutable; v2 pass is a new bounded verdict.','R02/R03 reader limitations remain; mechanical reader correction did not resolve them.','No new source/comparison/review credit, no source-only blindness claim, no eligibility/admission or promotion authorization.'],'canonical_mutations':0,'promotion_authorized':False,'new_source_credit':0,'new_comparison_credit':0,'new_review_credit':0,'full_admission':False,'ml_eligible':False}
out['coverage_delta_qualification']={'all_changed_cells':len(changedcells),'typed_record_membership_changed_cells':len(typed_changedcells),'rationale_only_cells':len(changedcells)-len(typed_changedcells),'assessment':'All160 rationale strings receive append-only version notes, including72 cells outside affected refs. Only34 cells change typed membership, all within four findings. Original rationale text is retained. These broad bookkeeping suffixes are not evidence of a new whole20 source pass or additional reconciliation/source credit.'}
(O/'RECEIPT.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8'); sha(O/'RECEIPT.json'); sha(O/'check.py'); (O/'HASH_MANIFEST.json').write_text(json.dumps(hashes,indent=2)+'\n',encoding='utf8')
print(json.dumps({'status':out['status'],'failed':[c for c in checks if not c['passed']],'history_proposals':len(replay),'changed_cells':len(changedcells),'receipt':sha(O/'RECEIPT.json'),'manifest':sha(O/'HASH_MANIFEST.json')}))
