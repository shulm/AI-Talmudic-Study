import sys,json
from pathlib import Path
root=Path('C:/Users/David/.codex/worktrees/bavli-integration-release/AI Talmudic Study');sys.path.insert(0,str(root/'research/bavli_production_v1'));import runner as r
p=Path('F:/Sefaria_QA/status_adjudication_20261201');a=r.read(p/'ADJUDICATION.json');assert r.sha((p/'MANIFEST.json').read_bytes())=='af16f82cce2a2a3657861c671cc102322a658b59c2d6946fbe2e45a32afa1398';assert r.sha((p/'ADJUDICATION.json').read_bytes())=='a353c026f834aff5a4d3334dbc16f62b38e9adc83a7a50c6438466522e4202ae'
for f in r.read(p/'MANIFEST.json')['files']:
 raw=(p/f['path']).read_bytes();assert len(raw)==f['bytes'] and r.sha(raw)==f['sha256']
states={};sources={}
for j in a['jobs']:
 job=Path(j['job']);meta,ss=r.load(job);state=r.current(job);assert r.sha(r.encoded(state))==j['base_snapshot_sha256'];states[j['job_id']]={x['id']:x for x in state['records']};sources[j['job_id']]=ss
notes={
'055':('STAGE_SCOPE_UNDERSPECIFIED','Rav Ashi argues reductively under the learning interpretation;3a7 makes the other verse redundant under that assumption and retains teaching.','Rav Ashi counterfactual reductio under the learning interpretation; that reading is rejected at3a7, not a conclusion that inability to speak prevents learning.'),
'060':('STAGE_SCOPE_UNDERSPECIFIED','The proposed hearing function of באזניהם is met by למען ישמעו in3a10; its modal content is accurately preserved.','Proposed verse allocation raised against the one-ear exclusion, answered by למען ישמעו; not the final allocation of באזניהם.'),
'1078':('STAGE_SCOPE_UNDERSPECIFIED','The צריכא explains why a single teaching could falsely narrow Beit Shammai; both teachings forestall that inference.','Discarded single-teaching inference in צריכא; not actual Beit Shammai agreement on Shavuot before Sabbath.'),
'1079':('STAGE_SCOPE_UNDERSPECIFIED','The reciprocal צריכא possibility concerns what would follow without the other teaching, not an actual Beit Hillel concession.','Discarded single-teaching inference in צריכא; not actual Beit Hillel agreement in the ordinary case.'),
'110':('COHERENT_MODAL_OR_REPORT','The isolated cemetery act admits a possible alternative motive; aggregation of all signs differs. No actual motive is asserted.',None),
'111':('COHERENT_MODAL_OR_REPORT','גנדריפס is offered as a possible explanation of going alone at night; retain the printed term without invented diagnosis.',None),
'112':('COHERENT_MODAL_OR_REPORT','בעל מחשבות is an offered possibility for tearing clothing, not a categorical mental-state judgment.',None),
'1148':('COHERENT_MODAL_OR_REPORT','A person waiting for a wave is a viable alternative setup defeating proof of no intention; it is not refuted before a different proof is offered.',None),
'1149':('COHERENT_MODAL_OR_REPORT','Intent for the utensils is part of that alternative reading; the modal proposition does not establish a universal intention requirement.',None),
'115':('COHERENT_MODAL_OR_REPORT','Rav Pappa actually asserts a counterfactual retraction prediction.4a2 leaves its extent unresolved and never reports an actual retraction.',None),
'1150':('STAGE_SCOPE_UNDERSPECIFIED','קמל דלא גזרינן expressly declines the proposed rain-stream decree. The possibility statement itself need not be deleted.','Discarded proposed decree concerning a rainwater stream; conclusion is that the decree is not made.'),
'1151':('STAGE_SCOPE_UNDERSPECIFIED','The decree from wave heads to arches is not made;19a5 separately forbids immersion in arches.','Discarded decree against wave heads because of arches; preserve the independent prohibition on arches.'),
'138':('COHERENT_MODAL_OR_REPORT','The אם branch challenges the need for all signs when foolishness is established; it is not an unconditional final threshold.',None),
'139':('COHERENT_MODAL_OR_REPORT','The converse אם branch challenges classification if acts are not foolish. The subsequent isolated-act explanations answer the challenge.',None),
'460':('COHERENT_MODAL_OR_REPORT','The אם conditional exposes apparent inconsistency;9b5 places the cited ruling within another view. No unconditional attribution is made by this proposition.',None),
'463':('COHERENT_MODAL_OR_REPORT','The proposition reports a הוה אמינא, rather than adopting it; source distinguishes Rav Shisha objection from Rav Yosef conclusion.',None),
'498':('COHERENT_MODAL_OR_REPORT','Rava needs an alternative interpretation to defeat the oath proof. The wording אפשר does not state a historical divine refusal to retract.',None),
'500':('COHERENT_MODAL_OR_REPORT','עשוי introduces a competing interpretation of the verse as a proof critique, not an independent ruling rejecting Shmuel.',None),
'510':('STAGE_SCOPE_UNDERSPECIFIED','Rav Pappa offers non-sacrificial celebration against the initial proof; final מדבר derivation establishes sacrifice.','Alternative non-sacrificial reading used as an objection; final מדבר derivation establishes sacrificial meaning.'),
'512':('STAGE_SCOPE_UNDERSPECIFIED','Eating/drinking/celebrating is an escape proposed against inference to sacrifice; the fat verse then challenges it.','Proposed non-sacrificial reading under challenge from חלב חגי; not the concluded reading.'),
'514':('STAGE_SCOPE_UNDERSPECIFIED','Festival-time fat is an alternate parsing, then challenged by the all-year rule; subsequent command-count alternatives follow.','Alternate parsing proposed and challenged by the all-year overnight rule; not the final derivation.'),
'516':('COHERENT_MODAL_OR_REPORT','An extra negative command can answer redundancy as a possibility. The text proceeds through a further objection; no categorical settled command count is asserted.',None),
'518':('COHERENT_MODAL_OR_REPORT','Two negatives plus one positive remains a proof-blocking possibility; the text changes to a different derivation rather than disproving it.',None),
'529':('STAGE_SCOPE_UNDERSPECIFIED','Rav Ashi spending analogy is expressly answered in11a4 by knowledge of sacred funds versus the unaware messenger; Rava account returns.','Proposed spending analogy defeated by the knowledge distinction at11a4; not the surviving explanation of messenger liability.'),
'640':('COHERENT_MODAL_OR_REPORT','Rabbi Akiva asserts a missing-word counterfactual and explicitly contrasts the actual את wording. This is not an identification of heaven with God.',None),
'788':('STAGE_SCOPE_UNDERSPECIFIED','Exposed feet is an alternative to missing wings, answered by the decorum distinction between face and feet.','Proposed temporary exposure of feet, rebutted by the face/feet propriety distinction at13b11.'),
'789':('STAGE_SCOPE_UNDERSPECIFIED','Face visibility remains a valid premise; its extension to feet is what the following distinction defeats.','Face-exposure premise retained; transfer of that explanation to feet rebutted by13b11. Do not mark the entire mixed proposition false.'),
'858':('STAGE_SCOPE_UNDERSPECIFIED','Fear of being tested is proposed against the honesty inference, but the available claim of forgetting and never-learned wording answer it.','Proposed alternative motive answered within14a17; keep the later Torah versus commerce distinction.'),
'945':('COHERENT_MODAL_OR_REPORT','The second איכא דאמרי reports a conditional threat, whereas the first reports action. Assertion of the report does not assert that the threat was carried out.',None),
'RH23':('COHERENT_MODAL_OR_REPORT','This explicitly reports one side of Rabbi Zeira inquiry. Abaye response is then limited לדבריו דרבי זירא; neither a blanket exemption nor Abaye own categorical position follows.',None),
'RH24':('COHERENT_MODAL_OR_REPORT','This explicitly reports the liability alternative in the same inquiry. Preserve Abaye answer as interlocutor-relative, not an unqualified independent ruling.',None)}
rows=[]
for x in a['rows']:
 if x['cohort']!='audit_detector_candidate':continue
 rid=x['position_id'];key=('RH'+('23' if '.c23.' in rid else '24')) if x['job_id']=='bavli_rosh_hashanah' else rid.split('.c')[1].split('.')[0]
 classification,reason,clarify=notes[key];records=states[x['job_id']];ss=sources[x['job_id']]
 for idfield,hashfield,objfield in [('position_id','position_sha256','original_position'),('claim_id','claim_sha256','original_claim')]:
  rec=records[x[idfield]];assert rec==x[objfield] and r.sha(r.encoded(rec))==x[hashfield] and rec['release_state']=='valid'
 for e in x['evidence']:
  s=ss[e['segment_id']];assert s['ref']==e['ref'] and s['text_sha256']==e['text_sha256'] and s['text'][e['start_char']:e['end_char']]==e['quote']
 rows.append(dict(job_id=x['job_id'],position_id=rid,position_sha256=x['position_sha256'],claim_id=x['claim_id'],claim_sha256=x['claim_sha256'],source_refs=[e['ref'] for e in x['evidence']],classification=classification,confirmed_false_doctrine=False,independent_reason=reason,recommended_local_status=clarify,repair_scope='If preparing a bounded clarification, revise only this position local_status with immutable lineage and dependency closure; keep claim modality/content and initial record.' if clarify else 'No mandatory repair established; optional descriptive local_status refinement must preserve the proposition modality.',task_qualification='Do not use bare generic status as settled scholar-position label.'))
assert len(rows)==31
r.immutable(p/'independent/FINDINGS.json',r.encoded(rows));print({c:sum(x['classification']==c for x in rows) for c in ['COHERENT_MODAL_OR_REPORT','STAGE_SCOPE_UNDERSPECIFIED']})
