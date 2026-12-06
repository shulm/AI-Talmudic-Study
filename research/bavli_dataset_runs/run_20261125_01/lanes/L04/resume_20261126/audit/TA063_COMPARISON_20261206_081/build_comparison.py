from pathlib import Path
import json,hashlib,datetime
from verify_only import P,R,O,read,sha
p=read(P/'proposal.json');candidate=read(P/'detached_snapshot.json');reader=read(R/'FINAL_READING.json');auth=read(P/'AUTHORIZATION_063.json');neutral=read(Path(auth['neutral_job']['path']));source=read(Path(neutral['source']['path']))
A={x['id']:x for x in candidate['records'] if x['release_state']=='valid'};B={x['id']:x for x in reader['records']};core={x['id']:x for x in auth['core_coordinates']};coreids={i for c in p['coverage'] for i in c['record_ids']};producer={i:A[i] for i in coreids}
def put(name,obj):(O/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
manual='''watch.prayer=c.guard
maamad.fasts=c.fast
monday=c.sea
tuesday=c.desert
wednesday=c.disease
thursday.pregnant=c.preg
thursday.nursing=c.milk
friday=c.fri
saturday=c.sat
sunday.christians=c.christ
sunday.creation=c.third
sunday.soul=c.soulreason
soul.given=c.soul
soul.taken=c.soul
soul.verse=c.soulverse
soul.derash=c.soulverse
bereshit.two=c.tworeaders
raqia.one=c.tworeaders
raqia.three=add.c.firmament
bereshit.five=add.c.fivecount
verse.minimum=c.minimum
rav.repeat=c.rav
shmuel.split=c.shmuel
rav.no.split=c.nosplit
hanina.exception=c.teacher
shmuel.necessity=c.need
shmuel.entrants=c.enter
shmuel.leavers=c.leave
baraita.six=c.bar.six
baraita.five=c.bar.five
baraita.next.one=c.bar.adjacent
baraita.next.three=c.bar.three
baraita.begin.minimum=add.c.startminimum,c.bar.three
baraita.room=c.room,add.c.distinction
oral.option.one=c.schedule1
oral.option.two=c.schedule2
oral.baraita.scroll=c.morn
oral.baraita.individual=c.individual
yosi.all.read=c.all
hallel.difference=c.torah
wood.absent=c.noWood
wood.volunteers=c.donated
wood.privilege=c.privilege
wood.verse=c.verseWood
decree.wood=c.banWood
decree.fruit=c.banFruit
decree.guards=c.guards
jeroboam=c.jeroboam
fruit.concealed=c.cover
fruit.pestles=c.cover
fruit.cover.story=c.pretext
fruit.delivered=c.arrived'''
mapping={'ta.det063.'+line.split('=')[0]:line.split('=')[1].split(',') for line in manual.splitlines()}
for a,b in [('ta.det058.context.sunday.creation','c.third'),('ta.det058.context.sunday.soul','c.soulreason'),('ta.det058.context.sunday.yohanan','c.christ'),('ta.det060.context.reading.baraita','c.morn'),('ta.det060.context.reading.collective','c.all'),('ta.det060.context.reading.first','c.schedule1'),('ta.det060.context.reading.individual','c.individual'),('ta.det060.context.reading.second','c.schedule2'),('ta.det062.context.pardon','c.forgive'),('ta.det062.context.reading.equivalence','c.recite'),('ta.det062.context.sacrificial.order','c.recite')]:mapping[a]=[b]
assert set(mapping)=={i for i,x in producer.items() if x['layer']=='claims'}
reverse={i:[] for i,x in B.items() if x['layer']=='claims'}
forward=[]
for i,targets in mapping.items():
 for t in targets:reverse[t].append(i)
 forward.append(dict(producer_id=i,reader_ids=targets,producer_record=producer[i],reader_records=[B[t] for t in targets],disposition='represented_with_granularity_difference' if i.endswith(('sacrificial.order','soul.verse','soul.derash','soul.given','soul.taken','bereshit.two','raqia.one','fruit.concealed','fruit.pestles','baraita.room')) else 'same_source_proposition',qualification='Institution is presupposed by reader c.recite, not independently predicated.' if i.endswith('sacrificial.order') else 'Record equality and atom counts are not assumed.'))
back=[]
for i,targets in reverse.items():back.append(dict(reader_id=i,producer_ids=targets,reader_record=B[i],disposition='P01_UNREPRESENTED_CITED_LEMMA' if not targets else 'represented',producer_records=[producer[t] for t in targets]))
assert [x['reader_id'] for x in back if not x['producer_ids']]==['add.c.hallellemma']
put('CLAIMS_BIDIRECTIONAL.json',dict(method='Manual proposition-level nonblind comparison after original-source reread. Complete all core-evidenced active producer claims, including inherited duplicate/context rows, against every reader claim. Context-only new claims outside core excluded separately.',producer_to_reader=forward,reader_to_producer=back,context_only_producer_claims=[x for x in p['records'] if x['layer']=='claims' and x['id'] not in producer]))
notes={
'27b:5':'Abraham and God are narrated voices; Rav Asi, reported by R. Yaakov bar Aha at27b3, is not Rav. Divine institution, conditional reading equivalence and forgiveness. Reader combines institution presupposition with equivalence.',
'27b:6':'Watch prayer differs from maamad assembly and four fasts; Monday seafarers, Tuesday desert travelers.',
'27b:7':'Wednesday askara/children; Thursday pregnancy and nursing; Friday Sabbath honor, a fortiori Shabbat.',
'27b:8':'Three explanations continue through27b9. R. Yohanan and R. Shmuel bar Nahmani are not Rav and Shmuel. Third-from-creation wording preserved; producer expanded man gloss is interpretation.',
'27b:9':'Resh Lakish explanation and nested additional-soul teaching, Friday giving and post-Shabbat removal, biblical phrase and wordplay. No inferred disagreement/reconciliation.',
'27b:10':'Two readers/five verses versus minimum three; firmament one reader/three verses. Numeric reasons and posed difficulty represented.',
'27b:11':'Direct Rav overlap and Shmuel divide; anonymous why-question and explanatory attribution to Rav concerning Moses. Not universal split permission.',
'27b:12':'Hanina Qara report and Hanina the Great permission-holder distinguished. Schoolchildren learning exception, anonymous necessity question and answer for Shmuel. Reader explicit necessity subquestion absent as question; reason retained in c.need.',
'27b:13':'Why Shmuel rejects overlap: separate entering and leaving concerns. Named position holder versus anonymous explanatory voice.',
'27b:14':'Six/two, five/one with bracketed [ביחיד ואם], then second reader two plus one versus others three from next section, beginning minimum reason. No emendation.',
'27b:15':'Challenges to each solution; distinction begins here, answer completes28a1. No retraction of Rav or Shmuel. Reader combines questions.',
'28a:1':'Room available in cited baraita permits reading further; completes27b15 distinction. Shared evidence and two-segment answer are legitimate.',
'28a:2':'Two hypothetical schedule parsings, not two established rulings: morning/musaf scroll vs only morning scroll.',
'28a:3':'Baraita supports first schedule. Individual oral Mincha challenged by R. Yosi, collective oral reading replaces it. Initial and corrected voices retained.',
'28a:4':'Cited Hallel/no-maamad lemma lacks producer claim; morning limitation from26a9 retained by reader. Difference question and Torah/scribal response have unresolved demonstratives.26a10 reversal is context only.',
'28a:5':'Question why fixed wood times; returned exiles found chamber empty and donors volunteered. Narrative origin, not bare unrelated assertions.',
'28a:6':'Prophetic condition preserves donor privilege even full chamber; Nehemiah quotation supports fixed annual family times.',
'28a:7':'Family-name question frames narrative through28a12. Context continuation grants no core credit.',
'28a:8':'Wood and first-fruit prohibitions, road guards, Jeroboam pilgrimage comparison distinguished.',
'28a:9':'Righteous travelers conceal baskets with figs, carry pestle, guards question destination, quoted fig-cake pretext is not factual destination; adorn and bring to Jerusalem. Continues identity and parallel ladder episode28a10–12.'}
cells=[]
for coord in auth['core_coordinates']:
 sid=coord['id'];ref=coord['ref'].replace('Taanit ','')
 for layer in ['structure','utterances','claims','attributions','questions','positions','edges','reconciliation']:
  pc=next(c for c in p['coverage'] if c['segment_id']==sid and c['layer']==layer);rc=next(c for c in reader['coverage'] if c['segment_id']==sid and c['layer']==layer)
  cells.append(dict(ref=coord['ref'],segment_id=sid,layer=layer,producer_coverage=pc,reader_coverage=rc,producer_records=[A[i] for i in pc['record_ids']],reader_records=[B[i] for i in rc['record_ids']],disposition='P01' if ref=='28a:4' and layer in ['claims','utterances','attributions','positions'] else 'R01' if ref=='27b:12' and layer=='questions' else 'bounded_source_review_no_additional_confirmed_defect',source_review=notes[ref],zero_review='No explicit reconciliation/retraction in this core; necessity distinction and Yosi correction are represented as relations, not forced reconciliations.' if layer=='reconciliation' else 'Empty layer does not imply unreviewed; source review above controls.'))
put('CELL_MAP_160.json',dict(cells=cells,scope='All twenty original segments, eight layers each, including zero cells. Numbers of records and segment structures need not match. Semantic dispositions are bounded AI review, not certification.'))
put('SOURCE_READING.json',dict(actual_start_utc='2026-12-06 18:58:46 UTC',source_pin=neutral['source'],core=[dict(ref='Taanit '+ref,text=source['text'][53 if ref.startswith('27b') else 54][int(ref.split(':')[1])-1],review=note) for ref,note in notes.items()],context=[dict(ref=f'Taanit {i//2+1}{"a" if i%2==0 else "b"}:{k+1}',text=source['text'][i][k]) for i,lo,hi in [(50,5,13),(53,2,4),(54,9,12)] for k in range(lo,hi)],source_only_reader_independence='Reader declares source-only. Comparator is expressly nonblind after both freezes; no claim of comparator blindness.',tool_failure='Initial inline source-display script failed at parse time (unmatched parenthesis); corrected command read original source. No source or frozen artifact modification.'))
put('FINDINGS.json',dict(status='BOUNDED_NONBLIND_COMPARISON_COMPLETE_WITH_FINDINGS_AI_PROVISIONAL',producer_findings=[dict(id='P01',ref='Taanit 28a:4',kind='omitted_cited_lemma',quote="כל יום שיש בו הלל אין בו מעמד כו'",detail='No core-evidenced active producer claim represents the Hallel/no-maamad lemma. Producer structure/question evidence contains wording but does not supply its propositional record. Reader add.c.hallellemma provides this and retains morning limitation from26a:9. This is a bounded omission; add claim and associated utterance/attribution/position if correcting, without resolving demonstratives.')],reader_findings=[dict(id='R01',ref='Taanit 27b:12',kind='explicit_subquestion_not_separately_represented',quote='התם טעמא מאי',detail='Reader q.split asks whether division is allowed; c.need retains necessity explanation, but the explicit question asking the reason there has no question record. Producer necessity.q represents it. The reason is not semantically lost; question-layer granularity omission remains.')],granularity=[dict(id='G01',ref='27b:5',detail='Producer sacrificial.order independently states divine institution; reader c.recite presupposes instituted sacrificial order. Reader retains meaning but atomization differs.'),dict(id='G02',ref='27b:9 /27b:10 /27b:15 /28a:9',detail='Producer splits soul giving/removal, verse/exegesis, allocations, dual objections and fruit/pestle actions; reader combines these. No count equality required.'),dict(id='G03',detail='Prior valid context claims are reused and some new claims duplicate core propositions. Retain occurrence and lineage distinction; do not count unique topics from row counts.')],unresolved=[dict(id='U01',ref='28a:4',detail='Demonstratives הללו/הללו unresolved;26a9–10 and reversal reread, no definitive referent assignment.'),dict(id='U02',ref='27b:14',detail='Printed bracketed [ביחיד ואם] preserved. No textual emendation or external witness adjudication.')],preservation=dict(producer_prefreeze_failures=[dict(path=str(P/f'PREFREEZE_FAILURE_{i:03d}.json'),sha256=sha(P/f'PREFREEZE_FAILURE_{i:03d}.json')) for i in range(1,4)],reader_initial_sha256=sha(R/'INITIAL_READING.json'),reader_additions_sha256=sha(R/'ADDITIONS.json'),inherited_qualifications_path=str(P/'INHERITED_QUALIFICATIONS.json'),inherited_qualifications_sha256=sha(P/'INHERITED_QUALIFICATIONS.json'),inherited=read(P/'INHERITED_QUALIFICATIONS.json'),scope_distinction='claims.content.scope is legitimate prose under schema; attributions.content.scope is a typed record foreign key. Preserve four malformed historical attribution scopes; no false claim-scope alarm.'),canonical_writes=0,admission=False,ml_eligible=False,new_review_credit=0))
print('wrote comparison artifacts',len(cells),'cells',len(forward),'producer claims',len(back),'reader claims')
