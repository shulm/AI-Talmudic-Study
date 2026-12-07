import sys,json
from pathlib import Path
root=Path.cwd();sys.path.insert(0,str(root/'research/bavli_production_v1'));import runner
out=Path(__file__).resolve().parent;lane=out.parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_kiddushin');j,src=runner.load(job);seg=list(src.values());priorpath=lane/'kiddushin_next20_006_review_20261127/SOURCE_READING.json';prior=runner.read(priorpath);findings=[]
def f(i,text,previous=None):
 s=seg[i];findings.append(dict(id='kid007.source.'+str(len(findings)+1).zfill(3),scope='core' if 110<=i<130 else 'context',segment_id=s['id'],ref=s['ref'],source_index=s['source_index'],quote=s['text'],finding=text,prior_reading_finding=previous))

rows=[
(110,'Crossfolio הני לישני בתראי completes prior answer: כי יקח excludes man taking himself, ושלחה excludes sending himself. Retain two proof applications.'),
(111,'Six effective betrothal formulas: אשתי, ארוסתי, קנויה לי; שלי, ברשותי, זקוקה לי. Distinct formulations, each explicit outcome.'),
(111,'Question why not teach all six together. Answer transmitter heard/learned three at a time; grouping explanation not substantive difference in validity.'),
(112,'Explicit unresolved questions for מיוחדת, מיועדת, עזרתי, נגדתי, עצורתי, צלעתי, סגורתי, תחתי, תפושתי, לקוחתי. Preserve every candidate and לי relationship; no silent omission.'),
(113,'Resolve at least one: לקוחתי valid, citing כי יקח איש אשה. Do not treat all preceding ten as resolved.'),
(114,'חרופתי question. Initial baraita validates using Judah’s local betrothed terminology; objection asks whether Judah is majority of world.'),
(115,'First repair gives שפחה נחרפת לאיש proof plus Judah usage; challenge objects to Judah as additional support to verse.'),
(115,'Final revised reading restricts חרופה validity to Judah where local usage names a betrothed woman; do not globalize the earlier provisional reading.'),
(116,'Case inquiry: without discussing divorce/betrothal how would she know his meaning? With discussion even silence should suffice. Retain both horns.'),
(117,'Quoted Mishnah: discussing divorce/betrothal then delivering without explaining—Rabbi Yose says enough; Rabbi Yehuda requires explanation. Separate views.'),
(117,'Rav Huna transmits Shmuel ruling Rabbi Yose; not Rav Huna independent competing position.'),
(118,'Case answer: indeed ongoing discussion; giving silently would work, but here he uses these particular ambiguous formulations.'),
(119,'Actual uncertainty whether formulas mean marriage or labor/service. תיקו explicitly preserves unresolved ambiguity, not negative ruling.'),
(120,'גופא repeats Yose/Yehuda exchange; preserve separate occurrence and count versus unique topic.'),
(120,'Rav Yehuda transmits Shmuel condition still occupied with same matter. Qualifies silence sufficiency.'),
(121,'Additional report ר״א א״ר אושעיא repeats same-topic qualification. Preserve raw abbreviated first speaker rather than unverified expansion; report to R Oshaya scope explicit.'),
(121,'Tannaitic comparison: Rabbi requires same-topic engagement; Rabbi Elazar son of Rabbi Shimon permits even no longer engaged in same topic, clarified next.'),
(122,'Question without same-topic engagement how knows meaning; Abaye says from one matter to another within same general subject. Prevent reading unlimited unrelated conversation.'),
(123,'Repeated Huna→Shmuel ruling Yose; Rav Yeimar asks Rav Ashi whether unfamiliarity even with this detail triggers Yehuda→Shmuel warning not to engage in divorce/betrothal without expertise.'),
(123,'Rav Ashi answers yes. Preserve addressed speaker identification from dialogue; no new practical eligibility certification of dataset/user.'),
(124,'Repeated divorce formulas valid—משולחת, מגורשת, מותרת לכל אדם. Explicit פשיטא question leads to crossfolio contrast.'),
(124,'Wife told הרי את בת חורין after document delivery: outcome continues6b1, no effect.'),
(125,'Female slave told הרי את מותרת לכל אדם: no effect. Contrast wife/slave formula targets, not blanket invalidation of wording.'),
(126,'Wife told הרי את לעצמך: question whether labor independence or complete release, preserve alternatives.'),
(127,'Ravina addresses Rav Ashi with emancipation-document formulas בן חורין / לעצמך. A-fortiori: if bodily owned Canaanite slave means full release, wife not bodily owned all the more.'),
(128,'Ravina asks Rav Ashi about slave told אין לי עסק בך: full release versus only labor meaning. Separate slave case from wife prior.'),
(129,'Report to Rav Ashi has variant speakers ר״נ or Rav Hanin of Mehoza; do not harmonize or silently expand ר״נ without caveat.'),
(129,'Proof teaching: one sells slave to gentile, slave goes free but needs emancipation document from original master. Source legal proposition kept separate from narrator framing.'),
(130,'Rabban Shimon ben Gamliel qualifies: if no אונו written needs document; if אונו written, that is emancipation. Question what אונו is.'),
(130,'Rav Sheshet defines written condition: when you escape from him, I have no business with you. Preserve when-escape condition and support for prior ambiguity question.'),
(131,'Next independent loan-betrothal teaching by Abaye inspected as boundary; no current-core coverage.')]
for i,t in rows:f(i,t)
doc=dict(reader='/root',source_sha256=j['source_sha256'],schema_sha256=j['schema_sha256'],protocol_sha256=j['protocol_sha256'],source_inventory=len(seg),core_refs=[seg[110]['ref'],seg[129]['ref']],core_indices=[seg[110]['source_index'],seg[129]['source_index']],new_cores=20,next_ref=seg[130]['ref'],context_refs=[seg[130]['ref'],seg[131]['ref']],continuation_read_through=seg[130]['ref'],scope_limit='Required slave-release phrase proof closes6b6; next Abaye loan teaching boundary only.',exposure='Root never produces Kiddushin. Raw source110–134 already read as006 boundary before new007 findings;006 sourcefinding110 explicitly reused by meaning with source reread. No006 or007 production labels seen when frozen. Prior005 labels stop100.',prior_reading_sha256=runner.sha(priorpath.read_bytes()),passes=runner.LAYERS,qualification=False,findings=findings)
runner.immutable(out/'SOURCE_READING.json',runner.encoded(doc));runner.immutable(out/'MANIFEST.json',runner.encoded(dict(files={p.name:runner.sha(p.read_bytes()) for p in out.iterdir() if p.is_file() and p.name!='MANIFEST.json'})))
print(json.dumps(dict(reading=runner.sha((out/'SOURCE_READING.json').read_bytes()),manifest=runner.sha((out/'MANIFEST.json').read_bytes()),core_findings=sum(f['scope']=='core' for f in findings),context_findings=sum(f['scope']=='context' for f in findings))))
