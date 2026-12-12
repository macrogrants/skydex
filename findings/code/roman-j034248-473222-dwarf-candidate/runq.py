"""Load-gated job queue: runs shell commands from a job file, at most NMAX at a time, each under nice -n 19 ionice -c3 with
the four thread variables set to 1, and starts a job only while the 1-minute load average is below LOADMAX (default 28, the project gate since 2026-12-12 03:45 UTC; it was 50 before).
New lines appended to the job file are picked up. usage: runq.py <jobfile> <nmax> [loadmax]"""
import sys, os, time, subprocess, shlex
jobf, nmax = sys.argv[1], int(sys.argv[2]); loadmax = float(sys.argv[3]) if len(sys.argv) > 3 else 28.0
env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
done = 0; running = []; idle = 0
while True:
    running = [p for p in running if p.poll() is None]
    jobs = [l.strip() for l in open(jobf) if l.strip() and not l.startswith("#")]
    if done < len(jobs) and len(running) < nmax:
        load = float(open("/proc/loadavg").read().split()[0])
        if load < loadmax:
            cmd = jobs[done]; done += 1; idle = 0
            p = subprocess.Popen("nice -n 19 ionice -c3 " + cmd, shell=True, env=env); running.append(p)
            print(time.strftime("%H:%M:%S"), "load %.1f start pid %d: %s" % (load, p.pid, cmd), flush=True)
            time.sleep(45); continue      # let the load average register the new job before testing again
    if done >= len(jobs) and not running:
        idle += 1
        if idle > 40: print("queue empty, exiting", flush=True); break
    time.sleep(15)
