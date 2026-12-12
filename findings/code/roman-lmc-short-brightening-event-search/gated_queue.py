#!/usr/bin/env python
"""Run the commands of a job file (one shell command per line, `#` comments) with at most --par at a time.
Each new process is started only after reading the 1-minute load: below --start (default 27; 28 until 2026-12-12 04:45 UTC) it starts;
otherwise it waits and reads again.  Several queues of this agent may run side by side, so the limits are
applied to ALL of this agent's worker processes (python processes of this user running a script under
code/lmcshort/ or code/m13/, counted from /proc; the queue processes themselves and shell waits are not
workers): never more than --total (default 10), and if the load stays at or above --ceiling (default 32) for five
minutes while more than 4 of them run, the flag file <queue dir>/REDUCED is written and from then on a job
is started only while fewer than 4 workers run (the running batch is allowed to finish).  The flag is
removed by hand.  Every job runs under `nice -n 19 ionice -c3` with single-threaded numeric libraries.

  gated_queue.py jobs.txt --par 8 --log queue.log
"""
import os, sys, time, argparse, subprocess, shlex
ap = argparse.ArgumentParser()
ap.add_argument("jobs"); ap.add_argument("--par", type=int, default=4); ap.add_argument("--start", type=float, default=27.0)
ap.add_argument("--ceiling", type=float, default=32.0); ap.add_argument("--log", default=""); ap.add_argument("--total", type=int, default=10)
a = ap.parse_args()
jobs = [l.strip() for l in open(a.jobs) if l.strip() and not l.startswith("#")]
env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
logf = open(a.log, "a") if a.log else sys.stdout
def say(*x):
    print(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), *x, file=logf, flush=True)
load = lambda: float(open("/proc/loadavg").read().split()[0])
FLAG = os.path.join(os.path.dirname(os.path.abspath(a.jobs)), "REDUCED")


def my_workers():
    n = 0; uid = os.getuid()
    for pid in os.listdir("/proc"):
        if not pid.isdigit(): continue
        try:
            if os.stat(f"/proc/{pid}").st_uid != uid: continue
            arg = open(f"/proc/{pid}/cmdline", "rb").read().split(b"\0")
        except Exception:      # noqa
            continue
        exe = arg[0].decode(errors="replace"); rest = b" ".join(arg[1:]).decode(errors="replace")
        if "python" in os.path.basename(exe) and ("code/lmcshort/" in rest or "code/m13/" in rest) and "gated_queue" not in rest: n += 1
    return n


running = []; over_since = None; cap = a.par; fails = 0
while jobs or running:
    for p, cmd in list(running):
        if p.poll() is not None:
            running.remove((p, cmd)); fails += p.returncode != 0
            say("done" if p.returncode == 0 else f"FAILED rc={p.returncode}", cmd[:160])
    l = load(); nw = my_workers()
    if l >= a.ceiling:
        over_since = over_since or time.time()
        if time.time() - over_since > 300 and nw > 4 and not os.path.exists(FLAG):
            open(FLAG, "w").write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + f" load {l:.1f} above {a.ceiling} for five minutes with {nw} workers\n")
            say(f"load {l:.1f} above {a.ceiling} for five minutes with {nw} workers: from now on at most 4 (flag {FLAG})")
    else:
        over_since = None
    limit = 4 if os.path.exists(FLAG) else a.total
    wait_job = bool(jobs) and jobs[0].startswith("sh -c 'until")           # a wait on another process is not a worker
    if jobs and len(running) < cap and (wait_job or (l < a.start and nw < limit)):
        cmd = jobs.pop(0)
        p = subprocess.Popen(("" if wait_job else "nice -n 19 ionice -c3 ") + cmd, shell=True, env=env)
        running.append((p, cmd)); say(f"start (load {l:.1f}, my workers {nw}, running here {len(running)})", cmd[:160])
        time.sleep(20)                       # let the load figure see the new process before the next start
        continue
    time.sleep(15)
say("queue finished; failures:", fails)
