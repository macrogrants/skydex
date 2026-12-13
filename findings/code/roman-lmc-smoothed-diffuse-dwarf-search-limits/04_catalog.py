import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
"""Catalogue checks for Tier-1 D finalists (RULES.md): Skydex match.py,
SIMBAD Harvard TAP cones (must-return N132D control first), dedupe vs
muse_lmcclusters/muse_oldclusters merged tables (read-only), and the
SIMBAD-cluster positive-control recovery count."""
import sys, json, math, time, subprocess
sys.path.insert(0, "code/muse_lmcsmooth")
import numpy as np, pandas as pd, requests

OUT = "work/muse_lmcsmooth"
UA = {"User-Agent": "muse-lmcsmooth-search/1.0 (public-data research)"}
TAP = "https://simbad.harvard.edu/simbad/sim-tap/sync"

def tap(query, timeout=120):
    r = requests.get(TAP, params={"query": query, "format": "csv", "LANG": "ADQL", "REQUEST": "doQuery"},
                     headers=UA, timeout=timeout)
    r.raise_for_status()
    lines = [l for l in r.text.strip().splitlines() if l.strip()]
    if len(lines) < 2:
        return []
    hdr = [h.strip().strip('"') for h in lines[0].split(",")]
    out = []
    for l in lines[1:]:
        vals = [v.strip().strip('"') for v in l.split(",")]
        out.append(dict(zip(hdr, vals)))
    return out

TYPES = "(otype='SNR' OR otype='PN' OR otype='HII' OR otype='Cl*' OR otype='OpC' OR otype='GlC' OR otype='MoC' OR otype='Em*')"
def cone(ra, dec, rad_as):
    q = ("SELECT TOP 200 main_id, ra, dec, otype FROM basic "
         f"WHERE {TYPES} AND 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {rad_as/3600.0}))")
    return tap(q)

def sep_as(ra1, dec1, ra2, dec2):
    return float(np.hypot((ra1 - ra2) * np.cos(np.radians(dec1)), dec1 - dec2) * 3600)

surv = pd.read_csv(f"{OUT}/survivors.csv")
fin = surv[surv.class_tier1 == "D"].copy().reset_index(drop=True)
print(f"Tier-1 D finalists: {len(fin)}")
log = {"date_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "n_finalists": int(len(fin))}

# --- Skydex (existing index via match.py; no rebuild) ---
sky = pd.DataFrame()
if len(fin):
    fin[["ra", "dec", "pid"]].to_csv(f"{OUT}/finalists_ra_dec.csv", index=False)
    cmd = [".venv/bin/python", "code/skydex/match.py", "--csv", f"{OUT}/finalists_ra_dec.csv",
           "--ra-col", "ra", "--dec-col", "dec", "--id-col", "pid", "--radius", "60",
           "--out", f"{OUT}/skydex_matches.csv"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    open(f"{OUT}/skydex_match_log.txt", "w").write(r.stdout[-4000:] + "\nSTDERR\n" + r.stderr[-2000:])
    print("match.py rc", r.returncode)
    try:
        sky = pd.read_csv(f"{OUT}/skydex_matches.csv")
    except Exception as e:
        print("skydex csv read fail", e)
log["skydex_rows"] = int(len(sky))

# --- SIMBAD control first ---
simbad_ok = False
try:
    ctrl = cone(81.2567, -69.6447, 60.0)
    log["control_N132D_ra81.2567_dec-69.6447_r60"] = ctrl[:5]
    print("CONTROL N132D rows:", len(ctrl), ctrl[:2])
    simbad_ok = len(ctrl) > 0
except Exception as e:
    log["control_error"] = repr(e)
    print("CONTROL FAILED:", repr(e))
log["simbad_control_pass"] = bool(simbad_ok)

# --- dedupe tables (read-only) ---
lc = pd.read_csv("work/muse_lmcclusters/candidates_merged.csv")
oc = pd.read_csv("work/muse_oldclusters/candidates_merged.csv")
log["lmcclusters_rows"] = int(len(lc)); log["oldclusters_rows"] = int(len(oc))

rows = []
for _, r in fin.iterrows():
    rec = dict(pid=r.pid, cell=r.cell, ra=r.ra, dec=r.dec, skydex_note="", simbad_note="NOT_CHECKED")
    # skydex nearest
    if len(sky):
        # match.py --csv output columns: query, sep_arcsec, finding_id, ...
        sub = sky.copy()
        idcol = "query" if "query" in sub.columns else ("pid" if "pid" in sub.columns else None)
        if idcol:
            sub = sub[sub[idcol] == r.pid]
        if len(sub):
            scol = "sep_arcsec" if "sep_arcsec" in sub.columns else ("sep" if "sep" in sub.columns else None)
            if scol:
                j = sub[scol].astype(float).idxmin()
                rec["skydex_nearest_sep_as"] = float(sub.loc[j, scol])
                rec["skydex_nearest"] = str(sub.loc[j].get("finding_id", sub.loc[j].get("entry", "")))[:120]
            rec["skydex_note"] = f"{len(sub)} rows within 60as"
    # simbad cone 60as
    if simbad_ok:
        try:
            ms = cone(float(r.ra), float(r.dec), 60.0)
            scored = []
            for m in ms:
                try:
                    s = sep_as(float(r.ra), float(r.dec), float(m["ra"]), float(m["dec"]))
                except Exception:
                    continue
                scored.append((s, m.get("main_id", ""), m.get("otype", "")))
            scored.sort()
            if scored:
                rec["simbad_nearest"] = scored[0][1]; rec["simbad_nearest_type"] = scored[0][2]
                rec["simbad_nearest_sep_as"] = round(scored[0][0], 1)
                rec["simbad_note"] = "; ".join(f"{n}({t},{s:.0f}as)" for s, n, t in scored[:4])
                rec["simbad_known60"] = True
            else:
                rec["simbad_note"] = "no cluster/nebula/SNR/PN/HII rows within 60as"
                rec["simbad_known60"] = False
        except Exception as e:
            rec["simbad_note"] = f"QUERY_FAILED {e!r}"
            rec["simbad_known60"] = np.nan
        time.sleep(0.2)
    # dedupe vs point-source searches (60as)
    for name, tab in [("lmcclusters", lc), ("oldclusters", oc)]:
        seps = np.hypot((tab.ra.values - r.ra) * np.cos(np.radians(r.dec)), tab.dec.values - r.dec) * 3600
        j = int(np.argmin(seps))
        rec[f"{name}_nearest_sep_as"] = round(float(seps[j]), 1)
        rec[f"{name}_nearest_label"] = str(tab.label.values[j]) if "label" in tab else ""
        rec[f"{name}_dup60"] = bool(seps[j] < 60)
    rows.append(rec)

fin_checks = pd.DataFrame(rows)
fin_checks.to_csv(f"{OUT}/finalists_catalog.csv", index=False)
json.dump(log, open(f"{OUT}/catalog_log.json", "w"), indent=1)
print(fin_checks.to_string() if len(fin_checks) else "no finalists")
print(json.dumps({k: v for k, v in log.items() if k != "control_N132D_ra81.2567_dec-69.6447_r60"}, indent=1))

# --- positive controls: SIMBAD clusters (existing cone list, read-only) ---
try:
    cl = pd.read_csv("work/muse_lmcclusters/simbad_clusters_cone.csv")
    inv = pd.read_csv(f"{OUT}/tiles_inventory.csv"); inv = inv[inv.included]
    hits = []
    surv_ra = surv.ra.values if len(surv) else np.array([])
    surv_dec = surv.dec.values if len(surv) else np.array([])
    for _, c in cl.iterrows():
        # inside any included tile (approx half-cell box on centre)
        dra = (inv.ra_c.values - c.ra) * np.cos(np.radians(c.dec)); ddec = inv.dec_c.values - c.dec
        if not np.any((np.abs(dra) < 0.045) & (np.abs(ddec) < 0.045)):
            continue
        ds = np.hypot((surv_ra - c.ra) * np.cos(np.radians(c.dec)), surv_dec - c.dec) * 3600 if len(surv) else np.array([])
        hits.append(dict(main_id=c.main_id, ra=c.ra, dec=c.dec, otype=c.otype,
                         survivor_within60=bool(len(ds) and ds.min() < 60),
                         nearest_survivor_as=float(ds.min()) if len(ds) else np.nan))
    pc = pd.DataFrame(hits)
    pc.to_csv(f"{OUT}/positive_controls.csv", index=False)
    print(f"positive controls: {len(pc)} clusters in footprint approx, survivor<60as: {int(pc.survivor_within60.sum()) if len(pc) else 0}")
except Exception as e:
    print("positive control fail", repr(e))
