"""Start the command lines of a list one by one, each only when the machine gate allows it.

Gate (AGENTS_COMMON.md, section of 2026-12-12 04:45 UTC): a process is started only while the 1-minute load average,
plus one for each process started here in the last 60 s that is still running, is below 27, and while fewer than MAXW
analysis processes of this task are running (the same count as 37_allfields_driver.py).  If the load stays at 32 or above for
five minutes while more than 4 run, the cap drops to 4.  Each command runs under nice -n 19 ionice -c3.

A line may start with `after=<path>`: the command is then held until that file exists (used to chain a step to the
end of another).  Lines can be appended to the list while this runs; it ends when every line has been started and has
finished and the file `<list>.end` exists.

Inputs : a text file with one command per line (arguments to .venv/bin/python, relative to the project root)
Outputs: work/trapezium/logs/gated_<n>.log per command, work/trapezium/logs/gated_queue.log
Run    : nohup .venv/bin/python code/trapezium/45_gated_queue.py work/trapezium/allfields/gated_tasks.txt &
"""
import os, sys, time, subprocess, shlex
ROOT = "the project root"; LOG = ROOT + "/work/trapezium/logs"; MAXW = 10; GATE = 27.0; CEIL = 32.0
lst = sys.argv[1]; started = int(open(sys.argv[1] + ".started").read()) if os.path.exists(sys.argv[1] + ".started") else 0      # the count survives a restart
running = []; recent = []; t_high = None
PAT = "trapezium/(34_allfields_search|41_allfields_trials|42_cluster_controls|43_gaia_neighbour|38_allfields_dossier)"
log = open(LOG + "/gated_queue.log", "a")
def say(*a): log.write(time.strftime("%H:%M:%S ", time.gmtime()) + " ".join(str(x) for x in a) + "\n"); log.flush()
def nwork(): return len(subprocess.run(["pgrep", "-u", str(os.getuid()), "-f", PAT], capture_output=True, text=True).stdout.split())
def load(): return float(open("/proc/loadavg").read().split()[0])
held = set()
while True:
    lines = [l.strip() for l in open(lst) if l.strip() and not l.startswith("#")]
    running = [p for p in running if p.poll() is None]
    L = load()
    if L >= CEIL:
        t_high = t_high or time.time()
        if time.time() - t_high >= 300 and nwork() > 4 and MAXW > 4: MAXW = 4; say("load at or above", CEIL, "for five minutes: cap lowered to 4")
    else: t_high = None
    while started < len(lines):
        cmd = lines[started]
        if cmd.startswith("after="):
            dep, cmd = cmd.split(None, 1)
            if not os.path.exists(os.path.join(ROOT, dep[6:])): break
        recent = [(t, p) for t, p in recent if time.time() - t < 60.0 and p.poll() is None]
        if nwork() >= MAXW or load() + len(recent) >= GATE: break
        p = subprocess.Popen(["nice", "-n", "19", "ionice", "-c3", ROOT + "/.venv/bin/python"] + shlex.split(cmd), stdout=open("%s/gated_%03d.log" % (LOG, started), "a"), stderr=subprocess.STDOUT, cwd=ROOT)
        running.append(p); recent.append((time.time(), p)); started += 1; open(lst + ".started", "w").write(str(started)); say("start", started - 1, cmd); time.sleep(1)
    if started >= len(lines) and not running and os.path.exists(lst + ".end"): break
    time.sleep(15)
say("queue finished;", started, "commands started")
