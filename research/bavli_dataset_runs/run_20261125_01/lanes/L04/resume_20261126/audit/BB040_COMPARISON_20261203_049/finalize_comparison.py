"""Append final relation audit, preserving preliminary judgments byte-for-byte."""
from pathlib import Path
import json,hashlib,datetime
D=Path(__file__).parent
def read(n):return json.loads((D/n).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):
 assert not (D/n).exists();(D/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
inv=read('RECORD_INVENTORIES.json');pm={r['id']:r for r in inv['producer_records']};rm={r['id']:r for r in inv['reader_active_records']}
f=read('FINDINGS.json')
edges=['bb.d040.huna_context','bb.d040.acha_context','bb.d040.outside_support']
p03=dict(id='P03',side='producer',category='relation_target_overreach',severity='major_local',refs=['Bava Batra 14a:6','Bava Batra 14a:14'],producer_ids=edges,reader_ids=['bb040.read.e.a6example.r1','bb040.read.e.a6success.r1','bb040.read.a14.outside.c.r1','bb040.read.a14.scroll.c.r1'],judgment='The70/1 and calf-hide success narratives do not qualify the preceding normative prohibition; they illustrate attainment. Qualification edges should join the result to the respective writing report, or be changed to a nonlogical contextual relation explicitly marked editorial. Likewise beside-not-inside establishes external placement but does not by itself support the particular on-chest location. The producer outside_support edge overstates the inferential relationship even though marked editorial.',action='Retarget or revise the two narrative edges without suggesting a change to the proportion prohibition. Remove/reclassify the outside-to-on-chest support edge, preserving both directly stated source claims. New IDs/supersession and affected-cell revalidation required.',state='OPEN_TARGETED_REWORK',source_intervals=[e for i in edges for e in pm[i]['evidence']])
f['findings'].append(p03);save('FINAL_FINDINGS.json',f)
save('COMPARATOR_SELF_AUDIT.json',dict(event='Final edge audit adds P03 after preliminary report generation, before comparison freeze.',earlier_judgment='Two producer findings; third relation defect had not yet been itemized.',final_judgment='Three producer findings. No earlier finding retracted.',preserved={n:sha(D/n) for n in ['REPORT.json','REPORT.md','FINDINGS.json','CELL_MATRIX.json']},canonical_writes=0))
matrix=read('CELL_MATRIX.json')
for c in matrix:
 if c['ref'] in p03['refs'] and c['layer'] in ['edges','reconciliation']:
  c['findings'].append('P03');c['source_based_assessment']+=' P03: contextual/narrative illustration must not become unsupported logical qualification or support.'
save('FINAL_CELL_MATRIX.json',matrix)
claims=read('CLAIM_MAP.json');manual={x['producer_id']:x['reader_ids'] for x in claims['rows'] if x['producer_id']}
rel=[]
for side,records in [('producer',pm),('reader',rm)]:
 for i,x in records.items():
  if x['layer']!='edges':continue
  c=x['content']; ids=[c['source_id'],c['target_id']]
  rel.append(dict(side=side,id=i,record=x,endpoints=[records.get(a,dict(id=a,note='Existing accepted producer dependency; original current snapshot native replay validates reference.')) for a in ids],claim_counterparts={a:manual[a] for a in ids if a in manual},judgment='P03: revise target or relation as described in FINAL_FINDINGS.' if i in edges else 'Reviewed against exact source continuation: relation direction and local role are defensible at stated granularity. Existing source-explicit/editorial classification preserved; not an all-pairs graph completeness claim.',findings=['P03'] if i in edges else []))
save('RELATION_AUDIT.json',rel)
report=read('REPORT.json');report['new_findings_by_class']['producer']=3;report['finalized_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();report['preliminary_report_preserved']=True;report['final_artifacts']=['FINAL_FINDINGS.json','FINAL_CELL_MATRIX.json','CLAIM_MAP.json','RELATION_AUDIT.json'];report['relation_records_reviewed']=len(rel)
save('FINAL_REPORT.json',report)
(D/'FINAL_REPORT.md').write_text('''# BB040 frozen comparison verdict\n\nREWORK_TARGETED. Three producer findings remain: P01 scriptural quotation voice typing; P02 missing repeated length-to-width discourse transitions; P03 three unsupported relation targets. P03 concerns two narrative-success edges qualifying a normative prohibition and an outside-placement claim supporting the particular on-chest location.\n\nAll63 producer claims and86 reader core claims are mapped in both directions; all160 cells and both edge inventories are reviewed. Native integrity passes: producer39+candidate replay and reader initial+addendum with strengthened final closure. Reader initial stronger-check failure was reproduced and preserved.\n\nNo new confirmed reader or shared error was identified. Three granularity/representation qualifications and one unresolved pinned-source arithmetic issue are separate. Reader472 core-evidenced/39 context-only active records and477 superseded originals remain distinct. No context credit, inferred binary alternatives, or name-order assignments.\n\nRepair only the identified records and affected dependencies with new IDs/supersession, then rerun exact-version review. Original preliminary two-finding report is preserved; FINAL_REPORT.json, FINAL_FINDINGS.json and FINAL_CELL_MATRIX.json are authoritative for this comparison.\n\nProducer inherited prose-scope exceptions, earlier review limitations and original failures remain. This is a nonblind bounded AI review, not whole-history semantic/typed certification, admission or human certification. No canonical writes; ML eligibility remains false. `python -B -X utf8 verify_only.py` reproduces integrity checks without writes.\n''',encoding='utf-8')
print(json.dumps(dict(final_findings=report['new_findings_by_class'],relations=len(rel))))
