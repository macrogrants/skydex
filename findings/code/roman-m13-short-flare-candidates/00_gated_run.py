#!/usr/bin/env python
"""Gated sequential runner: 1 worker, load<40 before each launch (never >=48)."""
import os, sys, time, subprocess
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PY = os.path.join(ROOT, ".venv", "bin", "python")
RES = os.path.join(ROOT, "work", "muse_m13flare", "results")
LOG = os.path.join(RES, "gated_run.log")
def load1(): return float(open("/proc/loadavg").read().split()[0])
def gate():
    while load1() >= 40.0:
        print(time.strftime("%H:%M:%S"), "load", load1(), "waiting", flush=True); time.sleep(30)
def run(args):
    gate()
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
    print(time.strftime("%H:%M:%S"), "launch load", load1(), args, flush=True)
    with open(LOG, "a") as lf:
        p = subprocess.Popen(["nice", "-n", "19", "ionice", "-c3", PY] + args, stdout=lf, stderr=subprocess.STDOUT, env=env, cwd=ROOT)
        rc = p.wait()
    print(time.strftime("%H:%M:%S"), "done rc", rc, args, flush=True); return rc
def main():
    stage = sys.argv[1] if len(sys.argv) > 1 else "all"
    os.makedirs(RES, exist_ok=True)
    dets = ["wfi%02d" % i for i in range(1, 19)]
    if stage in ("screen", "all"):
        for det, date in [(d, 1) for d in dets] + [(d, 0) for d in dets]:
            tag = "%s_d%d" % (det, date)
            if os.path.exists(os.path.join(RES, tag + "_summary.json")):
                print("skip screen", tag, flush=True); continue
            run([os.path.join(ROOT, "code", "muse_m13flare", "01_screen.py"), det, str(date)])
    if stage in ("inject", "all"):
        for det in ("wfi01", "wfi02", "wfi03", "wfi10"):
            for date in (0, 1):
                tag = "%s_d%d" % (det, date)
                if os.path.exists(os.path.join(RES, tag + "_inj.csv")):
                    print("skip inj", tag, flush=True); continue
                if os.path.exists(os.path.join(ROOT, "work", "muse_m13flare", "cache", tag + "_ens.pkl")):
                    run([os.path.join(ROOT, "code", "muse_m13flare", "02_inject.py"), det, str(date)])
                else: print("inj skipped (no cache)", tag, flush=True)
    if stage in ("pixel", "all"):
        run([os.path.join(ROOT, "code", "muse_m13flare", "03_pixel_latent.py")])
    if stage in ("cat", "all"):
        run([os.path.join(ROOT, "code", "muse_m13flare", "04_catalogues.py")])
    if stage in ("summary", "all"):
        run([os.path.join(ROOT, "code", "muse_m13flare", "05_summary.py")])
    print("ALL DONE stage=", stage, flush=True)
if __name__ == "__main__": main()
