"""Read-only public audit. Run from repository root with python -B -X utf8."""
from pathlib import Path
from hashlib import sha256
import json, subprocess, gzip
from collections import Counter

HERE=Path(__file__).resolve().parent
BASE='b16b33698de19d87e727ee142cb83c25a3440c95'
S='research/decision_functions_2026-12-31/bavli_decision_supply_audit_v1/runs/s01/'
def blob(name):
    return subprocess.check_output(['git','show',BASE+':'+S+name])
def load(name):return json.loads(blob(name+'.json'))
def digest(b):return sha256(b).hexdigest()
def audit():
    if not __debug__:raise ValueError('Assertions required')
    m=load('MANIFEST')
    leads=json.loads(gzip.decompress(blob('LEADS.json.gz')))
    assert digest(blob('LEADS.json.gz'))==m['lead_sha']
    rows=load('LEDGER')
    new={x['family']:x for x in m['personal']}
    assert len(new)==len(m['personal'])==34
    assert len({x['family'] for x in m['background']}|set(new))==46
    assert len(rows)==len({(r['person'],r['family']) for r in rows})==40
    assert len({r['component'] for r in rows})==39
    assert set(new)=={r['family'] for r in rows if r['key'].startswith('N')}
    assert sum(x['context']['entries'] for x in new.values())==757
    assert max(x['context']['entries'] for x in new.values())<=96
    assert len(set().union(*(set(x['access']) for x in new.values())))==715
    gate=load('GATE')
    raw=blob('PRIVATE_DIGESTS.json')
    assert digest(raw)==gate['frozen_input_sha']
    result={}
    for p,selection in m['selected'].items():
        assert {x['f']:x['i'] for x in leads[p] if not x['loss']}==selection
        assert len(selection)<=12 and not set(selection)&set(m['cached'])
        assert all(new[g]['anchor']==i and p in new[g]['targets'] for g,i in selection.items())
        assert not load('FUNNEL')[p]['uninspected_candidate_families']
        rr=[r for r in rows if r['person']==p]
        for r in rr:
            assert not r['problem'] or r['local']
            assert not r['historical'] or r['cluster']
            assert r['usable']==(all(r[k] for k in ('historical','problem','scope','local')) and not
                                 (r['dependency_block'] or r['exposure_block']))
        groups={}
        for span,tag in [('new','N'),('cached','P'),('combined','')]:
            part=[r for r in rr if r['key'].startswith(tag)]
            def count(*keys):
                return len({r['component'] for r in part if all(r[z] for z in keys)})
            counts=dict(inspected=len(part),independent_components=count(),local=count('local'),
                problems=count('problem'),textual_decisions=count('problem','cluster'),
                historical_decisions=count('problem','historical'),usable=count('usable'),
                conditional_ceiling=count('possibility'),textual_links_all=count('cluster'),
                historical_links_all=count('historical'))
            assert counts==load('LAYERED')[p][span]
            groups[span]=counts
        assert groups['combined']['usable']==gate['cleared'][p]<8
        result[p]=groups['combined']
    assert not gate['open_background'] and gate['opened']==0
    usage=load('USAGE')
    assert usage['assessments']==2*len(new)+2*4+usage['adjudication_local']+usage['adjudication_identity']==88
    return dict(commit=BASE,combined=result,units=39,packets=34,assessments=88,background_opened=0,
        ledger_lf=digest(blob('LEDGER.json')),private_manifest_lf=digest(raw),
        private_manifest_crlf=digest(raw.replace(b'\n',b'\r\n')),scope='Public accounting only. Semantic decisions are inputs.')
if __name__=='__main__':print(json.dumps(audit(),sort_keys=True,indent=2))
