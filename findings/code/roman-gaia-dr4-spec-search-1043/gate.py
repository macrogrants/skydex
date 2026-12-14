import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import time, sys

def load1():
    try:
        return float(open("/proc/loadavg").read().split()[0])
    except Exception:
        return float(os.getloadavg()[0])

def gate(tag="step"):
    L = load1()
    if L >= 48:
        print(f"LOAD {L:.1f} >=48 abort {tag}", flush=True); sys.exit(3)
    while L >= 40:
        print(f"load {L:.1f} >=40 waiting ({tag})", flush=True)
        time.sleep(15); L = load1()
        if L >= 48:
            print(f"LOAD {L:.1f} >=48 abort {tag}", flush=True); sys.exit(3)
    print(f"load gate ok {L:.1f} ({tag})", flush=True)
