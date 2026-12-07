import copy,sys,datetime
from pathlib import Path
sys.path.insert(0,'C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study/research/bavli_production_v1');import runner as r
root=Path(__file__).parent;v1=root/'producer_v1';out=root/'producer_v2';out.mkdir(exist_ok=True);job=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L03/bavli_arakhin');base=r.current(job);j,src=r.load(job);seg=list(src.values());pins=r.read(v1/'PINS.json');assert r.sha(r.encoded(base))==pins['base_snapshot_sha256'];p=r.read(v1/'INITIAL_PROPOSAL.json');old={x['id']:x for x in base['records']};prefix='ar.e3.b012.v2.'
def ev(i):s=seg[i];return dict(segment_id=s['id'],start_char=0,end_char=len(s['text']),quote=s['text'])
def add(k,l,ii,c,links=[],u=[]):
 rid=prefix+k;p['records'].append(dict(id=rid,layer=l,evidence=[ev(i) for i in ii],content=c,links=links,uncertainty=u,origin='source_paraphrase'));return rid
question=add('elaborative_question','questions',[227],dict(formulation='How are the minimum and maximum illustrated by payment followed by enrichment?',question_origin='explicit',conditions=['Mishnah כיצד introduces two examples'],answer_set_status='partial'))
for k in ['paid_sela_enriched','under_sela_enriched']:
 cid='ar.e3.b012.'+k;add(k+'_answers','edges',[227],dict(source_id=cid,target_id=question,relation='answer',explicitness='source_explicit'),[cid,question])
add('baraita_supports_alternative','edges',[222,225],dict(source_id='ar.e3.b011.context.woman_hair_alternative',target_id='ar.e3.b011.context.woman_death',relation='support',explicitness='source_explicit'),['ar.e3.b011.context.woman_hair_alternative','ar.e3.b011.context.woman_death'],['Support notice225 explicitly names Rav Nahman bar Yitzhak;222 reads short Rav Nahman. Naming variation remains unresolved.'])
mapping={};revised={}
def sup(oid,key):
 n={k:copy.deepcopy(v) for k,v in old[oid].items() if k not in ['release_state','review_state','ml_eligible']};n.update(id=prefix+key,supersedes=oid);mapping[oid]=n['id'];revised[oid]=n;p['records'].append(n);return n
cid='ar.e3.b011.context.hanging_wig';n=sup(cid,'hanging_wig');n['content']['proposition']='The anonymous continuation places Yosi bar Hanina’s inquiry in a wig hanging on a peg.';n['uncertainty'] += ['Rava is named at the opening, but the hanging-on-peg clarification has no renewed attribution; no secure attribution of that continuation to Rava.']
n=sup(cid+'.p','hanging_wig_position');n['content']['holder_candidates']=['anonymous continuation'];n['content']['local_status']='Continuation without renewed attribution; Rava opening and parenthetical (לא) retained, scope uncertain';n['uncertainty'] += ['Do not assign continuation to Rava merely from preceding named clause.']
# Recursively supersede active dependencies; graph links and content references must follow successors.
while True:
 changed=False
 for oid,x in old.items():
  if x['release_state']!='valid' or oid in mapping:continue
  deps=x['links']+[x['content'].get(k) for k in ['claim_id','question_id','source_id','target_id']]
  if any(d in mapping for d in deps if d):sup(oid,'dependent_'+str(len(mapping)));changed=True
 if not changed:break
for x in p['records']:
 x['links']=[mapping.get(k,k) for k in x['links']]
 for k in ['claim_id','question_id','source_id','target_id']:
  if x['content'].get(k) in mapping:x['content'][k]=mapping[x['content'][k]]
 if x['id']=='ar.e3.b012.utterance217':x['content'].update(textual_voice='Rav says אמר רב בפאה נכרית; following טעמא דאמרה... inference is anonymous',discourse_role='Rav wig specification followed by anonymous declaration-condition inference')
 if x['id']=='ar.e3.b012.frame217':x['content']['scope']='Rav only for named wig specification; following declaration inference is anonymous.'
 if x['id']=='ar.e3.b012.utterance219':x['content'].update(textual_voice='Rava opening; anonymous continuation without renewed attribution',discourse_role='Rava opening with (לא) variant, followed by hanging-on-peg clarification of uncertain speaker scope')
 if x['id']=='ar.e3.b012.frame219':x['content']['scope']='Rava explicitly named at opening only; hanging-on-peg clarification has no renewed attribution and is treated anonymously.'
 if x['id']=='ar.e3.b012.utterance227':x['content']['discourse_role']='Minimum/maximum rule, explicit כיצד elaborative question, and two enrichment examples answering it'
# Also qualify existing Rava attribution scope to prevent stronger old attribution claim surviving.
oid='ar.e3.b011.context.rava_wig';n=sup(oid,'rava_opening');n['content']['scope']='Named opening ואמר רבא בפאה נכרית (לא) קמיבעיא ליה; subsequent hanging-on-peg clarification lacks renewed attribution';n['uncertainty'] += ['Parenthetical (לא) remains unresolved; scope of named attribution beyond opening uncertain.']
obs=r.read(v1/'PRODUCER_SOURCE_OBSERVATIONS.json');om={x['ordinal']:x for x in obs['core_observations']}
fixes={217:'Rav restricted to named wig specification; following declaration inference anonymous.',219:'Rava named opening separate from anonymous hanging-on-peg clarification; parenthetical (לא) and uncertain speaker scope retained.',225:'Explicit supporting-baraita to alternative-explanation edge added; short Nahman222 versus full bar Yitzhak225 unresolved.',227:'Explicit כיצד elaborative question represented; both enrichment examples answer it.'}
for i,txt in fixes.items():
 for l in ['utterances','attributions','questions','positions','edges','reconciliation']:om[i]['layers'][l]+=' '+txt
live={k:v for k,v in old.items() if v['release_state']=='valid' and k not in mapping and k not in {x.get('supersedes') for x in p['records']}}
live.update({x['id']:x for x in p['records']})
coreids={seg[i]['id']:i for i in range(210,230)}
for c in p['coverage']:
 c['record_ids']=[mapping.get(k,k) for k in c['record_ids']]
 if c['segment_id'] in coreids:
  i=coreids[c['segment_id']];l=c['layer'];ids=[k for k,x in live.items() if (l=='reconciliation' or x['layer']==l) and any(e['segment_id']==c['segment_id'] for e in x['evidence'])];c.update(record_ids=ids,extraction_result='records_found' if ids else 'none_found_after_pass',rationale=om[i]['layers'][l]+' Context202–241; core210–229 only. Producer-safe bounded repair.')
existing={(c['segment_id'],c['layer']) for c in p['coverage']}
for c in base['coverage']:
 if set(mapping).intersection(c['record_ids']) and (c['segment_id'],c['layer']) not in existing:
  d={k:copy.deepcopy(v) for k,v in c.items() if k!='proposal_execution'};d['record_ids']=[mapping.get(k,k) for k in d['record_ids']];p['coverage'].append(d)
r.immutable(out/'INITIAL_PROPOSAL.json',r.encoded(p));cand=r.validate_apply(base,p,src,j);ph=r.sha(r.encoded(p));cand['proposals']=base['proposals']+[ph];r.immutable(out/'CANDIDATE.json',r.encoded(cand));pins.update(proposal_sha256=ph,candidate_sha256=r.sha(r.encoded(cand)),prior_v1_proposal_sha256=r.sha((v1/'INITIAL_PROPOSAL.json').read_bytes()),producer_safe_repairs=True);r.immutable(out/'PINS.json',r.encoded(pins));r.immutable(out/'AUTHORIZATION.json',(v1/'AUTHORIZATION.json').read_bytes());r.immutable(out/'PRODUCER_SOURCE_OBSERVATIONS.json',r.encoded(obs))
r.immutable(out/'REPAIR_LOG.json',r.encoded(dict(repairs=fixes,supersessions=mapping,base_snapshot_sha256=pins['base_snapshot_sha256'],v1_preserved=True,independent_reader_outputs_seen=False,repair_request_source='Root-relayed bounded comparator requests only',new_core_count=20,typed_cells=160,proposal_coverage_rows=len(p['coverage']),canonical_submission=False)))
script=(v1/'verify_package.py').read_text().replace('/producer_v1','/producer_v2');(out/'verify_package.py').write_text(script,encoding='utf-8');print(ph,pins['candidate_sha256'])
