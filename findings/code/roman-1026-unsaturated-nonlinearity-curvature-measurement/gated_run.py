import os, sys, subprocess, time

def load():
    return float(open("/proc/loadavg").read().split()[0])

def wait():
    while load() >= 40:
        print(f"gated_run: load {load():.1f} >=40, waiting", flush=True)
        time.sleep(20)
    if load() >= 48:
        print("gated_run: load>=48, refusing", flush=True)
        sys.exit(3)

for cmd in sys.argv[1:]:
    wait()
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
               MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
    print("RUN", cmd, "load", round(load(), 1), flush=True)
    r = subprocess.run("nice -n 19 ionice -c3 " + cmd, shell=True, env=env)
    if r.returncode != 0:
        sys.exit(r.returncode)
print("gated_run done")
