from pathlib import Path
import sys,copy,datetime,collections
R=Path('C:/Users/David/.codex/worktrees/bavli-global-coordination/AI Talmudic Study');sys.path.insert(0,str(R/'research/bavli_production_v1'));import runner as r
O=Path(__file__).resolve().parent;P=O.parent;J=P.parent/'bavli_bekhorot';j,ss=r.load(J);base=r.current(J);old=r.read(P/'producer/PROPOSAL.json');p=copy.deepcopy(old);pre='beh.n024.20261203.';np='beh.n024.20261203r1.';rec={x['id']:x for x in p['records']};by={s['ref'].split(' ')[1]:s for s in ss.values()}
assert r.sha((P/'comparator/COMPARISON.json').read_bytes())=='4a4f3d646430100d00b5e40be19c379ad4d59dabebd0135718f140993155754d'
def get(k):return rec[pre+k]
def updateedge(k,a,b,relation,exp='source_explicit'):
 x=get(k);x['content']=dict(source_id=pre+a,target_id=pre+b,relation=relation,explicitness=exp);x['links']=[pre+a,pre+b]
updateedge('eb7quote','b7gentile','b7counter','distinction')
updateedge('eb3','b1child','b3infer','support','editorial_reconstruction')
updateedge('e9analogy','a9name','a9redeem','support')
for k in ['a11trad','a12trad']:
 get(k)['content']['assertion_mode']='asserted';get(k+'.p')['content']['local_status']='Asserted received-tradition premise used to object to verse allocation; premise retained, not itself rejected'
for k in ['b6name','b6split']:
 get(k)['content']['assertion_mode']='asserted';get(k+'.p')['content']['local_status']='Rava raises this objection against Abaye; records the objection role, not a positive legal ruling or a refutation of Rava'
for k in ['a9weak','a10death']:
 for x in [get(k),get(k+'.p')]:x['content']['conditions']=['Substitution made after redemption of the original disqualified consecrated animal; inherited scope from16a6']
 get(k)['content']['scope']+='; post-redemption substitution scope from16a6'
 get(k)['links'].append('beh.next20.20261202r2.c6die');get(k+'.p')['links'].append('beh.next20.20261202r2.c6die')
# Attribution records separate named holders, anonymous discussion and cited authorities.
rows=[
 ('a10bar','16a:10','תניא','quoted_authority',['Anonymous baraita'],'Supporting baraita, distinct from Rav Nahman whom it supports'),
 ('a10anon','16a:10','האי מיבעי ליה','anonymous',['Anonymous Gemara'],'Verse-allocation objection and answer'),
 ('a11bar','16a:11','תניא נמי הכי','quoted_authority',['Anonymous baraita'],'Five-sin-offering proof citation'),
 ('a11anon','16a:11','הילכתא גמירי לה','anonymous',['Anonymous Gemara'],'Received-tradition objection and provisional guilt-offering reassignment'),
 ('a12anon','16a:12','תמורת אשם נמי','anonymous',['Anonymous Gemara'],'Tradition premise objecting to reassignment'),
 ('a13anon','16a:13','אלא לעולם','anonymous',['Anonymous Gemara'],'Return and complementary verse/tradition explanation'),
 ('a14anon','16a:14','ואיבעית אימא','anonymous',['Anonymous Gemara'],'Alternative derivational explanation'),
 ('a15m','16a:15','מתני׳','quoted_authority',['Anonymous Mishnah'],'Iron-flock case heading'),
 ('b1m','16b:1','ולדותיהן פטורין','quoted_authority',['Anonymous Mishnah first tanna'],'Anonymous generation and replacement rulings before named RSG dissent'),
 ('b2m','16b:2','רחל שילדה','quoted_authority',['Anonymous Mishnah'],'Species mismatch rules and partial-sign qualification'),
 ('b3anon','16b:3','למימרא','anonymous',['Anonymous Gemara'],'Queried inference from exemption'),
 ('b4anon','16b:4','ורמינהו','anonymous',['Anonymous Gemara'],'Introduces contradiction and draws recipient-jurisdiction inference'),
 ('b4quote','16b:4','אין מקבלין','quoted_authority',['Anonymous cited teaching'],'Interest prohibition quoted; named source not specified here'),
 ('b7quote','16b:7','אדתני סיפא','quoted_authority',['Anonymous cited teaching'],'Actual gentile-permission concluding clause, not counterfactual Israelite clause'),
 ('b9quote','16b:9','העמיד ולדותיהן','quoted_authority',['Quoted Mishnah'],'Lemma preceding Rav Huna and Rav Yehuda'),
 ('b10quote','16b:10','תנן','quoted_authority',['Quoted Mishnah'],'Replacement exemption quoted as basis of objection'),
 ('b10anon','16b:10','טעמא דהעמיד','anonymous',['Anonymous Gemara'],'Exclusive inference and proposed refutation'),
 ('b12voice','16b:12','דאורחיה','position_holder',['Rav Yehuda (reconstructed continuation)'],'Continuation of אמר לך reply from16b11, not new historical report'),
 ('b13anon','16b:13','בשלמא','anonymous',['Anonymous Gemara'],'Begins comparing how RSG fits the two interpretations')]
for k,ref,surface,role,candidates,scope in rows:
 s=by[ref];assert surface in s['text'];unc=['Speaker scope inherited from reconstructed reply16b11; no new naming here.'] if k=='b12voice' else []
 p['records'].append(dict(id=np+'at_'+k,layer='attributions',evidence=[dict(segment_id=s['id'],start_char=s['text'].index(surface),end_char=s['text'].index(surface)+len(surface),quote=surface)],content=dict(surface=surface,role=role,candidates=candidates,scope=scope,transmission_chain=[]),origin='editorial_inference' if k=='b12voice' else 'source_paraphrase',uncertainty=unc,links=[]))
mapping={x['id']:x['id'].replace(pre,np,1) for x in old['records']}
for x in p['records']:
 x['id']=mapping.get(x['id'],x['id']);x['links']=[mapping.get(v,v) for v in x['links']]
 for k in ['claim_id','question_id','source_id','target_id']:
  if k in x['content']:x['content'][k]=mapping.get(x['content'][k],x['content'][k])
p['open_tails']=[mapping.get(v,v) for v in p['open_tails']]
obs=r.read(P/'producer/PRODUCTION_OBSERVATIONS.json');obs['reader_findings_seen']=True;obs['revision_after_frozen_comparison']=r.sha((P/'comparator/COMPARISON.json').read_bytes())
extra={
 '16a:9':'Correction D03/D07: category supports redemption rule; inability to redeem is conditioned on substitution after original redemption, linked to accepted16a6 scope.',
 '16a:10':'Correction D04/D07: anonymous baraita and anonymous discussion distinct from Nahman; death assertion explicitly limited to post-redemption substitution.',
 '16a:11':'Correction D04/D05: quoted baraita and anonymous objection/reassignment separately attributed; received tradition asserted, not itself challenged.',
 '16a:12':'Correction D04/D05: anonymous voice explicit; received-tradition premise asserted and used as objection.',
 '16b:3':'Correction D02/D04: exemption supports queried jurisdiction inference, not quotation; anonymous voice retained.',
 '16b:6':'Correction D05: Rava objections assert their rhetorical role against Abaye; no implication Rava was refuted or a positive ruling established.',
 '16b:7':'Correction D01/D04: actual gentile clause distinguished from hypothetical same-Israelite contrast; cited anonymous teaching separated from Rava objection.',
 '16b:12':'Correction D04: inherited reconstructed Rav Yehuda voice explicitly attributed without inventing a new utterance.'}
for c,o in zip(p['coverage'],obs['observations']):
 ref=ss[c['segment_id']]['ref'].split(' ')[1];ids=[x['id'] for x in p['records'] if x['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in x['evidence'])]
 c['record_ids']=ids;c['extraction_result']='records_found' if ids else 'none_found_after_pass'
 note=c['rationale'].split(' Pass=')[0]
 if ref in extra:note+=' '+extra[ref]
 if any(row[1]==ref for row in rows):note+=' Attribution recheck distinguishes cited anonymous teaching, anonymous reasoning and inherited named scope where present.'
 c['rationale']=note+' Pass='+c['layer']+'. '+('Exact source-anchored records listed.' if ids else ('Source-specific omission reread completed; no reconciliation record type.' if c['layer']=='reconciliation' else 'No separate record for this layer after source-specific recheck.'))
 o['record_ids']=ids;o['observation']=c['rationale'];o['uncertainties']=[u for x in p['records'] if x['id'] in ids for u in x['uncertainty']]
result=r.validate_apply(base,p,ss,j);preh=r.sha(r.encoded(result));result['proposals']=base['proposals']+[r.sha(r.encoded(p))]
assert r.sha(r.encoded(r.current(J)))==r.sha(r.encoded(base))
for name,data in [('PROPOSAL.json',p),('PRODUCTION_OBSERVATIONS.json',obs),('LINEAGE.json',dict(initial_proposal_sha256=r.sha(r.encoded(old)),mapping=mapping,new_ids=[x['id'] for x in p['records'] if x['id'] not in mapping.values()],resolved_producer_findings=['D01','D02','D03','D04','D05','D07'],canonical_supersedes=[],original_preserved=True)),('DEPENDENCIES.json',dict(base_sha256=r.sha(r.encoded(base)),links={x['id']:x['links'] for x in p['records'] if x['links']},open_tails=p['open_tails'])),('VALIDATION.json',dict(status='DETACHED_VALIDATE_APPLY_PASS',records=len(p['records']),coverage_cells=160,zero_cells=sum(not c['record_ids'] for c in p['coverage']),records_by_layer=dict(collections.Counter(x['layer'] for x in p['records'])),base_unchanged=True,pre_append_sha256=preh,expected_post_submit_sha256=r.sha(r.encoded(result)),canonical_submit=False))]:r.immutable(O/name,r.encoded(data))
r.immutable(O/'FREEZE.json',r.encoded(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={f.name:r.sha(f.read_bytes()) for f in O.iterdir() if f.is_file() and f.name!='FREEZE.json'})))
print(r.encoded(r.read(O/'VALIDATION.json')).decode());print('proposal',r.sha((O/'PROPOSAL.json').read_bytes()));print('freeze',r.sha((O/'FREEZE.json').read_bytes()))
