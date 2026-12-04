"""Detached Arakhin repair preparation. Never calls submit or writes job store."""
import copy
import json
from pathlib import Path
import sys

REPO = Path('C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study')
sys.path.insert(0, str(REPO/'research/bavli_production_v1'))
import runner as r

OUT = Path(__file__).resolve().parent
JOB = Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_arakhin')
BASE = '805b7026fa601c02367bf539f022f2faec850f3e017994b67c40b7dc0f4b311a'
pointer = (JOB/'CURRENT.json').read_bytes()
owner = (JOB/'OWNER.json').read_bytes()
assert json.loads(pointer)['snapshot_sha256'] == BASE
j, segments = r.load(JOB)
source = list(segments.values())
byref = {x['ref'].split(' ', 1)[1]: x for x in source}
state = r.current(JOB)
byid = {x['id']: x for x in state['records']}
def emit(name, value):
    r.immutable(OUT/name, r.encoded(value))
def evidence(ref):
    x = byref[ref]
    return dict(segment_id=x['id'], start_char=0, end_char=len(x['text']), quote=x['text'])

# Explicit independently reasoned dispositions, not an assertion-mode lookup.
decisions = {
 'ar.e1.b004.head_exempt_hyp.p': ('Rejected head-tefillin exemption proposed from the arm/head dependency; 3b:12 says neither tefillin component prevents the other. The head placement objection is answered at3b:13–14.', ['3b:10','3b:11','3b:12','3b:13','3b:14']),
 'ar.e1.b004.shofar_exempt_trumpet.p': ('Abandoned first exemption rationale:3b:16 distinguishes the priests\' year-round trumpets from the Rosh Hashanah shofar; the Gemara then supplies a different Jubilee-based rationale.', ['3b:15','3b:16','3b:17','4a:1']),
 'ar.e1.b004.shofar_no_jubilee.p': ('Rejected Jubilee-based exemption hypothesis;4a:1 retains priests in monetary release and emancipation despite their distinct land-redemption rules, and maintains their Rosh Hashanah obligation.', ['3b:17','4a:1']),
 'ar.e1.b005.no_join_hyp.p': ('Rejected proposed non-joining rule: although the outsider cannot eat the priest\'s restricted food,4a:6 allows joining because the priest can eat the outsider\'s food.', ['4a:5','4a:6']),
 'ar.e1.b005.no_zimmun_hyp.p': ('Rejected exemption hypothesis based on sacrificial eating effecting atonement;4a:4 applies eating and satiation to these eaters and retains the zimmun obligation.', ['4a:3','4a:4']),
 'ar.e1.b005.priest_no_value_redemption.p': ('Proposed exclusion within Abaye\'s second explanatory attempt, not an operative exemption. The inclusive teaching defeats it; Rava challenges the underlying redemption/valuation method at4a:14, and4a:15 replaces the rationale with an explicitly alternatively attributed explanation.', ['4a:13','4a:14','4a:15']),
 'ar.e1.b005.priest_no_value_shekel.p': ('Proposed exclusion within Rava\'s Ben Bukhri explanation, defeated by the inclusive teaching. Abaye then rejects this use of the shekel verse at4a:12; later explanations replace the rationale.', ['4a:7','4a:10','4a:11','4a:12','4a:13','4a:14','4a:15']),
 'ar.e1.b006.androgynos_female_hyp.p': ('Rejected alternative female-valuation proposal in the baraita;4b:5 requires definite male or definite female and excludes androgynos from both fixed-valuation categories, without denying market-value vows.', ['4b:4','4b:5']),
 'ar.e1.b006.androgynos_no_damim_hyp.p': ('Rejected proposed market-value exclusion in the baraita;4b:4 includes androgynos. The later4b:21–23 discussion reallocates the verse to whole-person assessment, rather than reinstating exclusion from ordinary market-value vows.', ['4b:4','4b:21','4b:22','4b:23']),
 'ar.e1.b006.explicit_alt_hyp.p': ('Rejected supposition within the second איכא דאמרי version only:4b:11 retains means assessment despite the proposed resemblance to an explicitly specified undertaking. The opposite first version at4b:10 remains separately reported; no harmonization or final ruling is inferred.', ['4b:10','4b:11']),
 'ar.e1.b006.honor_dependency_hyp.p': ('Rejected proposed dependency in Rava\'s explanation of the inclusive verse at4b:22–23; it is not an operative exclusion. Abaye\'s challenge and4b:24–5a:9 introduce sanctuary/altar, intrinsic/value and fitness distinctions;5a:11–12 retains an unresolved personal-head-value altar inquiry.', ['4b:22','4b:23','4b:24','4b:25','4b:26','4b:27','4b:28','5a:1','5a:2','5a:3','5a:4','5a:5','5a:6','5a:7','5a:8','5a:9','5a:10','5a:11','5a:12']),
 'ar.e1.b006.tumtum_female_hyp.p': ('Rejected alternative female-valuation proposal in the baraita;4b:5 requires definite male or definite female and excludes tumtum from both fixed-valuation categories, without denying market-value vows.', ['4b:4','4b:5']),
 'ar.e1.b006.tumtum_no_damim_hyp.p': ('Rejected proposed market-value exclusion in the baraita;4b:4 includes tumtum. The later4b:21–23 discussion reallocates the verse to whole-person assessment, rather than reinstating exclusion from ordinary market-value vows.', ['4b:4','4b:21','4b:22','4b:23']),
}
mapping = {old: 'ar.e1.repair20261130.'+old.removeprefix('ar.e1.') for old in decisions}
mapping['ar.e1.b005.shmuel'] = 'ar.e1.repair20261130.shmuel_authority'
changes = {}
judgments = []
for old, (status, refs) in decisions.items():
    item = copy.deepcopy(byid[old])
    item.update(id=mapping[old], supersedes=old)
    item['content']['local_status'] = status
    # Preserve original evidence and add the exact continuation supporting status.
    seen = {json.dumps(e,sort_keys=True) for e in item['evidence']}
    for ref in refs:
        e = evidence(ref)
        if json.dumps(e,sort_keys=True) not in seen:
            item['evidence'].append(e)
            seen.add(json.dumps(e,sort_keys=True))
    item['uncertainty'] = list(item['uncertainty']) + ['Bounded nonblind repair preparation; independent exact-version review still required.']
    changes[old] = item
    judgments.append(dict(record_id=old, old_record_sha256=r.sha(r.encoded(byid[old])), classification='confirmed_position_status_stage_defect',
        rationale=status, continuation_refs=refs, replacement_id=item['id'], claim_unchanged=True))

old = 'ar.e1.b005.shmuel'
item = copy.deepcopy(byid[old]); item.update(id=mapping[old], supersedes=old)
item['content'].update(role='quoted_authority', surface='שמואל', scope='Shmuel is the quoted authority of the Megillah-over-service teaching reported by Rav Yehuda; original composite wording remains in evidence and superseded record.')
item['uncertainty'] = ['Bounded nonblind attribution correction; independent exact-version review still required.']
changes[old] = item
reporter = copy.deepcopy(item)
reporter.pop('supersedes'); reporter['id']='ar.e1.repair20261130.rav_yehuda_reporter'
reporter['content'].update(candidates=['Rav Yehuda'],role='transmitter',surface='רב יהודה',scope='Rav Yehuda reports Shmuel in the explicit אמר chain; not an independently attributed rival position.')
judgments.append(dict(record_id=old,old_record_sha256=r.sha(r.encoded(byid[old])),classification='confirmed_attribution_role_defect',
    rationale='אמר רב יהודה אמר שמואל distinguishes reporter Rav Yehuda from quoted authority Shmuel.',continuation_refs=['4a:1','4a:2','4a:3','4a:4'], replacement_id=item['id'],new_reporter_id=reporter['id']))

# Graph closure: change only IDs required by revised dependencies, preserving content.
def deps(item):
    return set(item['links']) | {item['content'][k] for k in ('claim_id','question_id','source_id','target_id') if item['content'].get(k)}
while True:
    added = False
    for item in state['records']:
        if item['release_state'] == 'valid' and item['id'] not in mapping and deps(item) & mapping.keys():
            mapping[item['id']] = 'ar.e1.repair20261130.dep.'+item['id'].removeprefix('ar.e1.')
            value = copy.deepcopy(item); value.update(id=mapping[item['id']],supersedes=item['id'])
            changes[item['id']] = value; added = True
    if not added: break
for item in changes.values():
    item['links'] = [mapping.get(k,k) for k in item['links']]
    for field in ('claim_id','question_id','source_id','target_id'):
        if item['content'].get(field): item['content'][field] = mapping.get(item['content'][field],item['content'][field])
records = list(changes.values()) + [reporter]
for item in records:
    for managed in ('release_state','review_state','ml_eligible'):
        item.pop(managed,None)
coverage = []
role_sid = reporter['evidence'][0]['segment_id']
for cell in state['coverage']:
    if set(cell['record_ids']) & mapping.keys() or (cell['segment_id']==role_sid and cell['layer'] in ('attributions','reconciliation')):
        value = copy.deepcopy(cell); value.pop('proposal_execution',None)
        value['record_ids'] = [mapping.get(k,k) for k in value['record_ids']]
        if cell['segment_id']==role_sid and cell['layer']=='attributions': value['record_ids'].append(reporter['id'])
        value['rationale'] += ' Detached bounded repair: preserve source-set coverage; substitute exact corrected status/role records and required dependencies.'
        coverage.append(value)
proposal = dict(schema_version=r.VERSION, tractate=j['tractate'], **json.loads(owner),
    source_sha256=j['source_sha256'],schema_sha256=j['schema_sha256'],protocol_sha256=j['protocol_sha256'],
    execution=dict(route='interactive_agent',agent_id='/root/export_repair_20261130',model_id=None),
    records=records,coverage=coverage,open_tails=state['open_tails'])
candidate = r.validate_apply(copy.deepcopy(state),proposal,segments,j)
proposal_hash = r.sha(r.encoded(proposal)); candidate['proposals'] = state['proposals'] + [proposal_hash]
candidate_hash = r.sha(r.encoded(candidate))

# Full historic replay against the pinned source and exact historic owner records.
replayed = r.empty()
for h in state['proposals']:
    raw=(JOB/'proposals'/f'{h}.json').read_bytes(); assert r.sha(raw)==h
    p=json.loads(raw)
    historic_owner = JOB/'ownership_history'/f"{p['epoch']}.json"
    authorized = r.read(historic_owner) if historic_owner.exists() else json.loads(owner)
    assert authorized == dict(owner=p['owner'],epoch=p['epoch'])
    prior=replayed['proposals']; replayed=r.validate_apply(replayed,p,segments,j); replayed['proposals']=prior+[h]
assert r.encoded(replayed)==r.encoded(state)
again=r.validate_apply(replayed,proposal,segments,j);again['proposals']=state['proposals']+[proposal_hash]
assert r.encoded(again)==r.encoded(candidate)
for layer in r.LAYERS:
    a={c['segment_id'] for c in state['coverage'] if c['layer']==layer and c['extraction_state']=='completed'}
    b={c['segment_id'] for c in candidate['coverage'] if c['layer']==layer and c['extraction_state']=='completed'}
    assert a==b and len(a)==130
assert (JOB/'CURRENT.json').read_bytes()==pointer and (JOB/'OWNER.json').read_bytes()==owner

retained=[]
for name in ('ownership_omer','ownership_two_loaves','ownership_showbread'):
    rid='ar.e1.b005.'+name+'.p'
    retained.append(dict(record_id=rid,record_sha256=r.sha(r.encoded(byid[rid])),classification='detector_candidate_not_confirmed_error',
        rationale='The named holder is priests as reported and the condition explicitly identifies their ownership argument. Asserted locally can coherently describe their reported argument, not its endorsement by Rabban Yohanan ben Zakkai. Source4a:8 frames it as the priests\' self-interested derivation; no automatic enum substitution is justified.',
        optional_recommendation='A future reviewed enrichment may explicitly mark reported contested argument; current record and claim preserved.',
        source_refs=['4a:7','4a:8','4a:9','4a:10']))
emit('PROPOSAL.json',proposal)
emit('CANDIDATE_SNAPSHOT.json',candidate)
emit('BASE_BINDING.json',dict(job_id='bavli_arakhin',snapshot_sha256=BASE,owner=json.loads(owner),
    current_sha256=r.sha(pointer),source_sha256=j['source_sha256'],schema_sha256=j['schema_sha256'],protocol_sha256=j['protocol_sha256'],
    runner_sha256=r.sha((REPO/'research/bavli_production_v1/runner.py').read_bytes()),detached_only=True))
emit('SEMANTIC_JUDGMENTS.json',dict(exposure='Nonblind producer repair: defect register and producer records seen before source review; not independent reading credit',
    source_review_scope='Arakhin3b:4 through5a:15, including alternative versions and renewed unresolved inquiries; limited analog chain cohort audit separately documented',
    status_candidates=16,confirmed_status_defects=13,not_confirmed_status_errors=3,confirmed_role_defects=1,
    judgments=judgments,retained_candidates=retained,independent_recheck_required=True))
emit('SOURCE_WINDOW.json',[x for x in source if 55<=source.index(x)<=132])
emit('VALIDATION.json',dict(status='PASS_OFFLINE_ONLY',base_snapshot_sha256=BASE,proposal_sha256=proposal_hash,
    hypothetical_snapshot_sha256=candidate_hash,historic_proposals_replayed=len(state['proposals']),
    additional_detached_proposals_replayed=1,new_records=len(records),supersessions=len(changes),dependency_only_supersessions=len(changes)-14,
    updated_existing_coverage_cells=len(coverage),completed_segments_each_layer=130,new_coverage=0,
    owner_unchanged=True,current_unchanged=True,canonical_promoted=False,independent_semantic_review=False))
print(json.dumps(r.read(OUT/'VALIDATION.json'),sort_keys=True))
