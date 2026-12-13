#!/usr/bin/env python
"""Gated sequential runner: 1 worker, load<27 checked before each launch."""
import os, sys, time, subprocess, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PY = os.path.join(ROOT, ".venv", "bin", "python")
RES = os.path.join(ROOT, "work", "muse_lmcflares", "results")
LOG = os.path.join(RES, "gated_run.log")

def load1():
    return float(open("/proc/loadavg").read().split()[0])

def gate():
    while load1() >= 27.0:
        print(time.strftime("%H:%M:%S"), "load", load1(), "waiting", flush=True)
        time.sleep(30)

def run(args):
    gate()
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
    print(time.strftime("%H:%M:%S"), "launch load", load1(), args, flush=True)
    with open(LOG, "a") as lf:
        p = subprocess.Popen(["nice", "-n", "19", "ionice", "-c3", PY] + args, stdout=lf, stderr=subprocess.STDOUT, env=env, cwd=ROOT)
        rc = p.wait()
    print(time.strftime("%H:%M:%S"), "done rc", rc, args, flush=True)
    return rc

def main():
    os.makedirs(RES, exist_ok=True)
    dets = ["wfi%02d" % i for i in range(1, 19)]
    sets = [(d, 1) for d in dets] + [(d, 0) for d in dets]
    for det, date in sets:
        tag = "%s_d%d" % (det, date)
        if os.path.exists(os.path.join(RES, tag + "_summary.json")):
            print("skip screen", tag, flush=True); continue
        run([os.path.join(ROOT, "code", "muse_lmcflares", "01_screen.py"), det, str(date)])
    for det in ("wfi01", "wfi02", "wfi03", "wfi10"):
        for date in (0, 1):
            tag = "%s_d%d" % (det, date)
            if os.path.exists(os.path.join(RES, tag + "_inj.csv")):
                print("skip inj", tag, flush=True); continue
            if os.path.exists(os.path.join(ROOT, "work", "muse_lmcflares", "cache", tag + "_ens.pkl")):
                run([os.path.join(ROOT, "code", "muse_lmcflares", "02_inject.py"), det, str(date)])
            else:
                print("inj skipped (no cache)", tag, flush=True)
    gate()
    print("pixel stage", flush=True)
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
    with open(LOG, "a") as lf:
        subprocess.run(["nice", "-n", "19", "ionice", "-c3", PY, os.path.join(ROOT, "code", "muse_lmcflares", "03_pixel_latent.py")],
                       stdout=lf, stderr=subprocess.STDOUT, env=env, cwd=ROOT)
    run([os.path.join(ROOT, "code", "muse_lmcflares", "04_summary.py")])
    print("ALL DONE", flush=True)

if __name__ == "__main__":
    main()
