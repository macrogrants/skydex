#!/usr/bin/env python
"""Known-object checks for a list of positions (read-only public queries, generic client name, positions only).

  12_catalogs.py <csv with id,ra,dec> <out prefix> [--radius 3] [--control NAME:RA:DEC ...]

Catalogues: SIMBAD (TAP cone), AAVSO VSX (VizieR B/vsx/vsx), Gaia DR3 variability (gaia_source flag +
vari_classifier_result + vari_eclipsing_binary), NASA Exoplanet Archive (confirmed planets, TOIs; box query),
and for the LMC the local OGLE table is checked elsewhere (10_known.py).  Each query path is first run on the
control objects given with --control (known variables of the same field): a path whose control fails is
recorded as NOT CHECKED for every position, never as "no match".  Every query is logged with UTC time and status.
"""
import os, sys, io, time, argparse
import numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "m13"))
import vizier as vz

GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
NEA_TAP = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
SIMBAD_URL = vz.SIMBAD_TAP             # CDS; --simbad-mirror switches to the CfA mirror of the same service
LOG = []


def log(src, obj, status, n, detail=""):
    LOG.append(dict(utc=vz.now(), source=src, object=obj, status=status, n_rows=n, detail=detail))


def simbad(ra, dec, rad):
    q = (f"SELECT main_id, otype, ra, dec FROM basic WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {rad / 3600:.6f}))")
    return vz.tap(SIMBAD_URL, q, timeout=60, retries=1)


def vsx(ra, dec, rad):
    return vz.viz_cone("B/vsx/vsx", ra, dec, rad / 3600.0, cols="Name, Type, Period, RAJ2000, DEJ2000")


def vsx_api(ra, dec, rad):
    """AAVSO VSX live API (cone search, JSON)."""
    try:
        r = requests.get("https://vsx.aavso.org/index.php", params=dict(view="api.list", ra=f"{ra:.6f}", dec=f"{dec:.6f}", radius=f"{rad / 3600:.6f}", format="json"),
                         headers=vz.HDR, timeout=60)
        if r.status_code != 200: return None, f"FAILED: HTTP {r.status_code}"
        j = r.json().get("VSXObjects", {})
        obj = j.get("VSXObject", []) if isinstance(j, dict) else []
        return pd.DataFrame([dict(Name=o.get("Name"), Type=o.get("VariabilityType"), Period=o.get("Period")) for o in obj], columns=["Name", "Type", "Period"]), "OK"
    except Exception as e:      # noqa
        return None, f"FAILED: {e!r}"


def gaia_var(ra, dec, rad):
    q = (f"SELECT g.source_id, g.ra, g.dec, g.phot_g_mean_mag, g.phot_variable_flag, c.best_class_name, e.frequency "
         f"FROM gaiadr3.gaia_source AS g LEFT JOIN gaiadr3.vari_classifier_result AS c ON g.source_id = c.source_id "
         f"LEFT JOIN gaiadr3.vari_eclipsing_binary AS e ON g.source_id = e.source_id "
         f"WHERE 1=CONTAINS(POINT('ICRS', g.ra, g.dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {rad / 3600:.6f}))")
    return vz.tap(GAIA_TAP, q, timeout=90)


def nea(ra, dec, rad, table, cols):
    d = rad / 3600.0; dr = d / max(np.cos(np.radians(dec)), 0.05)
    q = f"select {cols} from {table} where ra between {ra - dr:.6f} and {ra + dr:.6f} and dec between {dec - d:.6f} and {dec + d:.6f}"
    try:
        r = requests.get(NEA_TAP, params=dict(query=q, format="csv"), headers=vz.HDR, timeout=90)
        if r.status_code != 200: return None, f"FAILED: HTTP {r.status_code}"
        return pd.read_csv(io.StringIO(r.text)), "OK"
    except Exception as e:      # noqa
        return None, f"FAILED: {e!r}"


PATHS = {
    "SIMBAD": lambda ra, dec, rad: simbad(ra, dec, rad),
    "VSX (VizieR B/vsx)": lambda ra, dec, rad: vsx(ra, dec, rad),
    "VSX (AAVSO live API)": lambda ra, dec, rad: vsx_api(ra, dec, rad),
    "Gaia DR3 variability": lambda ra, dec, rad: gaia_var(ra, dec, rad),
    "NASA Exoplanet Archive pscomppars": lambda ra, dec, rad: nea(ra, dec, max(rad, 10), "pscomppars", "pl_name,ra,dec,pl_orbper"),
    "NASA Exoplanet Archive TOI": lambda ra, dec, rad: nea(ra, dec, max(rad, 10), "toi", "toi,ra,dec,pl_orbper,tfopwg_disp"),
}


def summarise(src, df):
    if df is None or not len(df): return ""
    if src == "SIMBAD": return "; ".join(f"{a} [{b}]" for a, b in zip(df.main_id, df.otype))
    if src.startswith("VSX"): return "; ".join(f"{a} type={b} P={c}" for a, b, c in zip(df.Name, df.Type, df.Period))
    if src.startswith("Gaia"):
        return "; ".join(f"Gaia DR3 {s} G={g:.2f} flag={f} class={c} ebfreq={e}" for s, g, f, c, e in
                         zip(df.source_id, df.phot_g_mean_mag, df.phot_variable_flag, df.best_class_name, df.frequency))
    return "; ".join(str(v) for v in df.iloc[:, 0])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("csv"); ap.add_argument("out"); ap.add_argument("--radius", type=float, default=3.0)
    ap.add_argument("--control", nargs="*", default=[], help="SOURCEKEY:NAME:RA:DEC, SOURCEKEY one of simbad,vsx,vsxapi,gaia,ps,toi")
    ap.add_argument("--only", nargs="*", default=None, help="restrict to these source keys")
    ap.add_argument("--simbad-mirror", action="store_true", help="use https://simbad.cfa.harvard.edu (when the CDS host fails)")
    a = ap.parse_args()
    global SIMBAD_URL
    if a.simbad_mirror: SIMBAD_URL = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
    T = pd.read_csv(a.csv)
    key = {"simbad": "SIMBAD", "vsx": "VSX (VizieR B/vsx)", "vsxapi": "VSX (AAVSO live API)", "gaia": "Gaia DR3 variability", "ps": "NASA Exoplanet Archive pscomppars", "toi": "NASA Exoplanet Archive TOI"}
    if a.only:
        for k in list(PATHS):
            if k not in [key[o] for o in a.only]: del PATHS[k]
    path_ok = {k: None for k in PATHS}
    for c in a.control:
        sk, name, ra, dec = c.split(":"); src = key[sk]
        df, st = PATHS[src](float(ra), float(dec), 5.0)
        good = st == "OK" and df is not None and len(df) > 0
        if src.startswith("Gaia") and good:
            good = bool(((df.phot_variable_flag == "VARIABLE") | df.best_class_name.notna()).any())
        log(src, f"control {name}", st if good or st != "OK" else "CONTROL NOT RETURNED", 0 if df is None else len(df), summarise(src, df))
        path_ok[src] = good if path_ok[src] is None else (path_ok[src] and good)
        print(f"control {src}: {name} -> {'pass' if good else 'FAIL'}  {summarise(src, df)[:150]}", flush=True)
        time.sleep(0.5)
    rows = []
    for _, r in T.iterrows():
        rec = dict(id=r["id"], ra=r["ra"], dec=r["dec"])
        for src, fn in PATHS.items():
            if path_ok[src] is not True:
                rec[src] = "NOT CHECKED (no passing control for this path)" if path_ok[src] is None else "NOT CHECKED (control failed)"
                continue
            df, st = fn(r["ra"], r["dec"], a.radius)
            if st != "OK":
                rec[src] = "NOT CHECKED (" + st[:80] + ")"; log(src, r["id"], st, 0)
            else:
                rec[src] = summarise(src, df) if len(df) else "no match"; log(src, r["id"], "OK", len(df), rec[src][:300])
            time.sleep(0.3)
        rows.append(rec); print(rec, flush=True)
    pd.DataFrame(rows).to_csv(a.out + "_catalogs.csv", index=False)
    pd.DataFrame(LOG).to_csv(a.out + "_catalog_log.csv", index=False)


if __name__ == "__main__":
    main()
