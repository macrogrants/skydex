"""Start one detached job (own session, fds redirected) under nice/ionice with single-threaded libraries, and print its PID.

Usage: .venv/bin/python code/trapezium/47_launch.py [--gate] <logfile> <cmd ...>
--gate: start only if the 1-minute load is below 27 (AGENTS_COMMON.md, 2026-12-12 04:45 UTC); otherwise print SKIP and exit 3.
"""
import os, sys, subprocess
a = sys.argv[1:]; gate = False
if a[0] == "--gate": gate = True; a = a[1:]
log, cmd = a[0], a[1:]
L = float(open("/proc/loadavg").read().split()[0])
if gate and L >= 27.0:
    print("SKIP load %.2f" % L); sys.exit(3)
env = dict(os.environ)
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): env[v] = "1"
p = subprocess.Popen(["nice", "-n", "19", "ionice", "-c3"] + cmd, stdout=open(log, "a"), stderr=subprocess.STDOUT,
                     stdin=subprocess.DEVNULL, start_new_session=True, cwd="the project root", env=env)
print("PID", p.pid, "load %.2f" % L)
