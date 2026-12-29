"""Finish only the unentered exact stage. No second bound or model invocation."""
from common import *
import sys,gzip,os,psutil,subprocess
labels=['B_CONDITIONAL_REVIEW','C_CONDITIONAL_REVIEW']
if len(sys.argv)>1:
    from solve import allocate
    label=sys.argv[1]
    assert label in labels
    assert digest(W/'graph.gz')==read(O/'GRAPH.json')['hashes']['graph.gz']
    d=json.load(gzip.open(W/'graph.gz'))
    # Rehydrate eligible IDs from input, no clique heuristic.
    counts=defaultdict(set)
    for x in d['graph'].values():
        for p,v in x['people'].items():
            if not x['exposed'] and v[1]<=label[0]:counts[p].add(x['f'])
    eligible=sorted(p for p in counts if len(counts[p])>=8)
    save(W/(label+'.json'),allocate(label[0],d['graph'],d['aliases'],eligible,dict(eligible=eligible)))
else:
    result=read(O/'INITIAL_STATUS.json');usage=read(O/'INITIAL_RESOURCE.json')
    for label in labels:
        start=float((W/(label+'.started')).read_text())
        assert usage[label]['exit']==1 and usage[label]['stop'] is None and time.time()-start<290
        with (W/(label+'.exact')).open('x') as f:f.write(str(time.time()))
        child=subprocess.Popen([sys.executable,'-B',__file__,label],env=dict(os.environ,PYTHONHASHSEED='0',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1'))
        proc=psutil.Process(child.pid); peak=cpu=0
        while child.poll() is None:
            try:
                tree=[proc,*proc.children(recursive=True)]
                peak=max(peak,sum(p.memory_info().rss for p in tree))
                cpu=max(cpu,sum(sum(p.cpu_times()[:2]) for p in tree))
            except psutil.Error:pass
            if time.time()-start>=295 or peak>=4*1024**3:
                child.kill();child.wait();break
            time.sleep(.025)
        usage[label].update(total_elapsed=time.time()-start,exact_cpu=cpu,exact_peak=peak,exact_exit=child.returncode)
        if child.returncode==0:result[label]=read(W/(label+'.json'))
        save(O/'RESOURCE.json',usage);save(O/'ASSIGNMENT_WITNESS.json',result)
        print(label,result[label]['status'],flush=True)
