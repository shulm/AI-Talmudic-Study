import runpy,json,hashlib,copy
from pathlib import Path
O=Path(__file__).resolve().parent
v=runpy.run_path(str(O/'verify_comparison.py'));R=v['R'];P=v['P'].parent/'detached_20261203_024';sha=v['sha'];read=v['read'];ss=v['ss'];j=v['j'];old=v['c'];base=v['base'];JOB=v['JOB']
pins={'FREEZE.json':'4ec873127526ee5c185a302bdf166b8e087a5e5710bff9cdb6402a0553afc629','proposal.json':'3775670d3eabc4040491b844941d84cddbd302153be79dcf84aed54080219f7a','candidate.json':'3939a7977c3a70a5a6ab6db2f227391d908b68ec6048b064c7e3fdf4ca9cb003','RECEIPT.json':'d960477d5cb9400f57aa0e9e672a2017335b77b5f5283b62ab91069b711b8c35','DISPOSITIONS.json':'44a3239bcdcef62bc64b00c3dde993f4b3dd4adc0f48b4b9f7fc00e1e2f6937e'}
for f,h in {**read(P/'FREEZE.json')['files'],**pins}.items():assert sha(P/f)==h,f
p=read(P/'proposal.json');d=read(P/'DISPOSITIONS.json');before={n:sha(JOB/n) for n in ['CURRENT.json','OWNER.json']}
c=R.validate_apply(copy.deepcopy(old),p,ss,j);c['proposals']=old['proposals']+[sha(P/'proposal.json')];assert R.encoded(c)==(P/'candidate.json').read_bytes()
assert len(p['records'])==12 and not any(x.get('supersedes') for x in p['records'])
prior={x['id']:x for x in old['records']};allr={x['id']:x for x in c['records']}
assert all(allr[k]==x for k,x in prior.items());assert len(allr)-len(prior)==12
keys=lambda p:{(x['segment_id'],x['layer']) for x in p['coverage']}
assert len(p['coverage'])==160 and keys(p)==keys(v['p']) and len({x['segment_id'] for x in p['coverage']})==20
assert R.report(c,ss)['completed_by_layer']==R.report(old,ss)['completed_by_layer'];assert p['open_tails']==v['p']['open_tails']
for x in p['records']:
 ct=x['content'];assert all(e['segment_id'] in v['ids'] for e in x['evidence'])
 if x['layer']=='attributions':assert ct['scope'] in x['links'] and allr[ct['scope']]['layer'] in ['claims','utterances','questions','positions']
 if x['layer']=='edges':assert ct['source_id'] in x['links'] and ct['target_id'] in x['links']
 for e in x['evidence']:assert x['id'] in next(z for z in p['coverage'] if z['segment_id']==e['segment_id'] and z['layer']==x['layer'])['record_ids']
for item in d['composition']:
 assert item['composite_id'] in prior
 for rid in item['atomic_component_ids']:assert allr[rid]['layer']=='claims' and item['composite_id'] in allr[rid]['links']
assert before=={n:sha(JOB/n) for n in before}
for f,h in read(O/'FREEZE.json')['files'].items():assert sha(O/f)==h
x={'status':'PASS_BOUNDED_REPAIR_RECHECK','verdict':'ACCEPT_PARTIAL_WITH_EXCEPTIONS','scope':'Repair024 only; original exact20cores/160cells; NONBLIND','producer_pins':pins,'native_chain':{'accepted_base_proposals':19,'detached_proposals':2,'base_sha256':R.sha(R.encoded(base)),'023_candidate_sha256':R.sha(R.encoded(old)),'024_candidate_sha256':R.sha(R.encoded(c))},'checks':{'original_records_unchanged':True,'twelve_additions_no_supersessions':True,'exact160same_cells':True,'no_coverage_increase':True,'candidate215_canonical195':True,'typed_links_and_reverse_coverage':True,'no_context_coverage':True,'open_tails_unchanged':True,'original_comparison_preserved':True,'canonical_pointers_unchanged':True},'dispositions':{'F01':'REPAIRED: separate8a11 proof occurrence, support edge and reported-authority scopes verified against source.','F04':'REPAIRED_GRANULARITY: explicit shortening-day observation claim; not new overall content.','F06':'REPAIRED: Dimi scope over treaty utterance and both clauses; no invented prior teacher.','F09':'ACCEPTED_WITH_EXPORT_RESTRICTION: source-supported before/after components. Composite retained; exclude composite from independent atomic counts.','F12':'ACCEPTED_WITH_EXPORT_RESTRICTION: source-supported opposing intention components; unnamed collective retained. Composite not a third independent proposition.','F02_F03_F05_F10':'READER_FINDINGS_UNCHANGED; no reader corrections or agreement inferred.','F07_F08_F11':'LIMITATIONS_UNCHANGED: contextual national deixis; event-time assertion versus corrected status; mnemonic not halakhic proof.'},'deduplication_limit':'DISPOSITIONS composition map is correct declarative metadata, not an executed downstream exporter. No general deduplication or task qualification proved. New claims link retained composites; attribution/position inheritance must follow links and scopes rather than assuming each atomic claim has new direct attribution or position rows.','affected_source_reread':['8a:6-11','8a:13-15','8b:4-9','9a:2'],'context_credit':0,'operational_limit':'Original author.py unsupported --verify-only receipt regeneration failure preserved. This separate helper performs direct native replay; no author or submit called.','canonical_writes':False,'admission':False,'ml_eligible':False,'scholarly_certification':False}
b=(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode();f=O/'RECHECK_024.json'
if f.exists():assert f.read_bytes()==b
else:f.write_bytes(b)
print('PASS repair024:',sha(f))
