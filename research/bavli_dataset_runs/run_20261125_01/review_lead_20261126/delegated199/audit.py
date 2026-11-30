"""Read-only coordinate accounting; writes only delegated199 outputs. No semantic credit."""
import json, hashlib, re
from pathlib import Path
R=Path(__file__).resolve().parent.parent
OUT=Path(__file__).resolve().parent
provenance={}; issues=[]; events=[]
def path(p):
    p=Path(p)
    if p.is_absolute(): return p
    if str(p).startswith('research'): return Path.cwd()/p
    return R/p
def read(p, expected=None):
    p=path(p); b=p.read_bytes(); h=hashlib.sha256(b).hexdigest()
    provenance.setdefault(str(p),{'sha256':h})
    assert provenance[str(p)]['sha256']==h,('Input changed during audit',str(p))
    if expected:
        provenance[str(p)]['accepted_expected_sha256']=expected
        if h!=expected: raise ValueError('Hash mismatch '+str(p))
    return json.loads(b.decode('utf-8-sig'))
def bindings(d):
    if isinstance(d,dict):
        for pk,hk in [('path','sha256'),('reading_path','reading_sha256'),('comparison_path','comparison_sha256')]:
            if pk in d and hk in d: yield d[pk],d[hk]
        for v in d.values(): yield from bindings(v)
    elif isinstance(d,list):
        for v in d: yield from bindings(v)
def ref_lists(d,keys=('core_refs',)):
    if isinstance(d,dict):
        for k,v in d.items():
            if k in keys and isinstance(v,list) and all(isinstance(x,str) for x in v): yield v
            elif isinstance(v,(dict,list)): yield from ref_lists(v,keys)
    elif isinstance(d,list):
        for v in d: yield from ref_lists(v,keys)
def refs(d):
    if isinstance(d,dict) and isinstance(d.get('core_refs'),list): return set(d['core_refs'])
    return set().union(*list(ref_lists(d)))
def add(kind,receipt,artifact=None,expected=None,explicit=None,scope=None,provenance_class='root_direct'):
    rec=read(receipt)
    d=read(artifact,expected) if artifact else rec
    rr=set(explicit) if explicit is not None else refs(d)
    if not rr and not scope:
        for bp,bh in bindings(d):
            if 'jobs' in str(bp):
                jd=read(bp,bh); rr=refs(jd)
                if rr: scope=bp; break
    if scope: rr=refs(read(scope))
    assert rr, (receipt,artifact,'empty refs')
    selection=d.get('cohort',rec.get('cohort','original_plan_or_declared_core_scope')) if isinstance(d,dict) else 'declared_core_scope'
    if scope: selection=read(scope).get('cohort',selection)
    events.append(dict(kind=kind,acceptance_receipt=str(path(receipt)),artifact=str(path(artifact or receipt)),scope_artifact=str(path(scope)) if scope else None,provenance_class=provenance_class,selection_cohort=selection,refs=sorted(rr)))
inventory=read('inventory.json'); plans={}; source={}
for job in inventory['jobs']:
    p=read(job['frozen_plan']['path'],job['frozen_plan']['sha256'])
    assert p['plan_sha256']==job['plan_sha256']
    prob=set(); end=set(); coords={}
    for block in p['review_blocks']:
        for sp in block['spans']:
            ref=sp['ref']; coords[ref]=sp
            if 'probability_sample' in block['roles']: prob.add(ref)
            if {'opening_check','closing_check'} & set(block['roles']): end.add(ref)
    plans[job['tractate']]=dict(job=job,prob=prob,end=end,coords=coords)
    source[job['tractate']]=job['source']['sha256']
# Initial all37 direct cores, and the explicitly accepted inherited cohorts.
for item in read('ALL37_READING_VALIDATION_007.json')['readings']:
    add('source','ALL37_READING_VALIDATION_007.json',item['path'],item['sha256'])
for receipt in ['inherited/L02_receipt_001.json','comparisons/l06_continuation002_integrity_receipt.json']:
    for item in read(receipt)['readings']:
        add('source',receipt,item['path'],item['sha256'],explicit=item['core_refs'],provenance_class='lane_declared')
        events[-1]['selection_cohort']=item.get('declared_cohort','original_plan_or_declared_core_scope')
receipt='comparisons/rosh_hashanah_external_reading_receipt.json'
for item in read(receipt)['artifacts']:
    add('source',receipt,item['path'],item['sha256'],provenance_class='lane_declared')
for receipt in ['VALIDATION_CHECKPOINT_014.json','VALIDATION_CHECKPOINT_022.json']:
    for item in read(receipt)['readings']:
        add('source',receipt,item['reading_path'],item['reading_sha256'])
for receipt in ['MOED_KATAN_BATCH005_VALIDATION.json','MOED_KATAN_SUPPLEMENT002_VALIDATION.json','NIDDAH_SUPPLEMENT002_VALIDATION.json']:
    item=read(receipt)
    add('source',receipt,item['reading_path'],item['reading_sha256'])
# Source-only delegated020 accepted by reconciliation036 at explicitly named block coordinates.
for row in read('REVIEW_RECONCILIATION_036.json')['rows']:
    job='bavli_'+row['tractate_slug']; p=read('frozen_plans/'+job+'.json')
    rr=[s['ref'] for b in p['review_blocks'] if b['block_id'] in row['block_ids'] for s in b['spans']]
    add('source','REVIEW_RECONCILIATION_036.json',explicit=rr,provenance_class='lane_declared')
# Effective source packages accepted before checkpoint194. Core lists are never inferred from annotation coverage.
source_intakes=['BB037_READING_INTAKE_046.json','MK047_READING_INTAKE_057.json','TA055_READING_INTAKE_062.json','ND081_READING_INTAKE_085.json','TA101_READING_INTAKE_105.json','ND118_READING_INTAKE_121.json','MA136_READING_INTAKE_138.json','TAMID145_READING_INTAKE_151.json','TAMID162_READING_INTAKE_173.json','TAMID161_READING_INTAKE_175.json','HORAYOT179_READING_INTAKE_183.json']
for receipt in source_intakes:
    d=read(receipt); pin=d.get('effective_reading_sha256',d.get('reading_sha256'))
    bb=list(bindings(d)); candidates=[(p,h) for p,h in bb if h==pin] if pin else []
    if not candidates:
        candidates=[(p,h) for p,h in bb if Path(p).name in ['taanit_delegated055.json','reading.json']]
    if not candidates:
        issues.append({'receipt':receipt,'issue':'effective reading binding not mapped'}); continue
    p,h=candidates[0]; rd=read(p,h); rr=refs(rd); scope=None
    explicit_jobs={'ND081_READING_INTAKE_085.json':'jobs/bavli_nedarim_delegated081.json','ND118_READING_INTAKE_121.json':'jobs/bavli_nedarim_delegated118.json','HORAYOT179_READING_INTAKE_183.json':'jobs/bavli_horayot_targeted179.json'}
    if receipt in explicit_jobs:
        scope=explicit_jobs[receipt]; rr=refs(read(scope))
    if not rr:
        # Bind exposure core scope within the same accepted capture/intake only.
        for ep,eh in bb:
            if 'exposure' in Path(ep).name and Path(ep).suffix=='.json':
                ed=read(ep,eh)
                if ed.get('core_refs'): rr=set(ed['core_refs']); scope=ep; break
    if not rr:
        for bp,bh in bindings(rd):
            if 'jobs' in str(bp):
                jd=read(bp,bh); rr=refs(jd); scope=bp; break
    if not rr:
        issues.append({'receipt':receipt,'artifact':p,'issue':'accepted reading core scope unmapped'}); continue
    add('source',receipt,p,h,explicit=rr,provenance_class='lane_declared' if receipt[:2] in ['BB','MK','TA','ND'] and not receipt.startswith('TAMID') else 'root_direct')
    events[-1]['scope_artifact']=str(path(scope)) if scope else None
    if scope: events[-1]['selection_cohort']=read(scope).get('cohort',events[-1]['selection_cohort'])
# 171 accepts exact frozen167 reading; job specifies only the20 targeted cores.
add('source','SANHEDRIN167_READING_INTAKE_171.json','delegated167/reading.json',read('SANHEDRIN167_READING_INTAKE_171.json')['reading_sha256'],scope='jobs/bavli_sanhedrin_targeted167.json')

# Explicit comparison scopes; only completed accepted events, never pending queues.
for row in read('COMPARISON_CHECKPOINT_008.json')['jobs']:
    if row['compared_core_refs']:
        add('comparison','COMPARISON_CHECKPOINT_008.json',row['comparison_path'],row['comparison_sha256'],explicit=row['compared_core_refs'])

def comp_refs(d):
    for k in ['compared_core_refs','core_refs_compared','compared_completed_core_refs','core_refs']:
        if isinstance(d,dict) and isinstance(d.get(k),list): return set(d[k])
    for k in ['scope','layer_matrix']:
        if k in d:
            rr=comp_refs(d[k])
            if rr: return rr
    if 'groups' in d: return set().union(*(set(g['core_refs']) for g in d['groups']))
    if 'cohorts' in d:
        return set().union(*(refs(v) for v in d['cohorts'].values() if isinstance(v,dict)))
    return set()
# Early accepted comparisons predating checkpoint008. Verdicts bind exact bytes.
early=['bava_kamma_batch001','bava_metzia_batch001','rosh_hashanah_batch001','taanit_batch001','chullin_batch001','zevachim_batch001','bava_batra_batch001','shabbat_batch001','yevamot_batch001','ketubot_batch001','eruvin_batch001']
for stem in early:
    choices=list((R/'verdicts').glob(stem+'*.json'))
    matching=[]
    for vp in choices:
        vd=read(vp)
        for bp,bh in bindings(vd):
            if Path(bp).parent.name=='comparisons' and Path(bp).suffix=='.json' and 'correction' not in str(bp): matching.append((vp,bp,bh))
    if not matching:
        # Some v2 verdicts store the comparison as a named binding.
        issues.append({'comparison':stem,'issue':'early verdict comparison binding not mapped'}); continue
    vp,bp,bh=matching[0]; cd=read(bp,bh); rr=comp_refs(cd)
    if rr: add('comparison',vp,bp,bh,explicit=rr)
    else: issues.append({'comparison':stem,'issue':'explicit completed core coordinates not mapped'})

# Two early ten-endpoint comparisons contain per-claim exact evidence coordinates.
for stem in ['pesachim','yoma']:
    vp='verdicts/'+stem+'_batch001_v2_verdict.json'; vd=read(vp)
    bp='comparisons/'+stem+'_batch001_exact_version.json'
    bh=next((h for p,h in bindings(vd) if path(p)==path(bp)),None)
    cd=read(bp,bh)
    # Both receipts explicitly state all10 independent endpoint cores compared,
    # and zero probability cores. Resolve those declared role coordinates.
    reading=read('readings/'+stem+'_batch001.json')
    tract=reading['tractate']; rr=refs(reading)&plans[tract]['end']
    assert len(rr)==cd['denominators']['compared_completed_cores']==cd['denominators']['compared_endpoint']==10
    assert cd['denominators']['compared_probability']==0
    add('comparison',vp,bp,bh,explicit=rr)
# Berakhot claim-level positive mappings identify18 of24 reported compared coordinates.
vp='verdicts/berakhot_03622eb5.json'; vd=read(vp)
cd=read(vd['comparison_path'],vd['comparison_sha256'])
rr={e['ref'] for c in cd['claim_comparison'] if not c['comparison'].startswith('not_yet_processed') for e in c['independent_claim']['evidence']}
add('comparison',vp,vd['comparison_path'],vd['comparison_sha256'],explicit=rr)
if len(rr)!=cd['coverage']['compared_core_segments']:
    issues.append({'tractate':'Berakhot','reported_compared':cd['coverage']['compared_core_segments'],'positive_claim_ref_mappings':len(rr),'unmapped_credit_count':cd['coverage']['compared_core_segments']-len(rr),'issue':'Claim comparison does not enumerate every reported compared segment. No absent reference or layer classification inferred; remaining six require explicit completed-coordinate receipt.'})

for receipt in ['REVIEW_CHECKPOINT_016.json','REVIEW_CHECKPOINT_024.json']:
    for item in read(receipt)['comparisons']:
        cd=read(item['path'],item['sha256']); rr=comp_refs(cd)
        assert rr,item['path']
        add('comparison',receipt,item['path'],item['sha256'],explicit=rr)
for receipt,bp in [('REVIEW_CHECKPOINT_009.json','comparisons/niddah_supplement002_exact_version.json'),('REVIEW_CHECKPOINT_012.json','comparisons/moed_katan_supplement002_exact_version.json')]:
    cd=read(bp); add('comparison',receipt,bp,explicit=comp_refs(cd))

# Later receipts explicitly accept the entire bounded source-core cohort, never context.
comparison_source_pairs=[
('BB037_COMPARISON_INTAKE_049.json','BB037_READING_INTAKE_046.json'),
('MK054_COMPARISON_INTAKE_064.json','MK047_READING_INTAKE_057.json'),
('TA062_COMPARISON_INTAKE_070.json','TA055_READING_INTAKE_062.json'),
('ND085_COMPARISON_INTAKE_089.json','ND081_READING_INTAKE_085.json'),
('TA105_COMPARISON_INTAKE_110.json','TA101_READING_INTAKE_105.json'),
('ND121_COMPARISON_INTAKE_125.json','ND118_READING_INTAKE_121.json'),
('MA139_COMPARISON_INTAKE_142.json','MA136_READING_INTAKE_138.json'),
('TAMID152_COMPARISON_INTAKE_154.json','TAMID145_READING_INTAKE_151.json'),
('TAMID177_COMPARISON_INTAKE_181.json','TAMID161_READING_INTAKE_175.json'),
('COMPARISON_INTAKE_182.json','TAMID162_READING_INTAKE_173.json'),
('COMPARISON_INTAKE_182.json','SANHEDRIN167_READING_INTAKE_171.json'),
('COMPLETED_REVIEW_INTAKE_192.json','HORAYOT179_READING_INTAKE_183.json')]
for receipt,sr in comparison_source_pairs:
    se=next(e for e in events if e['kind']=='source' and path(e['acceptance_receipt'])==path(sr))
    add('comparison',receipt,explicit=se['refs'],provenance_class='accepted_delegated_comparison')
    events[-1]['source_event_receipt']=se['acceptance_receipt']
    events[-1]['selection_cohort']=se['selection_cohort']
    # Preserve every declared comparison/snapshot version pin; this is not new replay.
    events[-1]['accepted_version_pins']={k:v for k,v in read(receipt).items() if 'sha256' in k}
    events[-1]['accepted_artifact_bindings']=[{'path':p,'sha256':h} for p,h in bindings(read(receipt))]
for row in read('REVIEW_RECONCILIATION_036.json')['rows']:
    tract=row['tractate_slug'].replace('_',' ').title()
    se=next(e for e in events if e['kind']=='source' and path(e['acceptance_receipt'])==path('REVIEW_RECONCILIATION_036.json') and e['refs'][0].startswith(tract+' '))
    add('comparison','REVIEW_RECONCILIATION_036.json',explicit=se['refs'],provenance_class='accepted_external_comparison')

# Hash only accepted local comparison artifacts, with no executor/replay invocation.
def all_pins(d,prefix=''):
    out={}
    if isinstance(d,dict):
        for k,v in d.items():
            if isinstance(v,str) and re.fullmatch('[0-9a-f]{64}',v): out[prefix+k]=v
            elif isinstance(v,(dict,list)): out.update(all_pins(v,prefix+k+'.'))
    elif isinstance(d,list):
        for i,v in enumerate(d): out.update(all_pins(v,prefix+str(i)+'.'))
    return out
for e in events:
    d=read(e['acceptance_receipt'])
    e['accepted_version_pins']=all_pins(d)
    if e['kind']=='comparison':
        e['comparison_artifact_pins']=all_pins(read(e['artifact']))
    # Verify captures specifically named in the accepted intake; no directory-wide intake.
    for bp,bh in bindings(d):
        pp=path(bp)
        if pp.suffix=='.json' and pp.is_relative_to(R) and ('compar' in pp.name.lower() or 'verdict' in pp.name.lower() or 'exposure' in pp.name.lower() or 'validation_receipt' in pp.name.lower()):
            read(pp,bh)

# Missing explicit pairs are not manufactured. Keep ledger194 authoritative.
read('REVIEW_CHECKPOINT_194.json')
read('COORDINATOR_GATE_AND_PROVENANCE_193.json')
for manifest,pin in [('delegated177/hashes.json',read('TAMID177_COMPARISON_INTAKE_181.json')['manifest_sha256']),*list(read('COMPLETED_REVIEW_INTAKE_192.json')['pins'].items())]:
    md=read(manifest,pin)
    ff=md.get('files',{})
    pairs=list(ff.items()) if isinstance(ff,dict) else [(x['path'],x['sha256']) for x in ff]
    for bp,bh in pairs:
        pp=Path(manifest).parent/bp
        if pp.suffix=='.json': read(pp,bh)

# Source bytes are hashed and coordinate metadata checked only, never copied or
# treated as a new semantic reading. Resolve accepted out-of-plan coordinates.
coordinate_catalog={}
for tract,p in plans.items():
    raw=read(p['job']['source']['path'],p['job']['source']['sha256'])
    text=raw['text']; union=set(p['coords'])
    union.update(ref for e in events for ref in e['refs'] if ref.rsplit(' ',1)[0]==tract)
    for ref in union:
        m=re.fullmatch(re.escape(tract)+r' (\d+)([ab]):(\d+)',ref); assert m,ref
        pi=(int(m[1])-1)*2+(m[2]=='b'); si=int(m[3])-1; s=text[pi][si]
        assert s,ref
        co=dict(ref=ref,source_sha256=p['job']['source']['sha256'],page_index=pi,segment_index=si,offsets_codepoints=[0,len(s)],span_sha256_utf8=hashlib.sha256(s.encode('utf-8')).hexdigest())
        if ref in p['coords']:
            for key in ['page_index','segment_index','offsets_codepoints','span_sha256_utf8']: assert co[key]==p['coords'][ref][key],(ref,key)
        coordinate_catalog[ref]=co

def finish():
    rows=[]
    for tract,p in plans.items():
        planned=p['prob']|p['end']; sr=set(); cr=set()
        for e in events:
            target=sr if e['kind']=='source' else cr
            target.update(x for x in e['refs'] if x.rsplit(' ',1)[0]==tract)
        def counts(s):
            return dict(union=len(s),probability_membership=len(s&p['prob']),endpoint_membership=len(s&p['end']),probability_endpoint_overlap=len(s&p['prob']&p['end']),original_plan_union=len(s&planned),outside_original_plan=len(s-planned))
        rows.append(dict(tractate=tract,job_id=p['job']['job_id'],source_pin=p['job']['source'],frozen_plan_pin=p['job']['frozen_plan'],domain_separated_plan_sha256=p['job']['plan_sha256'],planned=counts(planned),mapped_source=counts(sr),mapped_comparison=counts(cr),source_refs=sorted(sr),comparison_refs=sorted(cr),planned_not_in_mapped_source_refs=sorted(planned-sr),planned_not_in_mapped_comparison_refs=sorted(planned-cr),plan_coordinates=[dict(v,roles=(["probability_sample"] if k in p['prob'] else [])+(["endpoint"] if k in p['end'] else [])) for k,v in p['coords'].items()]))
    totals={k:{c:sum(x[k][c] for x in rows) for c in rows[0][k]} for k in ['planned','mapped_source','mapped_comparison']}
    assert len(rows)==37 and totals['planned']['union']==12433
    assert totals['mapped_source']['union']==2505
    assert totals['mapped_comparison']['union']==1351
    result=dict(artifact_kind='delegated199_read_only_coordinate_accounting_audit',status='COMPLETE_ACCOUNTING_AUDIT_WITH_SIX_UNMAPPED_COMPARISON_CREDITS',authority_checkpoint='REVIEW_CHECKPOINT_194.json',authoritative_totals_retained={'source_reading_union':2505,'comparison_union':1357},method='Exact ref union within tractate and frozen source SHA. Probability and endpoint membership intersect original frozen coordinate sets; targeted selection is not a new probability draw. Historical accepted comparison is not current-version adequacy. Six Berakhot reported comparison credits remain unmapped; mapped-comparison remaining lists are not exact authoritative remaining work.',totals=totals,unresolved=issues,tractates=rows,events=events,coordinate_catalog=coordinate_catalog,artifact_hash_provenance=provenance,excluded=['Active195 and198 drafts','Unaccepted external reading packages including later L06 921cores and graves27','Context-only annotations','Production extraction counts as semantic review','Current-version comparison transfer or blanket full-sugya credit'],new_source_credit=0,new_comparison_credit=0,full_admission=False,eligibility_change=False,human_certification=False)
    (OUT/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(totals)); print('issues',issues)
if __name__=='__main__': finish()

