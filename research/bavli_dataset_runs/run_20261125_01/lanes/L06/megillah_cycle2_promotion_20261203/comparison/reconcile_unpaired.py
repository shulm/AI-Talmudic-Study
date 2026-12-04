import pathlib,json,hashlib,datetime
B=pathlib.Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
M=read(B/'EXACT_MAPPINGS.json');P=read(B.parent/'megillah_cycle2_detached_20261202/proposal_v2.json')
rows=[]
for r in P['records']:
 if M['producer_to_reader'][r['id']]:continue
 id=r['id']; related=[]
 if id.startswith('mg31d_a_anon_'):
  explanation='Additional anonymous connective-frame attribution, explicitly excludes named/quoted voices. Reader represents questions or continuation under existing prologue scope; no additional named speaker or competing position inferred.'
 elif id=='mg31d_a_levi13':
  related=['reader2.a13'];explanation='Same Levi tradition and ancestral transmission. Candidate strings לוי versus רבי לוי prevented literal-name mapping; roles transmitter versus position_holder emphasize different aspects. Reader chain lists ancestors; producer chain also lists Levi. These are not conflicting speakers.'
 elif id=='mg31d_e_limited':
  related=['reader2.c11b','reader2.c4'];explanation='Restricted בימי claim qualifies inherited general formula. Reader preserves the restriction and prior claim with different edge targeting; extra direct producer qualification is source-supported.'
 elif id.startswith('mg31d_e_restricted_'):
  explanation='Direct support from an enumerated בימי example to restricted formula. Reader groups enumeration through the five-occurrence claim; direct producer relation adds no new textual proposition.'
 elif id=='mg31d_e_tamar_support':
  related=['reader2.c14tamar','reader2.c14k','reader2.c14p'];explanation='Tamar example supports the conditional modesty reward; reader routes granular proof/reward claims separately. Initial causal construal remains challenged and corrected in both.'
 elif id=='mg31d_e_brothers_answer':
  related=['reader2.c15repeat','reader2.q13'];explanation='Repeated brothers tradition resolves utility question via prophetic descent in the full explanation. This direct answer edge abbreviates that chain; reader retains constituent propositions.'
 elif id.startswith('mg31d_e_dimensions_'):
  related=['reader2.c17space','reader2.c17room','reader2.c17wing1','reader2.c17wing2','reader2.c17miracle'];explanation='Dimension premises directly support miracle conclusion; reader routes through where-Ark question. Source-supported transitive compression; both wing occurrences remain distinct in evidence.'
 else:raise AssertionError(id)
 rows.append(dict(producer_id=id,producer_content=r['content'],producer_evidence=r['evidence'],related_reader_ids=related,adjudication=explanation,required_producer_correction=False))
assert len(rows)==18
out=dict(status='ADDITIVE_UNPAIRED_AND_RELATION_RECONCILIATION',original_freeze_sha256=sha(B/'COMPARISON_FREEZE_MANIFEST.json'),producer_unpaired_records=rows,reader_unpaired=[dict(id='reader2.a4',adjudication='Pre-core context attribution at10b4; not missing core material. Prior scope remains inherited, no new-core credit.')],relation_differences=[dict(reader_id='reader2.e8analogy',reader_relation='analogy',producer_relation='support',adjudication='The shared day wording provides analogical support; more specific reader relation versus generic supported relation.'),dict(reader_id='reader2.e17resolution',reader_relation='local_resolution',producer_relation='support',adjudication='Miracle conclusion resolves local spatial problem and supports non-measurement tradition; representation emphasizes different argument functions.')],mapping_caution='Empty reverse mapping means no directly paired reader record, not unchecked producer record. Context maps to dependency anchors are not equivalence claims.',bounded_verdict_unchanged=True,canonical_changes=0)
(B/'UNPAIRED_RECONCILIATION_ADDENDUM.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
manifest=dict(frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),original_freeze_sha256=sha(B/'COMPARISON_FREEZE_MANIFEST.json'),files={n:sha(B/n) for n in ['UNPAIRED_RECONCILIATION_ADDENDUM.json','reconcile_unpaired.py']})
(B/'ADDITIVE_FREEZE_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
print(json.dumps({n:sha(B/n) for n in ['UNPAIRED_RECONCILIATION_ADDENDUM.json','ADDITIVE_FREEZE_MANIFEST.json']},indent=2))
