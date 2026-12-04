"""Bounded P1 repair, ordered after detached071b. --build only; never submit."""
from pathlib import Path
import sys,copy,json
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'detached_20261203_071'
sys.path.insert(0,str(OLD))
from author_071 import ROOT,JOB,BASE,r
COMPARISON=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/nedarim_next20_20261203')
PARENT='b6a3d6c8f992bbd7a4dbc1848af85132d028954f33046a5ff86cac964a9a98ad'
SPECS=[('fitabaye','אביי','abaye','64b:2','לאביי דאמר אם כן אין נדרים ניתרין'),('ravawhy','רבא','rava','64b:3','לרבא דאמר אם כן אין נדרים נשאלין לחכם'),('hunafit','רב הונא','huna','65b:1','לרב הונא דאמר נעשה כתולה נדרו בדבר'),('duplicate','רבי יוחנן','yohanan','65b:1',"לר' יוחנן דאמר כבר מת וכבר עשה תשובה")]
def inputs():
 assert r.sha((COMPARISON/'MANIFEST.json').read_bytes())=='889954dfeeb96c4590b459a58859c077f7b437a4e0f4c1b540ab30fa7896c73c'
 assert r.sha((COMPARISON/'FINDINGS.json').read_bytes())=='9f2d1b38ddd8a020fe464b57c8607a6ae24cda745b9ad9a2e43c435948e814b6'
 freeze=r.read(OLD/'FREEZE_071.json')
 assert all(r.sha((OLD/n).read_bytes())==h for n,h in freeze['files'].items())
 assert r.read(JOB/'CURRENT.json')['snapshot_sha256']==BASE
 assert r.read(JOB/'OWNER.json')==dict(epoch=3,owner='L04/nedarim_resume_20261126')
 j,ss=r.load(JOB);base=r.current(JOB);p=r.read(OLD/'proposal_071b.json')
 parent=r.validate_apply(base,p,ss,j);parent['proposals']=base['proposals']+[r.sha((OLD/'proposal_071b.json').read_bytes())]
 assert r.sha(r.encoded(parent))==PARENT
 return j,ss,parent
def dependencies(row):
 c=row['content']; out=list(row['links'])
 if row['layer']=='attributions':out.append(c['scope'])
 if row['layer']=='positions':out += [c['claim_id']]+([c['question_id']] if c['question_id'] else [])
 if row['layer']=='edges':out += [c['source_id'],c['target_id']]
 return out
def build():
 j,ss,parent=inputs();active={x['id']:x for x in parent['records'] if x['release_state']=='valid'};refs={x['ref'].split(' ')[1]:x for x in ss.values()}
 replace={'nd.r071.'+key+'.u' for key,*_ in SPECS}
 while True:
  closure=replace|{rid for rid,row in active.items() if any(x in replace for x in dependencies(row))}
  if closure==replace:break
  replace=closure
 mapping={old:old.replace('nd.r071.','nd.r072.') for old in replace}
 assert all(new!=old for old,new in mapping.items())
 rows=[];occ=[]
 for key,name,original,ref,quote in SPECS:
  seg=refs[ref];assert seg['text'].count(quote)==1;a=seg['text'].index(quote)
  evidence=[dict(segment_id=seg['id'],start_char=a,end_char=a+len(quote),quote=quote)]
  prefix='nd.r072.quoted_'+original
  def add(suffix,layer,content,links):
   row=dict(id=prefix+suffix,layer=layer,content=content,evidence=evidence,origin='source_paraphrase',uncertainty=[],links=links);rows.append(row);return row['id']
  u=add('.u','utterances',dict(textual_voice=name,discourse_role='embedded repeated quotation within anonymous application or question',composition='composite' if original=='yohanan' else 'atomic'),[])
  add('.a','attributions',dict(surface=quote.split(' דאמר')[0][1:],role='quoted_authority',candidates=[name],scope=u,transmission_chain=[]),[u])
  add('.quotation','edges',dict(source_id=u,target_id='nd.r071.'+original+'.c',relation='quotation',explicitness='source_explicit'),[u,'nd.r071.'+original+'.c'])
  occ.append(dict(ref='Nedarim '+ref,quote=quote,quoted_authority=name,utterance_id=u,original_claim_id='nd.r071.'+original+'.c',outer_utterance_id=mapping['nd.r071.'+key+'.u'],unique_topic_increment=0))
 for old in sorted(replace):
  row=copy.deepcopy(active[old])
  for field in ['review_state','release_state','ml_eligible']:row.pop(field,None)
  row['id']=mapping[old];row['supersedes']=old
  row['links']=[mapping.get(x,x) for x in row['links']]
  c=row['content']
  for field in ['scope','claim_id','question_id','source_id','target_id']:
   if field in c and c[field] in mapping:c[field]=mapping[c[field]]
  if old in {'nd.r071.'+key+'.u' for key,*_ in SPECS}:
   c['composition']='composite'
   occurrence=next(x for x in occ if x['outer_utterance_id']==row['id'])
   row['links'].append(occurrence['utterance_id'])
  rows.append(row)
 resulting={rid:row for rid,row in active.items() if rid not in replace};resulting.update({x['id']:x for x in rows})
 changed_sids={e['segment_id'] for x in rows for e in x['evidence']}
 assert {ss[sid]['ref'] for sid in changed_sids}=={'Nedarim 64b:2','Nedarim 64b:3','Nedarim 65b:1'}
 cov=[]
 for old in parent['coverage']:
  if old['segment_id'] not in changed_sids:continue
  c=copy.deepcopy(old);c.pop('proposal_execution',None)
  c['record_ids']=sorted(x['id'] for x in resulting.values() if x['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in x['evidence']))
  c['extraction_result']='records_found' if c['record_ids'] else 'none_found_after_pass'
  names=', '.join(x['quoted_authority'] for x in occ if x['ref']==ss[c['segment_id']]['ref'])
  c['rationale'] += ' P1 bounded reread: exact repeated quotation occurrence(s) for '+names+' now have distinct quoted-authority scopes linked to original claims. Surrounding anonymous application/question remains anonymous and composite; dependency/coverage revisions preserve its content. Repetition is not a new unique topic. Other comparison uncertainties remain unresolved.'
  cov.append(c)
 p=dict(schema_version=r.VERSION,tractate='Nedarim',owner='L04/nedarim_resume_20261126',epoch=3,source_sha256=j['source_sha256'],**r.hashes(),execution=dict(route='interactive_agent',agent_id='/root/nd071_writer',model_id=None),records=rows,coverage=cov,open_tails=parent['open_tails'])
 candidate=r.validate_apply(parent,p,ss,j)
 r.immutable(HERE/'proposal_072.json',r.encoded(p))
 findings=r.read(COMPARISON/'FINDINGS.json')['findings']
 disposition=dict(actual_start_utc='2026-12-03 20:37:20 UTC',scope='P1 only; ordered after frozen071b',parent_candidate_sha256=PARENT,comparison_manifest_sha256=r.sha((COMPARISON/'MANIFEST.json').read_bytes()),comparison_findings_sha256=r.sha((COMPARISON/'FINDINGS.json').read_bytes()),occurrences=occ,replacement_map=mapping,new_occurrence_records=12,replacement_records=len(replace),coverage_cells=len(cov),new_core_credit=0,unique_topic_increment=0,claims_policy='No new independent claims necessary: four quotation edges link the exact occurrence utterances to retained original claims. Only dependent existing claims/questions/relations are superseded for graph closure.',dispositions=[dict(id=x['id'],category=x['category'],disposition='Source-verified bounded repair; pending same-comparator recheck.' if x['id']=='P1' else 'Preserved unchanged; outside this P1 producer repair. No reader changes, uncertainty resolution, forced granularity or enum relabeling.',original_observation=x['observation']) for x in findings],canonical_writes=False,admission=False,ml_eligible=False)
 r.immutable(HERE/'DISPOSITIONS_072.json',r.encoded(disposition))
 print(json.dumps(dict(proposal_sha256=r.sha(r.encoded(p)),records=len(rows),superseded=len(replace),coverage=len(cov))))
if __name__=='__main__':
 assert sys.argv[1:]==['--build'];build()
