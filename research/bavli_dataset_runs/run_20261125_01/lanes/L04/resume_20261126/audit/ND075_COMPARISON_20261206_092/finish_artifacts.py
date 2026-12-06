from verify_only import *
from datetime import datetime,timezone
history=read(P/'HISTORY_075.json')
for n,h in history['preserved_files'].items():assert sha(ROOT/n)==h
pol=ROOT/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/audit'
dump('HISTORY_AND_FAILURES.json',dict(actual_start_utc='2026-12-06 19:16:36 UTC',nonblind=True,producer_freeze_utc=read(P/'FREEZE_075.json')['frozen_at_utc'],reader_freeze_utc=read(R/'FINAL_MANIFEST.json')['frozen_utc'],producer_original_attempts=read(P/'ORIGINAL_ATTEMPTS.json'),reader_original_failures=read(R/'QA_SUMMARY.json')['failures'],reader_precomparison_self_audit=read(R/'self_audit.json'),historical_restrictions=history,policy_hashes={n:sha(pol/n) for n in ['ND121_LOCAL_REVIEW_RESTRICTIONS.json','ND121_ENGINEERING_POLICY/ANSWER_SET_STATUS_001.json','ND121_ENGINEERING_POLICY/ANSWER_SET_STATUS_ND121_002.json']},comparator_failures=[dict(stage='first supplemental closure check after native replay and both reader proposals',failure='AssertionError: comparator incorrectly required reconciliation record_ids to enumerate all source records; producer uses empty reconciliation with substantive rationale, which native schema allows.',disposition='Preserved verify_initial_failed.py; corrected comparator only. Native source/data unchanged.'),dict(stage='attempted diagnostic shell edit',failure='PowerShell ParserError Missing argument in parameter list caused by nested quoting; command not executed.',disposition='Retried using literal here-string Python input.')],credit=0,admission=False,ml_eligible=False))
maps=read(D/'CLAIM_MAPS.json')
for row in maps['producer_to_reader']:
 if row['producer_id'] in ['nd.r075.fatherlogic.c','nd.r075.stronger.c']:
  row['additional_producer_ids']=['nd.r075.without.q' if 'fatherlogic' in row['producer_id'] else 'nd.r075.nofather.q']
  row['disposition']='Producer premise claim plus rhetorical-consequence question together represent reader compound conditional claim.'
for row in maps['reader_to_producer']:
 if row['reader_id']=='ind77.alone.fatherlogic.c':row['producer_ids'].append('nd.r075.without.q')
 if row['reader_id']=='ind77.alone.aruslogic.c':row['producer_ids'].append('nd.r075.nofather.q')
dump('CLAIM_MAPS.json',maps)
recs=read(D/'RECORDS_COMPARED.json');r=recs['reader_active']
partial=[]
for x in r:
 if x['layer']=='questions' and x['content']['answer_set_status']=='partial':
  answers=[y['id'] for y in r if y['layer']=='edges' and y['content']['relation']=='answer' and y['content']['target_id']==x['id']]
  if not answers:partial.append(dict(id=x['id'],evidence=x['evidence'],other_incoming_edges=[y for y in r if y['layer']=='edges' and y['content']['target_id']==x['id']]))
dump('ANSWER_INVENTORY_UNCERTAINTY.json',dict(status='FIELD_UNCERTAINTY_NOT_SCHEMA_FAILURE',reader_partial_without_explicit_answer_edge=partial,restriction='No automatic bulk relabeling, no source-answer absence inference, no choice-QA certification. Producer none at67b5 retains context answer in scope notes without manufacturing core endpoint.'))
print('unanswered-partial metadata',len(partial))
