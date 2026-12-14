import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Fresh SIMBAD + NED TAP cones (30as query, 10as identity radius, frozen in
# RULES) and Skydex match.py cones for pixel PASS finalists; canaries first.
import io, time, datetime, subprocess, sys, numpy as np, pandas as pd, requests, pathlib
OUT = pathlib.Path("work/muse_gaiadr41007apclass"); (OUT / "cones").mkdir(parents=True, exist_ok=True)
HDR = {"User-Agent": "sky-gaiadr41007apclass/1.0"}
Q = chr(39); LOG = open(OUT / "cones_log.txt", "a")
def lm(m):
    s = "[" + datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") + "] " + m
    print(s, flush=True); LOG.write(s + "\n"); LOG.flush()
def tap(name, adql, url, tries=2, timeout=180):
    (OUT / "cones" / f"{name}.adql.txt").write_text(adql + "\n")
    last = "not attempted"
    for a in range(tries):
        try:
            r = requests.post(url, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql}, headers=HDR, timeout=timeout)
            if r.status_code != 200 or r.text.lstrip().startswith("<"):
                last = f"HTTP {r.status_code} head={r.text[:160]!r}"; lm(f"{name} att{a+1} {last}"); time.sleep(3); continue
            df = pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()
            df.to_csv(OUT / "cones" / f"{name}.csv", index=False); lm(f"{name} OK n={len(df)}"); return df
        except Exception as e:
            last = f"{type(e).__name__}: {e}"; lm(f"{name} att{a+1} FAIL {last}"); time.sleep(3)
    lm(f"{name} UNAVAILABLE :: {last}"); return None
def sep_as(ra1, dec1, ra2, dec2):
    ra1, dec1, ra2, dec2 = [np.radians(x) for x in (ra1, dec1, ra2, dec2)]
    c = np.sin(dec1) * np.sin(dec2) + np.cos(dec1) * np.cos(dec2) * np.cos(ra1 - ra2)
    return float(np.degrees(np.arccos(np.clip(c, -1, 1))) * 3600)
def sim_cone(name, ra, dec, rad_as, url):
    return tap(name, "SELECT TOP 10 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT(%sICRS%s, ra, dec), CIRCLE(%sICRS%s, %.6f, %.6f, %.6f)) = 1" % (Q, Q, Q, Q, ra, dec, rad_as / 3600), url)
def ned_cone(name, ra, dec):
    return tap(name, "SELECT TOP 10 prefname, ra, dec, prefphytype, z FROM NEDTAP.objdir WHERE CONTAINS(POINT(%sJ2000%s, ra, dec), CIRCLE(%sJ2000%s, %.6f, %.6f, %.6f)) = 1" % (Q, Q, Q, Q, ra, dec, 30.0/3600), NED)
SIMS = ["https://simbad.harvard.edu/simbad/sim-tap/sync", "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"]
NED = "https://ned.ipac.caltech.edu/tap/sync"
sim_url = None
for u in SIMS:
    d = sim_cone("simbad_canary", 187.7749, 2.3052, 30.0, u)
    if d is not None and len(d) > 0: sim_url = u; break
lm(f"SIMBAD CANARY (3C273 cone) pass={sim_url is not None} url={sim_url}")
nd = tap("ned_canary", "SELECT TOP 5 prefname, ra, dec FROM NEDTAP.objdir WHERE CONTAINS(POINT(%sJ2000%s, ra, dec), CIRCLE(%sJ2000%s, 50.673800, -37.208200, 0.010000)) = 1" % (Q, Q, Q, Q), NED)
ned_ok = bool(nd is not None and len(nd) > 0 and nd.prefname.astype(str).str.contains("NGC 1316").any())
lm(f"NED CANARY pass={ned_ok}")
try:
    F = pd.read_csv(OUT / "pixel_verdicts.csv", dtype={"gaia_source_id": str})
    F = F[F.pixel_pass == True].copy()  # noqa: E712
except Exception:
    F = pd.DataFrame(columns=["gaia_source_id","ra","dec"])
lm(f"pixel PASS finalists for fresh cones: {len(F)}")
rows = []
for _, r in F.iterrows():
    sid = str(r.gaia_source_id); ra = float(r.ra); dec = float(r.dec)
    if sim_url:
        sdf = sim_cone(f"simbad_{sid}", ra, dec, 30.0, sim_url)
        if sdf is None: sv = "NOT_CHECKED (SIMBAD query failed)"; sn = None; smin = np.nan; snearest = ""
        else:
            sn = len(sdf)
            if sn:
                sdf = sdf.assign(sep=[sep_as(ra, dec, x, y) for x, y in zip(sdf.ra, sdf.dec)]).sort_values("sep")
                smin = float(sdf.sep.iloc[0]); snearest = f"{sdf.main_id.iloc[0]} ({sdf.otype.iloc[0]})"
                sv = "HIT<=10as: " + "; ".join(f"{m}({o},{s:.1f}as)" for m, o, s in zip(sdf.main_id, sdf.otype, sdf.sep))
            else: sv = "pass (no SIMBAD<30as)"; smin = np.inf; snearest = ""
    else: sv = "NOT_CHECKED (SIMBAD canary failed)"; sn = None; smin = np.nan; snearest = ""
    if ned_ok:
        ndf = ned_cone(f"ned_{sid}", ra, dec)
        if ndf is None: nv = "NOT_CHECKED (NED query failed)"; nn = None; nmin = np.nan
        else:
            nn = len(ndf)
            if nn:
                ndf = ndf.assign(sep=[sep_as(ra, dec, x, y) for x, y in zip(ndf.ra, ndf.dec)]).sort_values("sep")
                nmin = float(ndf.sep.iloc[0])
                nv = "HIT<=10as: " + "; ".join(f"{m}({t},{s:.1f}as)" for m, t, s in zip(ndf.prefname, ndf.prefphytype, ndf.sep))
            else: nv = "pass (no NED<30as)"; nmin = np.inf
    else: nv = "NOT_CHECKED (NED canary failed)"; nn = None; nmin = np.nan
    sky_out, sky_rc = "", None
    try:
        cp = subprocess.run([sys.executable, "code/skydex/match.py", f"{ra:.6f}", f"{dec:.6f}", "2"], capture_output=True, text=True, timeout=120)
        sky_out = (cp.stdout + cp.stderr).strip()[:2000]; sky_rc = cp.returncode
    except Exception as e:
        sky_out = f"match.py failed: {e!r}"
    (OUT / "cones" / f"skydex_{sid}.txt").write_text(sky_out + "\n")
    rows.append(dict(gaia_source_id=sid, simbad_n=sn, simbad_minsep=smin, simbad_nearest=snearest,
                     simbad_verdict=sv, ned_n=nn, ned_minsep=nmin, ned_verdict=nv,
                     skydex_rc=sky_rc, skydex_out=sky_out[:300]))
    lm(f"{sid} SIMBAD[{smin}] {sv} | NED[{nmin}] {nv} | skydex rc={sky_rc}: {sky_out[:120]!r}")
    time.sleep(0.4)
pd.DataFrame(rows).to_csv(OUT / "cone_disposition.csv", index=False)
lm("CONES DONE")
