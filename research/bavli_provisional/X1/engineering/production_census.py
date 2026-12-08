"""Read-only exact-ID census of explicitly selected published branches.
Not semantic validation or admission; prior unimported packages remain obligations.
"""
import pathlib,json,sys,subprocess,collections,datetime,csv,hashlib
W=pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0,str(W/'research/bavli_production_v1'));import runner
D=W/'research/bavli_provisional/X1'
def git(*args):return subprocess.check_output(['git',*args],cwd=W).decode('utf-8')
branches=['codex/bavli-provisional-x1','codex/bavli-provisional-x2','codex/bavli-provisional-c2','codex/bavli-provisional-g2','provisional/masechtot-c1','provisional/masechtot-g1']
pins={b:git('rev-parse','origin/'+b).strip() for b in branches}
jobs={};byhash={};byid={}
for p in pathlib.Path('F:/Sefaria_QA/bavli_production_run_20261125_01').glob('L*/bavli_*/JOB.json'):
 j,src=runner.load(p.parent);name=j['tractate']
 if name in jobs:raise ValueError('duplicate job '+name)
 snap=runner.current(p.parent);layers=collections.defaultdict(set)
 for r in snap['coverage']:
  if r['extraction_state']=='completed':layers[r['layer']].add(r['segment_id'])
 assert len(layers)==8,(name,list(layers))
 canonical=set.intersection(*layers.values())
 jobs[name]={'job':j,'source':src,'layers':layers,'canonical':canonical,'owner':json.loads((p.parent/'OWNER.json').read_bytes()),'current':json.loads((p.parent/'CURRENT.json').read_bytes()),'provisional':set(),'occurrences':collections.Counter(),'bindings':[]}
 byhash[j['source_sha256']]=name
 for sid in src:
  assert sid not in byid
  byid[sid]=name
assert len(jobs)==37 and sum(len(x['source']) for x in jobs.values())==81793
errors=[]
for branch,commit in pins.items():
 paths=git('ls-tree','-r','--name-only',commit,'research').splitlines()
 if branch.endswith('masechtot-g1'):
  paths=[p for p in paths if p.startswith('research/provisional_g1/') and p.endswith('_provisional.jsonl')]
 else:
  paths=[p for p in paths if p.endswith('/output/compact_ir.json') and ('bavli_provisional/' in p or 'bavli_compact_provisional/' in p)]
 for path in paths:
  raw=git('show',commit+':'+path);blobhash=hashlib.sha256(raw.encode('utf-8')).hexdigest()
  if path.endswith('.jsonl'):
   units=[json.loads(l) for l in raw.splitlines() if l.strip()];claimed_hash=None
  else:
   obj=json.loads(raw);units=obj['units'];claimed_hash=obj.get('source_sha256')
  ids=[]
  for u in units:ids.extend(u.get('source_ids',u.get('core_ids',[])))
  unknown=set(ids)-byid.keys()
  if unknown:errors.append({'path':path,'unknown_ids':sorted(unknown)});continue
  names={byid[i] for i in ids}
  if len(names)!=1:errors.append({'path':path,'tractates':sorted(names)});continue
  name=next(iter(names));job=jobs[name]
  if claimed_hash and claimed_hash!=job['job']['source_sha256']:
   errors.append({'path':path,'source_hash_mismatch':claimed_hash});continue
  job['provisional'].update(ids);job['occurrences'].update(ids)
  job['bindings'].append({'branch':branch,'commit':commit,'path':path,'read_utf8_sha256':blobhash,'unique_ids':len(set(ids)),'source_hash_binding':'matched' if claimed_hash else 'ID membership only; G1 source-hash binding not checked by this importer'})
dispatch=list(csv.DictReader(pathlib.Path('F:/Talmud_Workspace/Bavli_Whole_Masechtot_Dispatch/Assignments_37.csv').read_text(encoding='utf-8-sig').splitlines()))
holds={'Horayot':[('11a:20','12a:1'),('12a:2','12b:1')],'Megillah':[('12a:17','12b:17')],'Arakhin':[('8a:14','9a:2')],'Sotah':[('8a:7','8b:12')],'Bekhorot':[('18a:11','18b:15')],'Avodah Zarah':[('8b:7','9a:7')],'Taanit':[('28a:10','28b:11'),('28b:12','30b:9')]}
rows=[]
for assignment in dispatch:
 name=assignment['tractate'];x=jobs[name];src=x['source'];ordered=list(src);refs={r['ref'].replace(name+' ',''):sid for sid,r in src.items()};held=set()
 for first,last in holds.get(name,[]):held.update(ordered[ordered.index(refs[first]):ordered.index(refs[last])+1])
 if name=='Sanhedrin':held.update(set(src)-x['canonical'])
 provisional=x['provisional'];new=provisional-x['canonical'];remaining=set(src)-x['canonical']-new
 rows.append({'tractate':name,'ticket':assignment['ticket'],'source_sha256':x['job']['source_sha256'],'source_total':len(src),'owner':x['owner'],'canonical_checkpoint':x['current'],'canonical_per_layer':{k:len(v) for k,v in sorted(x['layers'].items())},'canonical_all_eight':len(x['canonical']),'new_published_provisional_ids':sorted(new),'new_published_provisional_count':len(new),'canonical_overlap_ids':sorted(provisional&x['canonical']),'repeated_membership_ids':sorted(i for i,c in x['occurrences'].items() if c>1),'held_or_prior_reserved_unreconciled_ids':sorted(remaining&held),'remaining_outside_selected_published_outputs_ids':sorted(remaining),'remaining_not_in_known_hold_count':len(remaining-held),'first_remaining_not_known_held':next((src[i]['ref'] for i in ordered if i in remaining-held),None),'dispatch_restriction':assignment['known_provisional_or_hold'],'bindings':x['bindings']})
result={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_denominator':81793,'branches':pins,'qualification':'Exact source IDs against locally hash-verified pinned sources. Selected published outputs only; prior pilots, frozen held candidates and other branches are not silently discarded or counted. This is not schema/semantic/independent-review certification. G1 import checks ID membership, not its source-hash manifest.','errors':errors,'tractates':rows,'total_new_provisional_ids_in_selected_outputs':sum(r['new_published_provisional_count'] for r in rows),'total_remaining_outside_selected_outputs':sum(len(r['remaining_outside_selected_published_outputs_ids']) for r in rows)}
(D/'PUBLISHED_SOURCE_ID_CENSUS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'tractates':len(rows),'source_denominator':81793,'new_provisional':result['total_new_provisional_ids_in_selected_outputs'],'errors':errors,'nonzero':{r['tractate']:r['new_published_provisional_count'] for r in rows if r['new_published_provisional_count']}}))
