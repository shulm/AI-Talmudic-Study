"""One-shot inventory closure, not a review dispatcher."""
from inventory import *
import psutil
start=time.perf_counter()
rows,private,locks=build()
stats=summarize(rows)
assert all(not (U/r/'b5.json').exists() for r in 'AB')
assert len({x['key'] for x in rows})==40
out=U/'sealed'
out.mkdir(exist_ok=False)
for k,c in private.items():
    save(out/(k+'.json'),c)
files=sorted(p for p in U.rglob('*.json') if p.name!='preliminary.json')
assert len(list(out.glob('*.json')))==40
stamp={p.relative_to(U).as_posix():digest(p) for p in files}
save(F/'PRIVATE_DIGESTS.json',dict(root='~/s62private',native=stamp))
save(F/'LAYERED.json',stats)
save(F/'LEDGER.json',rows)
# Only this decision can open the background gate.
clear_counts={p:s['combined']['usable'] for p,s in stats.items()}
gate=any(n>=8 for n in clear_counts.values())
save(F/'GATE.json',dict(required=8,cleared=clear_counts,open_background=gate,
    preselected=12,opened=0,original_background=97,required_background=100,
    frozen_input_sha=digest(F/'PRIVATE_DIGESTS.json'),time_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())))
first=(U/'A/b0.json').stat().st_mtime
last=(U/'C/history.sha256').stat().st_mtime
pr=psutil.Process()
save(F/'USAGE.json',dict(families=34,local_assessments=68,source_entries_each_reader=757,
    unique_segments=715,identity_assessments=8,dossier_entries_each_reader=222,adjudication_local=7,
    adjudication_identity=5,assessments=88,initial_to_last_lock_seconds=last-first,
    sealing_seconds=time.perf_counter()-start,sealing_cpu_seconds=sum(pr.cpu_times()[:2]),
    sealing_peak_process_bytes=pr.memory_info().peak_wset,
    total_tokens=None,total_cpu=None,total_peak_tree_rss=None,
    coordinator_and_reader_wall=None,downloads=0,paid_calls=0,searches=0,encodings=0,fits=0,
    readers=['GPT-6 A','GPT-6 B'],independent_adjudicator='GPT-6 C'))
print(clear_counts,gate)
