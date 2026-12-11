"""Rebuilds asassn_nightly_offsets.csv from ASAS-SN Sky Patrol V3 forced-photometry light curves of the star and its 8 comparison stars.

Usage:  uv run --with numpy --with pandas python asassn_photometry.py --lc <folder> [--out asassn_nightly_offsets.csv]
Dependencies: numpy, pandas (pyarrow only if the folder holds .parquet files instead of .csv). Reads asassn_stars.csv from this folder.

How the light curves were obtained: Sky Patrol V3 (https://asassn-v3.ifa.hawaii.edu), one light curve per Gaia DR3/DR4 source id (the 9 ids in
asassn_stars.csv), default aperture, all bands, quality-0 rows, release 85548276addd484b, downloaded 2026-12-11. The files are named
<gaia id>.csv (format SP3-CSV 1; columns bjd, flux [mJy], flux_err, limit, quality, detected, camera, image_num, ...). The raw light curves
are NOT attached to this package (about 4000 rows per star); fetch them from Sky Patrol V3 by Gaia id to rebuild.
Please cite: Shappee et al. 2014, ApJ, 788, 48; Kochanek et al. 2017, PASP, 129, 104502; Shappee et al., in prep. (Sky Patrol V3 paper); release 85548276addd484b.

Method. Only exposures (camera + image_num) present with quality 0, detected and flux > 0 for all 9 stars are used.
Per exposure dm = -2.5 log10(f_star / sum f_refs); the references are the 8 comparison stars for the target and the other 7 for a comparison star.
Per camera, exposures separated by gaps of 0.3 d or less form one night; the table value is the nightly mean of dm. Positive change = fainter.
Output columns: camera, band (br, bB, cB = g; bb = V), site_inferred (from the UT of the exposures), mjd (mean of the target's exposures), n_exp,
dm_target_<id>, dm_comp_<id> (nightly mean dm in mag; these are not calibrated magnitudes: only changes within one camera are meaningful).
"""
import argparse
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ST = pd.read_csv(os.path.join(HERE, "asassn_stars.csv"))
IDS = ST.source_id.tolist()           # 0 = target, 1..8 = comparison stars
TGT = IDS[0]
BAND = {"bb": "V", "br": "g", "bB": "g", "cB": "g"}
SITE = {"bb": "Haleakala", "br": "McDonald", "bB": "Haleakala", "cB": "Haleakala"}   # inferred from the UT of the exposures


def load(folder):
    """Exposures measured in all 9 stars: returns E (camera, image_num, mjd of the target, median limit) and the flux matrix (rows exposures, columns IDS)."""
    frames = []
    for sid in IDS:
        f = os.path.join(folder, f"{sid}.csv")
        if os.path.exists(f):
            r = pd.read_csv(f, comment="#")
            r = r[(r.detected == 1) & (r.flux > 0) & (r.quality == 0)]
            p = pd.DataFrame({"mjd": r.bjd - 2400000.5, "camera": r.camera, "image_num": r.image_num, "flux": r.flux, "limit": r.limit})
        else:   # parquet copy of the same light curve (quality-0 rows only)
            q = pd.read_parquet(os.path.join(folder, f"{sid}.parquet"))
            p = pd.DataFrame({"mjd": q.mjd, "camera": q.camera, "image_num": q.image_num, "flux": q.flux_mjy, "limit": q.limit})
        p["sid"] = sid
        frames.append(p)
    a = pd.concat(frames)
    keys = ["camera", "image_num"]
    F = a.pivot_table(index=keys, columns="sid", values="flux")
    M = a.pivot_table(index=keys, columns="sid", values="mjd")
    L = a.pivot_table(index=keys, columns="sid", values="limit")
    ok = F.notna().all(axis=1)
    F, M, L = F[ok][IDS], M[ok][IDS], L[ok][IDS]
    E = pd.DataFrame({"camera": F.index.get_level_values(0), "image_num": F.index.get_level_values(1), "mjd": M[TGT].values, "limit": L.median(axis=1).values})
    return E.reset_index(drop=True), F.values


def dm_matrix(flux):
    """per-exposure dm of each of the 9 stars against its reference set"""
    out = np.zeros(flux.shape)
    csum = flux[:, 1:].sum(axis=1)
    out[:, 0] = -2.5 * np.log10(flux[:, 0] / csum)
    for j in range(1, 9):
        out[:, j] = -2.5 * np.log10(flux[:, j] / (csum - flux[:, j]))
    return out


def nights(E):
    """night id per exposure, per camera (gap > 0.3 d)"""
    nid = np.zeros(len(E), dtype=int)
    k = 0
    for cam, g in E.sort_values("mjd").groupby("camera"):
        brk = np.r_[True, np.diff(g.mjd.values) > 0.3]
        ids = np.cumsum(brk) + k
        nid[g.index.values] = ids
        k = ids.max() + 1
    return nid


def nightly(E, dm, nid):
    df = pd.DataFrame(dm, columns=range(dm.shape[1]))
    df["nid"], df["camera"], df["mjd"] = nid, E.camera.values, E.mjd.values
    g = df.groupby("nid")
    N = g[list(range(dm.shape[1]))].mean()
    N["camera"], N["mjd"], N["n"] = g.camera.first(), g.mjd.mean(), g.size()
    return N.reset_index(drop=True)


def build(folder):
    E, flux = load(folder)
    N = nightly(E, dm_matrix(flux), nights(E))
    out = pd.DataFrame({"camera": N.camera, "band": N.camera.map(BAND), "site_inferred": N.camera.map(SITE), "mjd": N.mjd.round(4), "n_exp": N.n})
    out["dm_target_" + str(IDS[0])] = N[0].round(4)
    for j in range(1, 9):
        out["dm_comp_" + str(IDS[j])] = N[j].round(4)
    return out.sort_values(["camera", "mjd"]), len(E)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--lc", required=True, help="folder with <gaia id>.csv Sky Patrol V3 light curves of the 9 stars")
    ap.add_argument("--out", default=os.path.join(HERE, "asassn_nightly_offsets.csv"))
    a = ap.parse_args()
    out, n = build(a.lc)
    out.to_csv(a.out, index=False)
    print(n, "exposures with all 9 stars;", len(out), "camera-nights;", out.groupby("camera").size().to_dict(), "->", a.out)
