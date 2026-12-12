"""Direct SIMBAD (Harvard mirror) + VSX (VizieR TAP) cone checks for pixel
passers (or catalogue passers if --catalogue). Controls first (Algol must
return); failures recorded as not checked. Read-only, sequential.
Usage: 08_simbad.py [--catalogue]
"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vizier_copy as VZ

SIMBAD = "https://simbad.harvard.edu/simbad/sim-tap/sync"
R = 10.0 / 3600.0
ALGOL = (47.042226, 40.955192)
lines = []


def log(s):
    lines.append(s); print(s, flush=True)


def q(url, adql, label):
    df, status = VZ.tap(url, adql, timeout=90, retries=1)
    log(f"[{VZ.now()}] {label} -> {status} rows={0 if df is None else len(df)}")
    return df


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--catalogue", action="store_true")
    args = ap.parse_args()
    if args.catalogue:
        pv = pd.read_csv(os.path.join(ROOT, "work/muse_eclipse/results/passers_dedup.csv"))
    else:
        pvf = os.path.join(ROOT, "work/muse_eclipse/results/pixel_vet.csv")
        if os.path.exists(pvf):
            pv = pd.read_csv(pvf); pv = pv[pv.get("pix_pass", 0) == 1]
        else:
            pv = pd.DataFrame()
    log(f"=== CONTROLS ===")
    c = q(SIMBAD, f"SELECT TOP 10 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ALGOL[0]},{ALGOL[1]},{R}))=1", "SIMBAD control Algol")
    log(str(c.to_string()) if c is not None else "control FAILED")
    simbad_ok = c is not None and len(c) > 0
    c = q(VZ.VIZ_TAP, f"SELECT TOP 10 \"Name\", \"Type\", \"RAJ2000\", \"DEJ2000\" FROM \"B/vsx/vsx\" WHERE CONTAINS(POINT('ICRS',\"RAJ2000\",\"DEJ2000\"),CIRCLE('ICRS',{ALGOL[0]},{ALGOL[1]},{R}))=1", "VSX control Algol")
    log(str(c.to_string()) if c is not None else "control FAILED")
    vsx_ok = c is not None and len(c) > 0
    rows = []
    log(f"=== {len(pv)} targets (radius 10 arcsec) ===")
    for _, r in pv.iterrows() if len(pv) else []:
        ra, dec = float(r["ra"]), float(r["dec"])
        tag = f"{r['src']} {r['det']} sid{int(r['sid'])}"
        log(f"--- {tag} RA={ra:.6f} Dec={dec:.6f} ---")
        sim_txt = "not checked (SIMBAD control failed)"
        if simbad_ok:
            sim = q(SIMBAD, f"SELECT TOP 20 main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{R}))=1", f"SIMBAD {tag}")
            sim_txt = "FAILED query" if sim is None else (f"{len(sim)} object(s): " + "; ".join(f"{a} [{b}]" for a, b in zip(sim.main_id, sim.otype)) if len(sim) else "no match")
        log(f"  SIMBAD: {sim_txt}")
        vsx_txt = "not checked (VSX control failed)"
        if vsx_ok:
            v = q(VZ.VIZ_TAP, f"SELECT TOP 20 \"Name\", \"Type\", \"RAJ2000\", \"DEJ2000\" FROM \"B/vsx/vsx\" WHERE CONTAINS(POINT('ICRS',\"RAJ2000\",\"DEJ2000\"),CIRCLE('ICRS',{ra},{dec},{R}))=1", f"VSX {tag}")
            vsx_txt = "FAILED query" if v is None else (("; ".join(f"{a} (type {b})" for a, b in zip(v["Name"], v["Type"])) if len(v) else "no match"))
        log(f"  VSX: {vsx_txt}")
        rows.append(dict(src=r["src"], det=r["det"], sid=int(r["sid"]), ra=ra, dec=dec, simbad=sim_txt, vsx=vsx_txt))
    od = os.path.join(ROOT, "work/muse_eclipse/results")
    pd.DataFrame(rows).to_csv(os.path.join(od, "simbad_vsx_checks.csv"), index=False)
    with open(os.path.join(od, "simbad_vsx_checks.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    log("wrote simbad_vsx_checks.txt/.csv")


if __name__ == "__main__":
    main()
