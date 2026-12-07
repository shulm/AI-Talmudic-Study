"""Append-only independent self-review; no comparison input."""
import pathlib,json,hashlib,datetime,copy,collections
import jsonschema
O=pathlib.Path(__file__).parent
C=pathlib.Path('C:/Users/David/.codex/worktrees/bavli-l06-production/AI Talmudic Study/research/bavli_production_v1')
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def freeze(name,x):
    b=(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
    with (O/name).open('xb') as f:f.write(b)
    return sha(b)
p=json.loads((O/'FIRST_READING.json').read_bytes()); byid={r['id']:r for r in p['records']}
revisions=[];mapping={};reasons=[]
for key in ['exile_report','nineveh']:
    old=byid['ind.m01.'+key+'.a'];new=copy.deepcopy(old)
    new['id']=old['id']+'.selfreview001';new['supersedes']=old['id'];new['content']['role']='quoted_authority'
    revisions.append(new);mapping[old['id']]=new['id']
    reasons.append(dict(prior=old['id'],replacement=new['id'],reason='דאמר מר introduces an unnamed quoted authority; refine the prior generic speaker role. No named master or external transmitter is invented.'))
# The schema already permits null question IDs; add explicit native answer links
# where the wording directly supplies an answer to an extracted question.
for key,q in [('surplus','amram'),('solomon_end','solomon'),('solomon_unique','solomon_restored'),('jerusalem','sennacherib'),('darius_seven','darius'),('cyrus_boast','cyrus'),('settled_answer','settled'),('belshazzar_sum','calculation'),('fortyfive_sum','fortyfive'),('ctx_wrong_start','ctx_correct'),('ctx_partial','ctx_fourteen'),('ctx_visitation','ctx_verses')]:
    old=byid['ind.m01.'+key+'.p'];new=copy.deepcopy(old);qid='ind.m01.'+q+'.q'
    new['id']=old['id']+'.selfreview001';new['supersedes']=old['id'];new['content']['question_id']=qid
    new['links'].append(qid);revisions.append(new);mapping[old['id']]=new['id']
    reasons.append(dict(prior=old['id'],replacement=new['id'],reason='Bind position to its explicit native question; preserve previous null-link reading.'))
coverage=copy.deepcopy(p['coverage'])
for c in coverage:c['record_ids']=[mapping.get(r,r) for r in c['record_ids']]
delta={k:copy.deepcopy(v) for k,v in p.items() if k not in ['records','coverage']};delta['records']=revisions;delta['coverage']=coverage
delta_sha=freeze('CORRECTION_001.json',delta)
log_sha=freeze('SELF_REVIEW_001.json',dict(actual_utc=utc(),basis='Independent self-review of own frozen native records and already-read source; no producer/comparator exposure.',changes=reasons,failures=[],first_reading_sha256=sha((O/'FIRST_READING.json').read_bytes()),first_reading_unchanged=True))
# Explicit resolved view contains only current records; the immutable delta holds lineage.
resolved=copy.deepcopy(p);resolved['records']=[copy.deepcopy(r) for r in p['records'] if r['id'] not in mapping]+copy.deepcopy(revisions);resolved['coverage']=coverage
for r in resolved['records']:r.pop('supersedes',None)
rh=freeze('FINAL_NATIVE_READING.json',resolved)
schema=json.loads((C/'schema.json').read_bytes());jsonschema.Draft202012Validator(schema).validate(delta);jsonschema.Draft202012Validator(schema).validate(resolved)
active={r['id']:r for r in resolved['records']}
for r in resolved['records']:
    assert all(x in active for x in r['links'])
    if r['layer']=='positions':
        assert active[r['content']['claim_id']]['layer']=='claims'
        q=r['content']['question_id'];assert q is None or active[q]['layer']=='questions'
for c in coverage:
    for rid in c['record_ids']:
        r=active[rid];assert c['layer']=='reconciliation' or r['layer']==c['layer']
        assert any(e['segment_id']==c['segment_id'] for e in r['evidence'])
assert len(coverage)==160 and len({(c['segment_id'],c['layer']) for c in coverage})==160
assert all(r['supersedes'] in byid and r['evidence']==byid[r['supersedes']]['evidence'] for r in revisions)
assert sha((O/'FIRST_READING.json').read_bytes())=='4abdeeb4ce281ad3291032fbd8b4e77cca19eadb9badba3a210fdd8fcbe01467'
vh=freeze('VALIDATION_FINAL.json',dict(actual_utc=utc(),passed=True,checks=['delta and resolved-view schema','all active links and position foreign keys','coverage references active records and in-scope evidence','160 distinct core cells','correction evidence unchanged from validated first reading','first reading byte hash unchanged'],record_counts=dict(collections.Counter(r['layer'] for r in resolved['records'])),correction_records=len(revisions),core_segments=20,core_cells=160,context_core_cells=0,scholarly_certification=False))
mh=freeze('FINAL_MANIFEST.json',dict(actual_freeze_utc=utc(),files={'FIRST_FREEZE_MANIFEST.json':sha((O/'FIRST_FREEZE_MANIFEST.json').read_bytes()),'FIRST_READING.json':sha((O/'FIRST_READING.json').read_bytes()),'CORRECTION_001.json':delta_sha,'SELF_REVIEW_001.json':log_sha,'FINAL_NATIVE_READING.json':rh,'VALIDATION_FINAL.json':vh,'correct_self_review_001.py':sha(pathlib.Path(__file__).read_bytes())},first_reading_frozen_before_comparison=True,comparison_exposure=False,producer_exposure=False,canonical_writes=False,core_scope='Megillah 11a:15-24;11b:1-10',core_segments=20,core_cells=160,context_core_cells=0,open_tails=resolved['open_tails'],context_read_through='Megillah 12a:5',review_state='unreviewed',ml_eligible=False,session_id=None,cost_telemetry=None,telemetry_status='unknown',lineage='FIRST_READING + CORRECTION_001 is append-only history. FINAL_NATIVE_READING is a standalone resolved view; revised IDs retained, supersedes omitted only in this view.'))
print(json.dumps(dict(final_manifest_sha256=mh,final_native_sha256=rh,correction_sha256=delta_sha,validation_sha256=vh,actual_completion_utc=utc())))
