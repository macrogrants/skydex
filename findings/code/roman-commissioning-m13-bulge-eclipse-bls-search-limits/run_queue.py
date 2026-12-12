"""Gated queue runner for muse_eclipse: at most 1 concurrent worker (continuation cap),
each launch only while 1-min load < 27 (re-checked per launch).
Usage: run_queue.py search|inject_m13|inject_bulge [subset...]
"""
import os, sys, subprocess, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PY = os.path.join(ROOT, ".venv/bin/python")
ENV = "OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1"


def load1():
    return float(open("/proc/loadavg").read().split()[0])


def jobs(kind, extra):
    js = []
    if kind == "search":
        dets = [f"wfi{i:02d}" for i in range(1, 19)]
        for det in dets:
            for date in (0, 1):
                js.append((f"m13_{det}_d{date}",
                           f"nice -n 19 ionice -c3 env {ENV} {PY} code/muse_eclipse/01_m13.py --det {det} --date {date} >> work/muse_eclipse/search/logs.txt 2>&1"))
        for f in range(6):
            for i in range(1, 19):
                u = f"f{f}_n2_wfi{i:02d}"
                js.append((u, f"nice -n 19 ionice -c3 env {ENV} {PY} code/muse_eclipse/02_bulge.py --unit {u} >> work/muse_eclipse/search/logs.txt 2>&1"))
    elif kind == "inject_m13":
        for tok in extra:  # tok = wfi05_d1 form
            det, date = tok.rsplit("_d", 1)
            js.append((f"inj_m13_{det}_d{date}", f"nice -n 19 ionice -c3 env {ENV} {PY} code/muse_eclipse/03_inject_m13.py --det {det} --date {date} >> work/muse_eclipse/results/inject_logs.txt 2>&1"))
    elif kind == "inject_bulge":
        for u in extra:
            js.append((f"inj_{u}", f"nice -n 19 ionice -c3 env {ENV} {PY} code/muse_eclipse/04_inject_bulge.py --unit {u} >> work/muse_eclipse/results/inject_logs.txt 2>&1"))
    return js


def main():
    kind = sys.argv[1]
    extra = sys.argv[2:]
    js = jobs(kind, extra)
    # skip already-done jobs (json exists) so reruns resume
    todo = []
    for name, cmd in js:
        if kind == "search":
            src = name
            if os.path.exists(os.path.join(ROOT, "work/muse_eclipse/search", src + ".json")):
                continue
        elif kind in ("inject_m13","inject_bulge"):
            if os.path.exists(os.path.join(ROOT, "work/muse_eclipse/results", name + ".csv")):
                continue
        todo.append((name, cmd))
    print(f"queue {kind}: {len(js)} jobs, {len(todo)} to run, load={load1():.2f}", flush=True)
    running = {}  # name -> (proc, tstart)
    idx = 0
    done = fail = 0
    while idx < len(todo) or running:
        while len(running) < 1 and idx < len(todo):  # cap 1 worker (continuation brief)
            if load1() >= 27:
                print(f"gate: load {load1():.1f} >= 27, waiting", flush=True)
                time.sleep(20)
                continue
            name, cmd = todo[idx]; idx += 1
            p = subprocess.Popen(cmd, shell=True, cwd=ROOT)
            running[name] = (p, time.time())
            print(f"started {name} pid={p.pid} load={load1():.1f} ({idx}/{len(todo)})", flush=True)
        time.sleep(10)
        for name in list(running):
            p, ts = running[name]
            rc = p.poll()
            if rc is not None:
                done += 1; fail += int(rc != 0)
                print(f"finished {name} rc={rc} in {time.time()-ts:.0f}s (done={done} fail={fail})", flush=True)
                del running[name]
    print(f"QUEUE DONE {kind}: done={done} fail={fail}", flush=True)


if __name__ == "__main__":
    main()
