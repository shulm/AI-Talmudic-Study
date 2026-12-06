import pathlib,json,hashlib,ast,datetime,subprocess,collections,jsonschema
B=pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L06');A=B/'wave_20261206_block01_promotion';J=B/'bavli_megillah';OUT=pathlib.Path(__file__).parent
W=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study');HERE=W/'research/bavli_production_v1';REL='research/bavli_dataset_runs/run_20261125_01/lanes/L06/wave_20261206_block01_actual';PK=W/REL
def read(p):return json.loads(pathlib.Path(p).read_text('utf-8-sig'))
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def bh(b):return hashlib.sha256(b).hexdigest()
def encoded(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def need(x,s):
 if not x:raise AssertionError(s)
def save(n,x):(OUT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf-8')
def git(*args):return subprocess.check_output(['git',*args],cwd=W)
start=datetime.datetime.now(datetime.timezone.utc).isoformat();save('START_ACK.json',dict(actual_utc=start,role='Distinct technical verifier; did not produce or submit canonical data',scope='full35 native replay and exact actual/publication byte verification',fresh_source_credit=0,canonical_writes=False))
pins={'RESULT.json':'16e51667583da2fd284511dc6bdf3778dc224d903c18d4bbb378dafb66708720','receipt_manifest.json':'30abe4416f45cd5c1c3c54219e4c77a83176d954b131f821392779e4c359a822','authorization.json':'556bc6dcbeb9f3619b176e1556b75e8faa7f0ad61970d660a943cbe95460493a'}
for f,h in pins.items():need(sha(A/f)==h,f)
receipts=read(A/'receipt_manifest.json')['files'];need(len(receipts)==174,'174receipts')
for f,h in receipts.items():need(sha(A/f)==h,'receipt '+f)
auth=read(A/'authorization.json');owner=read(J/'OWNER.json');need(owner==auth['owner']==dict(owner='/root/bava_kamma_owner',epoch=2),'owner');need(auth['promotion_authorized'] and auth['publication_authorized'],'authorization')
current_before=(J/'CURRENT.json').read_bytes();head=read(J/'CURRENT.json')['snapshot_sha256'];need(head=='479ac7eb20df29dc98e13ce545ebb3c36f58e94ca1fe165d52d4f17ee008d2bd','actual');snapshot=J/'snapshots'/(head+'.json');need(sha(snapshot)==head,'snapshot');actual=read(snapshot)
need(len(actual['proposals'])==35 and actual['proposals'][-1]==auth['ordered_steps'][0]['proposal_sha256'],'named chain');need(auth['ordered_steps'][0]['expected_snapshot_sha256']==head,'authority final')
job=read(J/'JOB.json');need(sha(HERE/'schema.json')==job['schema_sha256'] and sha(HERE/'PROTOCOL.md')==job['protocol_sha256'],'contract');source=pathlib.Path('F:/Sefaria-Export-master/json/Talmud/Bavli/Seder Moed/Megillah/Hebrew/Wikisource Talmud Bavli.json');need(sha(source)==job['source_sha256']==auth['source_sha256'],'source');src=read(source)['text'];inv=read(J/'source_inventory.json');need(len(inv)==job['source_segments']==1213,'source inventory count')
for row in inv:
 i,j=row['source_index'];need(src[i][j]==row['text'] and bh(row['text'].encode())==row['text_sha256'],'original inventory coordinates')
segments={r['id']:r for r in inv};tree=ast.parse((HERE/'runner.py').read_text('utf-8-sig'));fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='validate_apply');env=dict(jsonschema=jsonschema,read=read,HERE=HERE,need=need);exec(compile(ast.Module(body=[fn],type_ignores=[]),'native_readonly','exec'),env)
s=dict(records=[],coverage=[],open_tails=[],proposals=[],review_state='unreviewed',ml_eligible=False);chain=[]
for ix,h in enumerate(actual['proposals']):
 f=J/'proposals'/(h+'.json');need(sha(f)==h,'proposal hash');p=read(f);s=env['validate_apply'](s,p,segments,job);s['proposals']=s['proposals']+[h];chain.append(dict(step=ix+1,proposal_sha256=h,snapshot_sha256=bh(encoded(s))))
 if ix==33:need(bh(encoded(s))==auth['base_snapshot_sha256'],'exact34base')
need(encoded(s)==snapshot.read_bytes(),'full35 exact replay');need((J/'proposals'/(actual['proposals'][-1]+'.json')).read_bytes()==pathlib.Path(auth['ordered_steps'][0]['proposal_path']).read_bytes(),'named proposal bytes')
counts=collections.Counter(c['layer'] for c in s['coverage'] if c['extraction_state']=='completed');need(len(counts)==8 and set(counts.values())=={400},'400each')
idem=read(A/'idempotent.json');need(idem==dict(idempotent=True,snapshot_sha256=head),'recorded idempotence');need(auth['ordered_steps'][0]['proposal_sha256'] in actual['proposals'],'idempotence membership');need((J/'CURRENT.json').read_bytes()==current_before,'no pointer regression')
v1=A/'export_v1';v2=A/'export_v2';files={f.relative_to(v1).as_posix():sha(f) for f in v1.rglob('*') if f.is_file()};files2={f.relative_to(v2).as_posix():sha(f) for f in v2.rglob('*') if f.is_file()};need(files==files2 and len(files)==84,'paired84 bytes');em=read(v1/'manifest.json');need(em['snapshot_sha256']==head,'export head')
for f,h in em['files'].items():need(sha(v1/f)==h,'export manifest')
for layer in ['structure','utterances','claims','attributions','questions','positions','edges']:need((v1/(layer+'.jsonl')).read_bytes()==b''.join(encoded(r) for r in s['records'] if r['layer']==layer),'layer content '+layer)
need((v1/'coverage.json').read_bytes()==encoded(s['coverage']),'coverage bytes');need(read(v1/'unresolved.json')==[dict(id=r['id'],uncertainty=r['uncertainty']) for r in s['records'] if r['uncertainty']],'uncertainties')
need(read(v1/'qualification.json')==dict(snapshot_sha256=head,ml_eligible=False,review_state='unreviewed',policy='no qualification implemented; independent review required'),'qualification')
active=[r for r in s['records'] if r['release_state']=='valid'];sugyas=[]
for sug in active:
 if sug['layer']!='structure':continue
 scopes={e['segment_id'] for e in sug['evidence']};f='per_sugya/'+bh(sug['id'].encode())+'.json';expected=dict(structure=sug,records=[r for r in active if any(e['segment_id'] in scopes for e in r['evidence'])],selection='segment-overlap context, not semantic containment');need((v1/f).read_bytes()==encoded(expected),'sugya content');sugyas.append(f)
need(set(files)==set(sugyas)|{'manifest.json','coverage.json','qualification.json','unresolved.json'}|{x+'.jsonl' for x in ['structure','utterances','claims','attributions','questions','positions','edges']},'exact exports file set')
commit=git('rev-parse','82c01dcc').decode().strip();need(commit=='82c01dcc96403f590f429ba1b8f3fc8dc8795c05','commit');pm=PK/'PACKAGE_MANIFEST.json';need(sha(pm)=='8f59149bd72777034e5e3561f096020a2407d8fed85e867074544e6bcfc481b1','package manifest');pf=read(pm)['files'];need(len(pf)==176,'176members')
allfiles={f.relative_to(PK).as_posix():sha(f) for f in PK.rglob('*') if f.is_file()};need(set(allfiles)==set(pf)|{'PACKAGE_MANIFEST.json'} and len(allfiles)==177,'177packagefiles')
for f,h in pf.items():need(sha(PK/f)==h,'package member')
blobchecks=[]
for f,h in allfiles.items():
 blob=git('show',commit+':'+REL+'/'+f);need(bh(blob)==h,'Git blob '+f);blobchecks.append(dict(path=f,sha256=h))
for f in receipts:need((PK/f).read_bytes()==(A/f).read_bytes(),'published actual receipt')
remote=git('ls-remote','origin','refs/heads/codex/bavli-l06-production-20261126').decode().strip();need(remote.split()[0]==commit,'remote branch')
pr=read(OUT/'REMOTE_PR24.json');need(pr['draft'] and not pr['merged'] and pr['state']=='open' and pr['head_sha']==commit and pr['merged_at'] is None,'PR24')
need(read(J/'OWNER.json')==owner and (J/'CURRENT.json').read_bytes()==current_before,'final owner/current stable')
save('TECHNICAL_RECEIPT.json',dict(status='PASS_TECHNICAL_ACTUAL_SUCCESSOR_AND_EXACT_PUBLICATION',actual_start_utc=start,actual_completed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reviewer='/root/megillah_next_source_review',independence='Did not produce proposal or execute canonical submit; previously nonblind comparator. This is local independent technical verification, not global lead acceptance.',pins=pins,source_sha256=sha(source),runner_sha256=sha(HERE/'runner.py'),owner=owner,current_snapshot_sha256=head,full_native_replay=chain,completed_by_layer=dict(counts),receipt_manifest_files=174,paired_exports_each=84,export_content_reconstructed_readonly=True,recorded_idempotence_no_regression='Recorded idempotent receipt binds exact final, named proposal is in chain, CURRENT stable before/after independent read-only verification; no resubmit performed by verifier.',publication_commit=commit,package_manifest_sha256=sha(pm),published_git_blobs=blobchecks,remote_branch=remote,PR24=dict(url=pr['url'],draft=pr['draft'],merged=pr['merged'],state=pr['state'],head_sha=pr['head_sha']),authority_status='W1_R1/R2 remain OPEN in adopted coordinator authority. Local post-comparison repair support and W1_POST_R1 resolution remain separate evidence pending coordinator intake; no blanket agreement.',limitations=['No fresh source or semantic reread credit. Original reader failures and all historical qualifications preserved.','No global review-lead acceptance, ledger modification, admission, ML eligibility, tractate completion, block2 activation or canonical write.','Only technical full35 replay and exact published version are verified; semantic support remains the earlier bounded verdict.'],global_ledger_writes=0,canonical_writes=0,fresh_source_credit=0))
save('MANIFEST.json',dict(actual_freeze_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={p.name:sha(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='MANIFEST.json'},immutable_technical_review=True))
print('RECEIPT',sha(OUT/'TECHNICAL_RECEIPT.json'),'MANIFEST',sha(OUT/'MANIFEST.json'))
