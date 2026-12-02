import sys
sys.dont_write_bytecode=True
from pathlib import Path
O=Path(__file__).parent
sys.path.insert(0,str(O.parent/'delegated177'))
from validate import rd,sha,runner,runnerpath,job,checks,texts,mp
O=Path(__file__).parent;R=O.parent;P=Path('F:/Sefaria_QA/tamid177_promoted_repair_20261130')
import json,hashlib,datetime
checks=list(checks)
def pin(p,h):
 assert sha(p)==h,str(p);checks.append(dict(path=str(p),sha256=h))
pin(P/'MANIFEST_FINAL.json','a3ecc89c2aa1f510a1947235bfe05d972ab31ca1e3da572073fb2e994c26d7eb')
manifest=rd(P/'MANIFEST_FINAL.json')
for x in manifest['files']:pin(P/x['path'],x['sha256'])
pin(P/'PROPOSAL.json','787a9d66396022b909aa47066823cdc2957d85c61e2d301a515cb2d5c6db883b')
pin(P/'ACCEPTED_SNAPSHOT.json','13f03ad8af8ed3056ea3517a84a1a487cfd5a017e96dbc9b5fc9abb295946fe3')
pin(R/'delegated177/comparison.json','06c3cfa5861c4ab6a7f9c045c614aed0c11f1557a8d3f5af15ec804a73b0cc35')
pin(R/'delegated177/verdict.json','50511ae271824f2c332a64bd2a92c70829976b7084c72a7fd8548b3bd138ea39')
auth=rd(P/'AUTHORIZATION.json');prop=rd(P/'PROPOSAL.json');original=rd(P/'detached_original/PROPOSAL.json')
pin(P/'detached_original/PROPOSAL.json',auth['proposal_reviewed_sha256'])
original_rebound=dict(original,owner=auth['new_owner'],epoch=auth['new_epoch']);assert original_rebound==prop
owner=dict(owner='/root/export_repair_20261130',epoch=3)
assert rd(P/'OWNER.json')==rd(job/'OWNER.json')==owner
assert all(prop[k]==owner[k] for k in owner)
assert auth['authority']=='GLOBAL_COORDINATOR /root' and auth['new_epoch']==3 and auth['old_epoch']==2
assert auth['base_snapshot_sha256']=='66c1f86a3685febbdbebe2cfea6c2803376c31ab65a2f0c5f1f202e00055d53d'
assert rd(P/'ROOT_REBINDING_CHECK.json')['authorization_sha256']==sha(P/'AUTHORIZATION.json')
j,segments=runner.load(job);current=rd(P/'ACCEPTED_SNAPSHOT.json');state=runner.empty();chain=[]
for h in current['proposals']:
 f=P/'accepted_proposals'/f'{h}.json';pin(f,h)
 state=runner.validate_apply(state,rd(f),segments,j);state['proposals'].append(h)
 chain.append(dict(proposal=h,snapshot_after=runner.sha(runner.encoded(state))))
assert len(chain)==18 and chain[-2]['snapshot_after']==auth['base_snapshot_sha256']
assert state==current and runner.sha(runner.encoded(state))==sha(P/'ACCEPTED_SNAPSHOT.json')
assert rd(P/'CURRENT.json')['snapshot_sha256']==rd(job/'CURRENT.json')['snapshot_sha256']==sha(P/'ACCEPTED_SNAPSHOT.json')
base=rd(Path('F:/Sefaria_QA/tamid152_correction_20261129/FINAL_SNAPSHOT.json'))
bids={x['id']:x for x in base['records']};nids={x['id']:x for x in current['records']}
assert all(nids[k]==v for k,v in bids.items())
new=[nids[k] for k in nids.keys()-bids.keys()];assert len(new)==3 and all(x['layer']=='edges' and 'supersedes' not in x for x in new)
bc={(x['segment_id'],x['layer']):x for x in base['coverage']};nc={(x['segment_id'],x['layer']):x for x in current['coverage']}
assert bc.keys()==nc.keys()
changed=[dict(segment_id=k[0],ref=mp[k[0]],layer=k[1],before=bc[k],after=nc[k]) for k in bc if bc[k]!=nc[k]]
assert len(changed)==2 and {x['ref'] for x in changed}=={'Tamid 27a:12','Tamid 28b:3'} and all(x['layer']=='edges' for x in changed)
assert all(set(x['before']['record_ids'])<=set(x['after']['record_ids']) for x in changed)
assert current['open_tails']==base['open_tails'] and current['review_state']==base['review_state']=='unreviewed' and not current['ml_eligible']
expected={'tam177.repair.gates_objection':('tam004.seven_gates','tam004.court_gates'),'tam177.repair.arcade_east_objection':('tam006.no_arcades','tam006.east'),'tam177.repair.arcade_west_objection':('tam006.no_arcades','tam006.west')}
evidence=[];duplicate_checks=[]
for x in sorted(new,key=lambda x:x['id']):
 c=x['content'];assert (c['source_id'],c['target_id'])==expected[x['id']] and c['relation']=='objection' and c['explicitness']=='source_explicit'
 duplicates=[y['id'] for y in current['records'] if y['release_state']=='valid' and y['layer']=='edges' and y['content']==c]
 assert duplicates==[x['id']];duplicate_checks.append(dict(id=x['id'],same_relation_and_endpoints=duplicates))
 for e in x['evidence']:
  ref=mp[e['segment_id']];assert texts[ref][e['start_char']:e['end_char']]==e['quote']
  evidence.append(dict(edge_id=x['id'],ref=ref,**e,quote_sha256=hashlib.sha256(e['quote'].encode()).hexdigest()))
deps=['tam004.seven_gates','tam004.court_gates','tam004.gates_q','tam004.abaye_guards','tam004.rava_tannaim','tam004.abaye_answer','tam004.rava_answer','tam006.no_arcades','tam006.east','tam006.west','tam006.masonry','tam006.masonry_answer','tam006.masonry_east','tam006.masonry_west','tam006.verse_arcade']
assert all(nids[k]==bids[k] and nids[k]['release_state']=='valid' for k in deps)
exports=[]
for folder in ['export_a','export_b']:
 exports.append({q.relative_to(P/folder).as_posix():sha(q) for q in (P/folder).rglob('*') if q.is_file()})
assert exports[0]==exports[1]
assert all(sha(q['path'])==q['sha256'] for q in checks)
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
save('validation.json',dict(status='PASS_EXACT_SUCCESSOR_BOUNDED',checked_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),manifest_sha256=sha(P/'MANIFEST_FINAL.json'),packet_file_count=len(manifest['files']),source_schema_protocol_runner_contract_pins='PASS; rechecked by imported read-only177 mechanical validator and current runner.load',full_chain_read_only_replay=chain,chain_access='All18accepted proposal files accessible in promotedpacket; no inaccessible-chain qualification required',ownership=owner,authorization=dict(path=str(P/'AUTHORIZATION.json'),sha256=sha(P/'AUTHORIZATION.json'),metadata_only_rebinding=True),existing_records_unchanged=True,new_records=3,supersessions=0,existing_coverage_cells_changed=changed,new_coverage_cells=0,duplicate_edge_check=duplicate_checks,export_bytes_sha256_equal=True,export_files=len(exports[0]),input_checks=checks,inputs_unchanged=True,producer_mutation=False,method='Imported177 validate.py performs read-only checks; no177 script run as main and no frozen177 file written. New18-chain replay executed independently in memory. External19df81b verdict content not used as judgment.',initial_console_event='Looked for MANIFEST.json; packet uses MANIFEST_FINAL.json. Correct path discovered from directory inventory; expected manifest pin passes.'))
save('evidence.json',dict(producer_snapshot_sha256=sha(P/'ACCEPTED_SNAPSHOT.json'),source_sha256=j['source_sha256'],offset_convention='Unicode codepoint half-open original substrings including markup; each quote one actual ref',new_edges=new,exact_evidence=evidence,unchanged_dependent_records=[dict(record=nids[k],canonical_record_sha256=hashlib.sha256(runner.encoded(nids[k])).hexdigest()) for k in deps],source_reader_sha256=sha(R/'delegated161/reading.json'),frozen_comparison_sha256=sha(R/'delegated177/comparison.json')))
save('verdict.json',dict(verdict='PASS_BOUNDED_EXACT_SUCCESSOR_RECHECK',scope=['177-P1','177-P2'],base_snapshot_sha256=auth['base_snapshot_sha256'],producer_snapshot_sha256=sha(P/'ACCEPTED_SNAPSHOT.json'),proposal_sha256=sha(P/'PROPOSAL.json'),manifest_sha256=sha(P/'MANIFEST_FINAL.json'),assessment=[dict(finding='177-P1',result='RESOLVED_AT_EXACT_SUCCESSOR',reason='The seven-gate teaching now objects to the five-guarded-gates formulation. This represents the local inference that five is the total, not a contradiction of guarding only five; the uncertainty note explicitly scopes that reading. Unchanged Abaye and Rava answers retain both reconciliations. Direction is challenger to challenged source.'),dict(finding='177-P2',result='RESOLVED_AT_EXACT_SUCCESSOR',reason='The baraita prohibition now objects to both eastern and western arcade claims. This is one local objection with two existing target claims; it is not two independent occurrences. Verse support and Rav Hisda masonry answer/qualifications remain active and unchanged. No duplicate relation with identical endpoints exists.')],limitations=['Bounded successor recheck only; no whole207 or whole-tractate acceptance.','Owner/epoch and scoped authorization verified from current bytes; historical timing of every older handoff is not newly reconstructed.','PR22 f9950fe publication reported by coordinator; this local packet/source recheck does not independently fetch or certify remote publication.','Stale wording in new-record uncertainty fields refers to detached preparation; retained historical provenance, not a new claim that final review already occurred.','174-P1 withdrawal per delegated180 retained; this repair does not touch that issue.','174 reader R1-R4,177 reader defects, Yoma external-context gap and lexical uncertainty remain unresolved by this repair.','Original source-only readings and initial comparison/adjudication history remain immutable.'],new_review_credit=0,source_coverage_added=0,full_admission=False,ml_eligible=False,human_certification=False,producer_mutation=False))
save('hashes.json',dict(files=[dict(path=q.name,sha256=sha(q),bytes=q.stat().st_size) for q in sorted(O.iterdir()) if q.is_file() and q.name!='hashes.json'],producer_mutation=False,review_credit_added=0))
print('PASS',sha(O/'verdict.json'),sha(O/'hashes.json'))
