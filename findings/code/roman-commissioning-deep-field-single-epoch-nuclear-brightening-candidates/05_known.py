import os, subprocess, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import pandas as pd, requests

OUT = "work/muse_tdenuc"
V = pd.read_csv(f"{OUT}/vet.csv") if os.path.exists(f"{OUT}/vet.csv") else pd.DataFrame()
L = pd.read_csv(f"{OUT}/latent.csv") if os.path.exists(f"{OUT}/latent.csv") else pd.DataFrame()
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print(s, flush=True)

def skydex(ra, dec):
    r = subprocess.run([".venv/bin/python", "code/skydex/match.py", str(ra), str(dec), "10"],
                       capture_output=True, text=True, timeout=120)
    return (r.stdout + r.stderr).strip()[:2000]

def tns(ra, dec):
    r = subprocess.run([".venv/bin/python", "code/skydex/tns_mirror.py", "cone", str(ra), str(dec), "10"],
                       capture_output=True, text=True, timeout=300)
    return (r.stdout + r.stderr).strip()[:2000]

def simbad(ra, dec, radius_arcmin=0.5):
    q = (f"SELECT TOP 5 main_id, ra, dec, otype FROM basic "
         f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {radius_arcmin/60:.5f})) = 1")
    r = requests.get("https://simbad.harvard.edu/simbad/sim-tap/sync",
                     params=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q),
                     headers={"User-Agent": "python-requests"}, timeout=120)
    return r.status_code, r.text[:1500]

# controls first
log("CONTROL skydex known transient position (264.7,73.07):")
log(skydex(264.71734, 73.07223)[:500])
log("CONTROL tns_mirror known cone 263.03981 73.05540 10 (must return AT 2026amvp):")
log(tns(263.03981, 73.05540)[:800])
try:
    code, txt = simbad(264.71734, 73.07223)
    log("CONTROL simbad Harvard TAP status", code, txt[:400])
except Exception as e:
    log("CONTROL simbad FAILED", repr(e)[:200])

rows = []
if len(V) and (V.claim_ready_pre_latent == True).any():
    lat_ok = {}
    if len(L):
        for (p, t), g in L.groupby([L.prog.astype(str), L.tid]):
            v = [s for s in g.status.astype(str) if s.startswith("VERDICT")]
            lat_ok[(p, int(t))] = v[0] if v else ""
    for r in V[V.claim_ready_pre_latent == True].itertuples():
        ra, dec = float(r.ra), float(r.dec)
        rec = dict(prog=str(r.prog), tid=int(r.tid), ra=ra, dec=dec,
                   latent=lat_ok.get((str(r.prog), int(r.tid)), "NOT CHECKED"))
        try: rec["skydex_10as"] = skydex(ra, dec)
        except Exception as e: rec["skydex_10as"] = "FAILED " + repr(e)[:200]
        try: rec["tns_mirror_10as"] = tns(ra, dec)
        except Exception as e: rec["tns_mirror_10as"] = "FAILED " + repr(e)[:200]
        try:
            code, txt = simbad(ra, dec)
            rec["simbad"] = f"status {code}: " + txt.replace("\n", " ")[:600]
        except Exception as e:
            rec["simbad"] = "FAILED " + repr(e)[:200]
        rows.append(rec); log(rec)
K = pd.DataFrame(rows); K.to_csv(f"{OUT}/known_checks.csv", index=False)
open(f"{OUT}/known_log.txt", "w").write("\n".join(LOG) + "\n")
print("DONE05", len(K))
