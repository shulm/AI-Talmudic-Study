import json, hashlib, pathlib, datetime
base=pathlib.Path(__file__).parent
jobpath=base.parent/'jobs/bavli_sotah_next228.json'
job=json.loads(jobpath.read_text('utf-8-sig'))
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
assert sha(jobpath)=='ddd51f5c34e60f18269a584ecc1553c3e9f0434b86b3ac0ed6de027a253ade58'
assert sha(job['source']['path'])==job['source']['sha256']
for d in job['common_documents']: assert sha(d['path'])==d['sha256']
src=json.loads(pathlib.Path(job['source']['path']).read_text('utf-8-sig'))['text']
texts={f'Sotah {i//2+1}{"a" if i%2==0 else "b"}:{k+1}':t for i in (6,7,8) for k,t in enumerate(src[i])}
for c in job['source_coordinates']: assert hashlib.sha256(texts[c['ref']].encode()).hexdigest()==c['text_sha256']
R=[]
def rec(layer,ref,quote,content,links=[],unc=[]):
 t=texts[ref]; start=t.index(quote); rid=f's228.{layer}.{len(R)+1}'
 R.append(dict(id=rid,layer=layer,evidence=[dict(segment_id=ref,start_char=start,end_char=start+len(quote),quote=quote)],content=content,origin='source_paraphrase',uncertainty=unc,links=list(links),supersedes=None)); return rid
def q(ref,quote,form): return rec('questions',ref,quote,dict(formulation=form,question_origin='explicit',conditions=[],answer_set_status='partial'))
def edge(ref,quote,a,b,rel): return rec('edges',ref,quote,dict(source_id=a,target_id=b,relation=rel,explicitness='source_explicit'),[a,b])
def claim(ref,quote,prop,holder='anonymous editorial voice',mode='asserted',question=None,cond=[],unc=[]):
 u=rec('utterances',ref,quote,dict(textual_voice=holder,discourse_role=mode,composition='atomic'),unc=unc)
 c=rec('claims',ref,quote,dict(proposition=prop,conditions=cond,scope=ref,assertion_mode=mode),[u],unc)
 rec('positions',ref,quote,dict(holder_candidates=[holder],claim_id=c,question_id=question,conditions=cond,local_status=mode),[c]+([question] if question else []),unc)
 return c
def attr(ref,quote,person,role,targets,chain=[],unc=[]):
 return rec('attributions',ref,quote,dict(surface=quote,role=role,candidates=person,scope='; '.join(targets),transmission_chain=chain),targets,unc)
for ref in job['core_refs']:
 boundary='open_both' if ref in ['Sotah 4a:21','Sotah 4b:1'] else 'closed'
 rec('structure',ref,texts[ref],dict(title='Seclusion duration analysis' if ref.startswith('Sotah 4a') or ref in ['Sotah 4b:1','Sotah 4b:2','Sotah 4b:3'] else 'Handwashing and moral scriptural exposition',primary=True,boundary=boundary,legacy_ids=[]))
r='Sotah 4a:13'; z=q(r,texts[r],'Does wind return mean going and returning, or also coming to rest in its original place?'); c=claim(r,'תיקו','The duration question remains unresolved','anonymous editorial voice','unresolved',z); attr(r,'רב אשי',['Rav Ashi'],'speaker',[z]); edge(r,'תיקו',c,z,'unresolved_outcome')
for n,who,left,right in [(14,'R. Eliezer','כדי מזיגת הכוס','כדי חזרת דקל'),(16,'Ben Azzai','כדי לצלות ביצה','כדי לשתותו')]:
 r=f'Sotah 4a:{n}'; z=q(r,texts[r],'How can the two reported measures agree?'); c=claim(r,'אידי ואידי חד שיעורא הוא',f'{who}: {left} and {right} denote the same duration.',mode='reconciled',question=z); edge(r,'אידי ואידי חד שיעורא הוא',c,z,'answer')
for n,who,answer,other in [(15,'R. Joshua','כדי למזוג ולשתות','R. Eliezer'),(17,'R. Akiva','כדי לצלות ביצה ולגומעה','Ben Azzai')]:
 r=f'Sotah 4a:{n}'; z=q(r,texts[r],'How are the two reports reconciled?'); c=claim(r,answer,f'{who} measures the combined actions: {answer}.',mode='reconciled',question=z); edge(r,answer,c,z,'answer'); z2=q(r,'ולימא אידי ואידי חד שיעורא הוא','Why not identify the two measures as equal?'); tail=texts[r].split('חד שיעורא הוא ')[1]; d=claim(r,tail,f'That would collapse this opinion into {other}.',mode='rejected',question=z2); edge(r,tail,d,z2,'answer')
r='Sotah 4a:18'; z=q(r,texts[r],'How does R. Judah b. Beteira’s three eggs agree with the report of swallowing one?'); c=claim(r,'אימא שיעור גמיעה לחודה כדי לגמע שלש ביצים זו אחר זו דהיינו צליאה וגמיעה','His reply to R. Akiva substitutes swallowing three eggs alone for roasting and swallowing; the durations are equivalent.',mode='reconciled',question=z); edge(r,texts[r],c,z,'answer'); attr(r,'יהודה בן בתירא',['R. Judah b. Beteira'],'position_holder',[c]); attr(r,'דרבי עקיבא',['R. Akiva'],'quoted_authority',[c])
for n,who,quote,form in [(19,'R. Eliezer b. Jeremiah','כדי שיקשור גרדי נימא','Is the thread far or near?'),(20,'Hanin b. Pinhas','כדי שתושיט ידה לתוך פיה ליטול קיסם','Is the splinter firmly lodged or not?')]:
 r=f'Sotah 4a:{n}'; c=claim(r,quote,'Duration is '+quote,who); attr(r,texts[r].split(' אומר')[0],[who],'position_holder',[c]); z=q(r,texts[r].split('בעי ')[1].split(' תיקו')[0],form); attr(r,'רב אשי',['Rav Ashi'],'speaker',[z]); d=claim(r,'תיקו','The specification remains unresolved',mode='unresolved',question=z); edge(r,'תיקו',d,z,'unresolved_outcome')
r='Sotah 4a:21'; c=claim(r,'כדי שתושיט ידה לסל ליטול ככר','Duration is reaching into a basket to take a loaf.','Pelimo'); attr(r,'פלימו',['Pelimo'],'position_holder',[c]); z=q(r,'דמהדק או דלא מהדק בחדתא או בעתיקא בחמימא או בקרירא','Tightly packed or not; fresh or old; hot or cold?'); attr(r,'רב אשי',['Rav Ashi'],'speaker',[z]); r='Sotah 4b:1'; z2=q(r,'בדחטי או בדשערי ברכיכא או באקושא','Wheat or barley; soft or hard?'); edge(r,texts[r],z2,z,'continuation'); c=claim(r,'תיקו','The loaf conditions remain unresolved',mode='unresolved',question=z2); edge(r,'תיקו',c,z2,'unresolved_outcome')
r='Sotah 4b:2'; c=claim(r,'כל אחד ואחד בעצמו שיער','Each authority measured from himself.','R. Yohanan',mode='challenged'); attr(r,'ר יצחק בר (רב) יוסף',['R. Isaac bar (Rav) Joseph'],'transmitter',[c],['R. Isaac bar (Rav) Joseph','R. Yohanan'],['Parenthetical רב preserved without resolving personal-name variant.']); attr(r,'ר יוחנן',['R. Yohanan'],'position_holder',[c]); z=q(r,'והאיכא בן עזאי דלא נסיב','But Ben Azzai did not marry?'); edge(r,'והאיכא בן עזאי דלא נסיב',z,c,'objection')
r='Sotah 4b:3'
for quote,prop in [('נסיב ופירש הוה','He married and separated.'),('מרביה שמיע ליה','He heard it from his teacher.'),("סוד ה' ליראיו",'Divine secrets are known to those who fear Him.')]:
 d=claim(r,quote,prop,mode='hypothetical',question=z,unc=['Anonymous alternative answer; none selected exclusively.']); edge(r,quote,d,z,'answer')
r='Sotah 4b:4'; c=claim(r,'כל האוכל לחם בלא נטילת ידים כאילו בא על אשה זונה','Eating bread without handwashing is likened to intercourse with a prostitute.','R. Ammi or R. Assi',mode='challenged'); attr(r,'רב עוירא',['Rav Avira'],'transmitter',[c],['Rav Avira','R. Ammi or R. Assi']); attr(r,'זמנין אמר לה משמיה דרבי אמי וזמנין אמר לה משמיה דרבי אסי',['R. Ammi','R. Assi'],'position_holder',[c],unc=['Occasional alternative transmission; not simultaneous joint authorship.'])
r='Sotah 4b:5'; z=q(r,'האי בעד אשה זונה עד ככר לחם בעד ככר לחם עד אשה זונה מיבעי ליה','Would the verse not need the reverse wording for that exposition?'); attr(r,'רבא',['Rava'],'speaker',[z]); edge(r,texts[r],z,c,'objection'); d=claim(r,'כל הבא על אשה זונה לסוף מבקש ככר לחם','One who goes to a prostitute will eventually seek a loaf of bread.','Rava'); attr(r,'אלא אמר רבא',['Rava'],'position_holder',[d]); edge(r,'אלא אמר רבא',d,c,'correction')
r='Sotah 4b:6'; c=claim(r,'כל המזלזל בנטילת ידים נעקר מן העולם','One who belittles handwashing is uprooted from the world.','R"A'); attr(r,'ר זריקא',['R. Zerika'],'transmitter',[c],['R. Zerika','R"A']); attr(r,'ר"א',['R"A'],'position_holder',[c],unc=['Abbreviation not expanded without evidence in this source.'])
for quote,prop in [('מים ראשונים צריך שיגביה ידיו למעלה','For first waters one must raise hands.'),('מים אחרונים צריך שישפיל ידיו למטה','For last waters one must lower hands.')]:
 c1=claim(r,quote,prop,'Rav'); attr(r,'רב חייא בר אשי',['Rav Hiyya bar Ashi'],'transmitter',[c1],['Rav Hiyya bar Ashi','Rav']); attr(r,'אמר רב',['Rav'],'position_holder',[c1])
 if quote.startswith('מים ראשונים'): first=c1
d=claim(r,'הנוטל ידיו צריך שיגביה ידיו למעלה','The baraita also requires raising the hands.','baraita'); edge(r,'תניא נמי הכי',d,first,'support'); e=claim(r,'שמא יצאו המים חוץ לפרק ויחזרו ויטמאו את הידים','Otherwise water might leave the joint and return, rendering the hands impure.','baraita',mode='conditional'); edge(r,'שמא יצאו המים חוץ לפרק ויחזרו ויטמאו את הידים',e,d,'support')
r='Sotah 4b:7'; c=claim(r,'כל האוכל פת בלא ניגוב ידים כאילו אוכל לחם טמא','Eating bread without drying hands is like eating impure bread.','R. Abbahu'); attr(r,'רבי אבהו',['R. Abbahu'],'position_holder',[c])
r='Sotah 4b:8'; z=q(r,'ומאי (משלי ו, כו) ואשת איש נפש יקרה תצוד','What does the verse about a married woman capturing a precious soul mean?'); c=claim(r,'כל אדם שיש בו גסות הרוח לבסוף נכשל באשת איש','Arrogance eventually leads to stumbling with a married woman.','R. Yohanan',mode='challenged',question=z); attr(r,'רבי חייא בר אבא',['R. Hiyya bar Abba'],'transmitter',[c],['R. Hiyya bar Abba','R. Yohanan']); attr(r,'ר יוחנן',['R. Yohanan'],'position_holder',[c]); edge(r,texts[r],c,z,'answer')
r='Sotah 4b:9'; z1=q(r,'נפש יקרה נפש גבוהה מיבעי ליה','Should the verse not say a lofty soul?'); z2=q(r,'ועוד היא תצוד מיבעי ליה','Should it not say that she captures?'); edge(r,texts[r],z1,c,'objection'); edge(r,texts[r],z2,c,'objection'); d=claim(r,'כל הבא על אשת איש אפילו למד תורה','A man who goes to a married woman is caught for Gehinnom judgment even if he studied Torah.','Rava',cond=['Even Torah study does not protect him.']); attr(r,'רבא',['Rava'],'position_holder',[d,z1,z2]); edge(r,'אלא אמר רבא',d,c,'correction'); e=claim(r,'יקרה היא מפנינים מכהן גדול שנכנס לפני ולפנים','Torah is more precious than the high priest who enters the innermost sanctuary.','Rava'); edge(r,'דכתיב בה (משלי ג, טו) יקרה היא מפנינים מכהן גדול שנכנס לפני ולפנים',e,d,'support')
r='Sotah 4b:10'; c=claim(r,'כל אדם שיש בו גסות הרוח כאילו עובד עבודת כוכבים','Arrogance is likened to idolatry.','R. Shimon b. Yohai'); attr(r,'ר יוחנן',['R. Yohanan'],'transmitter',[c],['R. Yohanan','R. Shimon b. Yohai']); attr(r,'ר"ש בן יוחי',['R. Shimon b. Yohai'],'position_holder',[c])
r='Sotah 4b:11'; d=claim(r,'כאילו כפר בעיקר','Arrogance is likened to denial of the fundamental divine principle.','R. Yohanan'); attr(r,'ורבי יוחנן דידיה אמר',['R. Yohanan'],'position_holder',[d]); edge(r,'ורבי יוחנן דידיה אמר',d,c,'distinction')
# Add explicit scriptural warrants as separate atomic supporting evidence, without making a verse author the exposition holder.
for ref,needle in [('Sotah 4b:4','שנאמר'),('Sotah 4b:7','שנאמר'),('Sotah 4b:8',"שנא'"),('Sotah 4b:10',"כתי' הכא"),('Sotah 4b:11','שנאמר')]:
 t=texts[ref]; quote=t[t.index(needle):]; target=next(x['id'] for x in R if x['layer']=='claims' and x['evidence'][0]['segment_id']==ref); d=claim(ref,quote,'The cited scriptural wording supplies the stated exposition’s textual warrant.','quoted scripture'); edge(ref,quote,d,target,'support')
coverage=[]
for ref in job['core_refs']:
 for layer in ['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']:
  ids=[x['id'] for x in R if x['layer']==layer and any(e['segment_id']==ref for e in x['evidence'])]
  coverage.append(dict(segment_id=ref,layer=layer,extraction_state='completed',extraction_result='records_found' if ids else 'none_found_after_pass',record_ids=ids,rationale=('Source-based omission pass checked alternate answers, inherited conditions, reports, objections and warrants against complete original segment and continuation; context-only segments earn no core coverage.' if layer=='reconciliation' else 'Explicit records anchored in original source.' if ids else 'Read full segment and continuation; no additional independent '+layer+' item identified.')))
out=dict(schema_version='2.0.0-production',tractate='Sotah',owner='blind_sotah_dec02',epoch=1,source_sha256=job['source']['sha256'],protocol_sha256=job['common_documents'][0]['sha256'],schema_sha256=job['common_documents'][1]['sha256'],execution=dict(route='interactive_agent',agent_id='/root/blind_sotah_dec02',model_id=None),records=R,coverage=coverage,open_tails=[])
def write(name,obj):
 p=base/name
 with p.open('x',encoding='utf-8') as f: json.dump(obj,f,ensure_ascii=False,indent=2); f.write('\n')
import jsonschema
jsonschema.validate(out,json.loads(pathlib.Path(job['common_documents'][1]['path']).read_text('utf-8-sig')))
ids={r['id'] for r in R}
for r in R:
 for e in r['evidence']: assert texts[e['segment_id']][e['start_char']:e['end_char']]==e['quote']
 assert all(i in ids for i in r['links'])
 if r['layer']=='edges': assert r['content']['source_id'] in ids and r['content']['target_id'] in ids
for ref in job['core_refs']:
 spans=[e for r in R if r['layer']=='structure' and r['content']['primary'] for e in r['evidence'] if e['segment_id']==ref]
 assert len(spans)==1 and spans[0]['start_char']==0 and spans[0]['end_char']==len(texts[ref])
write('reading.json',out)
write('exposure.json',dict(job_id=job['job_id'],job_sha256=sha(jobpath),blind=True,producer_access=False,accessed=[str(jobpath),job['source']['path']]+[d['path'] for d in job['common_documents']],core_refs=job['core_refs'],context_only_refs=[r for r in texts if r not in job['core_refs']],context_extent='Read original Sotah 4a through 5a, including entire 5a as displayed; no later source read.',initial_reading_preserved=True,corrections=[],limitations=['AI provisional source-only reading; no producer comparison or admission authority.','R"A abbreviation in 4b:6 left unexpanded.','Owner and epoch identify isolated reading only, not production ownership.','Semantic completeness remains fallible; mechanical checks do not certify scholarship.'],source_attribution='Sefaria export: Wikisource Talmud Bavli; preserve CC-BY-SA attribution without assuming numeric version.'))
write('validation.json',dict(schema_valid=True,source_hash_valid=True,job_hash_valid=True,common_hashes_valid=True,core_text_hashes_valid=True,offsets_valid=True,links_valid=True,structure_partition_valid=True,core_count=20,coverage_cells=len(coverage),record_count=len(R),layer_counts={l:sum(x['layer']==l for x in R) for l in ['structure','utterances','claims','attributions','questions','positions','edges']},limits='Mechanical schema and source fidelity only; not scholarly certification.'))
write('immutable_manifest.json',dict(frozen_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),status='frozen_before_comparison',files={n:sha(base/n) for n in ['reading.json','exposure.json','validation.json','build_reading.py']}))
print(json.dumps({'manifest_sha256':sha(base/'immutable_manifest.json'),'files':json.loads((base/'immutable_manifest.json').read_text('utf-8'))['files']},indent=2))

