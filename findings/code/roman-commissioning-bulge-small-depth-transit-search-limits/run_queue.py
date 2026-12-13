"""Gated queue: 1 worker, launch only while load1<27 (/task brief). Usage: run_queue.py search|inject [units...]"""
import os,sys,subprocess,time
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..",".."))
PY=os.path.join(ROOT,".venv/bin/python"); ENV="OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1"
def load1(): return float(open("/proc/loadavg").read().split()[0])
def all_units(): return [f"f{f}_n2_wfi{i:02d}" for f in range(6) for i in range(1,19)]
def main():
    kind=sys.argv[1]; extra=sys.argv[2:]
    if kind=="search": units=extra or all_units(); script="01_bulge.py"; outd="search"
    elif kind=="inject": units=extra; script="02_inject.py"; outd="results"
    else: raise SystemExit(kind)
    todo=[]
    for u in units:
        done=os.path.join(ROOT,"work","muse_bulgetransit",outd,u+(".json" if kind=="search" else ".csv"))
        if kind=="inject": done=os.path.join(ROOT,"work","muse_bulgetransit","results",f"inj_{u}.csv")
        if not os.path.exists(done): todo.append(u)
    print(f"queue {kind}: {len(units)} jobs, {len(todo)} to run, load={load1():.2f}",flush=True)
    log="work/muse_bulgetransit/search/logs.txt" if kind=="search" else "work/muse_bulgetransit/results/inject_logs.txt"
    done=fail=0
    for idx,u in enumerate(todo):
        while load1()>=27:
            print(f"gate: load {load1():.1f} >=27 waiting",flush=True); time.sleep(20)
        cmd=f"nice -n 19 ionice -c3 env {ENV} {PY} code/muse_bulgetransit/{script} --unit {u} >> {log} 2>&1"
        print(f"started {u} load={load1():.1f} ({idx+1}/{len(todo)})",flush=True); t=time.time()
        p=subprocess.Popen(cmd,shell=True,cwd=ROOT); rc=p.wait(); done+=1; fail+=int(rc!=0)
        print(f"finished {u} rc={rc} in {time.time()-t:.0f}s done={done} fail={fail}",flush=True)
    print(f"QUEUE DONE {kind} done={done} fail={fail}",flush=True)
if __name__=="__main__": main()
