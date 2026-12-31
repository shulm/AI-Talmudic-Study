from pathlib import Path
import hashlib,sys,gzip,json,sqlite3,time
from collections import defaultdict,Counter
sys.path.insert(0,'labs/bavli_source_incidence_feasibility_v1')
from common import *
F=Path(__file__).parent
J=F.parents[2]/'bavli_witness_source_review_v1'
V=Path.home()/'w60private'
U=Path.home()/'s62private'
cfg=read(F.parents[1]/'DESIGN.json')
targets=[x['person'] for x in cfg['targets']]
label='C_CONDITIONAL_REVIEW'
plan=read(O/'NEXT_REVIEW_MANIFEST.json')['plans'][label]['families']
witness=read(O/'ASSIGNMENT_WITNESS.json')[label]['rows']
old=read(J/'REVIEW_MANIFEST.json')
ref=read(J/'REFERENCE_RECEIPT.json')
ledger=[json.loads(l) for l in (J/'ELIGIBILITY_AND_IDENTITY.jsonl').read_bytes().splitlines()]
def verify():
    assert len(ledger)==len(witness)==223 and len(plan)==192
    assert read(J/'FIXED_WITNESS_CHECK.json')['base']['families']==[74,20,21,37,40]
    for n,v in old['native']['private'].items():assert digest(W/n)==v
    for n,v in ref['private_outputs'].items():assert digest(V/n)==v
    for folder,files in ref['native_sha256'].items():
        for n,v in files.items():assert digest(V/folder/n)==v.lower()
    assert digest(V/'context.json')==old['context_sha']
    assert all(digest(V/f'case{j}.json')==x['sha'] for j,x in enumerate(old['packets']))
    assert read(V/'verified.json')==old['native']
    assert len(read(V/'formulations.json'))==6
    assert read(V/'locks.json')==ref['native_sha256']
    assert all(h((O/n).read_text(encoding='utf8'))==v for n,v in old['parent_files'].items())
    exec(Path(sys.path[0],'access.py').read_text().split('save(O/')[0],globals())
    save(F/'ACCESS.json',dict(verified=old['native'],inputs=ref['private_outputs'],locks=ref['native_sha256'],
        context=old['context_sha'],packets_verified=76,reviewed=8,prior_manifest=digest(J/'REVIEW_MANIFEST.json')))
def load():
    return [json.load(gzip.open(W/n)) for n in ['events.gz','graph.gz']]
sql=sqlite3.connect((R/'bavli_v1.sqlite').as_uri()+'?mode=ro',uri=True).execute
if __name__=='__main__':verify()
