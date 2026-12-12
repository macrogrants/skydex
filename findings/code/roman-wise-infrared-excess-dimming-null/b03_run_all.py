#!/usr/bin/env python
"""Channel B step 3: run b02_search.py (or, with --field m13, b02m_search_m13.py) over every (detector, date) set, --par sets at a time,
each single-process (so at most --par busy processes).  Resumable.
  nohup nice -n 19 ionice -c3 python code/dyson/b03_run_all.py --par 2 > work/dyson/chanB/b03_run_all.log &
"""
import os, sys, time, subprocess, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ap = argparse.ArgumentParser()
ap.add_argument("--par", type=int, default=2); ap.add_argument("--dates", default="1,0")
ap.add_argument("--ninjB", type=int, default=1000); ap.add_argument("--ninjA", type=int, default=400)
ap.add_argument("--field", default="lmc")
a = ap.parse_args()
SFX = "" if a.field == "lmc" else "_m13"
SCRIPT = "b02_search.py" if a.field == "lmc" else "b02m_search_m13.py"
OUT = os.path.join(ROOT, "work", "dyson", "chanB", "search" + SFX); LOG = os.path.join(ROOT, "work", "dyson", "chanB", "logs" + SFX)
os.makedirs(OUT, exist_ok=True); os.makedirs(LOG, exist_ok=True)
env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
todo = [(f"wfi{i:02d}", d) for d in [int(x) for x in a.dates.split(",")] for i in range(1, 19)]
todo = [x for x in todo if not os.path.exists(os.path.join(OUT, f"{x[0]}_d{x[1]}.done"))]
running = {}; fails = []
while todo or running:
    for tag, (p, f) in list(running.items()):
        if p.poll() is not None:
            f.close(); del running[tag]
            if p.returncode != 0: fails.append(tag)
            print(time.strftime("%H:%M:%S"), tag, "OK" if p.returncode == 0 else f"FAILED rc={p.returncode}", flush=True)
    while todo and len(running) < a.par:
        det, date = todo.pop(0); tag = f"{det}_d{date}"
        f = open(os.path.join(LOG, tag + ".log"), "w")
        running[tag] = (subprocess.Popen(["nice", "-n", "19", "ionice", "-c3", sys.executable, os.path.join(HERE, SCRIPT), "--det", det,
                                          "--date", str(date), "--nproc", "1", "--ninj", str(a.ninjB if date == 1 else a.ninjA)],
                                         stdout=f, stderr=subprocess.STDOUT, env=env), f)
        print(time.strftime("%H:%M:%S"), "start", tag, flush=True)
    time.sleep(5)
print("ALL DONE; failures:", fails, flush=True)
