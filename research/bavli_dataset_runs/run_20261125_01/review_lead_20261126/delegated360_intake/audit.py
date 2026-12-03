from pathlib import Path
import json,hashlib,sys,copy,collections
O=Path(__file__).parent;R=O.parent;B=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06');C=B/'compare_megillah_cycle2_20261202';PD=B/'megillah_cycle2_detached_20261202';RD=B/'review_megillah_cycle2_20261202';pins={};checks=[]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def h(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def read(p):pins[str(p)]=sha(p);return json.loads(Path(p).read_text(encoding='utf8'))
def ck(n,b):checks.append({'check':n,'pass':bool(b)});assert b,n
def write(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
expected={'BOUNDED_VERDICT.json':'ff6464f3123f3daee64ef3cd82b8b6051ac9b20d837a9e7e219aea2b0d1e18dd','EXACT_MAPPINGS.json':'3a6bb9a64ad4a42b90d839b41405bc3c50d1d50e432be4f4c5fde36bd28cd88a','COMPARISON_FREEZE_MANIFEST.json':'b1dc54dcedd18d3c53374a610be75785759ad68ad1cbfc8b546c14fefb52f134','UNPAIRED_RECONCILIATION_ADDENDUM.json':'9c6d7f579d9532bed9d3248e395af65b741d7df1d1733cd8d126d96fa3d7b778','ADDITIVE_FREEZE_MANIFEST.json':'791a7354d2c53a7ae563b6b1877ea9c37fabd6c24f466a757e98f0aaa16a6ec3'}
for f,v in expected.items():ck('exact '+f,sha(C/f)==v)
freeze=read(C/'COMPARISON_FREEZE_MANIFEST.json');add=read(C/'ADDITIVE_FREEZE_MANIFEST.json')
for p,v in freeze['inputs'].items():ck('input '+p,sha(p)==v);pins[p]=v
for f,v in {**freeze['outputs'],**add['files']}.items():ck('output '+f,sha(C/f)==v);pins[str(C/f)]=v
rm=read(RD/'manifest.json');pf=read(PD/'FREEZE.json')
for f,v in rm['files'].items():ck('reader freeze '+f,sha(RD/f)==v)
for x in rm['common_format_inputs']:ck('common '+x['path'],sha(x['path'])==x['sha256'])
ck('chronology declared',rm['frozen_at_utc']<freeze['frozen_utc'] and pf['frozen_at']<freeze['frozen_utc']<add['frozen_utc'])
P=read(PD/'proposal_v2.json');Q=read(RD/'typed_records.json');S=read(PD/'candidate_snapshot.json');dep=read(PD/'dependencies.json');rdep=read(RD/'dependencies.json');obs=read(PD/'production_observations.json');maps=read(C/'EXACT_MAPPINGS.json');ad=read(C/'UNPAIRED_RECONCILIATION_ADDENDUM.json');verdict=read(C/'BOUNDED_VERDICT.json')
source=Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json');raw=read(source);texts={f'Megillah {i//2+1}{"a" if i%2==0 else "b"}:{j+1}':t for i,page in enumerate(raw['text']) for j,t in enumerate(page)}
ck('source pin',sha(source)==P['source_sha256']==Q['source_sha256']);refs=[f'Megillah 10b:{i}' for i in range(5,25)];ck('exact20',dep['core_refs']==rm['core_refs']==refs)
idrefs=dict(zip(dep['core_ids'],refs));idrefs.update({e['segment_id']:e['ref'] for e in dep['context_only_source_spans']})
def rrref(s):a=s.split('.');return f'{a[1]} {a[2]}:{a[3]}'
pr={r['id']:r for r in P['records']};rr={r['id']:r for r in Q['records']};sr={r['id']:r for r in S['records']};pc={(idrefs[c['segment_id']],c['layer']):c for c in P['coverage']};rc={(rrref(c['segment_id']),c['layer']):c for c in Q['coverage']}
ck('counts',len(pr)==235==len(P['records']) and len(rr)==402==len(Q['records']) and len(pc)==len(rc)==160 and set(pc)==set(rc))
quotes=0
for records,decoder in [(pr,idrefs.get),(rr,rrref)]:
 for r in records.values():
  for e in r['evidence']:ck('quote '+r['id'],texts[decoder(e['segment_id'])][e['start_char']:e['end_char']]==e['quote']);quotes+=1
ck('402 mappings',len(maps['reader_to_producer'])==402 and {m['reader_id'] for m in maps['reader_to_producer']}==set(rr));reverse={k:[] for k in pr}
for m in maps['reader_to_producer']:
 r=rr[m['reader_id']];ck('mapping reader '+r['id'],m['reader_record_hash']==h(r) and m['reader_content']==r['content'] and m['reader_uncertainty']==r['uncertainty'])
 ck('mapping evidence '+r['id'],[{k:e[k] for k in ['segment_id','start_char','end_char','quote']} for e in m['evidence']]==r['evidence'])
 for t in m['producer_ids']:
  ck('mapping target '+t,t in sr)
  if t in reverse:reverse[t].append(r['id'])
ck('reverse exact',{k:sorted(v) for k,v in reverse.items()}=={k:sorted(v) for k,v in maps['producer_to_reader'].items()})
unpaired={k for k,v in reverse.items() if not v};ck('18unpaired addendum complete',len(unpaired)==18 and {x['producer_id'] for x in ad['producer_unpaired_records']}==unpaired)
for a in ad['producer_unpaired_records']:
 r=pr[a['producer_id']];ck('addendum binding '+r['id'],a['producer_content']==r['content'] and a['producer_evidence']==r['evidence'] and all(t in rr for t in a['related_reader_ids']))
ck('160cell mappings',len(maps['cell_mappings'])==160)
for c in maps['cell_mappings']:
 key=(c['ref'],c['layer']);ck('cell IDs '+str(key),c['producer_ids']==pc[key]['record_ids'] and c['reader_ids']==rc[key]['record_ids']);e=c['source_evidence'];ck('cell quote '+str(key),texts[c['ref']][e['start_char']:e['end_char']]==e['quote'])
 if not c['producer_ids'] or not c['reader_ids']:ck('zero disposition '+str(key),bool(c['zero_adjudication']) and c['zero_adjudication']!='not_zero')
ck('zeros21/41',sum(not c['record_ids'] for c in pc.values())==21 and sum(not c['record_ids'] for c in rc.values())==41)
for row in maps['graph_endpoint_inventory']:
 rec=(rr if row['side']=='reader' else pr)[row['id']];universe=rr if row['side']=='reader' else sr;ct=rec['content'];ck('graph inventory '+row['id'],all(row[k]==ct[k] for k in ['relation','source_id','target_id']) and universe[ct['source_id']]['layer']==row['source_layer'] and universe[ct['target_id']]['layer']==row['target_layer'])
for item in rdep['dependencies']:
 r=rr[item['record_id']];ck('reader links '+r['id'],item['links']==r['links'])
 for k,v in item['typed_foreign_keys'].items():ck('reader FK '+r['id']+k,r['content'][k]==v and (v is None or v in rr))
for item in dep['new_records']:ck('producer dependency hash '+item['record_id'],h(sr[item['record_id']])==item['record_sha256'])
for cell in obs['cells']:
 path=PD/cell['source_pass_evidence']['path'];o=read(path);key=(idrefs[cell['segment_id']],cell['layer']);ck('observation file '+str(key),sha(path)==cell['source_pass_evidence']['sha256']);ck('observation cell '+str(key),h(dict(pc[key],proposal_execution=P['execution']))==o['coverage_cell_sha256'])
 for z in o['observations']:
  for rid,v in z['record_hashes'].items():ck('obs hash '+rid,h(sr[rid])==v)
  for e in z['source_spans']:ck('obs quote '+str(key),texts[idrefs[e['segment_id']]][e['start']:e['end']]==e['quote'])
ck('41observation dispositions',len(obs['cells'])==41 and {(idrefs[x['segment_id']],x['layer']) for x in obs['cells']}=={k for k,c in pc.items() if k[1]=='reconciliation' or not c['record_ids']})
# Native pure validator only; never execute builders/comparator scripts or write canonical.
runnerdir=Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_production_v1');sys.path.insert(0,str(runnerdir));import runner
basepath=B/'megillah_next20_detached_20261202/repair_v2/candidate_snapshot.json';base=read(basepath);ck('base pin',sha(basepath)==dep['base_snapshot_sha256']);psegs={k:{'text':texts[v]} for k,v in idrefs.items()}
for r in base['records']:
 for e in r['evidence']:
  if e['start_char']==0 and r['layer']=='structure' and r['content']['primary']:psegs.setdefault(e['segment_id'],{'text':e['quote']})
ps=runner.validate_apply(copy.deepcopy(base),P,psegs,{k:P[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']});ck('native producer exact excluding chain metadata',all(ps[k]==S[k] for k in ['records','coverage','open_tails']))
rsegs={e['segment_id']:{'text':texts[rrref(e['segment_id'])]} for r in rr.values() for e in r['evidence']};runner.validate_apply(runner.empty(),Q,rsegs,{k:Q[k] for k in ['tractate','source_sha256','schema_sha256','protocol_sha256']})
old=read(PD/'proposal.json');dups={k:v for k,v in collections.Counter(r['id'] for r in old['records']).items() if v>1};ck('original failure retained',dups=={'mg31d_c_david':2,'mg31d_p_david':2})
ledger=read(R/'delegated267_progress/progress.json');sh={t['tractate']:t['source_pin']['sha256'] for t in ledger['tractates']};union={(t['source_pin']['sha256'],ref) for t in ledger['tractates'] for ref in t['comparison_refs']}
for n in [268,272,290,293,306,314,324,332,339,344]:
 for ref in read(R/f'delegated{n}_intake/audit.json')['new_comparison_coordinates']:union.add((sh[ref.split(' ')[0]],ref))
for ref in read(R/'delegated354_intake/audit_v2.json')['new_comparison_coordinates']:union.add((sh['Sotah'],ref))
root=read(R/'COMPARISON_CREDIT_AND_AUDIT_ERRATUM_357.json');ck('positive baseline1681',len(union)==root['comparison_mapped_after']==1681);ck('Megillah coordinate source',sh['Megillah']==P['source_sha256']);overlap=[ref for ref in refs if (P['source_sha256'],ref) in union];fresh=[ref for ref in refs if ref not in overlap];plan=next(t for t in ledger['tractates'] if t['tractate']=='Megillah')
write('COMPARISON_COORDINATES.json',{'baseline_mapped':1681,'baseline_reported':1687,'historical_unmapped':6,'prior_Megillah_coordinates':sorted(ref for hsh,ref in union if hsh==P['source_sha256']),'new_coordinates':fresh,'overlap':overlap,'recommended_mapped':1681+len(fresh),'recommended_reported':1687+len(fresh),'probability_plan_membership':sorted(set(refs)&set(plan['probability_refs'])),'endpoint_plan_membership':sorted(set(refs)&set(plan['endpoint_refs'])),'outside_plan':sorted(set(refs)-set(plan['probability_refs'])-set(plan['endpoint_refs']))})
write('audit.json',{'status':'PASS_TECHNICAL_BOUNDED_COMPARISON_EFFORT','new_comparison_coordinates':fresh,'duplicate_comparison_coordinates':overlap,'recommended_comparison_effort_credit':len(fresh),'awarded_credit':0,'source_credit':0,'checks_count':len(checks),'counts':{'producer_records':235,'reader_records':402,'cells':160,'producer_zero_cells':21,'reader_zero_cells':41,'observation_files':41,'reverse_unpaired_additively_disposed':18,'source_quote_occurrences_checked':quotes},'independently_checked':'Exact frozen hashes,402forward/235reverse mapping inventories and record hashes/evidence/targets,18unpaired addendum,160cells/zero dispositions,41observations,dependencyFKs,quoteoffsets,native pure validator both inputs,producer state content excluding chain metadata,positive accepted-coordinate union and overlap.','delegated_semantic_verdict':verdict,'limitations':['No fresh semantic reread: source quote checks do not independently adjudicate interpretation or equivalence of mapping targets.','Source356 intake separate and not assumed PASS; zero source credit.','Freeze timestamps verified as declared ordering, not exposure telemetry. Producer declaration of no reader access not independently authenticated.','Reader C2_R1 Amos versus Amoz/Amotz naming correction remains unmade in original freeze; no blind agreement claim.','Continuation direction convention differs; native typed endpoint validity does not establish semantic arrow equivalence.','Original duplicate David-ID failure retained; v2 mechanical correction precedes comparison freeze.','R1-R3/D1-D7 inherited qualifications remain;20core10b5-24 only, safe context27/newtopic28 do not expand scope.','Candidate metadata chain not independently replayed historically here; both native validate_apply invocations independently checked against pinned base.','No canonical writes,promotion,admission,eligibility or human certification.']})
write('CHECKS.json',checks);write('INPUT_HASHES.json',pins);write('MANIFEST.json',{'files':{f.name:sha(f) for f in sorted(O.iterdir()) if f.is_file() and f.name!='MANIFEST.json'}});print('unique',len(fresh),'overlap',overlap);print('AUDIT',sha(O/'audit.json'));print('MANIFEST',sha(O/'MANIFEST.json'))
