import sys,json
from pathlib import Path
root=Path.cwd();sys.path.insert(0,str(root/'research/bavli_production_v1'));import runner
out=Path(__file__).resolve().parent;lane=out.parent;job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_kiddushin');j,src=runner.load(job);seg=list(src.values());priorpath=lane/'kiddushin_next20_005_review_20261127/SOURCE_READING.json';prior=runner.read(priorpath);findings=[]
def f(i,text,previous=None):
 s=seg[i];findings.append(dict(id='kid006.source.'+str(len(findings)+1).zfill(3),scope='core' if 90<=i<110 else 'context',segment_id=s['id'],ref=s['ref'],source_index=s['source_index'],quote=s['text'],finding=text,prior_reading_finding=previous))
for old in prior['findings']:
 i=next((n for n in range(90,104) if seg[n]['id']==old['segment_id']),None)
 if i is not None:f(i,old['finding'],old['id'])
extra=[
(101,'Money or money-equivalent given by him with any of three woman-directed betrothal formulations effects betrothal; preserve each formula and direction.'),
(101,'Her giving and her saying any of the three self-directed formulations fails betrothal; this is the explicit base case, not a final answer for all mixed cases.'),
(102,'Rav Pappa independently infers opposite results for he gives/she says from first and last baraita clauses; these are competing inferences, not two actual final rulings.'),
(103,'Initial reply treats first clause as exact and second incidental; objection asks why teach a latter clause contradicting first. Preserve rejected repair.'),
(104,'First revised reading: he gives/he says certainly betrothed; he gives/she says treated as her giving/her saying and no betrothal.'),
(104,'Alternative ואב״א reading: he gives/he says betrothed; she gives/she says not; he gives/she says is uncertain and rabbinically treated with concern. Do not collapse alternative to first categorical invalidity.'),
(105,'Shmuel money/money-equivalent betrothal with הרי את מקודשת / מאורסת / (לי) לאינתו valid; parenthetical לי preserved and explicit לי qualification later governs apparent ambiguity.'),
(105,'Shmuel הריני אישך / בעליך / ארוסיך produces no concern; three self-directed masculine formulations distinct from valid woman-directed ones.'),
(106,'Divorce with delivery plus הרי את משולחת / מגורשת / מותרת לכל אדם valid; retain each formula.'),
(106,'Divorce איני אישך / בעליך / ארוסיך produces no concern; final continuation explains not releasing himself.'),
(107,'Rav Pappa asks Abaye whether Shmuel thereby accepts non-demonstrative partial formulations; question is challenged inference, not Shmuel’s settled doctrine.'),
(108,'Quoted Mishnah אהא establishes nazir status; explicit possible fasting meaning raises ambiguity.'),
(108,'Shmuel limits אהא teaching to a nazir passing in front; inference absent passing nazir not effective. Preserve quoted occurrence and Shmuel attribution.'),
(109,'Answer specifies that he said לי in current betrothal case, removing inferred support for nondemonstrative formulations.'),
(109,'Question then asks what Shmuel teaches; answer begins הני and continues across folio6a1. Do not cut or shift index.'),
(110,'Crossfolio answer: latter formulations are novelty. כי יקח excludes taking himself; ושלחה excludes sending himself. Distinct betrothal and divorce proof applications.'),
(111,'Next baraita’s six woman-directed formulas and grouped-learning explanation inspected as new-unit boundary, not required extraction for current cores.'),
(112,'Later unresolved-formula list inspected as next unit; no final rulings inferred from proximity.'),
(119,'Later ambiguous marriage-versus-labor formulations end תיקו; boundary continuation inspected to avoid accidentally claiming entire formulas discussion resolved.')]
for i,t in extra:f(i,t)
doc=dict(reader='/root',source_sha256=j['source_sha256'],schema_sha256=j['schema_sha256'],protocol_sha256=j['protocol_sha256'],source_inventory=len(seg),core_refs=[seg[90]['ref'],seg[109]['ref']],core_indices=[seg[90]['source_index'],seg[109]['source_index']],new_cores=20,next_ref=seg[110]['ref'],context_refs=[seg[i]['ref'] for i in [110,111,112,119]],continuation_read_through=seg[110]['ref'],additional_boundary_inspection='Following formula/context units through6b10 were read as boundary context, not exhausted current-core findings.',scope_limit='Necessary current betrothal/divorce ambiguity explanation closes6a1; next formula catalogue and unresolved phrase unit are boundaries.',exposure='Root never produces Kiddushin. Prior005 source-only context90–103 and prior005 comparison labels90–100 openly known and linked; not a fresh blind cohort. No006 producer output seen.',prior_reading_sha256=runner.sha(priorpath.read_bytes()),passes=runner.LAYERS,qualification=False,findings=findings)
runner.immutable(out/'SOURCE_READING.json',runner.encoded(doc));runner.immutable(out/'MANIFEST.json',runner.encoded(dict(files={p.name:runner.sha(p.read_bytes()) for p in out.iterdir() if p.is_file() and p.name!='MANIFEST.json'})))
print(json.dumps(dict(reading=runner.sha((out/'SOURCE_READING.json').read_bytes()),manifest=runner.sha((out/'MANIFEST.json').read_bytes()),core_findings=sum(f['scope']=='core' for f in findings),context_findings=sum(f['scope']=='context' for f in findings))))
