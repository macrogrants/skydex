"""Match Gaia DR4 primaries to DR4 sources lacking a DR3 parallax (THRESHOLDS.txt steps 3-4).
usage: python3 02_match.py <shell A|B> [n_control]
Reads chunks/prim_*.csv and chunks/pool_*.csv; writes pairs_<shell>.csv, control_<shell>.csv, counts_<shell>.json."""
import sys, glob, json
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

SHELL = sys.argv[1]
NCTRL = int(sys.argv[2]) if len(sys.argv) > 2 else 5
M_TOT = 2.5  # Msun

def load(kind):
    fs = sorted(glob.glob(f"chunks/{kind}_L*.csv*"))
    d = pd.concat([pd.read_csv(f, low_memory=False) for f in fs], ignore_index=True)
    return d, len(fs)

def unit(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]

def offset(ra, dec, rng):
    """move each point by a random 1-8 deg offset in a random direction (great-circle)"""
    n = len(ra)
    rho = np.radians(rng.uniform(1, 8, n)); th = rng.uniform(0, 2 * np.pi, n)
    d0, a0 = np.radians(dec), np.radians(ra)
    d1 = np.arcsin(np.sin(d0) * np.cos(rho) + np.cos(d0) * np.sin(rho) * np.cos(th))
    a1 = a0 + np.arctan2(np.sin(th) * np.sin(rho) * np.cos(d0), np.cos(rho) - np.sin(d0) * np.sin(d1))
    return np.degrees(a1) % 360, np.degrees(d1)

def match(P, C, tree, pra, pdec):
    rad = np.minimum(10.0 * P.parallax.values, 300.0)  # arcsec
    up = unit(pra, pdec)
    chord = 2 * np.sin(np.radians(rad / 3600) / 2)
    lists = tree.query_ball_point(up, chord)
    ii = np.repeat(np.arange(len(P)), [len(l) for l in lists])
    jj = np.fromiter((j for l in lists for j in l), dtype=np.int64, count=len(ii))
    uc = unit(C.ra.values[jj], C.dec.values[jj])
    sep = np.degrees(2 * np.arcsin(np.clip(np.linalg.norm(up[ii] - uc, axis=1) / 2, 0, 1))) * 3600
    p, c = P.iloc[ii].reset_index(drop=True), C.iloc[jj].reset_index(drop=True)
    out = pd.DataFrame({"prim_id": p.source_id.values, "comp_id": c.source_id.values, "sep_arcsec": sep,
                        "plx_p": p.parallax.values, "plx_c": c.parallax.values,
                        "plxerr_p": p.parallax_error.values, "plxerr_c": c.parallax_error.values,
                        "G_p": p.phot_g_mean_mag.values, "G_c": c.phot_g_mean_mag.values})
    out["s_au"] = out.sep_arcsec / (out.plx_p / 1000.0)
    out["a_sep"] = (out.sep_arcsec >= 2.0) & (out.sep_arcsec <= np.minimum(10 * out.plx_p, 300)) & (out.prim_id != out.comp_id)
    out["b_plx"] = np.abs(out.plx_c - out.plx_p) <= 3 * np.hypot(out.plxerr_c, out.plxerr_p)
    dmu = np.hypot(c.pmra.values - p.pmra.values, c.pmdec.values - p.pmdec.values)
    sig = np.sqrt(c.pmra_error.values ** 2 + c.pmdec_error.values ** 2 + p.pmra_error.values ** 2 + p.pmdec_error.values ** 2)
    v = 29.78 * np.sqrt(2 * M_TOT / out.s_au.values)  # km/s
    out["dmu"], out["dmu_orb"], out["sig_dmu"] = dmu, v * out.plx_p.values / 4.74, sig
    out["c_pm"] = dmu <= out.dmu_orb + 3 * sig
    out["d_fainter"] = ~(out.G_c < out.G_p)  # NaN G counts as fainter
    out["a_sep"] &= ~masked(pra[ii], pdec[ii])  # AMENDMENT 1 (offset position for controls)
    out["a_sep"] &= covered(pra[ii], pdec[ii])  # D15 AMENDMENT 1: (shifted) primary position in a pixel fully covered by both scans
    out["T1"] = (c.ruwe.values < 1.4) & (c.visibility_periods_used.values >= 10) & (c.unreliable_astrometry.astype(str).str.lower().values != "true")
    return out

def counts(m):
    a = m.a_sep; ab = a & m.b_plx; abc = ab & m.c_pm; abcd = abc & m.d_fainter
    return {"a_sep": int(a.sum()), "ab_plx": int(ab.sum()), "abc_pm": int(abc.sum()), "abcd_fainter": int(abcd.sum()),
            "abcd_distinct_comp": int(m.loc[abcd, "comp_id"].nunique()), "abcd_T1": int((abcd & m.T1).sum())}

# AMENDMENT 1: crowded extragalactic fields (centre ra, dec, radius deg)
MASK = [(10.685, 41.269, 3.0), (23.462, 30.660, 1.5), (80.894, -69.756, 9.0), (13.187, -72.829, 4.0)]
def masked(ra, dec):
    u = unit(ra, dec); bad = np.zeros(len(ra), bool)
    for a, d, r in MASK:
        bad |= (u @ unit(np.array([a]), np.array([d]))[0]) > np.cos(np.radians(r))
    return bad

import os
from astropy_healpix import HEALPix
import astropy.units as u
COV = json.load(open("cov_final.json")) if os.path.exists("cov_final.json") else None
GOOD = None
if COV is not None:
    bad = set(COV["prim"]["none"]) | set(map(int, COV["prim"]["partial"])) | set(COV["pool"]["none"]) | set(map(int, COV["pool"]["partial"]))
    GOOD = np.array([p not in bad for p in range(768)])
HP = HEALPix(nside=8, order="nested")
def covered(ra, dec):
    if GOOD is None: return np.ones(len(ra), bool)
    return GOOD[HP.lonlat_to_healpix(np.asarray(ra) * u.deg, np.asarray(dec) * u.deg)]

if __name__ == "__main__":
    P, nP = load("prim"); C, nC = load("pool")
    print("chunks", nP, nC, "rows", len(P), len(C))
    C = C.drop_duplicates("source_id")  # several DR3 neighbours -> one row
    P = P[(P.parallax > 5) & (P.parallax <= 10)]  # D15 shell C: 100-200 pc
    P = P.reset_index(drop=True); C = C.reset_index(drop=True)
    C = C[(C.parallax >= 3.5) & (C.parallax <= 14)].reset_index(drop=True)
    P = P[~masked(P.ra.values, P.dec.values)].reset_index(drop=True)  # AMENDMENT 1
    P = P[covered(P.ra.values, P.dec.values)].reset_index(drop=True)  # D15 AMENDMENT 1
    P = P[P.unreliable_astrometry.astype(str).str.lower() != "true"].reset_index(drop=True)  # AMENDMENT 2
    C = C[~masked(C.ra.values, C.dec.values)].reset_index(drop=True)
    tree = cKDTree(unit(C.ra.values, C.dec.values))
    real = match(P, C, tree, P.ra.values, P.dec.values)
    res = {"n_primaries": len(P), "n_pool": len(C), "real": counts(real), "control": []}
    rng = np.random.default_rng(15)
    ctrl_rows = []
    for k in range(NCTRL):
        ra, dec = offset(P.ra.values, P.dec.values, rng)
        m = match(P, C, tree, ra, dec); m["realisation"] = k
        res["control"].append(counts(m))
        ctrl_rows.append(m[m.a_sep & m.b_plx & m.c_pm & m.d_fainter])
    res["control_mean"] = {k: float(np.mean([c[k] for c in res["control"]])) for k in res["real"]}
    keep = real[real.a_sep & real.b_plx & real.c_pm & real.d_fainter]
    keep = keep.merge(C.add_suffix("_c"), left_on="comp_id", right_on="source_id_c", how="left")
    keep = keep.merge(P.add_suffix("_p"), left_on="prim_id", right_on="source_id_p", how="left")
    keep.to_csv(f"pairs_{SHELL}.csv", index=False)
    ctrl = pd.concat(ctrl_rows).merge(C.add_suffix("_c"), left_on="comp_id", right_on="source_id_c", how="left")
    ctrl = ctrl.merge(P.add_suffix("_p"), left_on="prim_id", right_on="source_id_p", how="left")
    ctrl.to_csv(f"control_{SHELL}.csv", index=False)
    json.dump(res, open(f"counts_{SHELL}.json", "w"), indent=1)
    print(json.dumps(res, indent=1))
