import sys,gzip
sys.path.insert(0,'labs/bavli_source_incidence_feasibility_v1')
from common import *
from check import check
out=Path(__file__).parent
priv=Path.home()/'w60private'
label='C_CONDITIONAL_REVIEW'
plan=read(O/'NEXT_REVIEW_MANIFEST.json')['plans'][label]
families=plan['families']
blocks=design['target']['family_blocks']
subset=[f for f in families if not f['compatible_unselected_problems'] or any(x['origin']=='C' for x in f['observations'])]
def counts(fs):
    return [[sum(f['block']==b for f in fs) for b in blocks],[sum(len(f['observations']) for f in fs if f['block']==b) for b in blocks],len({x['person'] for f in fs for x in f['observations']})]
assert counts(subset)==[[19,12,13,17,15],[44,12,13,20,17],45]
assert counts(families)==[[74,20,21,37,40],[100,20,21,40,42],57]
assert len({f['family'] for f in families})==192
links=[(f['problem'],i) for f in subset for i in f['weak_links']]
assert len(links)==108
if __name__=='__main__':
    for n,v in read(O/'GRAPH.json')['hashes'].items():assert digest(W/n)==v
    g=json.load(gzip.open(W/'graph.gz'))
    e=json.load(gzip.open(W/'events.gz'))
    witness=read(O/'ASSIGNMENT_WITNESS.json')[label]['rows']
    check(g,'C',witness)
    assert sorted(witness)==sorted([blocks.index(f['block']),f['problem'],a['person'],a['event']] for f in families for a in f['observations'])
    for f in families:
        for a in f['observations']:assert e['events'][a['event']][:4]==[f['problem'],a['person'],a['role'],a['origin']]
    print(counts(subset),len(set(tuple(sorted(t)) for t in links)),len(set(i for p,i in links)),flush=True)
    exec((Path(sys.path[0])/'access.py').read_text().split("save(O/")[0])
    save(priv/'verified.json',dict(pins=design['source'],private=read(O/'GRAPH.json')['hashes'],sqlite=i['sqlite_bytes_sha256'],tables=len(tables),sources=len(i['source_files'])))
