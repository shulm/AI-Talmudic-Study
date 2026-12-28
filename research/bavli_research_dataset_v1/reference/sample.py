"""Source-first pilot. All source-bearing outputs are private."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

RELEASE = 'bavli_v1_eefbbe8b40e2'
SEED = 'issue52-source-windows-v1'
FAMILIES = ('canonical', 'c1_compact', 'gemini_jsonl_v1', 'codex_fv2',
            'recovered_c4_c5', 'recovered_waves')


def digest(data):
    return sha256(data).hexdigest()


def rank(key):
    return digest((SEED + '/' + key).encode())


def save(path, value):
    data = (json.dumps(value, ensure_ascii=False, sort_keys=True,
                       separators=(',', ':')) + '\n').encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(data)
    return digest(data)


def blank(cid):
    statement = dict.fromkeys('id ref quote text holder reporter questioner transmitter conditions exceptions scope status'.split(), '')
    statement['chain'] = []
    return dict(case_id=cid, problem='', boundaries='', statements=[statement],
                relations=[dict.fromkeys('src tgt type ref quote'.split(), '')],
                uncertainty='', missing_context='', commentary=[])


def private_context(db, out, chosen, expansion):
    """Keep raw markup separate from plain quotation text. Never export labels to readers."""
    extra = {}
    raw = {}
    for ref,text,expected in db.execute('select ref,text,text_sha256 from source_segments order by ref'):
        if ref in expansion:
            if digest(text.encode()) != expected:
                raise ValueError(f'source text digest mismatch at {ref}')
            raw[ref] = dict(text=text,text_sha256=expected)
    if raw.keys() != expansion.keys():
        raise ValueError('incomplete source expansion')
    for side in ('A','B'):
        extra[side+'/raw.json'] = save(out/side/'raw.json',raw)

    # Derive weak links only incident to sampled windows, including contextual occurrences.
    segment_case = {sid:x['case_id'] for x in chosen for sid in x['window']}
    cases = defaultdict(set)
    for sid,oid in db.execute("select segment_id,occurrence_id from occurrence_spans where span_role='core'"):
        if sid in segment_case:
            cases[oid].add(segment_case[sid])
    splits = dict(db.execute("select occurrence_id,split from group_memberships where group_type='leakage'"))
    incident = []
    for row in db.execute("""select * from parallel_edges where used_in='[]' and shared_segments=0
                           and edge_type in ('text_reuse_weak_candidate','local_repetition') order by edge_id"""):
        a,b = row['src_occurrence_id'],row['tgt_occurrence_id']
        if a in cases or b in cases:
            incident.append(dict(row,src_cases=sorted(cases.get(a,())),tgt_cases=sorted(cases.get(b,())),
                                 cross_split=splits[a]!=splits[b]))
    extra['coordinator/incident_weak.json'] = save(out/'coordinator/incident_weak.json',incident)

    ids = sorted({rid for x in chosen for rid in x['record_ids']})
    placeholders = ','.join(['?'] * len(ids))
    production = {}
    def collect(table, where, params):
        rows = db.execute(f'select * from {table} where {where}',params)
        production[table] = sorted(map(dict,rows),key=lambda x:json.dumps(x,sort_keys=True))
    collect('records',f"record_id in ({placeholders}) and version_status='effective'",ids)
    revisions = [x['revision_id'] for x in production['records']]
    if len(revisions)!=len(ids):
        raise ValueError('effective record count mismatch')
    for table in ('record_evidence','attributions','transmissions','conditions','record_payloads'):
        collect(table,f'revision_id in ({placeholders})',revisions)
    collect('relations',f"""version_status='effective' and
           (src_record_id in ({placeholders}) or tgt_record_id in ({placeholders}))""",ids+ids)
    occ = sorted(cases)
    selector = ','.join(['?']*len(occ))
    collect('occurrences',f'occurrence_id in ({selector})',occ)
    collect('decision_candidates',f'EXISTS (SELECT 1 FROM json_each(occurrence_ids) WHERE value IN ({selector}))',occ)
    for table in ('repair_proposals','quality_flags','enrichment_queue'):
        if table=='quality_flags':
            collect(table,f'EXISTS (SELECT 1 FROM json_each(occurrence_ids) WHERE value IN ({selector}))',occ)
        elif table=='enrichment_queue':
            collect(table,f'scope_id in ({placeholders}) or scope_id in ({selector})',ids+occ)
        else:
            collect(table,f'record_id in ({placeholders})',ids)
    extra['coordinator/production.json'] = save(out/'coordinator/production.json',production)
    return extra


def sample(db, out):
    info = dict(db.execute('select key,value from release_info'))
    if info['release_id'] != RELEASE or info['content_sha256'] != 'eefbbe8b40e2d464346fa85c7a1acaf90450e8c06f1fc76e9e86c542e6ffc5cd':
        raise ValueError('wrong frozen release')
    src = {x['segment_id']:dict(x) for x in db.execute(
        'select segment_id,tractate,ordinal,ref,edition,source_sha256,text_plain from source_segments order by tractate,ordinal')}
    index = {(v['tractate'],v['ordinal']):s for s,v in src.items()}
    def window(sid, radius=2):
        t,n = src[sid]['tractate'],src[sid]['ordinal']
        return [index[t,i] for i in range(n-radius,n+radius+1) if (t,i) in index]

    occ = defaultdict(set)
    for sid,oid in db.execute("select segment_id,occurrence_id from occurrence_spans where span_role='core'"):
        occ[sid].add(oid)
    groups = defaultdict(set)
    for oid,g in db.execute("select occurrence_id,group_id from group_memberships where group_type in ('text_reuse','leakage')"):
        groups[oid].add(g)
    candidates = {oid for ids, in db.execute('select occurrence_ids from decision_candidates') for oid in json.loads(ids)}
    occupied, seen = set(), set()
    frozen = json.loads(Path(__file__).with_name('sample_manifest.json').read_text(encoding='utf8'))
    priorities = frozen['frozen_frame_priorities']
    frame, chosen = {}, []
    def draw(group, label, pool, count):
        accepted = []
        order = {key:i for i,key in enumerate(priorities.get(label, []))}
        def priority(row):
            oid,_,qid = row
            return order.get((qid or '')+(oid or ''),len(order)), rank('prune/'+str(tuple(row)))
        for oid,sid,qid in sorted(pool,key=priority):
            if not sid or sid not in src:
                continue
            span = window(sid)
            ids = {o for s in span for o in occ[s]}
            keys = {g for o in ids for g in groups[o]}
            if occupied.intersection(span) or seen.intersection(keys) or (group=='control' and candidates.intersection(ids)):
                continue
            occupied.update(span)
            seen.update(keys)
            accepted.append(dict(group=group,stratum=label,occurrence_id=oid,segment_id=sid,
                                 ref=src[sid]['ref'],queue_id=qid,window=span,clusters=sorted(keys)))
        if len(accepted)<count:
            raise ValueError((label,len(accepted)))
        # Risk strata release unselected windows. Family frames retain all conflicts.
        frame[label] = accepted
        picks = sorted(accepted,key=lambda x:rank('draw/'+label+'/'+x['segment_id']))[:count]
        chosen.extend(dict(x, probability=f'{count}/{len(accepted)}') for x in picks)
        if group=='risk':
            for row in accepted:
                if row not in picks:
                    occupied.difference_update(row['window'])
                    seen.difference_update(row['clusters'])

    draw('risk','boundary',db.execute("""select o.occurrence_id,
          case when boundary_left='open' then first_segment_id else last_segment_id end,queue_id
          from enrichment_queue e join occurrences o on scope_id=occurrence_id
          where kind='edge_pass_without_relations' and (boundary_left='open' or boundary_right='open')"""),3)
    for label,predicate in [('argument_status',"e.kind='constructed_view_attributed'"),
                            ('conditions',"e.kind='transmission_unknown_marker' and r.conditions_state='recorded'"),
                            ('attribution_transmission',"e.kind='transmission_unknown_marker' and r.conditions_state!='recorded'")]:
        draw('risk',label,db.execute("""select p.occurrence_id,r.first_segment_id,e.queue_id from enrichment_queue e
            join records r on e.scope_id=r.record_id join record_places p on r.record_id=p.record_id
            where version_status='effective' and """+predicate),3)

    for family in FAMILIES:
        draw('probability',family,db.execute("""select occurrence_id,first_segment_id,null from occurrences
             where family=? and analysis_role='primary' and core_segments>0""",(family,)),6)
    # Source controls are conditioned on selected windows, not unselected frame units.
    occupied = {s for x in chosen for s in x['window']}
    seen = {g for x in chosen for g in x['clusters']}
    draw('control','outside_candidates',[(None,s,None) for s in src],12)
    chosen.sort(key=lambda x:rank('blind/'+x['segment_id']))
    cases, expansion = [], {}
    records = defaultdict(set)
    selected = {x['segment_id'] for x in chosen}
    for sid,rid in db.execute("""select e.segment_id,r.record_id from record_evidence e join records r
                               on r.revision_id=e.revision_id where r.version_status='effective'"""):
        if sid in selected:
            records[sid].add(rid)
    for n,row in enumerate(chosen,1):
        sid = row['segment_id']
        v = src[sid]
        row.update(case_id=f'W{n:03}',record_ids=sorted(records[sid]),occurrence_ids=sorted(occ[sid]))
        cases.append(dict(case_id=row['case_id'],ref=v['ref'],edition=v['edition'],source_sha256=v['source_sha256'],
                          window=[dict(ref=src[s]['ref'],text=src[s]['text_plain']) for s in row['window']]))
        for s in window(sid,30):
            expansion[src[s]['ref']] = src[s]['text_plain']
    artifacts = {}
    for side in ['A','B']:
        for name,payload in [('cases',cases),('source',expansion),('blank',[blank(c['case_id']) for c in cases])]:
            path = f'{side}/{name}.json'
            artifacts[path] = save(out/path,payload)
    for name,payload in [('frame',frame),('map',chosen)]:
        path = f'coordinator/{name}.json'
        artifacts[path] = save(out/path,payload)
    for name,checksum in artifacts.items():
        if frozen['artifacts'][name] != checksum:
            raise ValueError(f'failed frozen draw replay: {name}')
    artifacts.update(private_context(db,out,chosen,expansion))
    manifest = dict(frozen_frame_priorities=priorities,seed=SEED,release_id=RELEASE,artifacts=artifacts,replacements=[],
                    sizes={k:len(v) for k,v in frame.items()},
                    selection=[{k:v for k,v in x.items() if k not in ('window','clusters','record_ids','occurrence_ids')} for x in chosen])
    if frozen != manifest:
        raise ValueError('manifest mismatch')
    save(out/'coordinator/sample_manifest.json',manifest)
    return manifest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('database',type=Path)
    parser.add_argument('output',type=Path)
    a = parser.parse_args()
    output = a.output.resolve()
    if any((p/'.git').exists() for p in (output,*output.parents)):
        raise ValueError("choose a private directory outside Git")
    if output.exists() and any(output.iterdir()):
        raise ValueError('choose an empty directory')
    with sqlite3.connect(a.database.resolve().as_uri()+'?mode=ro',uri=True) as db:
        db.row_factory = sqlite3.Row
        print(sample(db,a.output)['sizes'])


if __name__ == '__main__':
    main()
