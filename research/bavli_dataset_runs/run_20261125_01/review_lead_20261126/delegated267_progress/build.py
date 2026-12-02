"""Additive progress inventory through delivery050; no reading or semantic review."""
from pathlib import Path
import json,hashlib,re
R=Path(__file__).resolve().parent.parent
D=Path(__file__).resolve().parent
seen={}; checks=[]
def sha(b): return hashlib.sha256(b).hexdigest()
def check(label,ok):
    assert ok,label
    checks.append(label)
def read(name,pin=None):
    p=Path(name); p=p if p.is_absolute() else R/p
    check('excluded active directory '+str(p),not any(x in str(p) for x in ['delegated262_intake','delegated263_comparison','delegated265_comparison','delegated258_actual']))
    b=p.read_bytes(); h=sha(b)
    rel=p.relative_to(R).as_posix() if p.is_relative_to(R) else None
    expected=pin or frozen.get(rel,{}).get('sha256')
    if expected: check('pin '+str(p),h==expected)
    seen[str(p)]={'sha256':h,'bytes':len(b),'expected_sha256':expected,'delivery050_binding':rel in frozen if rel else False}
    return json.loads(b.decode('utf-8-sig'))
frozen={}
delivery=read('DELIVERY_MANIFEST_050.json')
frozen={x['path']:x for x in delivery['files']}
baseline=read('delegated199/audit.json','a80fe6096c1b51c00c00b91f20a5420873ccb0797ab107de20131b44d74acb24')
read('delegated199/hash_manifest.json','2d1d22fed555bb747128b7fef1a242b3d6361087ffb70729898d1e2ee6a18e9d')
read('COORDINATE_AUDIT_INTAKE_201.json')
authority=read('REVIEW_CHECKPOINT_266.json'); read('PROGRESS_INTAKE_264.json')
rows={x['tractate']:x for x in baseline['tractates']}
source={t:set(x['source_refs']) for t,x in rows.items()}
comparison={t:set(x['comparison_refs']) for t,x in rows.items()}
events=[]
def pins(d,p=''):
    out={}
    if isinstance(d,dict):
        for k,v in d.items():
            if isinstance(v,str) and re.fullmatch('[0-9a-f]{64}',v):out[p+k]=v
            elif isinstance(v,(dict,list)):out.update(pins(v,p+k+'.'))
    elif isinstance(d,list):
        for i,v in enumerate(d):out.update(pins(v,p+str(i)+'.'))
    return out
def add(kind,root,artifact,rr,expected_increment,selection='targeted_source_first_continuation_not_new_probability_draw'):
    accepted=read(root); detail=read(artifact)
    rr=set(rr); ts={x.rsplit(' ',1)[0] for x in rr}; check('single tractate '+artifact,len(ts)==1)
    tract=ts.pop(); target=source[tract] if kind=='source' else comparison[tract]
    overlap=target&rr; new=rr-target
    check('expected unique increment '+root+' '+tract,len(new)==expected_increment)
    target.update(rr)
    events.append({'kind':kind,'tractate':tract,'root_acceptance':root,'coordinate_artifact':artifact,'selection_cohort':selection,'explicit_core_refs':sorted(rr),'prior_overlap_refs':sorted(overlap),'new_unique_refs':sorted(new),'new_unique_count':len(new),'version_pins':pins(accepted)|{'technical_receipt.'+k:v for k,v in pins(detail).items()},'verification_scope':'Exact artifact hash and explicit coordinate union checked here; source/semantic/graph/replay findings remain attributed to original reader/comparator/intake.'})
q=read('HORAYOT204_READING_INTAKE_210.json')
add('source','HORAYOT204_READING_INTAKE_210.json','HORAYOT204_READING_INTAKE_210.json',q['core_refs'],20)
for q in read('delegated238_intake/RECEIPT.json')['readings']:
    add('source','SOURCE_CREDIT_INTAKE_242.json','delegated238_intake/RECEIPT.json',q['core_refs'],q['source_credit_recommended'])
for q in read('delegated261_intake/audit.json')['readings']:
    add('source','PROGRESS_INTAKE_264.json','delegated261_intake/audit.json',q['core_refs'],q['recommended_unique_source_increment'])
add('comparison','TAMID203_COMPARISON_INTAKE_215.json','delegated203/scope.json',read('delegated203/scope.json')['core_refs'],30,'original_frozen_plan_initial30')
for root,artifact,key in [
 ('SCOPED_INTAKE_224.json','delegated223_intake/RECEIPT.json','new20_refs'),
 ('SOTAH_COMPARISON_INTAKE_244.json','delegated241_intake/RECEIPT.json','new_comparison_refs'),
 ('COMPARISON_REPAIR_INTAKE_249.json','delegated246_intake/audit.json','exact_new_comparison_refs'),
 ('COMPARISON_REPAIR_INTAKE_254.json','delegated250_intake/audit.json','new_comparison_coordinates')]:
    add('comparison',root,artifact,read(artifact)[key],20)
# Capture exact input manifests named by accepted intakes, but do not execute
# their programs or revisit semantic annotations. Delivery050 verifies these bytes.
for p in ['delegated238_intake/HASH_MANIFEST.json','delegated261_intake/MANIFEST.json','delegated261_intake/INPUT_HASHES.json','delegated223_intake/HASH_MANIFEST.json','delegated241_intake/HASH_MANIFEST.json','delegated246_intake/MANIFEST.json','delegated246_intake/INPUT_HASHES.json','delegated250_intake/MANIFEST.json','delegated250_intake/INPUT_HASHES.json','delegated203/MANIFEST.json','delegated203/VERDICT.json']:
    read(p)
outrows=[]; catalog={}
for tract,b in rows.items():
    plan=read(b['frozen_plan_pin']['path'],b['frozen_plan_pin']['sha256'])
    check('domain plan pin '+tract,plan['plan_sha256']==b['domain_separated_plan_sha256'])
    pp=set(); ep=set(); pc={}
    for block in plan['review_blocks']:
        for sp in block['spans']:
            ref=sp['ref']; pc[ref]=dict(sp,source_sha256=b['source_pin']['sha256'])
            if 'probability_sample' in block['roles']:pp.add(ref)
            if set(block['roles'])&{'opening_check','closing_check'}:ep.add(ref)
    planrefs=pp|ep; check('baseline exact plan '+tract,planrefs=={x['ref'] for x in b['plan_coordinates']})
    catalog.update(pc)
    def counts(ss):return {'union':len(ss),'probability_membership':len(ss&pp),'endpoint_membership':len(ss&ep),'probability_endpoint_overlap':len(ss&pp&ep),'original_plan_union':len(ss&planrefs),'outside_original_plan':len(ss-planrefs)}
    sr=source[tract]; cr=comparison[tract]
    check('comparisons subset source '+tract,cr<=sr)
    outrows.append({'tractate':tract,'job_id':b['job_id'],'source_pin':b['source_pin'],'frozen_plan_pin':b['frozen_plan_pin'],'domain_separated_plan_sha256':b['domain_separated_plan_sha256'],'planned':counts(planrefs),'source':counts(sr),'mapped_comparison':counts(cr),'source_refs':sorted(sr),'comparison_refs':sorted(cr),'source_original_plan_refs':sorted(sr&planrefs),'source_outside_plan_refs':sorted(sr-planrefs),'comparison_original_plan_refs':sorted(cr&planrefs),'comparison_outside_plan_refs':sorted(cr-planrefs),'remaining_planned_source_refs':sorted(planrefs-sr),'planned_not_in_mapped_comparison_refs':sorted(planrefs-cr),'planned_source_read_but_not_mapped_compared_refs':sorted((sr&planrefs)-cr),'unmapped_reported_comparison_credit':6 if tract=='Berakhot' else 0,'comparison_remainder_qualification':'Mapping difference, not authoritative outstanding count' if tract=='Berakhot' else 'Historical coordinate comparison remainder, not current-version adequacy','probability_refs':sorted(pp),'endpoint_refs':sorted(ep),'full_tractate_admission':False})
# Mechanical metadata resolution for newly accepted cores. No source text copied,
# interpreted or awarded credit by this inventory.
newrefs={ref for e in events for ref in e['explicit_core_refs']}
newcoords={}
for tract in {ref.rsplit(' ',1)[0] for ref in newrefs}:
    pin=rows[tract]['source_pin']; raw=read(pin['path'],pin['sha256'])['text']
    for ref in sorted(x for x in newrefs if x.rsplit(' ',1)[0]==tract):
        m=re.fullmatch(re.escape(tract)+r' (\d+)([ab]):(\d+)',ref); check('exact ref syntax '+ref,m is not None)
        pi=2*(int(m[1])-1)+(m[2]=='b'); si=int(m[3])-1; txt=raw[pi][si]
        co={'ref':ref,'source_sha256':pin['sha256'],'page_index':pi,'segment_index':si,'offsets_codepoints':[0,len(txt)],'span_sha256_utf8':sha(txt.encode())}
        check('nonempty accepted coordinate '+ref,bool(txt))
        if ref in catalog:check('planned source span '+ref,all(co[k]==catalog[ref][k] for k in co))
        newcoords[ref]=co
totals={k:{c:sum(x[k][c] for x in outrows) for c in outrows[0][k]} for k in ['planned','source','mapped_comparison']}
check('37 names retained',set(rows)=={x['tractate'] for x in outrows} and len(outrows)==37)
check('source exact2616',totals['source']['union']==authority['source_reading_union']==2616)
check('source plan2263/outside353',totals['source']['original_plan_union']==2263 and totals['source']['outside_original_plan']==353)
check('mapped comparison1461/reported1467',totals['mapped_comparison']['union']==1461 and authority['comparisons_reported_accepted']==1467)
check('source increment111',sum(e['new_unique_count'] for e in events if e['kind']=='source')==111)
check('comparison increment110 without184 double count',sum(e['new_unique_count'] for e in events if e['kind']=='comparison')==110)
result={'artifact_kind':'delegated267_all37_progress_inventory_through_delivery050','status':'COMPLETE_PROGRESS_INVENTORY_WITH_PRESERVED_SIX_UNMAPPED_COMPARISON_CREDITS','basis':'Frozen199 plus explicitly root-accepted intakes through264/266 in delivery050. No changes to authority.','authority':'REVIEW_CHECKPOINT_266.json','baseline_pin':seen[str(R/'delegated199/audit.json')],'delivery050_pin':seen[str(R/'DELIVERY_MANIFEST_050.json')],'totals':totals,'reported_accepted_comparison_total':1467,'unmapped_accepted_comparison_credits':baseline['unresolved'],'tractates':outrows,'new_accepted_events':events,'planned_coordinate_catalog':catalog,'new_event_coordinate_catalog':newcoords,'input_hash_provenance':seen,'baseline_provenance':'Original199 event-level accepted provenance retained unchanged in hash-bound baseline; not re-certified by267.','verified_here':['Used frozen-file hashes against delivery050 or explicit original pins','Explicit per-tractate ref unions, overlaps, increments and plan memberships','Original37 frozen-plan hashes and domain pins','Mechanical source coordinate/hash metadata for later event cores'],'attributed_not_repeated':['Reader source-only and semantic claims','Original graph and coverage-validation findings','Comparator semantic judgments, production replay and correction applicability','Historical blindness and exposure declarations'],'exclusions':['delegated263_comparison','delegated265_comparison','delegated262_intake','delegated258_actual','Context-only annotations','Repair and promotion events with zero coordinate credit','184 re-addition: already included in baseline199'],'new_credit_awarded_here':0,'new_semantic_review':False,'full_tractates_admitted':0,'eligibility_change':False,'human_certification':False}
def save(n,d): (D/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
save('progress.json',result)
save('validation.json',{'status':'PASS','checks':len(checks),'failures':[],'verified':result['verified_here'],'not_repeated':result['attributed_not_repeated']})
lines=['# All37 review progress through frozen delivery050','', 'Coordinate inventory only. Source2616 =2263 original-plan +353 outside. Explicitly mapped comparison1461; reported accepted1467 includes six still-unmapped Berakhot credits. No new review credit, admission, eligibility or certification.','', 'Probability and endpoint columns describe membership in the original frozen plan, including targeted selections that happen to intersect it; they are not fresh probability draws. Historical comparisons do not establish current-version adequacy.','', '| Tractate | Planned | Source | Source in plan | Outside | Planned source remaining | Mapped comparisons | Compared in plan | Plan absent mapped comparison |','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
for x in outrows:lines.append('| '+x['tractate']+' | '+' | '.join(str(v) for v in [x['planned']['union'],x['source']['union'],x['source']['original_plan_union'],x['source']['outside_original_plan'],len(x['remaining_planned_source_refs']),x['mapped_comparison']['union'],x['mapped_comparison']['original_plan_union'],len(x['planned_not_in_mapped_comparison_refs'])])+' |')
lines+=['','Exact refs and coordinates/pins are in progress.json. Remaining planned source scope totals10170. The comparison mapping difference includes the unresolved six Berakhot credits and must not be labeled an exact authoritative outstanding-work count. Source totals include historically attributed lane-declared readings retained by root; this inventory does not independently certify them.','','Later source events add111 unique refs:210 adds20;242/238 adds51 after nine Sotah overlaps;264/261 adds40. Later comparison events add110:215 adds30;224,244,249,254 add20 each. Horayot184 is already in baseline199 and is not added again. Active263/265 outputs were not inspected or counted.','','Resume with the per-tractate remaining_planned_source_refs and hash-bound original plans; dispatch any new reading only under separate authorization. For the six Berakhot comparison credits, preserve delegated199/RESUME.md exact-evidence lookup instructions. Do not manufacture coordinates from ranges, absent claims or producer coverage.','','Run build.py only within this additive directory; it writes progress.json, validation.json and REPORT.md here. Original199, deliveries and root authorities remain unchanged.']
(D/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps(totals));print('checks',len(checks))
