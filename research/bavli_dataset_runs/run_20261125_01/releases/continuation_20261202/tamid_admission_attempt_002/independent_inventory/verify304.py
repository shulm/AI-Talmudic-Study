exec(open('F:/Sefaria_QA/tamid_admission_20261202/independent_inventory/verify_v2.py',encoding='utf-8-sig').read().split('res=dict(')[0])
cp=p/'candidate304';m=read(cp/'MANIFEST.json');assert sha(cp/'MANIFEST.json')=='fbb051b4bf93084311fe575fd3f0b4295b39d8f1f1c849b9ef71ab57f450e9df'
for x in m['files']:assert sha(p/x['path'])==x['sha256'] and (p/x['path']).stat().st_size==x['bytes']
cov={(x['segment_id'],x['layer']):x for x in s['coverage']};orig={}
for h in s['proposals']:
 prop=read(p/'evidence/native_proposals'/(h+'.json'))
 for cell in prop['coverage']:orig[cell['segment_id'],cell['layer']]=(h,prop)
expected={(x['segment_id'],x['layer']) for x in b['cells'] if 'PER_REF_EVIDENCE' in x['inventory_class']};seen=set();features=set();recons=0;obs_count=0;supplements=[]
for f in (cp/'observations').glob('*.json'):
 x=read(f);key=x['segment_id'],x['layer'];seen.add(key);cell=cov[key];h,prop=orig[key];assert x['proposal_sha256']==h and x['coverage_cell_sha256']==digest(cell) and x['snapshot_sha256']==r.sha(r.encoded(s));assert x['observer_id']==prop['execution']['agent_id'];assert x['quote']==ss[key[0]]['text'][x['start']:x['end']];assert x['start']==0 and x['end']==len(ss[key[0]]['text']);assert cell['rationale'].startswith(x['observed_features'][0]);features.add(x['observed_features'][0]);assert x['new_source_credit']==x['new_comparison_credit']==0
 for z in x['observations']:
  obs_count+=1
  for e in z['source_spans']:assert e['segment_id']==key[0] and ss[key[0]]['text'][e['start']:e['end']]==e['quote']
  for k,hsh in z['record_hashes'].items():assert digest(active[k])==hsh and any(e['segment_id']==key[0] for e in active[k]['evidence'])
  if 'original_native_cell' in z:
   layer=z['observation_id'].split(':')[-1];native=cov[key[0],layer];ref=z['original_native_cell'];assert ref['proposal']['sha256']==orig[key[0],layer][0] and ref['coverage_cell_sha256']==digest(native);assert z['assessment']==native['rationale'];assert z['original_extraction_result']==native['extraction_result'];assert set(z['record_hashes'])==set(native['record_ids']);assert (z['disposition']=='represented')==bool(native['record_ids'])
  elif 'original_semantic_receipt' in z:
   ref=z['original_semantic_receipt'];assert sha(p/ref['path'])==ref['sha256'];decision=next(t for t in read(p/ref['path'])['decisions'] if t['issue']==z['finding_ids'][0]);assert z['assessment']==decision['assessment'];assert z['disposition']=='corrected_in_snapshot';assert all(k.startswith('tam177.repair.') for k in z['record_hashes']);supplements.append(dict(segment_id=key[0],finding=z['finding_ids'][0],records=list(z['record_hashes'])))
  else:
   assert z['disposition']=='retained_uncertainty';rid=z['observation_id'].split(':',1)[1];assert z['assessment']=='Preserved native uncertainty: '+'; '.join(active[rid]['uncertainty']);assert 'native:'+rid in z['finding_ids']
 if key[1]=='reconciliation':
  recons+=1;assert set(x['checked_layers'])=={'structure','utterances','claims','attributions','questions','positions','edges'};inventory={k:digest(v) for k,v in active.items() if any(e['segment_id']==key[0] for e in v['evidence'])};assert x['checked_record_hashes']==inventory;assert set().union(*(set(z['record_hashes']) for z in x['observations']))==set(inventory)
assert seen==expected and len(seen)==304 and recons==140 and len(supplements)==6
old=read(p/'candidate104/omission_pass_162_candidate.json');combo=read(cp/'omission_pass_466_candidate.json');assert len(combo['cells'])==466
for x in old['cells']:assert x in combo['cells']
res=dict(status='PASS_FAITHFUL_NATIVE_OBSERVATION_ADAPTATION_CANDIDATE',manifest_sha256=sha(cp/'MANIFEST.json'),cells=304,reconciliation_inventories=140,source_coordinate_features=140,distinct_native_feature_strings=len(features),dual_provenance_supplements=supplements,structured_observations_checked=obs_count,prior162_unchanged=True,remaining_adapter_cells_if_adopted=0,scope='All native assessments copied exactly from latest native coverage; original execution observer retained; exact source spans/proposal/cell/record hashes verified. Retained uncertainty text copied from current record. Adequate as producer-authored original pass evidence transcription, not fresh independent source judgment.',qualifications=['Existing174/177 comparisons and202 applicability stay separate.','No authority inventory extension or actual gate reevaluation performed.','Actual001 and421 baseline preserved; provenance/chronology requirements remain.'],new_source_credit=0,new_comparison_credit=0,admission=False)
out=p/'independent_inventory/CANDIDATE304_VERIFICATION.json';assert not out.exists();out.write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(res);print(sha(out))

