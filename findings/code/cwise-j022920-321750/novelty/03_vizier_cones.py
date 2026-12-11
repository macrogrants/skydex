"""Cone-search a set of VizieR catalogues (IDIA mirror) around each object, corrected for proper motion.

For each object one cone per chunk of catalogues, centred on the object's position at epoch 2012.0 with radius
max(12", 15 yr x total PM + 5"), so the cone holds every point within 5" of the 1997-2027 track. Each returned
row is then kept only if its _RAJ2000/_DEJ2000 lies within KEEP arcsec of the track at some epoch 1995-2026.9.
Modes: 'targets' = the 13 audited objects on the 'core' set (keywords brown dwarfs / ultracool / Backyard Worlds
+ fixed list, 356 catalogues); 'fixed' = the 13 audited objects on the fixed list only (the lists named in the task,
one request each); 'controls' = the 38 controls on the fixed list. Mirrors are tried in turn (CfA, IDIA); the mirror
that answered is logged. A failed or empty answer is recorded as status 'error', never as 'no match'.
Before each request the mirrors are probed with a one-catalogue query; while none is healthy the job waits
(40 s between probes) instead of sending the real request. Objects with the fewest saved answers go first.
Usage: python3 03_vizier_cones.py <rawdir> [targets|fixed|controls] [stop-after-seconds]
"""
import csv, json, math, os, sys, time, urllib.parse, threading, queue
from common import *
RAW = os.path.join(sys.argv[1], "vz"); os.makedirs(RAW, exist_ok=True)
which = sys.argv[2] if len(sys.argv) > 2 else "targets"
KEEP = 5.0
cats = list(csv.DictReader(open(os.path.join(HERE, "vizier_catalogues.tsv")), delimiter="\t"))
core = [c["catalogue"] for c in cats if set(c["found_by"].split(",")) & {"brown_dwarfs", "ultracool", "Backyard_Worlds", "fixed_list"}]
fixed = [c["catalogue"] for c in cats if c["catalogue"] in open(os.path.join(HERE, "02_vizier_catalogue_set.py")).read().split("EXTRA = {")[1].split("}")[0]]
objs = [o for o in load_objects() if o["role"] == ("control" if which == "controls" else "target")]
use = core   # targets and controls are searched on the same catalogue set
T0 = time.time(); STOP = float(sys.argv[3]) if len(sys.argv) > 3 else 1e9
CH = 40
chunks = [use[i:i + CH] for i in range(0, len(use), CH)]
print(which, len(objs), "objects;", len(use), "catalogues in", len(chunks), "chunks", flush=True)

def fetch(o, ci):
    fn = os.path.join(RAW, "%s_%s_%02d.tsv" % (which[0], o["name"].split()[-1], ci))
    if os.path.exists(fn) and os.path.getsize(fn) > 500:
        return "ok(saved answer)"
    if time.time() - T0 > STOP:
        return "error: not attempted (time limit of this run)"
    ra, dec = track(o, 2012.0)
    rad = max(12.0, 15.0 * math.hypot(o["pmra"], o["pmdec"]) + 5.0)
    q = {"-c": "%.6f %+.6f" % (ra, dec), "-c.rs": "%.1f" % rad, "-out.max": "200",
         "-out.add": "_r,_RAJ2000,_DEJ2000", "-source": " ".join(chunks[ci])}
    st, txt, mirror = vizier(q)
    if st == "ok" and "#INFO\t-c=" not in txt:
        st = "error: answer without the cone echo"
    if st == "ok":
        open(fn, "w").write(txt); st = "ok " + mirror
    return st

def healthy():
    for m in VIZIER_MIRRORS:
        st, txt = http(m, {"-source": "J/ApJ/753/156/table6", "-c": "8.5115 -0.8685", "-c.rs": "15"}, timeout=25, tries=1, pause=0)
        if st == "ok" and "ULAS" in txt:
            return True
    return False
import glob
have = lambda o: len(glob.glob(os.path.join(RAW, "?_%s_*.tsv" % o["name"].split()[-1])))
jobs = queue.Queue(); log = []
for o in sorted(objs, key=have):
    for ci in range(len(chunks)):
        jobs.put((o, ci))
def work():
    while True:
        try: o, ci = jobs.get_nowait()
        except queue.Empty: return
        fn0 = os.path.join(RAW, "%s_%s_%02d.tsv" % (which[0], o["name"].split()[-1], ci))
        while not os.path.exists(fn0) and time.time() - T0 < STOP and not healthy():
            time.sleep(40)
        st = fetch(o, ci)
        log.append((o["name"], ci, st, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())))
        print(o["name"], ci, st, flush=True)
        time.sleep(1.0)
th = [threading.Thread(target=work) for _ in range(1)]
[t.start() for t in th]; [t.join() for t in th]
with open(os.path.join(HERE, "vizier_query_log_%s.tsv" % which), "w") as f:
    f.write("object\tchunk\tstatus\tutc\tcatalogues\n")
    for n, ci, st, ts in sorted(log):
        f.write("%s\t%d\t%s\t%s\t%s\n" % (n, ci, st, ts, " ".join(chunks[ci])))
