"""Novelty lookups for vetted pairs, each with a positive control in the same session. A failed lookup (exception,
server error page, or an EMPTY reply) is recorded as 'FAILED', never as 'no match'.
 - SIMBAD (CfA TAP): objects within 3" of the object's motion track 1990-2027 (control: GD 165B).
 - WDS (VizieR B/wds/wds, CfA): 60" cone at the host's J2000 position; control 61 Cyg (316.75, +38.75) run
   immediately before EACH cone; a cone counts only if its control returned 61 Cyg.
 - El-Badry+2021 (J/MNRAS/506/2269/catalog): rows with Source1 or Source2 = host / companion DR3 id
   (control: a known pair 4282339100022417152).
 - Kervella+2022 (J/A+A/657/A7/tablea3, wide-pair table): 120" cone at the host (control: 61 Cyg).
 - UltracoolSheet v2.1.0 main + in-progress (local CSV copies ucs_main.csv / ucs_inprogress.csv in $UCS_DIR): nearest entry to the companion.
usage: python3 novelty.py objs.csv out.json   (objs.csv: tag,host_dr3,comp_dr3,host_ra,host_dec,host_pmra,host_pmdec,comp_ra,comp_dec,comp_pmra,comp_pmdec,sep)"""
import sys, io, os, json, math, time, urllib.request, urllib.parse
import numpy as np, pandas as pd
UA = {"User-Agent": "skydex-client"}
VZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?"
SIM = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
def get(url, data=None, timeout=90):
    d = urllib.parse.urlencode(data).encode() if data else None
    try: return urllib.request.urlopen(urllib.request.Request(url, data=d, headers=UA), timeout=timeout).read().decode()
    except Exception as e: return None
def vz(params):
    for k in range(3):
        t = get(VZ + urllib.parse.urlencode(params))
        if t and ("#INFO" in t or "#RESOURCE" in t) and not any(s in t for s in ("STDB_ERR", "no connection", "connect error", "Error=")):
            rows = [l for l in t.splitlines() if l and not l.startswith("#")]
            return rows[3:] if len(rows) >= 3 else []
        time.sleep(8)
    return None
def wds_ctrl():
    r = vz({"-source": "B/wds/wds", "-c": "316.75 +38.75", "-c.rs": 120, "-out": "WDS,Disc,Comp,sep2"})
    return r is not None and any("STF2758" in x or "21069+3845" in x for x in r)
def simbad_track(ra, dec, pmra, pmdec, t0=2017.5):
    rad = 3 + 40 * math.hypot(pmra, pmdec) / 1000
    t = get(SIM, dict(REQUEST="doQuery", LANG="ADQL", FORMAT="tsv", QUERY="select b.main_id,b.ra,b.dec,b.otype,b.sp_type,b.nbref from basic b where contains(point('ICRS',b.ra,b.dec),circle('ICRS',%.7f,%.7f,%.6f))=1" % (ra, dec, rad / 3600)))
    if not t or not t.startswith("main_id"): return "FAILED"
    df = pd.read_csv(io.StringIO(t), sep="\t"); hits = []; cd = math.cos(math.radians(dec))
    for x in df.itertuples():
        try: xr, xd = float(x.ra), float(x.dec)
        except (ValueError, TypeError): continue
        best = min(math.hypot((xr - (ra + pmra * (ep - t0) / 3.6e6 / cd)) * cd, xd - (dec + pmdec * (ep - t0) / 3.6e6)) * 3600 for ep in np.arange(1990, 2027.6, 0.25))
        if best <= 3: hits.append(f'{x.main_id} [{x.otype} {x.sp_type}, {x.nbref} refs] {best:.1f}"')
    return "; ".join(hits) if hits else "none"
def j2000(ra, dec, pmra, pmdec, t0=2017.5):
    return ra - pmra * (t0 - 2000) / 3.6e6 / math.cos(math.radians(dec)), dec - pmdec * (t0 - 2000) / 3.6e6
U = pd.concat([pd.read_csv(os.path.join(os.environ.get("UCS_DIR", "."), f), low_memory=False, usecols=["name", "ra_j2000_formula", "dec_j2000_formula"]) for f in ("ucs_main.csv", "ucs_inprogress.csv")])
U = U[pd.to_numeric(U.ra_j2000_formula, errors="coerce").notna()]
ura, udec = U.ra_j2000_formula.astype(float).values, U.dec_j2000_formula.astype(float).values
def ucs_nearest(ra, dec):
    d = np.degrees(np.arccos(np.clip(np.sin(np.radians(dec)) * np.sin(np.radians(udec)) + np.cos(np.radians(dec)) * np.cos(np.radians(udec)) * np.cos(np.radians(ura - ra)), -1, 1))) * 3600
    i = int(np.argmin(d)); return f"{U.name.iloc[i]} at {d[i]:.1f}\""
out = {"session": time.strftime("%Y-%m-%d %H:%M %Z")}
out["control_simbad_GD165B"] = simbad_track(216.162895 + -218.2 * 17.5 / 3.6e6 / math.cos(math.radians(9.286)), 9.286232 + -126.0 * 17.5 / 3.6e6, -218.2, -126.0)  # SIMBAD J2000 position moved to 2017.5
eb = vz({"-source": "J/MNRAS/506/2269/catalog", "Source1": "4282339100022417152", "-out": "Source1,Source2,sepAU,R"})
out["control_elbadry"] = "FAILED" if eb is None else f"{len(eb)} rows"
out["control_ucs_GD165B"] = ucs_nearest(216.1629, 9.2863)
objs = pd.read_csv(sys.argv[1]); res = []
for r in objs.itertuples():
    o = dict(tag=r.tag)
    o["simbad_comp"] = simbad_track(r.comp_ra, r.comp_dec, r.comp_pmra, r.comp_pmdec)
    o["simbad_host"] = simbad_track(r.host_ra, r.host_dec, r.host_pmra, r.host_pmdec)
    a, d = j2000(r.host_ra, r.host_dec, r.host_pmra, r.host_pmdec)
    c_ok = wds_ctrl()
    w = vz({"-source": "B/wds/wds", "-c": f"{a:.5f} {d:+.5f}", "-c.rs": 60, "-out": "WDS,Disc,Comp,Obs2,pa2,sep2,mag1,mag2"}) if c_ok else None
    o["wds_control_61Cyg"] = c_ok
    o["wds60"] = "FAILED (control not returned)" if not c_ok else ("FAILED" if w is None else (" | ".join(" ".join(y.strip() for y in x.split("\t")) for x in w) or "none"))
    hits = []
    for col in ("Source1", "Source2"):
        for sid in {str(r.host_dr3), str(r.comp_dr3)}:
            if sid in ("nan", "", "0"): continue
            q = vz({"-source": "J/MNRAS/506/2269/catalog", col: sid, "-out": "Source1,Source2,sepAU,R,BinType"})
            hits.append("FAILED" if q is None else "; ".join(" ".join(y.strip() for y in x.split("\t")) for x in q))
    o["elbadry"] = " | ".join(h for h in hits if h) or "none"
    c_ok2 = wds_ctrl()
    k = vz({"-source": "J/A+A/657/A7/tablea3", "-c": f"{a:.5f} {d:+.5f}", "-c.rs": 120}) if c_ok2 else None
    o["kervella_a3_120"] = "FAILED" if k is None else (f"{len(k)} rows: " + " | ".join(x[:160] for x in k) if k else "none")
    o["ucs_nearest_comp"] = ucs_nearest(*j2000(r.comp_ra, r.comp_dec, r.comp_pmra, r.comp_pmdec))
    res.append(o); print(json.dumps(o), flush=True); time.sleep(1)
out["objects"] = res
json.dump(out, open(sys.argv[2], "w"), indent=1)
print({k: v for k, v in out.items() if k != "objects"})
