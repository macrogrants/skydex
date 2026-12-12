"""Load-gated job queue: runs shell commands from a job file, at most NMAX at a time, each under nice -n 19 ionice -c3 with
the four thread variables set to 1, and starts a job only while the 1-minute load average is below LOADMAX (default 27, the project gate since
2026-12-12 04:45 UTC; 28 before, 50 before that) and while fewer than NMAX worker processes of code/dwarfgal run in total
(counted over the whole account with ps, so that workers started by an earlier runner or by hand count too).
New lines appended to the job file are picked up. usage: runq.py <jobfile> <nmax> [loadmax]"""
import sys, os, time, subprocess, shlex
jobf, nmax = sys.argv[1], int(sys.argv[2]); loadmax = float(sys.argv[3]) if len(sys.argv) > 3 else 27.0
env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
done = 0; running = []; idle = 0
def nwork():
    out = subprocess.run("ps -u %d -o args=" % os.getuid(), shell=True, capture_output=True, text=True).stdout.splitlines()
    return sum(1 for l in out if l.startswith(".venv/bin/python") and "code/dwarfgal/" in l and "runq.py" not in l)
while True:
    running = [p for p in running if p.poll() is None]
    jobs = [l.strip() for l in open(jobf) if l.strip() and not l.startswith("#")]
    if done < len(jobs) and len(running) < nmax and nwork() < nmax:
        load = float(open("/proc/loadavg").read().split()[0])
        if load < loadmax:
            cmd = jobs[done]; done += 1; idle = 0
            p = subprocess.Popen("nice -n 19 ionice -c3 sh -c " + shlex.quote(cmd), shell=True, env=env); running.append(p)      # sh -c: so that every part of "a && b" is niced (fixed 2026-12-12: append was inside the comment)
            print(time.strftime("%H:%M:%S"), "load %.1f start pid %d: %s" % (load, p.pid, cmd), flush=True)
            time.sleep(45); continue      # let the load average register the new job before testing again
    if done >= len(jobs) and not running:
        idle += 1
        if idle > 40: print("queue empty, exiting", flush=True); break
    time.sleep(15)
