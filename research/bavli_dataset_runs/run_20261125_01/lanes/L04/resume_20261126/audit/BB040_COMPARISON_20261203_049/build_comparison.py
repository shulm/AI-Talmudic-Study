"""Serialize manually adjudicated bounded comparison; does not author source judgments heuristically."""
from pathlib import Path
import json,hashlib,subprocess,sys,datetime,collections
D=Path(__file__).parent
ROOT=Path('C:/Users/David/.codex/worktrees/bavli-l04-production/AI Talmudic Study')
P=ROOT/'research/bavli_dataset_runs/run_20261125_01/lanes/L04/resume_20261126/bava_batra/detached_20261203_040'
R=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/review_bava_batra_next20b_20261203')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):
 p=D/n; assert not p.exists(),n;p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
pins=[]
for p,h in [(P/'FREEZE_040.json','2f4a40e330fe9871d352959404c515b35a725740fd6dc7820840d8a46a8bc9a3'),(P/'DELIVERY_MANIFEST.json','079a7065fef7976fb01afb22dfab6a736bdeb63efef67f394e7fe9b037d26745'),(R/'FINAL_SOURCE_ONLY_RECEIPT.json','d245e2c787a54da233c9d754bba4dafc4cb9e51d35155d3e2e710d3cb8e1e00d')]:
 assert sha(p)==h;pins.append(dict(path=str(p),sha256=h))
for root,manifest in [(P,'DELIVERY_MANIFEST.json'),(R,'FINAL_SOURCE_ONLY_RECEIPT.json')]:
 for n,h in read(root/manifest)['files'].items():
  assert sha(root/n)==h;pins.append(dict(path=str(root/n),sha256=h))
for x in read(R/'exposure_initial.json')['permitted_files']:
 assert sha(Path(x['path']))==x['sha256'];pins.append(dict(path=x['path'],sha256=x['sha256']))
for x in read(P/'INHERITED_QUALIFICATIONS.json')['bindings']:
 assert sha(Path(x['path']))==x['sha256'];pins.append(x)
save('PINS.json',pins)
native=[]
for label,args in [('reader_final',[str(R/'verify_only.py')]),('producer_full39_plus1',[str(P/'author_040.py'),'--verify-only']),('reader_initial_failure',[str(R/'verify_only.py'),'--initial-only'])]:
 result=subprocess.run([sys.executable,'-B','-X','utf8',*args],cwd=ROOT,capture_output=True,text=True,encoding='utf-8')
 native.append(dict(label=label,command=[sys.executable,'-B','-X','utf8',*args],returncode=result.returncode,stdout=result.stdout,stderr=result.stderr))
 assert (result.returncode==0)==(label!='reader_initial_failure')
 if label=='reader_initial_failure':assert "('scope_link', 'bb040.read.a10.double.c')" in result.stderr
save('NATIVE_REEXECUTION.json',native)
packet=read(R/'bounded_source_packet.json'); core={x['id']:x for x in packet['core']}; segs={x['id']:x for k in ['core','fully_reviewed_context','boundary_only_context'] for x in packet[k]}
pr=read(P/'PROPOSAL_040.json');rr=read(R/'self_audit_addendum.json')
pm={x['id']:x for x in pr['records']};rm={x['id']:x for x in rr['records']}
assert len(rm)==511
mapping='''sides=a3.resolve
torahcase=a4.resolve
otherroll=a4.books
centerroll=a4.torah
rollers=a4.rods
jerusalem=a4.practice
proportions=a5.long,a5.wide
six=a5.gevil
unknown=a5.unknown
huna_writes=a6.huna,a6.one
acha_writes=a6.aha,a6.success
death=a6.gaze,a6.death
ami_report=a7.ami
ami_possible=a7.moshe,@a7.torah
vine_report=a7.yanai
vine_possible=a7.vines
ark_dimensions=a8.length,a8.width,a8.height
rm_cubit=a8.cubit
tablets=a9.tlength,a9.twidth,a9.thick,a9.placed
rm_length12=a9.twelve
rm_remain3=a9.three
rm_walls=a9.walls
rm_scroll=a9.two
rm_verse=a10.verse
rm_double=a10.double,a10.rule,a10.include
rm_width6=a11.six
rm_width3=a11.three
rm_widthwalls=a11.walls
rm_clearance=a11.space
ry_cubit=a12.cubit
ry_tablets=a12.tlength,a12.twidth,a12.thick,a12.place
ry_length12=a12.twelve
ry_half=a12.half,a12.walls
ry_width6=a13.six
ry_width_remain=a13.remain
ry_width_walls=a13.walls
ry_pillars=a13.pillars
pillar_verse=a13.verse
ry_chest=a14.box
chest_verse=a14.boxverse
ry_on_chest=a14.scroll
side_verse=a14.scrollverse
ry_outside=a14.outside
ry_broken=a15.include,b1.shards,#a15b1.fullclaim
six_hyp=b1.six
ratio=b1.ratio
gap=b1.middle
temple_roll=b2.aha
fold=b2.ashi
board=b3.board
rm_side_inside=b3.side,b3.inside
rm_pillars_out=b4.out
huna_initial=b4.hunaintro
huna_verse=@b4.nameverse
huna_tablets=b4.hunaclaim
names=b5.names
ry_names_use=b5.other
both_names=b6.yes
yosef_allocation=b6.yosefintro
yosef_verse=b6.verse
yosef_teaching=b6.shards
resh_lakish=b7.exposition,b7.divine,@b7.shibarta
ry_rl_use=b7.other'''
def rid(k):return ('bb040.audit.'+k[1:]+'.c') if k.startswith('@') else ('bb040.read.'+k[1:]+'.r1') if k.startswith('#') else 'bb040.read.'+k+'.c.r1'
links={ 'bb.d040.'+a+'.c':[rid(b) for b in bs.split(',')] for a,bs in (l.split('=') for l in mapping.splitlines())}
assert set(links)=={i for i,x in pm.items() if x['layer']=='claims'}
for ids in links.values():assert set(ids)<=rm.keys()
missing=['bb040.read.a11.transition.c.r1','bb040.read.a13.transition.c.r1']
rcore={i for i,x in rm.items() if x['layer']=='claims' and any(e['segment_id'] in core for e in x['evidence'])}
assert {i for v in links.values() for i in v}|set(missing)==rcore
quote_keys=['ami_possible','rm_verse','pillar_verse','chest_verse','side_verse','huna_verse','yosef_verse','resh_lakish']
quote_claims=['bb.d040.'+k+'.c' for k in quote_keys]
findings=[dict(id='P01',side='producer',category='quoted_voice_typing',severity='major_local',refs=['Bava Batra 14a:7','Bava Batra 14a:10','Bava Batra 14a:13','Bava Batra 14a:14','Bava Batra 14b:4','Bava Batra 14b:6','Bava Batra 14b:7'],producer_ids=[i for k in quote_keys for i in ['bb.d040.'+k+'.u','bb.d040.'+k+'.a','bb.d040.'+k+'.c']],reader_ids=[rid(x) for x in ['@a7.torah','a10.verse','a13.verse','a14.boxverse','a14.scrollverse','@b4.nameverse','b6.verse','@b7.shibarta']],judgment='Scriptural wording is present in evidence and usually identified in prose scope, but typed utterance/attribution fields collapse the cited scriptural voice into the citing sage or anonymous discussion. The parenthetical quoted verse in14a:7 and lemma אשר שברת in14b:7 have no distinct quoted-voice node; typed assertion slots alone therefore cannot distinguish quotation from the sages\' expositions. This is a representation defect, not a claim that the sages never quoted these texts.',action='Add or revise source-anchored quoted-authority/quotation representation while retaining the citing authority and existing interpretive claim; update dependent links and coverage using new IDs. Do not replace Rabbi Meir/Yehuda positions with Scripture holders on their interpretations.',state='OPEN_TARGETED_REWORK'),
dict(id='P02',side='producer',category='omitted_discourse_transition',severity='minor_local',refs=['Bava Batra 14a:11','Bava Batra 14a:13'],producer_ids=['bb.d040.ark'],reader_ids=missing,judgment='פירנסת ארון לארכו צא ופרנס ארון לרחבו is preserved by full structure spans and edge evidence, but neither occurrence has a semantic utterance or claim. Reader retains each transition separately; these are source-attested instructions moving from length to width, not extra normative rulings.',action='Retain both repeated occurrences as discourse transitions, using utterance plus appropriately scoped claim or explicit semantic relation; update affected cells. Do not count them as new disputes.',state='OPEN_TARGETED_REWORK'),
dict(id='G01',side='granularity',category='clause_grouping',severity='none',refs=list(x['ref'] for x in core.values()),producer_ids=list(links),reader_ids=sorted(rcore),judgment='Producer groups prohibition halves, narrative events, three ark dimensions, tablet dimensions and placement, double-exclusion reasoning, half-handbreadth/walls and side/inside. Reader splits them. Content, negative polarity and qualifiers survive the mapped grouped records. Composite grouping is not an omitted proposition except P01/P02.',action='Preserve bidirectional map; no forced equal record counts.',state='ACCEPTED_GRANULARITY'),
dict(id='G02',side='granularity',category='zero_cell_and_narrative_positions',severity='none',refs=['Bava Batra 14a:6','Bava Batra 14a:8'],producer_ids=['bb.d040.huna_writes.p','bb.d040.acha_writes.p','bb.d040.death.p','bb.d040.geometry_objection'],reader_ids=['bb040.read.a8.objection.q.r1'],judgment='Reader has zero positions at14a:6; producer stores anonymous narrative propositions as positions with empty holder candidates and explicit narrative-only status. Neither assigns Rav Huna or Rav Aha a maintained ruling. Reader reconstructs an opening objection question at14a:8; producer binds מיתיבי to14b:1 objection edge and leaves questions zero at14a:8. Both retain the objection without manufacturing alternatives.',action='Keep both zero rationales and semantic distinctions; no negative scholar positions may be inferred.',state='ACCEPTED_GRANULARITY'),
dict(id='G03',side='granularity',category='local_status_and_editorial_origin',severity='qualification',refs=['Bava Batra 14a:5','Bava Batra 14a:7','Bava Batra 14b:1','Bava Batra 14b:3','Bava Batra 14b:4','Bava Batra 14b:5','Bava Batra 14b:6','Bava Batra 14b:7'],producer_ids=['bb.d040.unknown.c','bb.d040.ami_report.c','bb.d040.vine_report.c','bb.d040.gap.c','bb.d040.board.p','bb.d040.rm_side_inside.p','bb.d040.huna_initial.p'],reader_ids=['bb040.read.a5.unknown.c.r1','bb040.read.a7.ami.c.r1','bb040.read.a7.yanai.c.r1','bb040.read.b1.middle.c.r1','bb040.read.b3.board.p.r1'],judgment='Asserted report versus challenged report; asserted ignorance versus unresolved answer; challenged geometric premise versus conditional premise are compatible when full scopes, conditions and edges are read. Producer on-behalf-of holdings use source_paraphrase with explicit anonymous-reconstruction scope; reader uses editorial_inference. Preserve this origin granularity; neither supports direct tannaitic utterance exports. Both question answer_set_status=partial is conservative; it does not negate actual answer edges.',action='Retain anonymous voice and full status/context; require editorial origin normalization before any origin-only direct-speech export.',state='ACCEPTED_WITH_EXPORT_QUALIFICATION'),
dict(id='U01',side='unresolved',category='pinned_source_arithmetic',severity='source_uncertainty',refs=['Bava Batra 14a:13'],producer_ids=['bb.d040.ry_width_walls.c'],reader_ids=['bb040.read.a13.walls.c.r1'],judgment='Both preserve half a handbreadth total together with one-and-a-half fingers per wall. No textual witness adjudication or emendation is performed. This is retained source uncertainty, not an extraction correction.',action='Keep original wording and uncertainty; do not normalize arithmetic silently.',state='RETAINED_UNRESOLVED_SOURCE')]
for f in findings:
 f['source_intervals']=[dict(ref=segs[e['segment_id']]['ref'],**e) for i in f['reader_ids'] if i in rm for e in rm[i]['evidence'] if e['segment_id'] in core]
save('FINDINGS.json',dict(verdict='REWORK_TARGETED',findings=findings,new_confirmed_reader_errors=[],new_confirmed_shared_errors=[],classification_note='No newly confirmed reader/shared error found in this bounded comparison. Historical reader/self-audit and shared failures remain preserved; absence here is not a global correctness claim.'))
claimmap=[]
for p,rs in links.items():
 claimmap.append(dict(producer_id=p,producer_record=pm[p],reader_ids=rs,reader_records=[rm[i] for i in rs],judgment=('P01: proposition retained, quoted-voice typing requires repair' if p in quote_claims else 'Equivalent source content with clause grouping/status qualifications G01/G03'),checks=['source wording and negation','holder vs voice vs transmitter','conditions','local status through14b:7','hypothetical and narrative restrictions']))
for i in missing:claimmap.append(dict(producer_id=None,reader_ids=[i],reader_records=[rm[i]],judgment='P02: source transition omitted semantically, retained structurally'))
save('CLAIM_MAP.json',dict(method='Manual semantic map after source reread; IDs serialized mechanically, no lexical similarity matching.',producer_core_claims=len(links),reader_core_claims=len(rcore),rows=claimmap))
notes={
'14a:3':'לצדדין: Rav Nahman bar Yitzhak answers previous conditional margin problem; no new question. Left continuation retained; original producer open fragment not silently closed.',
'14a:4':'Rav Ashi Torah-scroll alternative, cited ordinary/middle rolling and two rods, Rabbi Eliezer bar Tzadok Jerusalem report; resolution is not retraction of first answer.',
'14a:5':'Both prohibited inequalities, gevil-six and klaf ignorance, two questions; no invented parchment number. Unit from14b:1 not written into literal quote.',
'14a:6':'Seventy/one and calf-hide one/success, gaze/death are anonymous narrative. No named actor becomes speaker/halakhic holder; no causal mechanism added.',
'14a:7':'Two400 reports, two recipients and two tentative דילמא reductions; Rabbi Ami/Yannai actors, Rava reporter. Nested Torah phrase P01.',
'14a:8':'Opening מיתיבי reaches geometric fit question14b:1; Rabbi Meir retrospective attribution at14a:11, six-cubit premise and all three ark dimensions.',
'14a:9':'Six/six/three tablets and length placement;12 occupied,3 remain,1 walls,2 scroll. Explicit question and answer; no alternative fabricated.',
'14a:10':'Quoted I Kings restriction and double restriction include Torah scroll. Interpretation is Rabbi Meir; scripture voice needs P01 typed repair.',
'14a:11':'Width transition P02;6 occupied/3 remain/1 walls/2 clearance; דברי ר"מ retrospectively anchors prior baraita, not a separate disagreement.',
'14a:12':'Explicit Rabbi Yehuda five-cubit alternative; repeated tablet dimensions;12 length,half remainder and one finger per wall.',
'14a:13':'Width transition P02;6 occupied/1.5 remain/half walls/1 pillars. Printed fingers tension U01 retained; Song citation P01.',
'14a:14':'Philistine chest beside ark, scroll on chest, I Samuel and Deuteronomy citations, beside not inside. P01 quoted voices; pre-chest condition continued14b:3.',
'14a:15':'Question and לרבות connect14b:1 broken tablets; no unresolved truncation or duplication of independent topic.',
'14b:1':'Broken tablets completes Rabbi Yehuda then anonymous six circumference,3:1 premise,middle-roll gap and fit objection. General measure not refuted.',
'14b:2':'Rav Aha Temple scroll special rolling, renewed tight-fit question, Rav Ashi small part above. No repeal of ordinary rule; no invented dimensions.',
'14b:3':'Anonymous answers for Rabbi Yehuda board before chest and Rabbi Meir inside-side not between tablets; holders inferred from explicit question context, not direct named speech.',
'14b:4':'Anonymous pillars outside and first broken-tablet proof allocation; Rav Huna exposition remains quoted teaching. Allocation rejected at14b:6, not Rav Huna retraction. Verse P01.',
'14b:5':'Other is Rabbi Yehuda by preceding Rabbi Meir question. Rabbi Yohanan transmits Rabbi Shimon ben Yohai names teaching; transmitter not holder.',
'14b:6':'Other Rabbi Meir also needs names verse; concession displaces initial allocation; new proof via Rav Yosef recital, not invented authorship. Verse P01.',
'14b:7':'Other returns to Rabbi Yehuda; Resh Lakish exposition, scriptural lemma P01, nested divine approval/Moses addressee. Next14b:8 new baraita.'}
pc={(x['segment_id'],x['layer']):x for x in pr['coverage']};rc={(x['segment_id'],x['layer']):x for x in rr['coverage']}
assert set(pc)==set(rc) and len(pc)==160
cells=[]
for sid,s in core.items():
 for layer in ['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']:
  a,b=pc[sid,layer],rc[sid,layer]
  for cmap,records in [(a,pm),(b,rm)]:
   expected={i for i,x in records.items() if (layer=='reconciliation' or x['layer']==layer) and any(e['segment_id']==sid for e in x['evidence'])}
   assert set(cmap['record_ids'])==expected
  fs=[f['id'] for f in findings if s['ref'] in f['refs'] and (f['id']!='P01' or layer in ['utterances','claims','attributions','positions','edges','reconciliation']) and (f['id']!='P02' or layer in ['utterances','claims','attributions','edges','reconciliation'])]
  cells.append(dict(ref=s['ref'],segment_id=sid,layer=layer,source_sha256=s['text_sha256'],producer_cell=a,reader_cell=b,findings=fs,source_based_assessment=notes[s['ref'].replace('Bava Batra ','')],zero_assessment=('No zero cell.' if a['record_ids'] and b['record_ids'] else 'Exact source has no independent explicit question here;14a:8 editorial objection and14a:6 narrative-position alternatives handled in G02. Full original rationales retained.'),coverage_binding='Exact evidence-to-cell and cell-to-evidence closure independently asserted for both bounded states.'))
save('CELL_MATRIX.json',cells)
save('RECORD_INVENTORIES.json',dict(producer_records=pr['records'],reader_active_records=rr['records'],context_only_reader_ids=[i for i,x in rm.items() if not any(e['segment_id'] in core for e in x['evidence'])],note='All original content/evidence/links preserved for record-level audit; semantic judgments live in claim map, cell matrix, findings and source notes. Context does not add core credit.'))
save('SOURCE_REVIEW_NOTES.json',notes)
save('ORIGINAL_FAILURES.json',dict(producer=read(P/'PREFREEZE_FAILURE001.json'),reader_initial=read(R/'INITIAL_VALIDATION_FAILURE_REPRODUCTION.json'),reader_self_audit=read(R/'SELF_AUDIT_LEDGER.json'),inherited=read(P/'INHERITED_QUALIFICATIONS.json'),note='Original bytes remain at pinned input paths; native initial stronger-check failure reproduced separately. No historical regrading.'))
summary=dict(verdict='REWORK_TARGETED',agent='/root/bb040_comparator',nonblind=True,capacity_start_utc='2026-12-03 20:24:28 UTC',comparison_start_note='Authorized after both freezes; first explicit post-dispatch UTC clock observation20:52:47, not asserted as exact research-start instant.',completed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),producer_proposal_sha256=sha(P/'PROPOSAL_040.json'),candidate_sha256=sha(P/'DETACHED_SNAPSHOT_040.json'),base_sha256='e1262fdd4b215400f81d6c4771118d1ebfe72851c1e58d07b5eb6c6a0579327e',producer_prior_completed=337,detached_completed=357,next_unprocessed='Bava Batra 14b:8',core_segments=20,core_cells=160,producer_core_claims=len(links),reader_core_claims=len(rcore),producer_records=len(pm),reader_active=511,reader_superseded_preserved=477,reader_core_records=sum(any(e['segment_id'] in core for e in x['evidence']) for x in rm.values()),reader_context_only_records=sum(not any(e['segment_id'] in core for e in x['evidence']) for x in rm.values()),native_histories='Both reproduced; producer all39+candidate exact native chain, reader initial+addendum native plus strengthened closure.',new_findings_by_class={'producer':2,'reader':0,'shared':0,'granularity':3,'unresolved_source':1},limitations=['AI nonblind bounded comparison, not human certification or a probability accuracy estimate.','Native validation does not certify semantics.','Producer prose claim scopes remain inherited exceptions; no whole-history typed closure PASS.','No all-history semantic or all-pairs graph completeness certification.','Question answer sets are partial; no manufactured binary alternatives.','No source witness adjudication.','No direct-speech export from anonymous reconstructed positions.'],context= dict(reader_fully_reviewed=read(R/'exposure_initial.json')['fully_reviewed_context_refs'],reader_boundary_only=['Bava Batra 14b:8'],producer=read(P/'RECEIPT_040.json')['context'],comparison_reread_context=['Bava Batra 13b:12','Bava Batra 14a:1','Bava Batra 14a:2','Bava Batra 14b:8'],extra_credit=0),canonical_writes=0,admission=False,ml_eligible=False,human_certification=False)
save('REPORT.json',summary)
report='''# BB040 exact-version comparison\n\nREWORK_TARGETED. Native integrity passes for both frozen inputs; two bounded producer representation defects remain: P01 quoted scriptural voice typing and P02 the repeated length-to-width discourse transitions at14a:11/13. Existing propositions mostly agree; no new confirmed reader/shared semantic error was identified. Original prefreeze, initial reader scope-link and self-audit failures remain visible.\n\nThe claim map covers all63 producer claims and all86 reader core claims in both directions. The160-cell matrix preserves every original cell, both zero rationales and source-based assessment. All511 active reader records are inventoried (472 core-evidenced;39 context-only);477 superseded originals remain frozen. No context credit is added.\n\nG01–G03 separate clause grouping, narrative/objection zero-cell granularity and status/origin representation. U01 retains the pinned numerical wording at14a:13 without emendation. The anonymous reconstructions, Rabbi Yohanan transmission, Rav Yosef recital and14b:6 replacement proof are preserved. No new binary alternatives or name-order assignments were made.\n\nFull39+candidate native replay and reader native plus strengthened closure were rerun read-only. Producer claim scopes remain prose strings under the inherited exception; this report does not assert whole-history typed closure or historical semantic completeness.\n\nBefore reconsidering the exact candidate, repair P01/P02 with new IDs and supersession, update dependent coverage, and rerun exact-version comparison of affected records. Do not revise canonical data from this review. This is nonblind AI provisional comparison, without admission, ML eligibility or human certification.\n\nSee REPORT.json, FINDINGS.json, CELL_MATRIX.json, CLAIM_MAP.json, RECORD_INVENTORIES.json, ORIGINAL_FAILURES.json and NATIVE_REEXECUTION.json. Run `python -B -X utf8 verify_only.py` for read-only integrity reproduction.\n'''
assert not (D/'REPORT.md').exists();(D/'REPORT.md').write_text(report,encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
