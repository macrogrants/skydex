import os
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"; os.environ["NUMEXPR_NUM_THREADS"] = "1"
import numpy as np, pandas as pd, requests, io, gzip
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "work/muse_oldclusters")
H = {"User-Agent": "sky-search-agent (public research)"}
log = []
def sep_arcsec(ra1, dec1, ra2, dec2):
    c = np.cos(np.deg2rad(dec1)); return np.hypot((ra1-ra2)*c, dec1-dec2) * 3600.0
simbad = pd.DataFrame()
try:
    q = ("SELECT main_id, ra, dec, otype FROM basic WHERE "
         "1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',80.5,-69.5,0.9)) "
         "AND otype IN ('Cl*','ClG','ass')")
    r = requests.get("https://simbad.harvard.edu/simbad/sim-tap/sync",
                     params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":q}, headers=H, timeout=180)
    log.append(f"SIMBAD TAP status {r.status_code} len {len(r.text)}")
    simbad = pd.read_csv(io.StringIO(r.text))
    ctrl = simbad.main_id.str.contains("OGLE-CL LMC 370", na=False).any()
    log.append(f"SIMBAD control OGLE-CL LMC 370 present: {bool(ctrl)}; rows {len(simbad)}")
    if not ctrl: simbad = pd.DataFrame()
    else: simbad.to_csv(os.path.join(OUT, "simbad_clusters_cone.csv"), index=False)
except Exception as e:
    log.append(f"SIMBAD FAILED: {type(e).__name__}: {e}")
for url in ["https://cdsarc.cds.unistra.fr/ftp/J/ApJS/179/97/clusters.dat.gz",
            "https://cdsarc.cds.unistra.fr/ftp/J/ApJS/179/97/ReadMe"]:
    try:
        r = requests.get(url, headers=H, timeout=120)
        log.append(f"VizieR GET {url} -> {r.status_code} {len(r.content)} bytes")
        if url.endswith("ReadMe") and r.status_code == 200:
            open(os.path.join(OUT, "bica_readme.txt"), "wb").write(r.content)
        if url.endswith(".gz") and r.status_code == 200:
            raw = gzip.decompress(r.content).decode(errors="replace")
            open(os.path.join(OUT, "bica_clusters.dat"), "w").write(raw)
            log.append(f"Bica lines: {len(raw.splitlines())}")
    except Exception as e:
        log.append(f"VizieR GET {url} FAILED: {type(e).__name__}: {e}")
# named old/intermediate-age LMC GCs (positive control list, frozen in RULES.md)
NAMED = ["NGC 1783","NGC 1916","NGC 1928","NGC 1939","NGC 1978","NGC 2005","NGC 2173","NGC 2210","NGC 2257"]
for nm in NAMED:
    if len(simbad):
        m = simbad[simbad.main_id.str.replace("  "," ",regex=False).str.strip() == nm]
        log.append(f"Named {nm}: in SIMBAD cone: {len(m)>0}" + (f" ra={m.ra.iloc[0]} dec={m.dec.iloc[0]} id={m.main_id.iloc[0]}" if len(m) else ""))
    else:
        log.append(f"Named {nm}: SIMBAD cone unavailable")
cand = pd.read_csv(os.path.join(OUT, "candidates_merged.csv")) if os.path.exists(os.path.join(OUT,"candidates_merged.csv")) else pd.DataFrame()
res = []
for _, c in cand.iterrows():
    row = dict(c)
    if len(simbad):
        d = sep_arcsec(c.ra, c.dec, simbad.ra.values, simbad.dec.values); j = int(np.argmin(d))
        row["SIMBAD_nearest"] = str(simbad.main_id.iloc[j]); row["SIMBAD_sep"] = float(d[j]); row["SIMBAD_known120"] = bool(d[j] <= 120)
    else:
        row["SIMBAD_nearest"] = ""; row["SIMBAD_sep"] = np.nan; row["SIMBAD_known120"] = False
    res.append(row)
out = pd.DataFrame(res); out.to_csv(os.path.join(OUT, "candidates_known.csv"), index=False)
print("\n".join(log))
print(f"candidates {len(out)}; SIMBAD-known<=120arcsec: {int(out.SIMBAD_known120.sum()) if len(simbad) and len(out) else 'NOT CHECKED'}")
if len(out): print(out[["ra","dec","channel","R_arcsec","S","excess","SIMBAD_nearest","SIMBAD_sep"]].to_string())
open(os.path.join(OUT, "known_querylog.txt"), "w").write("\n".join(log) + "\n")
