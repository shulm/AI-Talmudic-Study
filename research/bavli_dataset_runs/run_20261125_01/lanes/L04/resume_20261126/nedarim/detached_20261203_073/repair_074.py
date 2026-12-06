"""Authorized bounded F01 repair; creates new detached files only, never submits."""
from author_073 import HERE,ROOT,JOB,BASE,r
from pathlib import Path
import copy,json,sys
START='2026-12-06 18:32:27 UTC'
PARENT='c75b1c8f7af619b01081640fa85597404879c39342087c732688623185b4bfce'
COMPARISON=Path('F:/Sefaria_QA/bavli_production_run_20261125_01/L04/comparisons/nedarim_next20b_20261203')
PINS={'FINAL_MANIFEST.json':'a4d33bcb1bf9b2d07f0732a06a612bff07df9f5875a5c95432af7d389b2827a9','FINDINGS.json':'3cd80a008bc1fec015ff1eddce3eae027e3bc4e92cdb4e877608690ed99730bc'}
SPECS=[('case','רבי עקיבא','ר"ע','Nedarim 65b:5','ובא לפני ר"ע וחייבו ליתן לה כתובתה'),('released','רבי עקיבא','רבי עקיבא','Nedarim 65b:5','והתירה רבי עקיבא'),('meir','רבי מאיר','ר"מ','Nedarim 66a:6','מעשה היה והתירו ר"מ בכל הבצלים'),('ishrelease','רבי ישמעאל',"ר' ישמעאל",'Nedarim 66a:13',"והתירה ר' ישמעאל")]
def inputs():
 for n,h in PINS.items():assert r.sha((COMPARISON/n).read_bytes())==h
 freeze=r.read(HERE/'FREEZE_073.json')
 assert all(r.sha((HERE/n).read_bytes())==h for n,h in freeze['files'].items())
 assert r.read(JOB/'CURRENT.json')['snapshot_sha256']==BASE
 assert r.read(JOB/'OWNER.json')==dict(epoch=3,owner='L04/nedarim_resume_20261126')
 j,ss=r.load(JOB);base=r.current(JOB);assert len(base['proposals'])==74
 parent=r.validate_apply(base,r.read(HERE/'proposal_073.json'),ss,j)
 parent['proposals']=base['proposals']+[r.sha((HERE/'proposal_073.json').read_bytes())]
 assert r.sha(r.encoded(parent))==PARENT
 return j,ss,parent
def dependencies(row):
 c=row['content'];d=list(row['links'])
 if row['layer']=='attributions':d.append(c['scope'])
 if row['layer']=='positions':d += [c['claim_id']]+([c['question_id']] if c['question_id'] else [])
 if row['layer']=='edges':d += [c['source_id'],c['target_id']]
 return d
def build():
 j,ss,parent=inputs();old={x['id']:x for x in parent['records'] if x['release_state']=='valid'};refs={x['ref']:x for x in ss.values()};rows=[];occ=[]
 mapping={'nd.r073.'+key+'.p':'nd.r074.'+key+'.p' for key,*_ in SPECS}
 # Existing graph has no dependents of these four position nodes; assert rather than omit closure.
 assert not any(any(d in mapping for d in dependencies(x)) for x in old.values())
 for key,name,surface,ref,quote in SPECS:
  seg=refs[ref];assert seg['text'].count(quote)==1;a=seg['text'].index(quote)
  ev=[dict(segment_id=seg['id'],start_char=a,end_char=a+len(quote),quote=quote)]
  claim='nd.r073.'+key+'.c'
  if key=='case':
   # Isolate the decision from the composite estate narrative before assigning its holder.
   claim='nd.r074.case.ruling.c'
   rows.append(dict(id=claim,layer='claims',content=dict(proposition='Rabbi Akiva requires the man to give his wife her ketubah.',conditions=['the narrated vow concerning benefit from his wife and her four-hundred-dinar ketubah'],scope='Only the narrated ketubah-payment ruling, not Rabbi Akiva as narrator or holder of the inheritance narrative; original composite claim remains intact.',assertion_mode='asserted'),evidence=ev,links=['nd.r073.case.u','nd.r073.case.c'],uncertainty=[],origin='source_paraphrase'))
  rows.append(dict(id='nd.r074.'+key+'.holder.a',layer='attributions',content=dict(surface=surface,role='position_holder',candidates=[name],scope=claim,transmission_chain=[]),evidence=ev,links=[claim],uncertainty=[],origin='source_paraphrase'))
  position=copy.deepcopy(old['nd.r073.'+key+'.p'])
  for field in ['review_state','release_state','ml_eligible']:position.pop(field,None)
  position['id']=mapping[position['id']];position['supersedes']='nd.r073.'+key+'.p'
  position['content']['holder_candidates']=[name];position['content']['claim_id']=claim
  position['content']['local_status']='Named decision holder of the narrated local ruling; anonymous narrative voice remains separately attributed.'
  if key=='case':position['content']['conditions']=rows[-2]['content']['conditions']
  position['evidence']=ev;position['links']=[claim]
  rows.append(position)
  occ.append(dict(key=key,ref=ref,holder=name,quote=quote,claim_id=claim,attribution_id='nd.r074.'+key+'.holder.a',position_id=position['id'],superseded_position=position['supersedes'],narrator_utterance='nd.r073.'+key+'.u',narrator_attribution='nd.r073.'+key+'.a'))
 resulting={rid:x for rid,x in old.items() if rid not in mapping};resulting.update({x['id']:x for x in rows})
 changed={e['segment_id'] for x in rows for e in x['evidence']};cov=[]
 for cell in parent['coverage']:
  if cell['segment_id'] not in changed:continue
  c=copy.deepcopy(cell);c.pop('proposal_execution',None)
  c['record_ids']=sorted(x['id'] for x in resulting.values() if x['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in x['evidence']))
  c['extraction_result']='records_found' if c['record_ids'] else 'none_found_after_pass'
  c['rationale']+=' F01 bounded source reread: named decision holders are now claim-scoped separately from preserved anonymous narration. Akiva’s payment ruling is narrowly isolated from the composite inheritance narrative; original narrative claim stays intact. Corresponding positions supersede only four empty-holder positions. No new source-core credit or unique-topic credit; F02–F09 qualifications remain in force.'
  cov.append(c)
 p=dict(schema_version=r.VERSION,tractate='Nedarim',owner='L04/nedarim_resume_20261126',epoch=3,source_sha256=j['source_sha256'],**r.hashes(),execution=dict(route='interactive_agent',agent_id='/root/nd073_writer',model_id=None),records=rows,coverage=cov,open_tails=parent['open_tails'])
 r.validate_apply(parent,p,ss,j)
 r.immutable(HERE/'proposal_074.json',r.encoded(p))
 findings=r.read(COMPARISON/'FINDINGS.json')['findings']
 dispositions=[dict(id=f['id'],status=f['status'],title=f['title'],judgment=f['judgment'],proposed_disposition=f['proposed_disposition'],disposition='Bounded F01 immutable correction; pending same-comparator recheck.' if f['id']=='F01' else 'Preserved explicit qualification, unchanged source records. No optional enhancement, bulk enum relabel, manufactured alternatives or scope expansion authorized.') for f in findings]
 r.immutable(HERE/'DISPOSITIONS_074.json',r.encoded(dict(actual_start_utc=START,authority='Exact parent dispatch to /root/nd073_writer on2026-12-06; F01 only',base_snapshot_sha256=BASE,parent_candidate_sha256=PARENT,comparison_pins=PINS,occurrences=occ,replacement_map=mapping,dispositions=dispositions,source_context='Reread exact65b5,66a6,66a13; inherited073 context and all160cells remain. No additional context or source-core extraction.',new_core_credit=0,unique_topic_increment=0,all_prior_qualifications_preserved=True,admission=False,ml_eligible=False,canonical_writes=False)))
 print(json.dumps(dict(proposal_sha256=r.sha(r.encoded(p)),records=len(rows),coverage_cells=len(cov))))
if __name__=='__main__':
 assert sys.argv[1:]==['--build'];build()
