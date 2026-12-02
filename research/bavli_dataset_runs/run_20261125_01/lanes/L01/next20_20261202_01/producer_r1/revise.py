from pathlib import Path
import sys,copy,datetime,collections
sys.path.insert(0,'C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1')
import runner as r
OUT=Path(__file__).resolve().parent;PARENT=OUT.parent;JOB=PARENT.parent/'bavli_bekhorot'
assert len(sys.argv)==2,'Provide frozen initial comparison path'
review=Path(sys.argv[1]);assert review.exists()
j,ss=r.load(JOB);base=r.current(JOB);old=r.read(PARENT/'producer/PROPOSAL.json');p=copy.deepcopy(old)
assert r.sha(r.encoded(base))=='e485048c56fd9c25e5c843aaa61f93f304785b0b6120f0822c721fdb1774f360'
by={v['ref'].split(' ')[1]:v for v in ss.values()};pre='beh.next20.20261202.'
records={x['id']:x for x in p['records']};changes=[]
def get(k):return records[pre+k]
get('c6sub')['content']['proposition']='The cited lemma states that substitution takes effect both before and after redemption; this is efficacy, not permission to perform substitution.'
get('c6sub.p')['content']['local_status']='Quoted lemma states legal efficacy, not permission; retained before/after timing'
changes.append(dict(issue='efficacy_not_permission',ids=[pre+'c6sub',pre+'c6sub.p']))
for k,ref,holder in [('c6offer','15b:6','רב הונא'),('c6redeem','15b:6','רב הונא'),('c6notraise','16a:6','רבה בר אבוה'),('c6notred','16a:6','רבה בר אבוה')]:
 note='Explanatory reasoning follows the named ruling; source does not separately mark whether these reasons are the named authority’s speech or anonymous Gemara explanation.'
 for x in [get(k),get(k+'.p')]:x['uncertainty'].append(note)
 get(k+'.p')['content']['holder_candidates']=[holder,'Anonymous Gemara explaining the reported ruling']
 get(k+'.p')['content']['local_status']='Rationale supporting reported ruling; attribution of explanatory voice unresolved, not a separately attested named utterance'
 changes.append(dict(issue='qualified_reasoning_attribution',ids=[pre+k,pre+k+'.p']))
get('u15b_6')['content']['textual_voice']='Anonymous question; Rav Huna ruling; explanatory voice not separately identified'
get('u16a_6')['content']['textual_voice']='Quoted Mishnah; Rav Nahman reporting Rabbah bar Avuha; explanatory voice not separately identified'
def ev(ref):
 s=by[ref];return dict(segment_id=s['id'],start_char=0,end_char=len(s['text']),quote=s['text'])
def add(k,layer,ref,content,links=()):
 x=dict(id=pre+k,layer=layer,evidence=[ev(ref)],content=content,links=[pre+a for a in links],uncertainty=[],origin='source_paraphrase');p['records'].append(x);records[x['id']]=x
milk_conditions=['Dedication before permanent blemish, or temporary blemish before dedication followed by permanent blemish','After redemption']
add('c2milk','claims','15b:2',dict(proposition='The quoted Mishnah also prohibits their milk after redemption.',conditions=milk_conditions,scope='Bekhorot15b2 quoted milk prohibition; separate from offspring conception/birth reasoning and separate occurrence from16a1',assertion_mode='asserted'))
add('c2milk.p','positions','15b:2',dict(holder_candidates=['Quoted Mishnah'],claim_id=pre+'c2milk',question_id=None,conditions=milk_conditions,local_status='Quoted milk prohibition retained as distinct occurrence; offspring timing explanation not transferred to milk'),['c2milk'])
changes.append(dict(issue='D02_restore_milk_lemma_occurrence',ids=[pre+'c2milk',pre+'c2milk.p']))
get('q7why')['content']['formulation']='What is the reason invoked in this local discussion? The compressed text does not spell out the exact reach of the rationale.'
for k in ['q7why','c7decree','c7decree.p']:
 get(k)['uncertainty'].append('The precise target/reach of the herd-raising decree rationale is compressed in the source; do not fix it solely to the same-sacrifice procedure.')
changes.append(dict(issue='D09_decree_referent_uncertainty',ids=[pre+'q7why',pre+'c7decree',pre+'c7decree.p']))
for k,text in [('c4initial_o','Without the added אם wording, the stated derivation initially establishes offspring of unblemished animals only.'),('c4initial_t','Without the added אם wording, the stated derivation initially establishes substitutes of unblemished animals only.')]:
 add(k,'claims','15b:4',dict(proposition=text,conditions=['Before applying the additional אם inclusions'],scope='Bekhorot15b4 initial scope premise, not final exclusion of blemished offspring/substitutes',assertion_mode='hypothetical'))
 add(k+'.p','positions','15b:4',dict(holder_candidates=['Anonymous baraita'],claim_id=pre+k,question_id=pre+'q4',conditions=['Before additional אם inclusions'],local_status='Initial limited derivational premise explicitly broadened by subsequent inclusions; not a final exclusion'),[k,'q4'])
 changes.append(dict(issue='optional_explicit_initial_scope_premise_not_confirmed_omission',ids=[pre+k,pre+k+'.p']))
for k,ref,a,b,relation in [
 ('e3holiness','15b:3','c3o','c2b','support'),
 ('e7fate','15b:7','c7new','q5','answer'),
 ('e8qualification','15b:8','c8no','c7new','qualification'),
 ('e4extend_o','15b:4','c4o','c4initial_o','qualification'),
 ('e4extend_t','15b:4','c4t','c4initial_t','qualification'),
 ('e11first','15b:11','c11first','c9first','distinction'),
 ('e11gifts','15b:11','c11gifts','c9gifts','distinction'),
 ('e11shear','15b:11','c11shear','c9shear','distinction'),
 ('e11work','15b:11','c11work','c9work','distinction'),
 ('e11sub','15b:11','c11sub','c9sub','distinction')]:
 add(k,'edges',ref,dict(source_id=pre+a,target_id=pre+b,relation=relation,explicitness='source_explicit'),[a,b]);changes.append(dict(issue='restore_source_argument_link',ids=[pre+k]))
# Every proposed record gets a new detached-version ID. Initial records were never canonical,
# so supersedes cannot point to those unaccepted records; this explicit mapping preserves lineage.
mapping={x['id']:x['id'].replace(pre,'beh.next20.20261202r1.',1) for x in p['records']}
for x in p['records']:
 x['id']=mapping[x['id']];x['links']=[mapping.get(v,v) for v in x['links']]
 for k in ['claim_id','question_id','source_id','target_id']:
  if k in x['content'] and x['content'][k] is not None:x['content'][k]=mapping.get(x['content'][k],x['content'][k])
p['open_tails']=[mapping.get(v,v) for v in p['open_tails']]
extra={
 '15b:2':'Revision: quoted milk prohibition extracted as distinct occurrence with governing sanctity regime, without applying offspring timing to milk or collapsing it into16a1.',
 '15b:3':'Revision: explicit support link connects offspring derivation to prior holiness distinction.',
 '15b:4':'Revision: independently extracted initial unblemished-offspring and unblemished-substitute scope premises, with later inclusions broadening each; initial limitation is not a final ruling.',
 '15b:6':'Revision: offering/redemption reasons support Rav Huna’s ruling, but explanatory voice is not separately identified; named-authority versus anonymous-explanation attribution remains uncertain.',
 '15b:7':'Revision: corrected maternal-redemption procedure explicitly answers prior offspring-fate question. The precise target/reach of the herd-raising rationale remains uncertain; question wording does not force a procedure-only referent.',
 '15b:8':'Revision: restriction on arbitrary sacrifice qualifies corrected same-sacrifice procedure.',
 '15b:11':'Revision: five explicit contrast edges preserve firstborn/gifts/shearing/work/substitution differences from15b9; edge cell is no longer zero.',
 '16a:6':'Revision: substitution takes effect, not permission to perform it. Named report preserved while attribution of following rationale remains uncertain.'}
obs=r.read(PARENT/'producer/PRODUCTION_OBSERVATIONS.json')
obs['revision_after_independent_comparison']=str(review);obs['independent_reader_findings_seen']=True
for cov,ob in zip(p['coverage'],obs['observations']):
 assert (cov['segment_id'],cov['layer'])==(ob['segment_id'],ob['layer'])
 ids=[x['id'] for x in p['records'] if x['layer']==cov['layer'] and any(e['segment_id']==cov['segment_id'] for e in x['evidence'])]
 cov['record_ids']=ids;cov['extraction_result']='records_found' if ids else 'none_found_after_pass'
 ref=ss[cov['segment_id']]['ref'].split(' ')[1]
 if ref in extra:
  cov['rationale']=cov['rationale'].split(' Pass=')[0]+' '+extra[ref]+' Pass='+cov['layer']+'. '+('Source-specific omission reread completed after exact review corrections.' if cov['layer']=='reconciliation' else ('Source-anchored records listed.' if ids else 'No additional record in this layer after source-specific recheck.'))
 ob['record_ids']=ids;ob['observation']=cov['rationale'];ob['uncertainties']=[u for x in p['records'] if x['id'] in ids for u in x['uncertainty']]
result=r.validate_apply(base,p,ss,j)
assert r.sha(r.encoded(r.current(JOB)))==r.sha(r.encoded(base))
r.immutable(OUT/'PROPOSAL.json',r.encoded(p));r.immutable(OUT/'PRODUCTION_OBSERVATIONS.json',r.encoded(obs))
r.immutable(OUT/'LINEAGE.json',r.encoded(dict(initial_proposal_sha256=r.sha(r.encoded(old)),initial_proposal_preserved=True,comparison_path=str(review),comparison_sha256=r.sha(review.read_bytes()),record_id_mapping=mapping,semantic_changes=changes,canonical_supersedes=[],reason='Initial detached proposal never accepted; explicit version mapping, not references to nonexistent canonical records')))
r.immutable(OUT/'DEPENDENCIES.json',r.encoded(dict(base_snapshot_sha256=r.sha(r.encoded(base)),same_proposal_links={x['id']:x['links'] for x in p['records'] if x['links']},existing_record_dependencies=[],open_tails=p['open_tails'],core_context_tail='Abaye reply continues16a9; original context read16a9–14, no extraction credit')))
r.immutable(OUT/'VALIDATION.json',r.encoded(dict(status='DETACHED_VALIDATE_APPLY_PASS',proposal_sha256=r.sha(r.encoded(p)),core_count=20,coverage_cells=len(p['coverage']),records=len(p['records']),records_by_layer=dict(collections.Counter(x['layer'] for x in p['records'])),canonical_promotion=False,base_unchanged=True,ml_eligible=False)))
r.immutable(OUT/'FREEZE.json',r.encoded(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),phase='post-comparison-correction',files={v.name:r.sha(v.read_bytes()) for v in OUT.glob('*') if v.is_file() and v.name!='FREEZE.json'})))
print(r.encoded(r.read(OUT/'VALIDATION.json')).decode());print('FREEZE',r.sha((OUT/'FREEZE.json').read_bytes()))
