#!/usr/bin/env python
"""Run 03_search.py for every (detector, date) set whose light-curve matrices are built.
Waits for sets still being built; resumable (sets with a .done marker are skipped).

  nohup nice -n 19 ionice -c3 python 03_run_all.py > work/m13/03_run_all.log 2>&1 &
Resource limits: --par sets x (1 parent + --nproc pool workers) processes; default 2 x (1 + 4) = 10.
Every set is started with `nice -n 19 ionice -c3`.
"""
import os, sys, time, subprocess, argparse
sys.path.insert(0, os.path.dirname(__file__))
from common import *

ap = argparse.ArgumentParser()
ap.add_argument("--par", type=int, default=2); ap.add_argument("--nproc", type=int, default=4)
ap.add_argument("--dets", default=",".join(DETS))
ap.add_argument("--extra", default="", help="extra options passed to 03_search.py, e.g. '--ninj 3000 --nflare 2000 --nsin 3000 --necl 2000'")
a = ap.parse_args()
LC = os.path.join(WORK, "lc"); OUT = os.path.join(WORK, "search"); LOG = os.path.join(WORK, "search_logs")
os.makedirs(OUT, exist_ok=True); os.makedirs(LOG, exist_ok=True)
todo = [(d, k) for d in a.dets.split(",") for k in (0, 1)]
todo = [x for x in todo if not os.path.exists(os.path.join(OUT, f"{x[0]}_d{x[1]}.done"))]
running = {}
env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
py = sys.executable; script = os.path.join(os.path.dirname(__file__), "03_search.py")
fails = []
while todo or running:
    for tag, (p, f) in list(running.items()):
        if p.poll() is not None:
            f.close(); del running[tag]
            ok = p.returncode == 0
            if not ok: fails.append(tag)
            print(time.strftime("%H:%M:%S"), tag, "OK" if ok else f"FAILED rc={p.returncode}", flush=True)
    ready = [x for x in todo if os.path.exists(os.path.join(LC, f"{x[0]}_d{x[1]}.done"))]
    while ready and len(running) < a.par:
        det, date = ready.pop(0); todo.remove((det, date))
        tag = f"{det}_d{date}"
        f = open(os.path.join(LOG, tag + ".log"), "w")
        running[tag] = (subprocess.Popen(["nice", "-n", "19", "ionice", "-c3", py, script, "--det", det, "--date", str(date), "--nproc", str(a.nproc)] + a.extra.split(),
                                         stdout=f, stderr=subprocess.STDOUT, env=env), f)
        print(time.strftime("%H:%M:%S"), "start", tag, flush=True)
    time.sleep(10)
print("ALL DONE; failures:", fails, flush=True)
