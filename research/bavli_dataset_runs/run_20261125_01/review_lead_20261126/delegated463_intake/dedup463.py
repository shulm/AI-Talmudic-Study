import pathlib,json,hashlib,datetime
O=pathlib.Path(__file__).parent;R=O.parent;pins={}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rd(p):
 pins[str(p)]=sha(p);return json.loads(p.read_text(encoding='utf-8-sig'))
def save(n,x):
 with (O/n).open('x',encoding='utf-8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
original_manifest=sha(O/'manifest.json')
recipe=R/'delegated453_intake/audit.py';pins[str(recipe)]=sha(recipe)
m=rd(R/'delegated453_intake/MANIFEST.json')
for n,h in m['files'].items():assert sha(R/'delegated453_intake'/n)==h
old=rd(R/'delegated267_progress/progress.json');sh={t['tractate']:t['source_pin']['sha256'] for t in old['tractates']};union={(t['source_pin']['sha256'],ref) for t in old['tractates'] for ref in t['comparison_refs']}
for n in [268,272,290,293,306,314,324,332,339,344,354,360,368,392,393,403,408,412,413,416,434,442,439]:
 for ref in rd(R/f'delegated{n}_intake/audit.json')['new_comparison_coordinates']:
  tractate=next(t for t in sh if ref.startswith(t+' '));union.add((sh[tractate],ref))
assert len(union)==1921
a453=rd(R/'delegated453_intake/audit.json');bb=a453['new_comparison_coordinates'];assert len(bb)==20 and all((sh['Bava Batra'],ref) not in union for ref in bb)
union.update((sh['Bava Batra'],ref) for ref in bb);assert len(union)==1941
neutral=rd(pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_taanit_next20c_20261203/neutral_job.json'));assert neutral['source']['sha256']==sh['Taanit']
core=neutral['core_refs'];assert len(core)==len(set(core))==20
overlap=[ref for ref in core if (sh['Taanit'],ref) in union];new=[ref for ref in core if (sh['Taanit'],ref) not in union]
union.update((sh['Taanit'],ref) for ref in new)
save('dedup_audit.json',dict(kind='ADDITIVE_INTAKE463_GLOBAL_COMPARISON_DEDUP',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),original_intake_manifest_unchanged=original_manifest,recipe='453 audit source-keyed union:267 inventory plus listed intake coordinates→1921;453BB20→1941',baseline_mapped=1941,historical_unmapped=6,baseline_reported=1947,source_sha256=sh['Taanit'],core_refs=core,duplicate_comparison_coordinates=overlap,new_comparison_coordinates=new,recommended_unique_comparison_effort=len(new),recommended_mapped_union=len(union),recommended_reported_union=len(union)+6,source_total_unchanged=3056,source_credit=0,context_credit=0,credit_awarded_here=0,canonical_writes=0,admission=False,semantic_rerun=False,native_rerun=False,qualification='Recommendation only after source-keyed global deduplication. Historical six unmapped entries stay separate and are not mapped or recredited. Bounded technical comparison effort is not semantic accuracy or admission.'))
save('dedup_inputhashes.json',pins)
assert sha(O/'manifest.json')==original_manifest
save('dedup_manifest.json',dict(artifact_kind='ADDITIVE_DEDUP463_NO_AWARD',original_manifest_sha256=original_manifest,files={n:sha(O/n) for n in ['dedup463.py','dedup_audit.json','dedup_inputhashes.json']}))
print(json.dumps(dict(baseline=1941,new=len(new),duplicates=overlap,recommended_mapped=len(union),recommended_reported=len(union)+6,manifest_sha256=sha(O/'dedup_manifest.json'))))
