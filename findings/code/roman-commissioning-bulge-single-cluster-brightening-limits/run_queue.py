"""Sequential 1-worker queue for 01_search.py. Checks 1-min load before
each unit; exits 75 (no internal waiting loop) if load>=27."""
import os, sys, glob, subprocess, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
PY = os.path.join(ROOT, ".venv/bin/python")
units = sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(ROOT, "work/bulge/lc/f*_n2_wfi*.npz")))
done = 0
for u in units:
    meta = os.path.join(ROOT, "work/muse_bulgesn/search", u + "_meta.json")
    if os.path.exists(meta):
        done += 1; continue
    load1 = float(open("/proc/loadavg").read().split()[0])
    if load1 >= 27:
        print(f"ABORT load {load1} before {u} after {done} done", flush=True); sys.exit(75)
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
               MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
    r = subprocess.run(["nice", "-n", "19", "ionice", "-c3", PY,
                        os.path.join(ROOT, "code/muse_bulgesn/01_search.py"), "--unit", u],
                       env=env, cwd=ROOT)
    print(u, "rc", r.returncode, "load", load1, flush=True)
    if r.returncode != 0:
        sys.exit(r.returncode)
    done += 1
print("QUEUE DONE", done, "/", len(units))
