import os
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"; os.environ["NUMEXPR_NUM_THREADS"] = "1"
import numpy as np, pandas as pd, requests, io, gzip, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "work/muse_lmcclusters")
H = {"User-Agent": "sky-search-agent (public research)"}
log = []

def sep_arcsec(ra1, dec1, ra2, dec2):
    c = np.cos(np.deg2rad(dec1))
    return np.hypot((ra1-ra2)*c, dec1-dec2) * 3600.0

# --- SIMBAD field cone (control: must return OGLE-CL LMC 370) ---
simbad = pd.DataFrame()
try:
    q = ("SELECT main_id, ra, dec, otype FROM basic WHERE "
         "1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',80.5,-69.5,0.9)) "
         "AND otype IN ('Cl*','ClG','ass')")
    r = requests.get("https://simbad.harvard.edu/simbad/sim-tap/sync",
                     params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":q},
                     headers=H, timeout=180)
    log.append(f"SIMBAD TAP status {r.status_code} len {len(r.text)}")
    simbad = pd.read_csv(io.StringIO(r.text))
    ctrl = simbad.main_id.str.contains("OGLE-CL LMC 370", na=False).any()
    log.append(f"SIMBAD control OGLE-CL LMC 370 present: {bool(ctrl)}; rows {len(simbad)}")
    if not ctrl: simbad = pd.DataFrame()
    else: simbad.to_csv(os.path.join(OUT, "simbad_clusters_cone.csv"), index=False)
except Exception as e:
    log.append(f"SIMBAD FAILED: {type(e).__name__}: {e}")

# --- VizieR Bica et al. 2008 (J/ApJS/179/97) direct download attempt ---
bica = pd.DataFrame()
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

cand = pd.read_csv(os.path.join(OUT, "candidates_merged.csv"))
res = []
for _, c in cand.iterrows():
    row = dict(c)
    for src, df, namecol in [("SIMBAD", simbad, "main_id")]:
        if len(df):
            d = sep_arcsec(c.ra, c.dec, df.ra.values, df.dec.values)
            j = int(np.argmin(d))
            row[f"{src}_nearest"] = str(df[namecol].iloc[j]); row[f"{src}_sep"] = float(d[j])
            row[f"{src}_known120"] = bool(d[j] <= 120)
        else:
            row[f"{src}_nearest"] = ""; row[f"{src}_sep"] = np.nan; row[f"{src}_known120"] = False
    res.append(row)
out = pd.DataFrame(res)
out.to_csv(os.path.join(OUT, "candidates_known.csv"), index=False)
print("\n".join(log))
print(f"candidates {len(out)}; SIMBAD-known<=120arcsec: {int(out.SIMBAD_known120.sum()) if len(simbad) else 'NOT CHECKED'}")
if len(out): print(out[["ra","dec","channel","R_arcsec","S","excess","SIMBAD_nearest","SIMBAD_sep"]].to_string())
open(os.path.join(OUT, "known_querylog.txt"), "w").write("\n".join(log) + "\n")
