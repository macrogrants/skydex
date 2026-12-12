"""All-fields extension: runs 34_allfields_search.py for every field as soon as its Gaia tiles are on disk.

For each ready field it queues the real search, the controls (50 seeds) and, where planned, the injections, cut into
parts so that several single-threaded processes share a field.  At most MAXW analysis processes of this task run at once (searches and the hand-started scripts 41 to 43).  The load
gate of AGENTS_COMMON.md (section of 2026-12-12 04:45 UTC) is read before every single start: a process is started only
while the 1-minute load average, plus one for each process this driver started in the last 60 s (the average lags),
is below 27 (processes that have already ended are not counted); if the load stays at 32 or above for five minutes while more than 4 of these processes run, the cap drops to 4
for the rest of the run.  The driver can be restarted: every task skips the tiles and seeds already on disk, and a
task whose process is still running is not started a second time.  Ends when the Gaia download process has ended and the queue is empty.

Inputs : work/trapezium/allfields/fields_plan.csv, tiles.csv, gaia_plan.csv, gaia/*.json
Outputs: work/trapezium/logs/allfields_run_<task>.log, allfields_driver.log
Run    : nohup .venv/bin/python code/trapezium/37_allfields_driver.py [skip-field ...] &
"""
import os, sys, time, json, subprocess, math
import pandas as pd
ROOT = "the project root"; AF = ROOT + "/work/trapezium/allfields"; LOG = ROOT + "/work/trapezium/logs"
MAXW = 10; GATE = 27.0; CEIL = 32.0; skip = {int(x) for x in sys.argv[1:]}
plan = pd.read_csv(AF + "/fields_plan.csv"); TL = pd.read_csv(AF + "/tiles.csv"); G = pd.read_csv(AF + "/gaia_plan.csv")
PY = [ "nice", "-n", "19", "ionice", "-c3", ROOT + "/.venv/bin/python", ROOT + "/code/trapezium/34_allfields_search.py"]


def ready(f):
    need = G[[str(f) in s.split() for s in G.fields.astype(str)]]
    return all(os.path.exists("%s/gaia/%s.json" % (AF, n)) for n in need.name)


def nsearch():
    # every analysis worker of this task counts towards the cap, also the ones started by hand (scripts 41 to 43)
    out = subprocess.run(["pgrep", "-u", str(os.getuid()), "-f", "trapezium/(34_allfields_search|41_allfields_trials|42_cluster_controls|43_gaia_neighbour)"], capture_output=True, text=True).stdout.split()
    return len(out)


def downloading():
    return bool(subprocess.run(["pgrep", "-u", str(os.getuid()), "-f", "33_allfields_gaia.py run"], capture_output=True, text=True).stdout.split())


queued = set(skip); queue = []; running = []; n_done = 0; recent = []; t_high = None
def finished(f, kind, k, n):
    """True if every tile of part k of n of field f already has its output on disk (the task would do nothing)."""
    row = plan[plan.field == f].iloc[0]; t = TL[TL.field == f].sort_values(["field", "i", "j"]).iloc[k::n]; R = AF + "/results/"
    for u in t.itertuples():
        tag = "%d_%d_%d" % (f, u.i, u.j)
        if kind == "real":
            if not os.path.exists(R + "real_%s.json" % tag): return False
        elif kind == "inject":
            if not os.path.exists(R + "inj_%s.parquet" % tag): return False
        else:
            seen = set()
            for p_ in [R + "ctl_%s.jsonl" % tag] + [R + x for x in os.listdir(R) if x.startswith("ctl_%s.s" % tag)]:
                if not os.path.exists(p_): continue
                for l in open(p_):
                    try: r = json.loads(l); seen.add((r["control"], r["seed"]))
                    except ValueError: pass
            if any((c, s_) not in seen for s_ in range(1, 51) for c in (("C2", "C3", "C3W") if int(row.wide) else ("C2", "C3"))): return False
    return True


def live():
    """Argument strings of the search processes running now (a restarted driver must not start a second copy of them)."""
    out = subprocess.run(["ps", "-u", str(os.getuid()), "-o", "args="], capture_output=True, text=True).stdout.splitlines()
    return [l.split("34_allfields_search.py", 1)[1].strip() for l in out if "34_allfields_search.py" in l]
log = open(LOG + "/allfields_driver.log", "a")
def load(): return float(open("/proc/loadavg").read().split()[0])
def tname(kind, f, args): return "%s_%d_%s" % (kind, f, "_".join(args[-4:-1]) if "part" in args else "")
def say(*a):
    log.write(time.strftime("%H:%M:%S ", time.gmtime()) + " ".join(str(x) for x in a) + "\n"); log.flush()
while True:
    for f in plan.field:
        if f in queued or not ready(f): continue
        queued.add(f); nt = int((TL.field == f).sum()); n = min(8, max(1, math.ceil(nt / 6.0))); row = plan[plan.field == f].iloc[0]
        for k in range(n): queue.append((0, f, "real", ["real", "part", str(k), str(n), str(f)]))
        for k in range(n): queue.append((1, f, "control", ["control", "50", "part", str(k), str(n), str(f)]))
        if int(row.inject):
            per = max(3, math.ceil(600.0 / nt))
            for k in range(n): queue.append((2, f, "inject", ["inject", str(per), "part", str(k), str(n), str(f)]))
        lv = live(); queue = [t for t in queue if " ".join(t[3]) not in lv and not (t[1] == f and finished(f, t[2], int(t[3][-3]), int(t[3][-2])))]
        queue.sort(key=lambda t: (t[0], t[1])); say("field", f, "ready:", nt, "tiles,", n, "parts")
    running = [(p, name) for p, name in running if p.poll() is None]
    L = load()
    if L >= CEIL:
        t_high = t_high or time.time()
        if time.time() - t_high >= 300 and nsearch() > 4 and MAXW > 4: MAXW = 4; say("load at or above", CEIL, "for five minutes: cap lowered to 4")
    else: t_high = None
    while queue and nsearch() < MAXW:
        recent = [(t, p_) for t, p_ in recent if time.time() - t < 60.0 and p_.poll() is None]      # a process that has already ended adds no load
        if load() + len(recent) >= GATE: break
        pr, f, kind, args = queue.pop(0); name = tname(kind, f, args)
        p = subprocess.Popen(PY + args, stdout=open("%s/allfields_run_%s.log" % (LOG, name), "a"), stderr=subprocess.STDOUT, cwd=ROOT)
        running.append((p, name)); recent.append((time.time(), p)); n_done += 1; say("start", name, "| queue", len(queue), "| running", len(running)); time.sleep(1)
    if not queue and not running and not downloading() and all(f in queued for f in plan.field): break
    if not queue and not running and not downloading():
        say("download ended; fields never ready:", [int(f) for f in plan.field if f not in queued]); break
    time.sleep(20)
say("driver finished;", n_done, "processes started")
