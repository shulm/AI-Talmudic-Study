import json,hashlib,copy
from pathlib import Path
O=Path(__file__).resolve().parent
def read(n):return json.loads((O/n).read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,x):
 b=(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode();p=O/name
 if p.exists():assert p.read_bytes()==b,'immutable conflict'
 else:p.write_bytes(b)
 return sha(b)
initial=read('initial.native.json');scope=read('source_scope.json');ss={s['ref'].split(' ')[-1]:s for s in scope['segments']}
records=copy.deepcopy(initial['records']);mapping={r['id']:r['id']+'.sa1' for r in records};byold={r['id']:r for r in records}
events=[]
def event(id,refs,category,description,ids):events.append(dict(id=id,refs=refs,category=category,description=description,initial_ids=ids,resolution='corrected_additively',producer_comparison=False))
# Correct explicit alternative candidates, without expanding the ambiguous abbreviation.
for key in ['eight.deathq','eight.before','eight.after']:
 byold[key+'.a']['content']['candidates']=['ר"י',"ר' נחמיה"]
 if key+'.p' in byold:byold[key+'.p']['content']['holder_candidates']=['ר"י',"ר' נחמיה"]
event('SA1',['Bava Batra 15a:4'],'alternative_attribution','Initial text preserved the alternatives, but candidate arrays incorrectly contained a single combined label. Now two alternatives are explicit; no order assignment or abbreviation expansion.',[k+'.a' for k in ['eight.deathq','eight.before','eight.after']])
# Known unnamed individual must not be represented as an identified personal candidate.
byold['job.parable.a']['content'].update(role='anonymous',candidates=[])
byold['job.parable.p']['content']['holder_candidates']=[]
byold['job.parable.a']['uncertainty'].append('One unnamed scholar is attested; no personal identity is recoverable.')
byold['job.parable.p']['uncertainty'].append('The holder is the unnamed scholar introduced by ההוא מרבנן; empty candidates means unknown identity, not absence of a holder.')
byold['job.reply.a']['origin']='editorial_inference'
event('SA2',['Bava Batra 15a:15'],'typed_attribution','Anonymous scholar is now typed anonymous with no invented identity candidate; Rabbi Samuel bar Nahmani attribution to אמר ליה is explicitly editorial reconstruction from the scene.', ['job.parable.a','job.parable.p','job.reply.a'])
# Composition describes the textual span, not the number of generated propositions.
composites=['order.prophets','hosea.firstq','hosea.johanan','hosea.group','isaiah.q','order.writings','ruth.name','david.ten','eight.reprise','eight.deathq','shimon.q','shimon.before','shimon.after','baruch.analogy','reading.rav','reading.both','david.reprise','ethan.proof','heman.proof','moses.job.reprise','levi.proof','job.lawgiver','rava.lexical','job.scene','job.reply','parable.analogy']
composites += [r['id'][:-2] for r in records if r['layer']=='utterances' and r['id'].startswith('author.')]
for key in composites:byold[key+'.u']['content']['composition']='composite'
event('SA3',['Bava Batra 14b:8–15a:16'],'span_composition','Composite catalogue/reason/proof spans were marked atomic by the construction helper. Textual composition corrected while atomic authored-work claims remain separate.',[k+'.u' for k in composites])
# Preserve attribution evidence precisely, including abbreviations as printed.
surface={'hosea.johanan.a':'ר יוחנן','ruth.name.a':'רבי יוחנן','ezra.rav.a':'רב','reading.rav.a':'רב','ethan.rav.a':'רב','heman.rav.a':'רב','levi.date.a':'ר\' לוי בר לחמא','rava.date.a':'רבא','reading.transmitter.j':'ר יהושע בר אבא'}
for key,value in surface.items():byold[key]['content']['surface']=value
for key in ['eight.deathq','eight.before','eight.after']:byold[key+'.a']['content']['surface']='ר"י ואמרי לה ר\' נחמיה'
# Expand attribution evidence to the actual attribution marker where unit evidence had only content.
def ev(ref,q=None):
 s=ss[ref];t=s['text'];q=t if q is None else q;a=t.index(q);return dict(segment_id=s['id'],start_char=a,end_char=a+len(q),quote=q)
for key in ['eight.deathq','eight.before','eight.after']:byold[key+'.a']['evidence']=[ev('15a:4','דברי ר"י ואמרי לה ר\' נחמיה')]
for key in ['shimon.before','shimon.after','baruch.analogy']:byold[key+'.a']['evidence']=[ev('15a:5','אמר לו ר"ש')]
# Surface is a literal source label, where an explicit label is present.
byold['hosea.johanan.a']['content']['surface']='ר יוחנן' # source abbreviation occurs as וא"ר יוחנן
byold['reading.transmitter.j']['content']['surface']='ר יהושע בר אבא'
event('SA4',['Bava Batra 14b:8','Bava Batra 15a:4','Bava Batra 15a:5','Bava Batra 15a:6'],'attribution_evidence','Alternative-holder and inherited ר"ש attribution records now point to the exact naming clauses; printed abbreviations are retained in surface labels. Broad initial claim evidence is preserved.', ['eight.deathq.a','eight.before.a','eight.after.a','shimon.before.a','shimon.after.a','baruch.analogy.a'])
for r in records:
 old=r['id'];r['id']=mapping[old];r['supersedes']=old;r['links']=[mapping.get(x,x) for x in r['links']]
 c=r['content']
 for k in ['claim_id','question_id','source_id','target_id','scope']:
  if c.get(k) in mapping:c[k]=mapping[c[k]]
def add(id,layer,e,c,links=(),unc=(),origin='source_paraphrase'):
 records.append(dict(id=id,layer=layer,evidence=e,content=c,links=list(links),uncertainty=list(unc),origin=origin));return id
def edge(id,a,b,ref,q,relation='support',explicit='source_explicit'):
 a=mapping.get(a,a);b=mapping.get(b,b)
 return add(id,'edges',[ev(ref,q)],dict(source_id=a,target_id=b,relation=relation,explicitness=explicit),[a,b])
# Add source-explicit relation evidence omitted or under-specified in the first graph.
edge('sa.e.ezra.support.exact','author.ezra1.c','ezra.rav.c','15a:3','מסייעא ליה לרב','support')
edge('sa.e.levi.support.exact','moses.job.reprise.c','levi.date.c','15a:11','מסייעא ליה לר\' לוי בר לחמא','support')
edge('sa.e.reading.rule','reading.rav.c','reading.q.q','15a:6',ss['15a:6']['text'],'answer',explicit='editorial_reconstruction')
edge('sa.e.rava.protection','rava.protection.c','rava.q.q','15a:14','ומגין על דורו כעץ','answer')
edge('sa.e.heman.objection','heman.rav.c','heman.q.q','15a:10','והאמר רב הימן זה משה','support')
edge('sa.e.eight.quotation','eight.reprise.u','author.joshua1.c','15a:4','אמר מר יהושע כתב ספרו ושמונה פסוקים שבתורה','quotation')
edge('sa.e.joshua.quotation','joshua.reprise.u','author.joshua0.c','15a:7','יהושע כתב ספרו','quotation')
edge('sa.e.samuel.quotation','samuel.reprise.u','author.samuel0.c','15a:8','שמואל כתב ספרו','quotation')
edge('sa.e.david.quotation','david.reprise.u','david.ten.c','15a:9','דוד כתב ספר תהלים על ידי עשרה זקנים','quotation')
edge('sa.e.moses.quotation','moses.job.reprise.u','author.moses2.c','15a:11','משה כתב ספרו ופרשת בלעם ואיוב','quotation')
for key,q in [('adam','ע"י אדם הראשון'),('melchizedek','על ידי מלכי צדק'),('abraham','ועל ידי אברהם'),('moses','וע"י משה'),('heman','ועל ידי הימן'),('jeduthun','וע"י ידותון'),('asaph','ועל ידי אסף')]:edge('sa.e.elder.'+key,'david.through.'+key+'.c','david.ten.c','14b:12',q,'qualification')
event('SA5',['Bava Batra 14b:12','Bava Batra 15a:3','Bava Batra 15a:4','Bava Batra 15a:7–15a:11','Bava Batra 15a:14'],'omitted_relations','Added explicit support-marker evidence, reprise quotation links, individual elder qualifications, and tree-protection answer link. These are source-derived omissions, not producer discrepancies.',[])
# Embedded quoted speech is typed separately from the current sugya speaker.
add('sa.a.baruch','attributions',[ev('15a:5','ויאמר להם ברוך מפיו יקרא אלי את כל הדברים האלה ואני כותב על הספר בדיו')],dict(surface='ברוך',role='quoted_authority',candidates=['ברוך (scriptural quoted speaker)'],scope=mapping['baruch.analogy.u'],transmission_chain=[]),[mapping['baruch.analogy.u']],['Baruch is the embedded biblical speaker, not the tannaitic disputant.'])
add('sa.a.moses','attributions',[ev('15a:14','הכי קאמר להו משה לישראל')],dict(surface='משה',role='quoted_authority',candidates=['משה (biblical Moses)'],scope=mapping['rava.age.u'],transmission_chain=[]),[mapping['rava.age.u']],['Interpretively reconstructed biblical speech introduced by הכי קאמר; not a literal transcript beyond the source’s own exposition.'])
event('SA6',['Bava Batra 15a:5','Bava Batra 15a:14'],'embedded_attribution','Added distinct quoted-authority roles for Baruch and Moses within the cited/interpreted speech, without confusing them with local amoraic holders.',[])
# Atomic factual premises separated from a combined rationale span.
def claim(id,ref,q,proposition,parent):
 e=[ev(ref,q)];c=add(id+'.c','claims',e,dict(proposition=proposition,conditions=[],scope=ref,assertion_mode='asserted'),[mapping[parent+'.u']]);add(id+'.p','positions',e,dict(holder_candidates=[],claim_id=c,question_id=None,conditions=[],local_status='asserted as local source premise'),[c]);return c
c=claim('sa.hosea.late','14b:9','וחגי זכריה ומלאכי סוף נביאים הוו','Haggai, Zechariah and Malachi were the last prophets.','hosea.group');edge('sa.e.hosea.late',c,'hosea.group.c','14b:9','וחגי זכריה ומלאכי סוף נביאים הוו','support')
c=claim('sa.hosea.collected','14b:9','כיון דכתיב נבואתיה גבי חגי זכריה ומלאכי','Hosea’s prophecy is written together with Haggai, Zechariah and Malachi.','hosea.group');edge('sa.e.hosea.collected',c,'hosea.group.c','14b:9','כיון דכתיב נבואתיה גבי חגי זכריה ומלאכי','support')
event('SA7',['Bava Batra 14b:9'],'atomic_premises','Separated the two factual premises of the grouping rationale: colocation and final-prophet chronology. Initial composite rationale remains as the answer.',[])
coverage=copy.deepcopy(initial['coverage'])
for c in coverage:
 c['record_ids']=[r['id'] for r in records if r['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence'])]
 c['extraction_result']='records_found' if c['record_ids'] else 'none_found_after_pass'
 c['rationale']+=' Additive self-audit: reread original source after initial freeze; checked alternate attribution candidates, embedded speakers, quotation/reason links, and atomic premises against SA1–SA7. Original first-pass findings remain preserved.'
p=copy.deepcopy(initial);p['records']=records;p['coverage']=coverage
save('selfaudit.additive.native.json',p)
save('final.active.native.json',p)
save('selfaudit.ledger.json',dict(method='Original source reread after initial freeze; no producer exposure or comparison',events=events,initial_sha256=sha((O/'initial.native.json').read_bytes()),unresolved=[dict(ref='Bava Batra 15a:4',issue='ר"י abbreviation not expanded; alternative ר\' נחמיה retained.'),dict(ref='Bava Batra 15a:5',issue='בדמע remains uninterpreted.'),dict(ref='Bava Batra 15a:6',issue='יחיד קורא אותן practical interpretation not resolved.'),dict(ref='Bava Batra 15a:15–16',issue='Interlocutor inference distinguished from explicit naming; final local name/city challenge is unanswered.'),dict(ref='Bava Batra 15a:3',issue='Completion antecedent restricted to immediate genealogical account; no wider authorship claim.')],mechanical_failure_attempts=[],semantic_first_pass_defects_preserved=True))
print(json.dumps(dict(additive_sha256=sha((O/'selfaudit.additive.native.json').read_bytes()),final_sha256=sha((O/'final.active.native.json').read_bytes()),records=len(records),events=len(events)),indent=2))
