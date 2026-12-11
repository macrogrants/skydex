"""VVV/VVVX VIRAC2 baseline for a list of catalogue-stage survivors (ESO catalogue TAP, table
safcat.VVVX_VIRAC_V2_SOURCES: per-source Ks percentiles 2010-2019).  One 20-arcsec box query per star.
For each star: the VIRAC2 source within 0.7", its robust Ks scatter relative to neighbours of similar Ks
('quiet' test), and the Roman F213 magnitude at each epoch relative to the VVV median, on the VVV scale defined by
the neighbours (offset = median(F213_ref - ks_p50), sigma_cal = robust scatter): the 'excursion' test of cuts.json S3.
Usage: 09_virac.py in.csv out.csv [NTHREADS=4]    (in.csv needs ra, dec, ref_F213, r_F213_E1..E5, tile, idx)"""
import os, sys, io, time, numpy as np, pandas as pd, requests
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import importlib
F6 = importlib.import_module("06_forced")
TAP = "https://archive.eso.org/tap_cat/sync"
COLS = "sourceid, ra, de, pmra, pmde, phot_ks_mean_mag, phot_ks_std_mag, ks_n_det, ks_n_obs, ks_p2, ks_p16, ks_p50, ks_p84, ks_p98, ks_mad, ks_Stetson_J, ks_eta, phot_h_mean_mag, phot_j_mean_mag"
_s = requests.Session(); _s.headers["User-Agent"] = "astro-catalog-client/1.0"


def box(ra, dec, half=20.0):
    q = (f"SELECT {COLS} FROM safcat.VVVX_VIRAC_V2_SOURCES WHERE ra BETWEEN {ra - half/3600/np.cos(np.radians(dec)):.6f} AND {ra + half/3600/np.cos(np.radians(dec)):.6f} "
         f"AND de BETWEEN {dec - half/3600:.6f} AND {dec + half/3600:.6f}")
    for k in range(4):
        try:
            r = _s.post(TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q, MAXREC="20000"), timeout=120)
            if r.status_code == 200 and r.text.startswith("sourceid"):
                return pd.read_csv(io.StringIO(r.text))
        except Exception:
            pass
        time.sleep(2 + 3 * k)
    return None


def one(t):
    out = dict(tile=t.tile, idx=t.idx, virac="FAILED")
    V = box(t.ra, t.dec)
    if V is None:
        return out
    out["virac"] = "no source"; out["n_box"] = len(V)
    if len(V) < 5:
        return out
    R, d = F6.comps(t.ra, t.dec, rad=21.0)                          # master stars: ra, dec, ref_F213
    cd = np.cos(np.radians(t.dec))
    vx = np.c_[(V.ra.values - t.ra) * cd, V.de.values - t.dec] * 3600; mx = np.c_[(R[:, 0] - t.ra) * cd, R[:, 1] - t.dec] * 3600
    tr = cKDTree(mx); off = np.zeros(2)
    for r in (0.5, 0.3):
        dd, j = tr.query(vx - off, distance_upper_bound=r); k = np.isfinite(dd)
        if k.sum() < 5:
            break
        off = off + np.median(vx[k] - off - mx[j[k]], 0)
    dd, j = tr.query(vx - off, distance_upper_bound=0.3); k = np.isfinite(dd)
    V = V.assign(f213=np.where(k, R[np.minimum(j, len(R) - 1), 2], np.nan), dtar=np.hypot(*(vx - off).T))
    V["srob"] = (V.ks_p84 - V.ks_p16) / 2
    out["off_x"], out["off_y"] = off
    it = V.dtar.values.argmin()
    if V.dtar.values[it] > 0.7:
        out["nearest_virac_arcsec"] = float(V.dtar.values[it]); return out
    T = V.iloc[it]
    out.update(virac="match", sourceid=int(T.sourceid), sep=float(T.dtar), ks_p50=T.ks_p50, ks_n_det=T.ks_n_det, ks_n_obs=T.ks_n_obs, srob=T.srob, ks_p2=T.ks_p2, ks_p98=T.ks_p98,
               stetson_J=T.ks_Stetson_J, eta=T.ks_eta, pm=float(np.hypot(T.pmra, T.pmde)), H_K=T.phot_h_mean_mag - T.phot_ks_mean_mag)
    nb = V[(V.dtar > 1.0) & (V.ks_n_det >= 20) & np.isfinite(V.srob)]
    for w in (0.5, 1.0, 2.0):
        s = nb[np.abs(nb.ks_p50 - T.ks_p50) < w]
        if len(s) >= 8:
            break
    out["n_nb_quiet"] = len(s); out["srob_nb"] = float(s.srob.median()) if len(s) else np.nan
    out["quiet_ratio"] = float(T.srob / s.srob.median()) if len(s) >= 3 and s.srob.median() > 0 else np.nan
    c = nb[np.isfinite(nb.f213) & (np.abs(nb.ks_p50 - T.ks_p50) < 1.5)]
    if len(c) >= 5:
        dcal = (c.f213 - c.ks_p50).values; o = np.median(dcal); sc = 1.4826 * np.median(np.abs(dcal - o))
        out.update(cal_off=o, sigma_cal=sc, n_cal=len(c))
        for e in ("E1", "E2", "E3", "E5"):
            r = getattr(t, "r_F213_" + e, np.nan)
            out["exc_" + e] = (t.ref_F213 + r - o) - T.ks_p50 if np.isfinite(r) else np.nan
        out["exc_ref"] = (t.ref_F213 - o) - T.ks_p50
    return out


if __name__ == "__main__":
    I = pd.read_csv(sys.argv[1]); nth = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    done = pd.read_csv(sys.argv[2]) if os.path.exists(sys.argv[2]) else pd.DataFrame(columns=["tile", "idx"])
    key = set(zip(done.tile, done.idx)); todo = [t for t in I.itertuples() if (t.tile, t.idx) not in key]
    print("to query:", len(todo), "already done:", len(done), flush=True)
    rows = [r for r in done.to_dict("records")]
    with ThreadPoolExecutor(nth) as ex:
        for n, r in enumerate(ex.map(one, todo)):
            rows.append(r)
            if (n + 1) % 200 == 0:
                pd.DataFrame(rows).to_csv(sys.argv[2], index=False); print(n + 1, flush=True)
    O = pd.DataFrame(rows); O.to_csv(sys.argv[2], index=False)
    print(O.virac.value_counts().to_dict(), "query date", time.strftime("%Y-%m-%d"))
