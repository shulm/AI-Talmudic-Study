import pathlib,json,hashlib,sys,runpy,contextlib,io
sys.dont_write_bytecode=True
O=pathlib.Path(__file__).parent
original_args=list(sys.argv);sys.argv=[str(O/'compare_001.py'),'--verify-only']
with contextlib.redirect_stdout(io.StringIO()):g=runpy.run_path(str(O/'compare_001.py'))
sys.argv=original_args
D=g['D'];m=g['m'];S=g['S'];meta=g['meta'];prior=g['C'];core=g['coreids'];read=g['read'];sha=g['sha'];enc=g['enc'];save=g['save']
expected={'REPAIR_PROPOSAL_038.json':'19cfa9d76f631daf501b92e662eb6433b0492098f629dc9dc72f96e7baea2c29','DETACHED_SNAPSHOT_038.json':'d5d5706624d1b8178defb5b406e0334e31f66400965807aa59ef90569aca8ae8','RECEIPT_038.json':'4187631c057e7594b93227f7257b99d67f8b6b117aeaf6dbb3f8c6ded415b4d9','FREEZE_038.json':'d55dec68a48c8650f13f6b3cb49437b7e6377ada537b1e8c86a7b61415a155e7'}
for n,h in expected.items():assert sha((D/n).read_bytes())==h,n
for n,h in read(D/'FREEZE_038.json')['files'].items():assert sha((D/n).read_bytes())==h,n
p=read(D/'REPAIR_PROPOSAL_038.json');receipt=read(D/'RECEIPT_038.json')
new=m.validate_apply(prior,p,S,meta);new['proposals']=prior['proposals']+[sha(m.encoded(p))]
assert m.encoded(new)==(D/'DETACHED_SNAPSHOT_038.json').read_bytes()
old={r['id']:r for r in prior['records']};allnew={r['id']:r for r in new['records']};active={i:r for i,r in allnew.items() if r['release_state']=='valid'}
mapping={r['supersedes']:r['id'] for r in p['records'] if r.get('supersedes')};adds=[r['id'] for r in p['records'] if not r.get('supersedes')]
assert mapping==receipt['mapping'] and len(mapping)==40 and len(adds)==4 and len(p['records'])==44
assert set(old)<=allnew.keys()
for i,r in old.items():
 if i not in mapping:assert allnew[i]==r,i
 else:
  assert allnew[i]['release_state']!='valid';assert allnew[i]['content']==r['content'] and allnew[i]['evidence']==r['evidence'],i
def deps(r):
 d=set(r['links']);c=r['content']
 for k in {'attributions':['scope'],'positions':['claim_id','question_id'],'edges':['source_id','target_id']}.get(r['layer'],[]):
  if c.get(k):d.add(c[k])
 return d
effective={i:r for i,r in active.items() if any(e['segment_id'] in core for e in r['evidence'])}
for i,r in effective.items():
 assert deps(r)<=active.keys(),i
 assert not deps(r)&mapping.keys(),i
 c=r['content']
 if r['layer']=='attributions':assert c['scope'] in r['links'] and active[c['scope']]['layer']=='utterances'
 if r['layer']=='positions':assert c['claim_id'] in r['links'] and active[c['claim_id']]['layer']=='claims'
 if r['layer']=='edges':assert {c['source_id'],c['target_id']}<=set(r['links'])
 for e in r['evidence']:assert S[e['segment_id']]['text'][e['start_char']:e['end_char']]==e['quote']
assert len(p['coverage'])==160
for c in p['coverage']:
 expectedids={i for i,r in active.items() if (c['layer']=='reconciliation' or c['layer']==r['layer']) and any(e['segment_id']==c['segment_id'] for e in r['evidence'])}
 assert set(c['record_ids'])==expectedids
assert set(m.report(new,S)['completed_by_layer'].values())=={337}
assert sha(m.encoded(m.current(g['J'])))==g['A']['base_snapshot_sha256']
assert set(m.report(m.current(g['J']),S)['completed_by_layer'].values())=={317}
def reverse(seeds,rows):
 seen=set(seeds)
 while True:
  nxt=seen|{i for i,r in rows.items() if deps(r)&seen}
  if nxt==seen:return sorted(seen)
  seen=nxt
judgments={
'P01':'Inherited Beit Shammai candidates/collective role and holders restored; six utterance voices now identify Beit Shammai, and attribution evidence includes antecedent. Substantive attribution repair supported, but new qualified identity-string defect N03801 remains.',
'P02':'Narrator now reports retraction; empty narrator candidates replace Beit Hillel self-report. New adopted-force and adopted-debt positions register Beit Hillel, while original retracted position and retraction/adoption edges remain. Supported.',
'P03':'Objection source now operative compelled emancipation rather than initial alternating-days claim; evidence spans objection introduction, remedy and retraction. Editorial endpoint reconstruction explicitly retained. Supported within that qualification.',
'P04':'Objection source now personal-use branch, with cross-page invitations as evidence; no longer rental-sharing branch. Supported.',
'P05':'Invented teaching-transmission chain removed; separate quoted approving authority preserves abbreviation and uncertainty. Reporter no longer mistaken for holder of approving act. Supported.',
'S02':'Producer attribution surface now literal ר\' יהודה with normalized candidate רבי יהודה separate. Producer side repaired; reader side remains unchanged and open.'}
for stem in ['maid','free','idle','world','verse','debt']:
 assert active['bb.d038.'+stem+'.a']['content']['candidates']==['בית שמאי']
 assert active['bb.d038.'+stem+'.a']['content']['role']=='collective'
assert active['bb.d038.return.a']['content']['candidates']==[]
assert active['bb.d038.half_challenge']['content']['source_id']=='bb.d037.force.c'
assert active['bb.d038.rent_objection']['content']['source_id']=='bb.d037.private.c'
assert active['bb.d038.precedent.a']['content']['transmission_chain']==[]
assert active['bb.d038.precedent_approver']['content']['role']=='quoted_authority'
assert active['bb.d038.ysep.a']['content']['surface']=="ר' יהודה"
bad=[r for r in p['records'] if r['layer']=='utterances' and ' — quoted collective argument' in r['content']['textual_voice']];assert len(bad)==6
nf=dict(id='N03801',responsibility='producer',category='identity_string_editorial_qualifier',severity='moderate',resolution_state='OPEN_TARGETED_REWORK',ids=[r['id'] for r in bad],original_records=bad,judgment='Six textual_voice values are בית שמאי — quoted collective argument. Neutral V2 explicitly prohibits identity strings containing editorial qualifiers. Keep identity בית שמאי alone and put quotation/collective information in discourse_role or attribution role. This does not negate restored speaker attribution but fails the explicit field contract.',requirement='No identity strings containing editorial qualifiers.',forward_dependency_ids=sorted(set().union(*(deps(r) for r in bad))),reverse_dependency_ids=reverse([r['id'] for r in bad],effective),proposed_action='New superseding revisions of six utterances and their actual reverse dependencies; retain first repair and present recheck immutable.')
preserved=[f for f in g['findings'] if f['id'] in ['R01','R02','R03','R04','S01','G01','G02','S02']]
refs=['13a:3','13a:4','13a:5','13a:6','13a:7','13b:1','13b:9','13b:10']
result=dict(status='REWORK_TARGETED_NEW_IDENTITY_STRING_DEFECT',role='BOUNDED_NONBLIND_INDEPENDENT_REPAIR_RECHECK',agent='/root/bb_capacity_comparator_20261203',mechanical_status='PASS',semantic_judgments=judgments,new_findings=[nf],preserved_findings=preserved,preserved_S02_note='Producer side now repaired, reader side original field remains unchanged; do not close shared finding globally.',mapping=mapping,additions=adds,repaired_record_count=44,supersessions=40,source_reread=[g['ev'](ref,g['byref'][ref]['text']) for ref in refs],old_reverse_closure=reverse(mapping,old),new_reverse_closure=reverse([r['id'] for r in p['records']],effective),source_sha256=meta['source_sha256'],original_comparison_manifest_sha256=sha((O/'FROZEN_COMPARISON_MANIFEST_001.json').read_bytes()),input_hashes=expected,native_replay='Actual317base+proposal037+repair038 byte-identically reproduces frozen038 candidate',candidate_sha256=sha(m.encoded(new)),candidate_completed_each_layer=337,canonical_completed_each_layer=317,core_count=20,core_cells=160,context_credit=0,checks=['40original records preserved with superseded state','4 additions','All untouched records byte-equivalent as objects','All effective20core typed scopes/links and reverse closure','Quote offsets and source fidelity','160cell exact reverse coverage and native primary partition/open tails','Canonical remains pinned317base'],inherited_scope_exception='bb.alternative003.acquisition.a historical prose scope remains unchanged outside bounded repair; no full-history typed-scope PASS claimed.',prefreeze_writer_error=(D/'REPAIR038_ATTEMPT001_ERROR.txt').read_text(),limitations=['Only repair038 and affected dependency/source scope rechecked; initial comparison retained.','Original reader defects, nested case-voice issue and granularity dispositions remain.','No admission, canonical mutation, exhaustive semantic certification or inherited qualification.'],admission=False,ml_eligible=False,promotion_authorized=False)
files={'RECHECK_038.json':save('RECHECK_038.json',result),'recheck_038.py':sha(pathlib.Path(__file__).read_bytes())}
save('RECHECK_FREEZE_038.json',dict(files=files,inputs=expected,original_comparison_manifest_sha256=result['original_comparison_manifest_sha256'],verify_only_command='python -B -X utf8 "'+str(O/'recheck_038.py')+'" --verify-only',status=result['status'],admission=False,ml_eligible=False))
print(json.dumps(dict(status=result['status'],files=files,freeze_sha256=sha((O/'RECHECK_FREEZE_038.json').read_bytes())),indent=2))
