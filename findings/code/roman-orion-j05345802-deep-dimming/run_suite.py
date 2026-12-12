"""Launcher: calibration then the selection runs (real, 8 displaced controls, 2 injection sets) for one field and survey.
Each process is started only after reading the 1-minute load (gate below 27) and at most `nmax` run at once.
usage: run_suite.py <field> <survey> <others-comma-list or -> [nmax] [skipcal] [reduced]
"""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
field, survey, others = sys.argv[1], sys.argv[2], sys.argv[3]
nmax = int(sys.argv[4]) if len(sys.argv) > 4 else 4
py = os.path.join(ROOT, ".venv/bin/python"); here = os.path.dirname(os.path.abspath(__file__))
LOGD = os.path.join(W, "logs")
def run(args, tag, wait=False):
    wait_gate()
    f = open(os.path.join(LOGD, "sel_%s_%s_%s.log" % (field, survey, tag)), "w")
    p = subprocess.Popen(["nice", "-n", "19", "ionice", "-c3", py] + args, stdout=f, stderr=subprocess.STDOUT, cwd=ROOT)
    if wait: p.wait()
    return p
if "skipcal" not in sys.argv:
    run([os.path.join(here, "05_calibrate.py"), field, survey], "calib", wait=True)
jobs = [(["--tag", "real"] + (["--others", others] if others != "-" else []), "real")]
REDUCED = "reduced" in sys.argv          # 4 displaced controls and 1 injection run (amendment 9)
for k, (dx, dy) in enumerate([(20, 0), (-20, 0), (0, 20), (0, -20), (14.14, 14.14), (-14.14, 14.14), (14.14, -14.14), (-14.14, -14.14)][:4 if REDUCED else 8]):
    jobs.append((["--shift", str(dx), str(dy), "--tag", "ctl%d" % k], "ctl%d" % k))
jobs.append((["--inject", "1", "--tag", "inj1"] + (["--others", others] if others != "-" else []), "inj1"))
if not REDUCED: jobs.append((["--inject", "2", "chromatic", "--tag", "inj2"] + (["--others", others] if others != "-" else []), "inj2"))
running = []
for extra, tag in jobs:
    while len([p for p in running if p.poll() is None]) >= nmax:
        time.sleep(5)
    running.append(run([os.path.join(here, "06_select.py"), field, survey] + extra, tag))
    time.sleep(20)          # let the new process show up in the load average before the next gate reading
for p in running: p.wait()
print("suite done", field, survey, [p.returncode for p in running])
