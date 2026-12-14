import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import io, time, subprocess
import numpy as np, pandas as pd, requests

OUT = "work/muse_eclipticorphan"
DISP = f"{OUT}/disp"; os.makedirs(DISP, exist_ok=True)
log = open(f"{OUT}/cones_log.txt", "w")
def logmsg(s):
    print(s, flush=True); log.write(str(s) + "\n"); log.flush()
logmsg(f"start {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}")

F = pd.read_csv(f"{OUT}/finalists.csv")
logmsg(f"finalists={len(F)}")

# --- Skydex match.py (existing index, not rebuilt)
sky_csv = f"{OUT}/skydex_matches.csv"
cmd = [".venv/bin/python", "code/skydex/match.py", "--csv", f"{OUT}/finalists.csv",
       "--ra-col", "ra", "--dec-col", "dec", "--id-col", "rid", "--radius", "10", "--out", sky_csv]
logmsg("SKYDEX CMD " + " ".join(cmd))
sky = {}
try:
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    logmsg(f"skydex exit={res.returncode} stdout={res.stdout[-1500:]!r} stderr={res.stderr[-800:]!r}")
    open(f"{DISP}/skydex_stdout.txt", "w").write(res.stdout + "\nSTDERR\n" + res.stderr)
except Exception as e:
    logmsg(f"skydex FAILED {e!r}")
if os.path.exists(sky_csv):
    try:
        SK = pd.read_csv(sky_csv)
        logmsg(f"skydex rows={len(SK)} cols={list(SK.columns)}")
        SK.to_csv(f"{DISP}/skydex_raw.csv", index=False)
        idcol = [c for c in SK.columns if c.lower() in ("rid", "id") or "query" in c.lower()]
        idcol = idcol[0] if idcol else [c for c in SK.columns if "id" in c.lower()][0]
        sepcol = [c for c in SK.columns if "sep" in c.lower() or "dist" in c.lower()]
        findcol = [c for c in SK.columns if "finding" in c.lower()]
        for _, r in SK.iterrows():
            try: rid = int(float(r[idcol]))
            except Exception: continue
            sep = float(r[sepcol[0]]) if sepcol else np.nan
            if rid not in sky or sep < sky[rid][0]:
                sky[rid] = (sep, str(r[findcol[0]]) if findcol else str(r.to_dict()))
    except Exception as e:
        logmsg(f"skydex parse failed {e!r}")

# --- SIMBAD TAP cones, canary first (Sirius field; sibling pattern)
TAP = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
HDR = {"User-Agent": "sky-eclipticorphan/1.0 read-only TAP"}
def simtap(name, ra, dec, radius_arcsec=10.0, tries=2):
    cf = f"{DISP}/{name}.csv"
    if os.path.exists(cf):
        try: return pd.read_csv(cf)
        except Exception: pass
    rad = radius_arcsec / 3600.0
    adql = (f"SELECT main_id, otype, ra, dec, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{float(ra):.6f},{float(dec):.6f}))*3600 AS sep_arcsec "
            f"FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{float(ra):.6f},{float(dec):.6f},{rad:.6f})) ORDER BY sep_arcsec")
    open(f"{DISP}/{name}.adql.txt", "w").write(adql + "\n")
    for a in range(tries):
        try:
            r = requests.post(TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=adql), headers=HDR, timeout=90)
            logmsg(f"{name} HTTP {r.status_code}")
            if r.status_code != 200 or r.text.lstrip().startswith("<"):
                time.sleep(3); continue
            df = pd.read_csv(io.StringIO(r.text)); df.to_csv(cf, index=False)
            return df
        except Exception as e:
            logmsg(f"{name} FAILED {e!r}"); time.sleep(3 + 3 * a)
    return None

can = simtap("simbad_canary_sirius", 101.287, -16.716, 10)
canok = can is not None and len(can) >= 1 and can.main_id.astype(str).str.contains("Sirius|alf CMa", regex=True).any()
logmsg(f"SIMBAD CANARY Sirius pass={canok} n={None if can is None else len(can)} ids={[] if can is None else can.main_id.tolist()[:3]}")
if not canok:
    can2 = simtap("simbad_canary_algol", 46.196, 40.956, 10)
    canok = can2 is not None and len(can2) >= 1
    logmsg(f"SIMBAD CANARY2 Algol-field pass={canok}")

# --- NED attempt (canary on Sirius; recorded NOT CHECKED on failure)
NED_BASE = "https://ned.ipac.caltech.edu"
ned_ok = False
try:
    r = requests.get(NED_BASE + "/", headers=HDR, timeout=30)
    logmsg(f"NED root HTTP {r.status_code} len={len(r.text)}")
    ned_ok = (r.status_code == 200)
except Exception as e:
    logmsg(f"NED root FAILED {e!r}")

rows = []
for _, r in F.iterrows():
    rid = int(r.rid)
    sim_verdict = "NOT CHECKED (SIMBAD canary failed)"
    sim_sep = np.nan; sim_name = ""
    if canok:
        df = simtap(f"simbad_rid{rid}", float(r.ra), float(r.dec), 10)
        if df is None:
            sim_verdict = "NOT CHECKED (SIMBAD query failed)"
        elif len(df) == 0:
            sim_verdict = "no SIMBAD within 10as"
        else:
            s0 = df.sort_values("sep_arcsec").iloc[0]
            sim_sep = float(s0.sep_arcsec); sim_name = str(s0.main_id)
            sim_verdict = f"nearest {s0.main_id} ({s0.otype}) sep {sim_sep:.2f}as"
    sky_sep, sky_find = (sky.get(rid, (np.nan, "")))
    ned_verdict = "NOT CHECKED (NED probe failed 2026-12-13)" if not ned_ok else "NOT CHECKED (NED cone not run: root probe only, no cone endpoint used)"
    rows.append(dict(field=str(r.field), rid=rid, ra=float(r.ra), dec=float(r.dec),
                     simbad_verdict=sim_verdict, simbad_sep=sim_sep, simbad_name=sim_name,
                     skydex_sep=float(sky_sep) if sky_sep == sky_sep else np.nan,
                     skydex_finding=sky_find, skydex_hit5=bool(np.isfinite(sky_sep) and sky_sep <= 5.0),
                     skydex_hit2=bool(np.isfinite(sky_sep) and sky_sep <= 2.0), ned_verdict=ned_verdict))
    logmsg(f"rid{rid}: simbad={sim_verdict} skydex_sep={sky_sep}")

D = pd.DataFrame(rows)
D.to_csv(f"{OUT}/disposition.csv", index=False)
logmsg(f"CONES DONE simbad_le2={int((D.simbad_sep<=2.0).sum())} skydex_le5={int(D.skydex_hit5.sum())} ned_ok={ned_ok}")
print(D.to_string())
