"""Additive self-audit only. Never rewrites frozen initial artifacts."""
from pathlib import Path
import json,hashlib,datetime,copy
O=Path(__file__).parent
def sha(b):return hashlib.sha256(b).hexdigest()
def read(n):return json.loads((O/n).read_text(encoding='utf-8'))
def freeze(n,obj):
 b=(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode();p=O/n
 if p.exists():assert p.read_bytes()==b,n
 else:p.write_bytes(b)
 return sha(b)
p=read('independent_initial.json'); packet=read('bounded_source_packet.json')
source={r['ref'].replace('Bava Batra ',''):r for r in packet['core']+packet['fully_reviewed_context']}
old={r['id']:r for r in p['records']}; mapping={rid:rid+'.r1' for rid in old}
records=[]
for original in p['records']:
 r=copy.deepcopy(original);r['id']=mapping[original['id']];r['supersedes']=original['id'];r['links']=[mapping[x] for x in r['links']]
 for key in ['scope','claim_id','question_id','source_id','target_id']:
  if r['content'].get(key) in mapping:r['content'][key]=mapping[r['content'][key]]
 if r['layer']=='claims' and r['content']['scope'] not in r['links']:r['links'].append(r['content']['scope'])
 records.append(r)
idx={r['id']:r for r in records}
def rid(key):return mapping['bb040.read.'+key]
def ev(ref,q):
 s=source[ref];a=s['text'].index(q);return dict(segment_id=s['id'],start_char=a,end_char=a+len(q),quote=q)
def add(key,layer,evidence,c,links=(),origin='source_paraphrase',unc=()):
 r=dict(id='bb040.audit.'+key,layer=layer,evidence=evidence,content=c,origin=origin,uncertainty=list(unc),links=list(links));records.append(r);idx[r['id']]=r;return r['id']
def quoted(key,ref,quote,authority,proposition,structure):
 evidence=[ev(ref,quote)];s=rid('s.'+structure)
 u=add(key+'.u','utterances',evidence,dict(textual_voice=authority,discourse_role='nested scriptural quotation',composition='atomic'),[s])
 c=add(key+'.c','claims',evidence,dict(proposition=proposition,conditions=[],scope=s,assertion_mode='asserted'),[u,s])
 a=add(key+'.a','attributions',evidence,dict(surface=authority,role='quoted_authority',candidates=[authority],scope=u,transmission_chain=[]),[u])
 return u,c,a
def edge(key,a,b,relation,evidence,explicit=True):
 return add(key,'edges',evidence,dict(source_id=a,target_id=b,relation=relation,explicitness='source_explicit' if explicit else 'editorial_reconstruction'),[a,b],origin='source_paraphrase' if explicit else 'editorial_inference')
# Restore explicit semantic scope membership and question association.
answers={
'a3.resolve':'ctx.rollq','a4.resolve':'ctx.rollq','a5.gevil':'a5.sizeq','a5.unknown':'a5.klafq',
'a9.twelve':'a9.howmuch','a10.include':'a10.what','a11.six':'a11.howmuch','a12.twelve':'a12.howmuch','a13.six':'a13.howmuch',
'b1.shards':'a15.what','b2.aha':'b1.fit','b2.ashi':'b2.tight','b3.board':'b3.before','b3.side':'b3.sideq','b3.inside':'b3.sideq','b4.out':'b4.pillarq','b4.hunaintro':'b4.shardq','b4.hunaclaim':'b4.verseq','b6.yes':'b6.need','b6.yosefintro':'b6.sourceq','b6.shards':'b6.sourceq'}
for a,q in answers.items():
 r=idx[rid(a+'.p')];r['content']['question_id']=rid(q+'.q');r['links'].append(rid(q+'.q'))
# Initial two editorial support edges overreached: success is a narrative result,
# not independent logical support for the normative scroll-proportion rule.
for key,a,b,ref,quote in [
 ('e.a6example','a6.one.c','a6.huna.c','14a:6','רב הונא כתב שבעין ספרי דאורייתא ולא איתרמי ליה אלא חד'),
 ('e.a6success','a6.success.c','a6.aha.c','14a:6','רב אחא בר יעקב כתב חד אמשכיה דעיגלי ואיתרמי ליה')]:
 r=idx[rid(key)];r['evidence']=[ev(ref,quote)];r['content']=dict(source_id=rid(a),target_id=rid(b),relation='qualification',explicitness='source_explicit');r['links']=[rid(a),rid(b)];r['origin']='source_paraphrase'
# Literal quoted voices receive source roles, rather than being treated as new
# named human speakers. The initial evidence remains unchanged.
for r in records:
 if r['layer']=='attributions' and r['content']['surface'].startswith('Scripture quoted'):
  r['content']['role']='quoted_authority'
 if r['id']==rid('a7.ami.a'):r['content']['role']='collective'
# Distinguish transmitting from authoring the recited teaching.
idx[rid('b6.shards.a')]['content'].update(role='anonymous',candidates=['Unnamed teaching recited by Rav Yosef'])
idx[rid('b6.shards.p')]['content']['holder_candidates']=['Unnamed authority in teaching recited by Rav Yosef']
# Direct holder allocations in the anonymous debate are expressly editorial
# ascriptions, supported by the surrounding sequence, never direct tanna speech.
for key in ['b3.board.p','b3.side.p','b3.inside.p','b4.out.p','b4.hunaintro.p','b5.other.p','b6.yes.p','b6.yosefintro.p','b7.other.p']:
 idx[rid(key)]['origin']='editorial_inference'
# A correct final source cannot leave the initially proposed source as a
# maintained position. Rav Huna's quoted exposition itself is not retracted.
idx[rid('b4.hunaintro.c')]['content']['assertion_mode']='rejected'
idx[rid('b4.hunaintro.p')]['content']['local_status']='Initial proposed application to Rabbi Meir is displaced by the 14b:6 concession and Rav Yosef proof; Rav Huna’s exposition itself is not retracted.'
# Three omitted nested quotations, identified on the second complete source reread.
u,c,a=quoted('a7.torah','14a:7','(דברים לג, ד) תורה צוה לנו משה','Scripture (Deuteronomy 33:4)','The quoted phrase says that Moses commanded us Torah.','numbers')
edge('a7.quote',u,rid('a7.moshe.u'),'quotation',[ev('14a:7','אמר להו דילמא (דברים לג, ד) תורה צוה לנו משה כתב')])
u,c,a=quoted('b4.nameverse','14b:4',"(שמואל ב ו, ב) אשר נקרא שם שם ה' צבאות יושב הכרובים עליו",'Scripture (II Samuel 6:2)','The cited wording speaks of the Name, the Lord of hosts who sits upon the cherubs, being called upon it.','ark')
edge('b4.quote',u,rid('b4.verseq.u'),'quotation',[ev('14b:4',"מאי דכתיב (שמואל ב ו, ב) אשר נקרא שם שם ה' צבאות יושב הכרובים עליו")])
u,c,a=quoted('b7.shibarta','14b:7','אשר שברת','Scripture (Deuteronomy 10:2 phrase)','The cited phrase says which you broke.','ark')
edge('b7.quote',u,rid('b7.exposition.u'),'quotation',[ev('14b:7','דאמר ר"ל אשר שברת')])
# The split inclusion gets a complete typed position, with an explicit question
# link. The initial incomplete syntactic units remain as superseded lineage.
full=rid('a15b1.fullclaim')
add('a15b1.position','positions',[ev('14a:15','לרבות'),ev('14b:1','שברי לוחות שמונחים בארון')],dict(holder_candidates=['Rabbi Yehuda'],claim_id=full,question_id=rid('a15.what.q'),conditions=[],local_status='Completed cross-segment interpretation, grounded in Rabbi Yehuda’s continued baraita.'),[full,rid('a15.what.q')])
# Add explicit holder evidence for Rabbi Yehuda's inherited baraita claims,
# analogous to the already recorded retrospective Rabbi Meir attribution.
for key in ['a12.cubit','a12.tlength','a12.twidth','a12.thick','a12.place','a12.twelve','a12.half','a12.walls','a13.six','a13.remain','a13.walls','a13.pillars','a14.box','a14.scroll','a14.outside','a15.include','b1.shards']:
 target=rid(key+'.c')
 add(key+'.holder','attributions',[ev('14a:12',"ר' יהודה אומר")],dict(surface="ר' יהודה",role='position_holder',candidates=['Rabbi Yehuda'],scope=target,transmission_chain=[]),[target],unc=['Inherited baraita scope continues through 14b:1 opening, ending before ואי ס"ד.'])
# Explicit transmission/quoted-authority roles for remaining named citations.
add('b4.huna.authority','attributions',[ev('14b:4','דאמר רב הונא')],dict(surface='רב הונא',role='quoted_authority',candidates=['Rav Huna'],scope=rid('b4.hunaclaim.c'),transmission_chain=['Anonymous dialectical voice','Rav Huna']),[rid('b4.hunaclaim.c')])
add('a7.ham.speaker','attributions',[ev('14a:7','אמרו ליה רבנן לרב המנונא'),ev('14a:7','אמר להו דילמא')],dict(surface='רב המנונא / אמר להו',role='speaker',candidates=['Rav Hamnuna'],scope=rid('a7.moshe.u'),transmission_chain=[]),[rid('a7.moshe.u')])
add('a7.zeira.speaker','attributions',[ev('14a:7',"א\"ל רבא לר' זירא"),ev('14a:7','אמר ליה דילמא שתים כנגד שתים ואחת יוצא זנב')],dict(surface="ר' זירא / אמר ליה",role='speaker',candidates=['Rabbi Zeira'],scope=rid('a7.vines.u'),transmission_chain=[]),[rid('a7.vines.u')])
# Include the completed objection's answer relation to its opening marker;
# this is an editorial cross-segment alignment, not an extra question.
edge('b2.openinganswer',rid('b2.aha.c'),rid('a8.objection.q'),'answer',[ev('14a:8','מיתיבי'),ev('14b:2','אמר רב אחא בר יעקב ספר עזרה לתחלתו הוא נגלל')],False)
# Normalize link duplicates after additive closure only.
for r in records:r['links']=list(dict.fromkeys(r['links']))
core={r['id'] for r in packet['core']}
oldcov={(c['segment_id'],c['layer']):c for c in p['coverage']}
coverage=[]; inventory=[]
for row in packet['core']:
 sid=row['id'];ref=row['ref']; cells=[]
 for layer in ['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']:
  ids=[r['id'] for r in records if (r['layer']==layer or layer=='reconciliation') and any(e['segment_id']==sid for e in r['evidence'])]
  note=oldcov[sid,layer]['rationale']
  note+=' Additive self-audit reread completed for this exact source cell; typed scope links, quote voices, holder/transmitter distinctions, conditions, question associations, edge meaning and continuation endpoints were rechecked. Initial bytes remain frozen.'
  if ref=='Bava Batra 14a:6':note+=' The two result edges now qualify the narrative reports; they no longer claim logical support for the normative rule.'
  if ref in ['Bava Batra 14a:7','Bava Batra 14b:4','Bava Batra 14b:7']:note+=' A separately typed nested scriptural voice was added from the exact quoted phrase.'
  if ref=='Bava Batra 14b:4':note+=' The proposed Rav Huna proof for Rabbi Meir is marked displaced/rejected in light of 14b:6; the Rav Huna teaching is not retracted.'
  c=dict(segment_id=sid,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=note);coverage.append(c);cells.append(c)
 inventory.append(dict(ref=ref,segment_id=sid,all_eight_cells_reread=True,cell_inventory=cells,source_omission_status='No further local omission identified in this additive pass; AI provisional, not a guarantee of completeness.'))
delta={k:copy.deepcopy(v) for k,v in p.items() if k not in ['records','coverage','open_tails']};delta.update(records=records,coverage=coverage,open_tails=[])
freeze('self_audit_addendum.json',delta)
freeze('omission_inventory_addendum.json',inventory)
freeze('SELF_AUDIT_LEDGER.json',dict(phase='additive_self_audit_after_initial_freeze',actual_started_after='2026-12-03 20:44:28 UTC',initial_receipt_sha256=sha((O/'INITIAL_FREEZE_RECEIPT.json').read_bytes()),all20_source_strings_reread=True,events=[
 dict(id='A01',kind='preserved_validation_failure',initial_native_validate_apply='PASS',stronger_check='FAIL',failure="AssertionError: ('scope_link', 'bb040.read.a10.double.c')",cause='Claim scopes existed and were type-valid but were omitted from generic links.',repair='All claims explicitly link their typed structure scope; dependent records and coverage are revised using new IDs and supersedes. Entire initial graph retained.'),
 dict(id='A02',kind='semantic_edge_correction',initial_ids=['bb040.read.e.a6example','bb040.read.e.a6success'],reason='Narrative outcomes illustrate proportion attainment but do not independently support the normative prohibition.',repair='Replace with source-explicit qualification edges from narrative result to narrative writing report.'),
 dict(id='A03',kind='source_omission',refs=['Bava Batra 14a:7','Bava Batra 14b:4','Bava Batra 14b:7'],reason='Quoted scriptural wording was present in parent utterance evidence but lacked a separately typed quoted voice.',repair='Add utterance, claim, attribution and quotation edge for each.'),
 dict(id='A04',kind='typed_question_link_enrichment',reason='Initial answer edges were present but position.question_id remained null.',repair='Attach exact extant question IDs for reviewed answer positions; no binary alternative generated.'),
 dict(id='A05',kind='attribution_scope_enrichment',reason='Rabbi Yehuda inherited baraita scope and several named citation roles were less explicit than the Rabbi Meir retrospective markers.',repair='Add source-anchored position-holder, transmitter and quoted-authority records; mark anonymous on-behalf-of ascriptions editorial.'),
 dict(id='A06',kind='local_status_correction',initial_id='bb040.read.b4.hunaintro.c',reason='Initial challenged status did not explicitly mark the application to Rabbi Meir as displaced after concession.',repair='Revise to rejected application; retain Rav Huna’s exposition without retraction.'),
 dict(id='A07',kind='technical_command_failure',reason='One source reread print failed under Windows cp1252 when printing Hebrew.',repair='Reran with python -X utf8; all20 exact source strings then displayed successfully.'),
 dict(id='A08',kind='no_new_scope',reason='Context remains three fully reviewed contextual segments plus boundary-only14b:8; incidental display remains inventoried.',repair='Core denominator remains20segments/160cells, context_extra_credit=0.')],no_comparison_exposure=True,records_added=len(records)-len(p['records']),records_revised=len(p['records']),initial_mistakes_preserved=True))
freeze('ADDITIVE_FREEZE_RECEIPT.json',dict(phase='self_audit_addendum_frozen',frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),initial_receipt_sha256=sha((O/'INITIAL_FREEZE_RECEIPT.json').read_bytes()),files={n:sha((O/n).read_bytes()) for n in ['author_addendum.py','self_audit_addendum.json','omission_inventory_addendum.json','SELF_AUDIT_LEDGER.json','verify_only.py']},revised_records=len(p['records']),added_records=len(records)-len(p['records']),active_records=len(records),core_cells=160))
print(json.dumps(dict(addendum_frozen=True,active_records=len(records),revised_records=len(p['records']),added_records=len(records)-len(p['records']),cells=len(coverage)),indent=2))
