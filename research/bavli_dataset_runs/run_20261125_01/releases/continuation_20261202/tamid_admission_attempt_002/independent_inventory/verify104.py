exec(open('F:/Sefaria_QA/tamid_admission_20261202/independent_inventory/verify_v2.py',encoding='utf-8-sig').read().split('res=dict(')[0])
cp=p/'candidate104';m=read(cp/'MANIFEST.json');assert sha(cp/'MANIFEST.json')=='d30b50bad4f72f620e866e1ad2cafde360a072260425fd55c35693c287102615'
for x in m['files']:assert sha(p/x['path'])==x['sha256'] and (p/x['path']).stat().st_size==x['bytes']
cov={(x['segment_id'],x['layer']):x for x in s['coverage']};orig={}
for h in s['proposals']:
 prop=read(p/'evidence/native_proposals'/(h+'.json'))
 for cell in prop['coverage']:orig[cell['segment_id'],cell['layer']]=(h,prop)
expected={(x['segment_id'],x['layer']) for x in b['cells'] if 'BATCH_EVIDENCE' in x['inventory_class']};seen=set();features=set();recons=0;obs_count=0
for f in (cp/'observations').glob('*.json'):
 x=read(f);key=x['segment_id'],x['layer'];seen.add(key);cell=cov[key];h,prop=orig[key];assert x['proposal_sha256']==h and x['coverage_cell_sha256']==digest(cell) and x['snapshot_sha256']==r.sha(r.encoded(s));assert x['observer_id']==prop['execution']['agent_id'];assert x['quote']==ss[key[0]]['text'][x['start']:x['end']];assert x['start']==0 and x['end']==len(ss[key[0]]['text']);assert cell['rationale'].startswith(x['observed_features'][0]);features.add(x['observed_features'][0]);assert x['new_source_credit']==x['new_comparison_credit']==0
 for z in x['observations']:
  obs_count+=1
  for e in z['source_spans']:assert e['segment_id']==key[0] and ss[key[0]]['text'][e['start']:e['end']]==e['quote']
  for k,hsh in z['record_hashes'].items():assert digest(active[k])==hsh and any(e['segment_id']==key[0] for e in active[k]['evidence'])
  if 'original_native_cell' in z:
   layer=z['observation_id'].split(':')[-1];native=cov[key[0],layer];ref=z['original_native_cell'];assert ref['proposal']['sha256']==orig[key[0],layer][0] and ref['coverage_cell_sha256']==digest(native);assert z['assessment']==native['rationale'];assert z['original_extraction_result']==native['extraction_result'];assert set(z['record_hashes'])==set(native['record_ids']);assert (z['disposition']=='represented')==bool(native['record_ids'])
  else:
   assert z['disposition']=='retained_uncertainty';rid=z['observation_id'].split(':',1)[1];assert z['assessment']=='Preserved native uncertainty: '+'; '.join(active[rid]['uncertainty']);assert 'native:'+rid in z['finding_ids']
 if key[1]=='reconciliation':
  recons+=1;assert set(x['checked_layers'])=={'structure','utterances','claims','attributions','questions','positions','edges'};inventory={k:digest(v) for k,v in active.items() if any(e['segment_id']==key[0] for e in v['evidence'])};assert x['checked_record_hashes']==inventory and set(cell['record_ids'])==set(inventory)
assert seen==expected and len(seen)==104 and recons==37 and len(features)==36
old=read(p/'evidence/omission_pass_partial.json');combo=read(cp/'omission_pass_162_candidate.json');assert len(combo['cells'])==162
for x in old['cells']:assert x in combo['cells']
res=dict(status='PASS_FAITHFUL_NATIVE_OBSERVATION_ADAPTATION_CANDIDATE',manifest_sha256=sha(cp/'MANIFEST.json'),cells=104,reconciliation_inventories=37,source_coordinate_features=37,distinct_native_feature_strings=36,structured_observations_checked=obs_count,prior58_unchanged=True,remaining_adapter_cells_if_adopted=304,scope='All native assessments copied exactly from latest native coverage; original execution observer retained; exact source spans/proposal/cell/record hashes verified. Retained uncertainty text copied from current record. Adequate as producer-authored original pass evidence transcription, not fresh independent source judgment.',qualifications=['Existing152 comparison and202 applicability stay separate.','No authority inventory extension or actual gate reevaluation performed.','Actual001 and421 baseline preserved; provenance/chronology requirements remain.'],new_source_credit=0,new_comparison_credit=0,admission=False)
out=p/'independent_inventory/CANDIDATE104_VERIFICATION.json';assert not out.exists();out.write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(res);print(sha(out))

