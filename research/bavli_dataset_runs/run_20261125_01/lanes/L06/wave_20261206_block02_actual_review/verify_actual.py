import pathlib,json,hashlib,ast,datetime,subprocess,collections,jsonschema
B=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06');A=B/'wave_20261206_block02_promotion';J=B/'bavli_megillah';OUT=pathlib.Path(__file__).parent
W=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study');HERE=W/'research/bavli_production_v1';REL='research/bavli_dataset_runs/run_20261125_01/lanes/L06/wave_20261206_block02_actual';PK=W/REL
def read(p):return json.loads(pathlib.Path(p).read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def bh(b):return hashlib.sha256(b).hexdigest()
def encoded(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def need(x,s):
 if not x:raise AssertionError(s)
def save(n,x):(OUT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf-8')
def git(*args):return subprocess.check_output(['git',*args],cwd=W)
start=datetime.datetime.now(datetime.timezone.utc).isoformat();save('START_ACK.json',dict(actual_utc=start,role='Distinct technical verifier; did not produce or submit canonical data',scope='full36 native replay and exact actual verification; remote publication pending',fresh_source_credit=0,canonical_writes=False))
pins={'RESULT.json':'c7fac5f98338c7ac53adb780b3c405b33ec9db4486ca71102d66090511beb77b','receipt_manifest.json':'c5ba748b3c2f6ee37ea6aef07d3cf6a368173425918963568d8bcdb70a2ff6a9','MEGILLAH_BLOCK02_PROMOTION_AUTHORIZATION.json':'42c12654ccac55ec6612a41a7f8e0f651732dccc818de40d6c3f03d1f1d29bd5'}
for f,h in pins.items():need(sha(A/f)==h,f)
receipts=read(A/'receipt_manifest.json')['files'];need(len(receipts)==199,'199receipts')
for f,h in receipts.items():need(sha(A/f)==h,'receipt '+f)
auth=read(A/'MEGILLAH_BLOCK02_PROMOTION_AUTHORIZATION.json');owner=read(J/'OWNER.json');need(owner==auth['owner']==dict(owner='/root/bava_kamma_owner',epoch=2),'owner');need(auth['promotion_authorized'],'authorization')
current_before=(J/'CURRENT.json').read_bytes();head=read(J/'CURRENT.json')['snapshot_sha256'];need(head=='4c7ed6014f2856546dda8e36a260dd225a16d16ee260694818c79fa3e68bd09c','actual');snapshot=J/'snapshots'/(head+'.json');need(sha(snapshot)==head,'snapshot');actual=read(snapshot)
need(len(actual['proposals'])==36 and actual['proposals'][-1]==auth['ordered_steps'][0]['proposal_sha256'],'named chain');need(auth['ordered_steps'][0]['expected_snapshot_sha256']==head,'authority final')
job=read(J/'JOB.json');need(sha(HERE/'schema.json')==job['schema_sha256'] and sha(HERE/'PROTOCOL.md')==job['protocol_sha256'],'contract');source=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json');need(sha(source)==job['source_sha256']==auth['source_sha256'],'source');src=read(source)['text'];inv=read(J/'source_inventory.json');need(len(inv)==job['source_segments']==1213,'source inventory count')
for row in inv:
 i,j=row['source_index'];need(src[i][j]==row['text'] and bh(row['text'].encode())==row['text_sha256'],'original inventory coordinates')
segments={r['id']:r for r in inv};tree=ast.parse((HERE/'runner.py').read_text('utf-8-sig'));fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='validate_apply');env=dict(jsonschema=jsonschema,read=read,HERE=HERE,need=need);exec(compile(ast.Module(body=[fn],type_ignores=[]),'native_readonly','exec'),env)
s=dict(records=[],coverage=[],open_tails=[],proposals=[],review_state='unreviewed',ml_eligible=False);chain=[]
for ix,h in enumerate(actual['proposals']):
 f=J/'proposals'/(h+'.json');need(sha(f)==h,'proposal hash');p=read(f);s=env['validate_apply'](s,p,segments,job);s['proposals']=s['proposals']+[h];chain.append(dict(step=ix+1,proposal_sha256=h,snapshot_sha256=bh(encoded(s))))
 if ix==34:need(bh(encoded(s))==auth['base_snapshot_sha256'],'exact35base')
need(encoded(s)==snapshot.read_bytes(),'full36 exact replay');need((J/'proposals'/(actual['proposals'][-1]+'.json')).read_bytes()==pathlib.Path(auth['ordered_steps'][0]['proposal_path']).read_bytes(),'named proposal bytes')
counts=collections.Counter(c['layer'] for c in s['coverage'] if c['extraction_state']=='completed');need(len(counts)==8 and set(counts.values())=={420},'420each')
idem=read(A/'idempotent.json');need(idem==dict(idempotent=True,snapshot_sha256=head),'recorded idempotence');need(auth['ordered_steps'][0]['proposal_sha256'] in actual['proposals'],'idempotence membership');need((J/'CURRENT.json').read_bytes()==current_before,'no pointer regression')
v1=A/'export_v1';v2=A/'export_v2';files={f.relative_to(v1).as_posix():sha(f) for f in v1.rglob('*') if f.is_file()};files2={f.relative_to(v2).as_posix():sha(f) for f in v2.rglob('*') if f.is_file()};need(files==files2 and len(files)==96,'paired96 bytes');em=read(v1/'manifest.json');need(em['snapshot_sha256']==head,'export head')
for f,h in em['files'].items():need(sha(v1/f)==h,'export manifest')
for layer in ['structure','utterances','claims','attributions','questions','positions','edges']:need((v1/(layer+'.jsonl')).read_bytes()==b''.join(encoded(r) for r in s['records'] if r['layer']==layer),'layer content '+layer)
need((v1/'coverage.json').read_bytes()==encoded(s['coverage']),'coverage bytes');need(read(v1/'unresolved.json')==[dict(id=r['id'],uncertainty=r['uncertainty']) for r in s['records'] if r['uncertainty']],'uncertainties')
need(read(v1/'qualification.json')==dict(snapshot_sha256=head,ml_eligible=False,review_state='unreviewed',policy='no qualification implemented; independent review required'),'qualification')
active=[r for r in s['records'] if r['release_state']=='valid'];sugyas=[]
for sug in active:
 if sug['layer']!='structure':continue
 scopes={e['segment_id'] for e in sug['evidence']};f='per_sugya/'+bh(sug['id'].encode())+'.json';expected=dict(structure=sug,records=[r for r in active if any(e['segment_id'] in scopes for e in r['evidence'])],selection='segment-overlap context, not semantic containment');need((v1/f).read_bytes()==encoded(expected),'sugya content');sugyas.append(f)
need(set(files)==set(sugyas)|{'manifest.json','coverage.json','qualification.json','unresolved.json'}|{x+'.jsonl' for x in ['structure','utterances','claims','attributions','questions','positions','edges']},'exact exports file set')

C=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study')
commit=subprocess.check_output(['git','rev-parse','42e8cceb'],cwd=C).decode().strip()
need(commit=='42e8cceb67cba2971aaa1c0cca4e753b82f33bcc','authority commit')
authority_blobs={}
for name in ['MEGILLAH_BLOCK02_PROMOTION_AUTHORIZATION.json','LOCAL_COMMITTED_AUTHORITY_DISPATCH_ADDENDUM_001.json']:
 rel='research/bavli_dataset_runs/run_20261125_01/releases/continuation_20261206/'+name
 blob=subprocess.check_output(['git','show',commit+':'+rel],cwd=C)
 need(blob==(A/name).read_bytes(),'exact authority Git blob '+name);authority_blobs[rel]=bh(blob)
add=read(A/'LOCAL_COMMITTED_AUTHORITY_DISPATCH_ADDENDUM_001.json')
need(add['scope']['MEGILLAH_BLOCK02_PROMOTION_AUTHORIZATION.json']==sha(A/'MEGILLAH_BLOCK02_PROMOTION_AUTHORIZATION.json'),'addendum scope')
need(sha(HERE/'runner.py')=='b929c6bb529eb27c306d925bc234cfa051ea199fd7dcbce4be0a3be4673f8dc0','implementation pin')
need(job['schema_sha256']==auth['schema_sha256'] and job['protocol_sha256']==auth['protocol_sha256'],'authority contract')
need(auth['base_snapshot_sha256']=='479ac7eb20df29dc98e13ce545ebb3c36f58e94ca1fe165d52d4f17ee008d2bd','named base')
need(actual['proposals'][-1]=='56fe6c869c7e4838dbdf45c2e1147e9a47e5411287ea80df73947af44e849912','named last')
need(read(J/'OWNER.json')==owner and (J/'CURRENT.json').read_bytes()==current_before,'final stable')
need(set(receipts)=={p.relative_to(A).as_posix() for p in A.rglob('*') if p.is_file() and p.name!='receipt_manifest.json'},'receipt complete set')
save('TECHNICAL_VERDICT.json',dict(status='PASS_INDEPENDENT_TECHNICAL_ACTUAL_SUCCESSOR_REMOTE_PUBLICATION_PENDING',actual_start_utc=start,actual_completed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reviewer='/root/megillah_next_source_review',independence='Did not produce or submit canonical data; prior nonblind comparator; no new semantic reread.',pins=pins,local_authority_commit=commit,authority_git_blobs=authority_blobs,owner=owner,source_sha256=sha(source),implementation_sha256=sha(HERE/'runner.py'),current_snapshot_sha256=head,full_native_replay=chain,completed_by_layer=dict(counts),receipt_files=len(receipts),paired_export_files_each=len(files),all_export_content_reconstructed=True,recorded_idempotence=idem,current_stable=True,remote_publication_pending=True,github_verified=False,global_acceptance=False,preserve=auth['preserve'],limitations=['Prior direct and artifact exposures remain; zero fresh source credit.','Original first readings, native failures, selfcorrections, W2 findings and postcomparison repairs remain separate history.','Historical W1 authority OPEN restrictions remain; local repair support does not close coordinator intake.','No global ledger, canonical writes, admission, ML eligibility or block03 activation.','UTC is local observation, not authenticated chronology; session/token/cost unknown.'],canonical_writes=0,fresh_source_credit=0))
save('MANIFEST.json',dict(actual_freeze_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={p.name:sha(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='MANIFEST.json'},immutable_technical_review=True))
print('VERDICT',sha(OUT/'TECHNICAL_VERDICT.json'),'MANIFEST',sha(OUT/'MANIFEST.json'))
