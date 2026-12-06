import sys,runpy,json,copy,hashlib
from pathlib import Path
OUT=Path(__file__).resolve().parent
verify='--verify-only' in sys.argv
sys.argv=[str(OUT/'build_initial.py'),'--verify-only']
g=runpy.run_path(str(OUT/'build_initial.py'))
claim,question,edge=g['claim'],g['question'],g['edge']
R=g['R']; original_ids={r['id'] for r in R}
# Supplemental source-derived granularity; originals are preserved verbatim on disk.
a=claim('8a:8','הוא קבעם לשם שמים','Adam established the days for Heaven.',role='narrative purpose')
b=claim('8a:8','והם קבעום לשם עבודת כוכבים','The contrasting later group established the days for idolatry.',role='narrative purpose',unc=['No named identification is supplied for הם.'])
edge('8a:8','הוא קבעם לשם שמים והם קבעום לשם עבודת כוכבים',b,a,'distinction')
a=claim('8a:10','היה יושב בתענית ובוכה כל הלילה','Adam fasted and wept throughout the night.',role='narrative action')
b=claim('8a:10','וחוה בוכה כנגדו','Eve wept opposite him.',role='narrative action')
a=claim('8a:14','לפניו אסור','Before the listed festival observance is prohibited.',conditions=['Festival list in this baraita'],position=True)
b=claim('8a:14','אחריו מותר','After the listed festival observance is permitted.',conditions=['Festival list in this baraita'],position=True)
edge('8a:14','לפניו אסור אחריו מותר',b,a,'distinction')
q=question('8a:18','מאי וקרא לך','What does the added invitation wording establish?','רבא')
edge('8a:18','משעת קריאה',g['c18'],q,'answer')
a=claim('8b:4','אחת בימי קלפטרא מלכתא','One Roman accession occurred in Queen Cleopatra\'s days.','רב יוסף',role='first distinguished accession')
b=claim('8b:4','ואחת שתפסה בימי יונים','Another Roman accession occurred in the Greek period.','רב יוסף',role='second distinguished accession')
edge('8b:4','שתי תפיסות תפסה רומי',b,a,'distinction')
a=claim('8b:5','אי מינן מלכי מנייכו הפרכי','If kings are from our party, subordinate rulers are from yours.','רומאי',mode='conditional',conditions=['Kings supplied by the Roman party'],role='reported pact clause')
b=claim('8b:5','אי מנייכו מלכי מינן הפרכי','If kings are from your party, subordinate rulers are from ours.','רומאי',mode='conditional',conditions=['Kings supplied by the Israelite party'],role='reported pact clause')
edge('8b:5','אי מינן מלכי מנייכו הפרכי אי מנייכו מלכי מינן הפרכי',b,a,'distinction')
edge('8a:6','וסימנך (תהלים קלט, ה) אחור וקדם צרתני וגו\'',g['c6c'],g['c6b'],'support')
# Explicit reporting chain for the embedded Roman words in Rav Dimi's narrative.
for scope in [g['cB5b'],a,b]:g['attr']('8b:5','דכי אתא רב דימי אמר','רב דימי',scope,'transmitter',['רב דימי'])
segment_reread={
'8a:5':'Rechecked six named public occasions, explicit Rabbi Meir closure, both positive and negative burning conditions, four personal occasions, son\'s feast, and dual limitation to day/person. No explicit interrogative; closing rule has no individually named holder.',
'8a:6':'Rechecked Rav Hanan bar Rava, eight days after versus before, and mnemonic verse. Mnemonic now links both date claims. No question.',
'8a:7':'Rechecked diminishing day, שמא, sin/chaos/death fear, eight-day fast and bracketed prayer. Fear remains tentative; no maintained position or explicit question is invented.',
'8a:8':'Rechecked solstice, lengthening, recognition, first celebration, next-year two sets, and opposed sacred/idolatrous purposes. Purposes now also represented separately.',
'8a:9':'Rechecked Tishri concession, Nisan objection and degree-of-shortness answer. Creation-month holders remain unidentified; no name-order assignment.',
'8a:10':'Rechecked creation-day sunset, unqualified fear, fasting/weeping, Eve\'s separate act, dawn correction, offering, horns-before-hooves and Psalm support. Eve\'s act now separate; no halachic dispute forced.',
'8a:11':'Rechecked Rav Yehuda→Shmuel chain, one forehead horn, bracketed לו, scriptural support, plural objection and Rav Nahman bar Yitzhak\'s written-form response. Not Rav himself.',
'8a:12':'Rechecked Rav Matna question, Rome/dependent-towns condition, Rabbi Yehoshua ben Levi all versus Rabbi Yohanan observers-only, without merging the two named holders.',
'8a:13':'Rechecked baraita, notwithstanding clause and observers-only limitation; explicit supporting formula points to Rabbi Yohanan. No new question.',
'8a:14':'Rechecked festival list, additional accession day, before forbidden/after permitted, and feast limited to day/person. Temporal branches now separate as well as combined.',
'8a:15':'Rechecked Rav Ashi\'s quoted Mishnah, all listed personal occasions, day and person restrictions. Question occurs next segment rather than here.',
'8a:16':'Rechecked exclusion of before/after, explicit exclusion question, subordinate-person inference and שמע מינה. Anonymous analysis of Rav Ashi\'s proof remains anonymous.',
'8a:17':'Rechecked Rabbi Yishmael attribution, rhetorically paradoxical thesis, כיצד, city-wide invitation, own food/drink/attendant notwithstanding, כאלו status and verse. Thesis scoped by example.',
'8a:18':'Rechecked until-eating objection, Rava\'s hypothetical shorter wording, explicit מאי question, from-invitation answer and trailing הלכך. The question now separately encoded; continuation kept open.',
'8b:1':'Rechecked thirty days, with/without explicit wedding reason, then explicit-reason prohibition versus no-reason permission. Anonymous inference not silently assigned to Rava.',
'8b:2':'Rechecked two questions and separate attributions: Rav Pappa twelve months; Rav Pappa in Rava\'s name for barley preparation. No transmission conflation.',
'8b:3':'Rechecked after-year challenge, Rav Yitzhak son of Rav Mesharshiya visit, thanks heard, withdrawal/non-eating, and important-person distinction. Narrated actor not made speaker of the general answer.',
'8b:4':'Rechecked Kartesim question, Rav Yehuda→Shmuel answer, baraita objection, and Rav Yosef\'s two events. Cleopatra and Greek-period branches now distinct; festival-to-event mapping remains unassigned.',
'8b:5':'Rechecked Rav Dimi, thirty-two unsuccessful wars, Israel alliance, and both reciprocal conditional pact clauses. Clauses and transmitter scopes now distinct. No amoraic legal position inferred.',
'8b:6':'Rechecked Roman sender, Greek recipient, war-to-adjudication proposal, explicit pearl/stone question, Greek response and continuation through further hierarchy and Roman use of Torah/Israel. Initial answer not treated as whole story\'s conclusion.'}
p=copy.deepcopy(g['p']);p['records']=copy.deepcopy(R)
for r in p['records']:
 if r['id'] in [g['ctx7'],g['ctx8']]:pass
 if r['layer']=='utterances' and r['evidence'][0]['segment_id'] in [g['S']['8b:7']['id'],g['S']['8b:8']['id']]:r['content']['composition']='composite'
# New revision namespace prevents same-ID changed content; this is a complete isolated review version,
# not a production revision or a native submit against the initial reading.
mapping={r['id']:r['id']+'.audit2' for r in p['records']}
for r in p['records']:
 r['id']=mapping[r['id']];r['links']=[mapping[x] for x in r['links']]
 for k in ['claim_id','question_id','source_id','target_id']:
  if r['content'].get(k):r['content'][k]=mapping[r['content'][k]]
 if r['layer']=='attributions':r['content']['scope']=mapping[r['content']['scope']]
p['open_tails']=[mapping[x] for x in p['open_tails']]
for c in p['coverage']:
 ref=next(r['ref'].split(' ')[-1] for r in g['core'] if r['id']==c['segment_id'])
 ids=[r['id'] for r in p['records'] if r['layer']==c['layer'] and any(e['segment_id']==c['segment_id'] for e in r['evidence'])]
 c['record_ids']=ids;c['extraction_result']='records_found' if ids else 'none_found_after_pass'
 c['rationale']=segment_reread[ref]+' Layer '+c['layer']+': '+str(len(ids))+' records. '+(c['rationale'] if not ids else 'Exact source evidence and typed links checked.')
state=g['native'].validate_apply(g['native'].empty(),p,{v['id']:v for v in g['S'].values()},p)
by={r['id']:r for r in p['records']}
for r in p['records']:
 if r['layer']=='attributions':assert r['content']['scope'] in by and r['content']['scope'] in r['links'] and by[r['content']['scope']]['layer'] in ['utterances','claims','questions','positions']
 if r['layer']=='positions':assert r['content']['claim_id'] in r['links'] and (not r['content']['question_id'] or r['content']['question_id'] in r['links'])
 if r['layer']=='edges':assert r['content']['source_id'] in r['links'] and r['content']['target_id'] in r['links']
 for e in r['evidence']:
  if e['segment_id'] in {s['id'] for s in g['core']}:assert r['id'] in next(c for c in p['coverage'] if c['segment_id']==e['segment_id'] and c['layer']==r['layer'])['record_ids']
assert len(p['coverage'])==160
payloads={
'self_audit_reading.json':p,
'self_audit_omission_inventory.json':segment_reread,
'self_audit_claim_inventory.json':g['inventory'],
'self_audit_mapping.json':dict(original_to_additive_version=mapping,initial_ids=sorted(original_ids),added_source_records=[x for x in mapping if x not in original_ids],semantic_changes=['Split opposed purposes, Eve narrative action, temporal branches, accession branches and reciprocal pact conditions','Add explicit invitation-wording question','Add Rav Dimi transmission scopes for embedded pact','Link mnemonic to both calendar claims','Mark context composite utterances correctly','Replace generic reconciliation-only phrasing with segment-specific reread inventory'],originals_untouched=True,production_revision=False),
'self_audit_validation.json':dict(result='PASS',native_function='validate_apply',native_validator_sha256=g['j']['native_validator']['sha256'],reading_sha256=g['sha'](g['enc'](p)),state_sha256=g['sha'](g['native'].encoded(state)),counts={l:sum(r['layer']==l for r in p['records']) for l in g['j']['required_layers']},core_cells=160,extra_core_credit=0,typed_scopes_links_reverse_coverage='PASS',production_access=False),
}
if verify:
 receipt=json.loads((OUT/'SELF_AUDIT_FREEZE.json').read_bytes())
 for name,h in receipt['files'].items():assert g['sha']((OUT/name).read_bytes())==h,name
 for name,x in payloads.items():assert (OUT/name).read_bytes()==g['enc'](x),name
else:
 for name,x in payloads.items():g['freeze'](name,x)
 g['freeze']('SELF_AUDIT_FREEZE.json',dict(initial_freeze_sha256=g['sha']((OUT/'FREEZE.json').read_bytes()),files={name:g['sha']((OUT/name).read_bytes()) for name in [*payloads,'self_audit_addendum.py']},verify_command='python "'+str(OUT/'self_audit_addendum.py')+'" --verify-only',status='ADDITIVE_SOURCE_ONLY_SELF_AUDIT'))
print(json.dumps(payloads['self_audit_validation.json']))
