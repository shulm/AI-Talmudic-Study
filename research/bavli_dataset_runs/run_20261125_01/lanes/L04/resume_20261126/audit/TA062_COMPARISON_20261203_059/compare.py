import json,pathlib,hashlib,sys,importlib.util,datetime,collections
sys.dont_write_bytecode=True
O=pathlib.Path(__file__).parent
P=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study/research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/taanit/detached_20261203_062')
R=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_taanit_next20c_20261203')
J=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/bavli_taanit')
load=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x): (O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
expected={P/'proposal.json':'22cc78669397f8be53b00d477e5d845af1d1fa95a99fe80c9800d98c64d787e5',P/'detached_snapshot.json':'3101fe2df53f5a684e02e8d043fb1967ed3d465cb6fbc2591fdf8be8c9cc5797',P/'PACKAGE_MANIFEST.json':'88c91c4d1fdb4cb6b13fd73f830a5c0383ccf7f066db02553809fadc673971b6',P/'FREEZE.json':'fe2da0e485a36d299283873b4ea93717ba87156ef04fdb955e17652a815e1aac',R/'FINAL_MANIFEST.json':'19650cefa0e8c358c9f210041d54ffbb48ac9845ba0e8c358c9f210041d54ffbb48ac'}
expected[R/'FINAL_MANIFEST.json']='19650cefa0e8c358c9f210041d54ffbb48ac9845ba0e3218096f9704579fabce'
for p,h in expected.items(): assert H(p)==h,(p,H(p))
for n,h in load(R/'FINAL_MANIFEST.json')['files'].items():assert H(R/n)==h
for n,h in load(P/'FREEZE.json')['artifacts'].items():assert H(P/n)==h
for n,h in load(P/'PACKAGE_MANIFEST.json')['files'].items():assert H(P/n)==h
for d in load(P/'INHERITED_QUALIFICATIONS.json')['records']:assert H(pathlib.Path(d['path']))==d['sha256']
job=load(R/'neutral_job.json');source=load(pathlib.Path(job['source']['path']));assert H(pathlib.Path(job['source']['path']))==job['source']['sha256']
sp=importlib.util.spec_from_file_location('comparison_native',R/'native/runner.py');r=importlib.util.module_from_spec(sp);sp.loader.exec_module(r)
j=load(J/'JOB.json');seg={}
for i,page in enumerate(source['text']):
 for k,t in enumerate(page):
  sid='seg_'+hashlib.sha256('|'.join(['Taanit',source['versionTitle'],str(i),str(k)]).encode()).hexdigest()[:20];seg[sid]={'id':sid,'text':t}
basehash=load(P/'FREEZE.json')['base_snapshot_sha256'];base=load(J/'snapshots'/(basehash+'.json'));state=r.empty();history=[]
for h in base['proposals']:
 f=J/'proposals'/(h+'.json');assert H(f)==h;state=r.validate_apply(state,load(f),seg,j);state['proposals']=history+[h];history.append(h)
assert len(history)==63 and r.encoded(state)==r.encoded(base)
p=load(P/'proposal.json');state=r.validate_apply(state,p,seg,j);state['proposals']=history+[H(P/'proposal.json')];assert r.encoded(state)==(P/'detached_snapshot.json').read_bytes()
reader=r.empty()
for f in [R/'initial/proposal.json',R/'self_audit/errata.json']:reader=r.validate_apply(reader,load(f),seg,j)
assert reader==load(R/'final/replayed_state.json')
A={z['id']:z for z in state['records'] if z['release_state']=='valid'};B={z['id']:z for z in reader['records'] if z['release_state']=='valid'}
core={s['id']:s['ref'] for s in job['source_coordinate_manifest']}
new={z['id'] for z in p['records']};seed=new|{z['id'] for z in A.values() if any(e['segment_id'] in core for e in z['evidence'])};closure=set(seed)
while True:
 before=len(closure)
 for k in list(closure):closure.update(A[k]['links'])
 if len(closure)==before:break
scopebad=[];linkbad=[]
for z in A.values():
 if z['layer']=='attributions' and (z['content']['scope'] not in A or A.get(z['content']['scope'],{}).get('layer') not in ['utterances','claims','positions','questions']):scopebad.append(z['id'])
for k in closure:
 z=A[k];c=z['content'];deps=[]
 if z['layer']=='attributions':deps=[c['scope']]
 if z['layer']=='positions':deps=[c['claim_id']]+([c['question_id']] if c['question_id'] else [])
 if z['layer']=='edges':deps=[c['source_id'],c['target_id']]
 if not set(deps)<=set(z['links']):linkbad.append(k)
assert len(scopebad)==4 and not set(scopebad)&closure and not linkbad
assert len(B)==392
for z in B.values():
 c=z['content'];deps=[]
 if z['layer']=='claims':assert c['scope'] in B and B[c['scope']]['layer'] in ['utterances','structure'];deps=[c['scope']]
 if z['layer']=='attributions':assert c['scope'] in B and B[c['scope']]['layer'] in ['utterances','claims','positions','questions'];deps=[c['scope']]
 if z['layer']=='positions':deps=[c['claim_id']]+([c['question_id']] if c['question_id'] else [])
 if z['layer']=='edges':deps=[c['source_id'],c['target_id']]
 assert set(deps)<=set(z['links'])
for st,records in [(state,A),(reader,B)]:
 for sid in core:
  for layer in job['required_layers']:
   cc=next(c for c in st['coverage'] if c['segment_id']==sid and c['layer']==layer)
   assert cc['extraction_state']=='completed'
   assert set(cc['record_ids'])=={z['id'] for z in records.values() if z['layer']==layer and any(e['segment_id']==sid for e in z['evidence'])}

receipt=dict(status='PASS_ENGINEERING_ONLY',checked_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),base_hash=basehash,accepted_raw_history=63,producer_candidate_hash=H(P/'detached_snapshot.json'),reader_active=392,core_cells=160,scope_closure=len(closure),inherited_attribution_scope_exceptions=scopebad,claim_scope_policy='Schema string permits prose scope; no imposed claim-FK requirement. Reader has voluntarily stronger claim-ID links.',canonical_writes=False,authoring_rerun=False)
if '--verify-only' in sys.argv:
 for n,h in load(O/'FINAL_MANIFEST.json')['files'].items():assert H(O/n)==h,n
 cells=load(O/'CELL_MATRIX.json');assert len(cells)==160
 assert {(c['segment_id'],c['layer']) for c in cells}=={(sid,l) for sid in core for l in job['required_layers']}
 for c in cells:
  for label,records in [('producer',A),('reader',B)]:
   actual={z['id']:z for z in c[label+'_records']};expectedrows={z['id']:z for z in records.values() if z['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in z['evidence'])};assert actual==expectedrows

 maps=load(O/'CLAIM_MAP.json');assert len(maps['producer_to_reader'])==len({z['id'] for z in A.values() if z['layer']=='claims' and any(e['segment_id'] in core for e in z['evidence'])})
 assert len(maps['reader_to_producer'])==len({z['id'] for z in B.values() if z['layer']=='claims' and any(e['segment_id'] in core for e in z['evidence'])})
 print(json.dumps(receipt,indent=2));sys.exit()
save('REPLAY_RECEIPT.json',receipt)
save('INPUT_BINDINGS.json',{str(k):v for k,v in expected.items()})
# Explicit manually reviewed semantic mappings. A producer question/lemma can cover a reader claim without a duplicate claim record.
table='''a1=060.context.ruling.halakha
a2=060.context.ruling.custom
a3=060.context.ruling.practiced
b1=058.context.local.ruling
b2=058.context.local.ruling
b3=062.mincha.practice.q
b4=058.context.late.mincha
c1=062.drunk.common
c2=062.drunk.basis.q
c3=062.nazir.adjacency.q
c4=062.nazir.wine
d1=062.grapeseed.objection
d2=062.grapeseed.allowed,062.service.verse
e1=062.blemish.objection
e2=062.blemish.nazir
f1=062.leniency.q
f2=062.asmakhta
g1=062.maamad.lemma
g2=062.maamad.wording.q
g3=062.maamad.reconstruction,062.maamad.verse
h1=062.offering.presence.q
h2=062.watches.institution,062.maamad.members
h3=062.watch.ascent
i1=062.watches.baraita.raw
i2=062.watches.count.q
i3=062.watches.jericho.subset
i4=062.watches.ascent.halves,062.watches.provisions
j1=062.obstruction.shmuel
j2=062.obstruction.shimon
j3=062.song.dispute.q
j4=062.song.oral
j5=062.song.instrumental
k1=062.rav.moses.eight
k2=062.rav.samuel.sixteen
k3=062.rav.david.twentyfour
k4=062.david.year.verse
l1=062.baraita.moses.eight
l2=062.baraita.david.samuel,062.foundation.verse
l3=062.foundation.reinterpretation
m1=062.baraita.moses.sixteen
m2=062.baraita.elazar.growth
m3=062.division.verse.one
m4=062.division.verse.two
n1=062.second.verse.q
n2=062.itamar.hypothesis
n3=062.itamar.verse.answer
n4=062.hama.refutation
o1=062.hama.defense
p1=062.return.four,062.return.yedayah,062.return.harim,062.return.pashhur,062.return.immer
p2=062.return.expand
r1=062.return.expand
r2=062.return.lottery
r3=062.lot.yedayah
r4=062.lot.harim
r5=062.lot.pashhur,062.lot.immer
s1=062.return.stipulation
s2=062.return.stipulation
t1=062.creation.reading
t2=062.creation.basis.q
t3=062.creation.cosmos
t4=062.abraham.verse
v1=062.abraham.sin.q
v2=062.divine.no
v3=062.abraham.inheritance.q
v4=062.divine.animals'''
reverse={};forward=[]
for line in table.splitlines():
 rk,pks=line.split('=');rid='ta062.'+rk+'.c';ids=['ta.det'+k for k in pks.split(',')];assert rid in B and all(k in A for k in ids)
 refs=sorted({core[e['segment_id']] for e in B[rid]['evidence'] if e['segment_id'] in core})
 disposition='shared_semantic_content' if len(ids)==1 and A[ids[0]]['layer']=='claims' else 'granularity_or_layer_difference'
 forward.append(dict(reader_id=rid,producer_ids=ids,refs=refs,classification=disposition,reader_content=B[rid]['content'],producer_content=[A[k]['content'] for k in ids],evidence=B[rid]['evidence'],rationale='Source-reread correspondence of this proposition; question/lemma representations, composite claims and separate scriptural units do not alone establish omissions. Local status, holders and relations assessed in CELL_MATRIX and FINDINGS.'))
 for k in ids:reverse.setdefault(k,[]).append(rid)
pcs=[z for z in A.values() if z['layer']=='claims' and any(e['segment_id'] in core for e in z['evidence'])]
rcs=[z for z in B.values() if z['layer']=='claims' and any(e['segment_id'] in core for e in z['evidence'])]
assert {x['reader_id'] for x in forward}=={z['id'] for z in rcs};assert all(z['id'] in reverse for z in pcs)
save('CLAIM_MAP.json',dict(reader_to_producer=forward,producer_to_reader=[dict(producer_id=z['id'],reader_ids=reverse[z['id']],proposition=z['content'],evidence=z['evidence'],classification='shared_or_granularity',rationale='Inverse of explicit source-reviewed reader map; all source propositions represented, including cross-segment antecedent.') for z in pcs],counts=dict(producer_claims=len(pcs),reader_claims=len(rcs))))

