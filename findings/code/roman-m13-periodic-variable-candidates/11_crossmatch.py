#!/usr/bin/env python
"""Step 11: is a candidate already known?  For every input position (CSV: name, ra, dec):

  local tables (downloaded with logged queries by 02_known_variables.py / 02c_extra_catalogues.py):
     Clement catalogue of variables in globular clusters (M13 file), VSX (VizieR B/vsx), GCVS,
     Gaia DR3 variability (ESA archive vari_* tables and VizieR I/358), SIMBAD (all objects within 0.75 deg),
     ATNF pulsars, ZTF periodic variables (Chen+ 2020), ATLAS variables (Heinze+ 2018), Kopacki+ 2003,
     PS1 RR Lyrae (Sesar+ 2017), Catalina (Drake+ 2014), Chandra CSC2, 4XMM-DR13
  live queries: SIMBAD cone (TAP), VizieR VSX cone, and the Skydex position index (rebuilt first).
Radii: 1.0 arcsec for optical catalogues with good astrometry (and SIMBAD), 2.0 arcsec for ground-based
variable lists (crowded cluster: every match within the radius is listed with its separation), X-ray: 1.5 arcsec.
Every path is first run on a known variable (positive control, V55 = V1580 Her unless stated).
A failed query is written as FAILED / not checked, never as "no match".
Transient Name Server: not checked (refuses scripted requests).

  11_crossmatch.py --list work/m13/results/candidates_positions.csv --out work/m13/results/xmatch
"""
import os, sys, io, time, argparse, datetime, subprocess
import numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(__file__))
from common import *

EXT = os.path.join(WORK, "ext")
HDR = {"User-Agent": "python-requests"}
SIMBAD_TAPS = ["https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"]
VIZ = ["https://vizier.idia.ac.za/viz-bin/asu-tsv", "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", "https://vizier.cds.unistra.fr/viz-bin/asu-tsv"]
LOG = []


def log(what, status):
    LOG.append(f"{datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\t{what}\t{status}")
    print(LOG[-1], flush=True)


def sep_arcsec(ra1, dec1, ra2, dec2):
    """Angular separation (arcsec), haversine."""
    r1, d1, r2, d2 = map(np.radians, (ra1, dec1, ra2, dec2))
    a = np.sin((d2 - d1) / 2) ** 2 + np.cos(d1) * np.cos(d2) * np.sin((r2 - r1) / 2) ** 2
    return np.degrees(2 * np.arcsin(np.sqrt(a))) * 3600


def to_deg(ra, dec):
    try:
        return np.asarray(ra, float), np.asarray(dec, float)
    except Exception:
        from astropy.coordinates import SkyCoord; import astropy.units as u
        c = SkyCoord(list(ra), list(dec), unit=(u.hourangle, u.deg)); return c.ra.deg, c.dec.deg


def local_tables():
    T = {}
    def add(name, path, racol, deccol, labcols, radius, pm=None):
        if not os.path.exists(path) or os.path.getsize(path) < 5: T[name] = None; return
        df = pd.read_csv(path, low_memory=False)
        if not len(df): T[name] = None; return
        ra, dec = to_deg(df[racol].values, df[deccol].values)
        if pm is not None:      # propagate Gaia 2016.0 positions to the Roman epoch
            dt = 2026.80 - 2016.0
            pra = pd.to_numeric(df[pm[0]], errors="coerce").fillna(0).values; pde = pd.to_numeric(df[pm[1]], errors="coerce").fillna(0).values
            ra = ra + pra * dt / 3.6e6 / np.cos(np.radians(dec)); dec = dec + pde * dt / 3.6e6
        lab = df[labcols].astype(str).agg(" ".join, axis=1).values
        T[name] = (ra, dec, lab, radius)
    k = os.path.join(EXT, "known_all.csv")
    if os.path.exists(k):
        ka = pd.read_csv(k)
        for src, rad in (("Clement", 2.0), ("VSX", 2.0), ("GaiaDR3", 1.0), ("SIMBAD", 1.0), ("ATNF", 1.5)):
            g = ka[ka.src == src]
            if len(g): T["known:" + src] = (g.ra.values, g.dec.values, (g.name.astype(str) + " " + g.type.astype(str) + " P=" + g.period_d.astype(str)).values, rad)
    add("SIMBAD any object (0.75 deg dump)", os.path.join(EXT, "simbad_field_0p75deg.csv"), "ra", "dec", ["main_id", "otype"], 1.0)
    add("VizieR VSX", os.path.join(EXT, "viz_vsx.csv"), "RAJ2000", "DEJ2000", ["Name", "Type", "Period"], 2.0)
    add("VizieR GCVS", os.path.join(EXT, "viz_gcvs.csv"), "RAJ2000", "DEJ2000", ["GCVS", "VarType"], 2.0)
    add("VizieR Gaia DR3 vclassre", os.path.join(EXT, "viz_gaia_vclassre.csv"), "RA_ICRS", "DE_ICRS", ["Source", "Class"], 1.0)
    add("VizieR Gaia DR3 varisum", os.path.join(EXT, "viz_gaia_varisum.csv"), "RA_ICRS", "DE_ICRS", ["Source"], 1.0)
    add("ZTF periodic (Chen+2020)", os.path.join(EXT, "viz_ztf_chen2020.csv"), "RAJ2000", "DEJ2000", ["ID", "Type", "Per"], 2.0)
    add("ATLAS variables (Heinze+2018)", os.path.join(EXT, "viz_atlas_heinze2018.csv"), "RAJ2000", "DEJ2000", ["ATOID"], 2.0)
    add("Kopacki+2003", os.path.join(EXT, "viz_kopacki2003.csv"), "RAJ2000", "DEJ2000", ["Saw", "Lud", "VType"], 2.0)
    add("PS1 RR Lyrae (Sesar+2017)", os.path.join(EXT, "viz_ps1_rrl_sesar2017.csv"), "RAJ2000", "DEJ2000", ["S3ab", "S3c", "Per"], 1.5)
    add("Catalina (Drake+2014)", os.path.join(EXT, "viz_catalina_drake2014.csv"), "RAJ2000", "DEJ2000", ["CRTS", "Cl", "Per"], 2.5)
    add("Chandra CSC2", os.path.join(EXT, "viz_csc2.csv"), "RAICRS", "DEICRS", ["2CXO"], 1.5)
    add("4XMM-DR13", os.path.join(EXT, "viz_4xmm_dr13.csv"), "RA_ICRS", "DE_ICRS", ["4XMM"], 3.0)
    return T


def match_local(T, ra, dec):
    out = {}
    for name, t in T.items():
        if t is None: out[name] = "not available (table empty or not downloaded)"; continue
        tra, tdec, lab, rad = t
        s = sep_arcsec(ra, dec, tra, tdec); j = np.where(s <= rad)[0]
        out[name] = "; ".join(f"{lab[i]} ({s[i]:.2f}\")" for i in j[np.argsort(s[j])]) if len(j) else f"none within {rad:g}\""
    return out


def simbad_cone(ra, dec, rad_arcsec):
    q = (f"SELECT main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.7f}, {dec:.7f}, {rad_arcsec / 3600:.7f})) = 1")
    last = "FAILED"
    for url in SIMBAD_TAPS:
        for a in range(2):
            try:
                r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=HDR, timeout=60)
                if r.status_code == 200 and not r.text.lstrip().startswith("<"):
                    df = pd.read_csv(io.StringIO(r.text))
                    if not len(df): return f"none within {rad_arcsec:g}\""
                    s = sep_arcsec(ra, dec, df.ra.values, df.dec.values)
                    return "; ".join(f"{m} [{o}] ({x:.2f}\")" for m, o, x in sorted(zip(df.main_id, df.otype, s), key=lambda z: z[2]))
                last = f"FAILED: HTTP {r.status_code}"
            except Exception as e:      # noqa
                last = f"FAILED: {e!r}"[:120]
            time.sleep(2)
    return last


def vsx_cone(ra, dec, rad_arcsec):
    last = "FAILED"
    for base in VIZ:
        try:
            r = requests.get(base, params={"-source": "B/vsx/vsx", "-c": f"{ra:.6f} {dec:+.6f}", "-c.rs": f"{rad_arcsec:g}", "-out": "OID,Name,Type,Period,RAJ2000,DEJ2000", "-out.max": "50"}, headers=HDR, timeout=60)
            if r.status_code != 200: last = f"FAILED: HTTP {r.status_code} at {base.split('/')[2]}"; continue
            lines = [l for l in r.text.splitlines() if l and not l.startswith("#")]
            if len(lines) < 3: return f"none within {rad_arcsec:g}\""
            return "; ".join(" ".join(x.strip() for x in l.split("\t")[1:4]) for l in lines[3:])
        except Exception as e:      # noqa
            last = f"FAILED: {e!r}"[:120]
    return last


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--list", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--no-live", action="store_true"); a = ap.parse_args()
    L = pd.read_csv(a.list)
    T = local_tables()
    # ---- positive controls: V55 (Skydex / VSX / Clement / SIMBAD), a Gaia variable, a ZTF/ATLAS/X-ray row each
    V55 = (250.452012, 36.437174)
    c = match_local(T, *V55)
    for k in ("known:Clement", "known:VSX", "VizieR VSX", "SIMBAD any object (0.75 deg dump)", "VizieR GCVS"):
        log(f"positive control (V55) local {k}", ("PASSED: " + c.get(k, "")) if k in c and not c[k].startswith("none") and not c[k].startswith("not available") else "FAILED: " + str(c.get(k)))
    for k, t in T.items():
        if t is None or k in ("known:Clement", "known:VSX", "VizieR VSX", "SIMBAD any object (0.75 deg dump)", "VizieR GCVS"): continue
        i = len(t[0]) // 2; cc = match_local({k: t}, t[0][i], t[1][i])[k]
        log(f"positive control (own row {i}) local {k}", "PASSED" if not cc.startswith("none") else "FAILED")
    live_ok = {}
    if not a.no_live:
        s = simbad_cone(*V55, 2.0); live_ok["simbad"] = "V1580" in s or "V55" in s or "Her" in s; log("positive control (V55) live SIMBAD cone 2 arcsec", ("PASSED: " if live_ok["simbad"] else "FAILED: ") + s[:200])
        s = vsx_cone(*V55, 2.0); live_ok["vsx"] = "1580" in s; log("positive control (V55) live VizieR VSX cone 2 arcsec", ("PASSED: " if live_ok["vsx"] else "FAILED: ") + s[:200])
    # ---- Skydex index
    sky = {}
    try:
        r = subprocess.run([".venv/bin/python", "code/skydex/build_index.py"], capture_output=True, text=True, timeout=600, cwd=ROOT)
        log("Skydex index rebuilt", (r.stdout.strip().splitlines() or ["?"])[-1][:150])
        tmp = a.out + "_skydex_in.csv"; L[["name", "ra", "dec"]].to_csv(tmp, index=False)
        r = subprocess.run([".venv/bin/python", "code/skydex/match.py", "--csv", tmp, "5"], capture_output=True, text=True, timeout=600, cwd=ROOT)
        open(a.out + "_skydex.txt", "w").write(r.stdout + r.stderr)
        log("Skydex match.py --csv (5 arcsec)", (r.stdout.strip().splitlines() or ["?"])[1][:150] if len(r.stdout.strip().splitlines()) > 1 else r.stdout[:150])
        r2 = subprocess.run([".venv/bin/python", "code/skydex/match.py", f"{V55[0]}", f"{V55[1]}", "5"], capture_output=True, text=True, timeout=600, cwd=ROOT)
        log("positive control (V55) Skydex match.py", "PASSED" if "roman-m13-v55-period-correction" in r2.stdout else "FAILED: " + r2.stdout[:150])
    except Exception as e:      # noqa
        log("Skydex", f"FAILED: {e!r}"[:200])
    rows = []
    for r in L.itertuples():
        row = dict(name=r.name, ra=r.ra, dec=r.dec); row.update(match_local(T, r.ra, r.dec))
        if not a.no_live:
            row["live SIMBAD cone 2 arcsec"] = simbad_cone(r.ra, r.dec, 2.0); row["live VizieR VSX cone 2 arcsec"] = vsx_cone(r.ra, r.dec, 2.0); time.sleep(0.3)
        row["TNS"] = "not checked (refuses scripted requests)"
        rows.append(row)
    X = pd.DataFrame(rows)
    def any_var(row):
        ks = [k for k in X.columns if k.startswith("known:") or k in ("VizieR VSX", "VizieR GCVS", "VizieR Gaia DR3 vclassre", "ZTF periodic (Chen+2020)", "ATLAS variables (Heinze+2018)", "Kopacki+2003",
                                                                    "PS1 RR Lyrae (Sesar+2017)", "Catalina (Drake+2014)", "live VizieR VSX cone 2 arcsec")]
        return any(isinstance(row[k], str) and not row[k].startswith("none") and not row[k].startswith("not available") and not row[k].startswith("FAILED") for k in ks)
    X["in_a_variable_catalogue"] = X.apply(any_var, axis=1)
    X.to_csv(a.out + ".csv", index=False)
    open(a.out + "_querylog.txt", "w").write("\n".join(LOG) + "\n")
    print(X[["name", "in_a_variable_catalogue"]].to_string())
