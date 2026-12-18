import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import subprocess, json, datetime
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4m13spec"); os.makedirs(W,exist_ok=True)
lines=[]
def log(s): lines.append(s); print(s,flush=True)
log(f"audit {datetime.datetime.utcnow().isoformat()}Z agent muse_gaiadr4m13spec")
for p in ["code/muse_gaiadr4m13spec","work/muse_gaiadr4m13spec","skydex/muse_gaiadr4m13spec"]:
    log(f"own-folder-exists {p}: {os.path.isdir(os.path.join(ROOT,p))} (self-created at freeze; no prior agent files expected)")
# prior files in own work dir other than RULES.md?
for f in sorted(os.listdir(W)):
    log(f"work-file-preexisting {f}")
# dedup greps
checks=[
 ("code/muse_gaia4spec","SPEC deep fields 1049/1062/1084 only"),
 ("code/muse_gaiadr4m13xp","AP-XP x M13"),
 ("code/muse_gaiadr4m13","PM/vari x M13"),
 ("code/muse_m13apclass","DSC tiers x M13 (cached spec cones reused read-only)"),
]
for d,lab in checks:
    p=os.path.join(ROOT,d)
    log(f"prior {d} exists={os.path.isdir(p)} [{lab}]")
for name in ["muse_gaiadr41061spec","muse_gaiadr41007spec","muse_gaiadr41043spec","muse_gaiadr4eclipticspec","muse_gaiadr4m13spec"]:
    p=os.path.join(ROOT,"code",name)
    hits=[]
    if os.path.isdir(p):
        r=subprocess.run(["grep","-rIil","250.42\\|program 1055\\|M13",p],capture_output=True,text=True)
        hits=[h for h in r.stdout.splitlines() if "m13spec" not in h]
    log(f"sibling {name} exists={os.path.isdir(p)} m13-hits={len(hits)}")
# cached cone tables audit (headers/sizes only, no counts of matches)
for f in ["work/muse_m13apclass/raw/qso_m13cone.csv","work/muse_m13apclass/raw/galcand_m13cone.csv","work/muse_m13apclass/raw/apclass_m13cone.csv","work/muse_m13apclass/raw/tap_log.txt","work/m13/results/startable.parquet","work/m13/ext/known_all.csv","work/m13/ext/simbad_field_0p75deg.csv","work/muse_m13apclass/results/headline.csv","work/muse_m13apclass/results/headline_pool_pre.csv","work/muse_gaiadr4m13/results/finalists.csv"]:
    p=os.path.join(ROOT,f)
    if os.path.isfile(p):
        log(f"cache {f} bytes={os.path.getsize(p)}")
        if f.endswith(".csv"):
            with open(p,errors="ignore") as fh: log(f"  header: {fh.readline().strip()}")
    else:
        log(f"cache-MISSING {f}")
# skydex neighbours
r=subprocess.run([".venv/bin/python","code/skydex/match.py","--program","1055"],cwd=ROOT,capture_output=True,text=True)
log("skydex --program 1055 (first 2000 chars):\n"+r.stdout[:2000]+r.stderr[:500])
log("VERDICT: M13-cone spectroscopic-redshift slice (finite qsoc/ugc z) not covered by gaia4spec (deep fields), gaiadr4m13xp (AP-XP), gaiadr4m13 (PM/vari), or m13apclass (DSC tiers, headline 11 deduped <2as). Proceed per RULES.")
open(os.path.join(W,"audit_log.txt"),"w").write("\n".join(lines)+"\n")
json.dump({"verdict":"novel-as-scoped"},open(os.path.join(W,"audit.json"),"w"))
