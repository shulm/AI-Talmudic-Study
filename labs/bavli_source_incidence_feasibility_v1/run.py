from common import *
import subprocess,sys,os,psutil
result={};usage={}
for label in design['search']['graphs_searched']:
    with (W/(label+'.started')).open('x') as f:f.write(str(time.time()))
    start=time.monotonic()
    child=subprocess.Popen([sys.executable,'-B',str(Path(__file__).with_name('solve.py')),label],
        env=dict(os.environ,PYTHONHASHSEED='0',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1'))
    proc=psutil.Process(child.pid);peak=cpu=0;stop=None
    while child.poll() is None:
        try:
            tree=[proc,*proc.children(recursive=True)]
            peak=max(peak,sum(p.memory_info().rss for p in tree))
            cpu=max(cpu,sum(sum(p.cpu_times()[:2]) for p in tree))
        except psutil.Error:pass
        if peak>=4*1024**3 or time.monotonic()-start>=295:
            stop='memory or time cap';child.kill();child.wait();break
        time.sleep(.025)
    usage[label]=dict(wall=time.monotonic()-start,sampled_cpu=cpu,sampled_peak_tree_rss=peak,exit=child.returncode,stop=stop)
    result[label]=read(W/(label+'.json')) if child.returncode==0 else dict(status='SEARCH_UNRESOLVED')
    save(O/'ASSIGNMENT_WITNESS.json',result);save(O/'RESOURCE.json',usage)
    print(label,result[label]['status'],len(result[label].get('cover',[])),flush=True)
