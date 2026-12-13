#!/usr/bin/env python
"""Injections for the exactly-2 screen (RULES sec.4). Usage: 02_inject.py <det> <date>
Loads ensemble cache from 01_screen, injects Davenport templates into raw fluxes of seeded
quality stars, detrends those rows, runs scan_pairs + aperture stage."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, time, zlib, pickle
import numpy as np, pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "code", "flare"))
sys.path.insert(0, os.path.dirname(__file__))
import flib as L
from flib import T
import importlib.util
_spec = importlib.util.spec_from_file_location("scr01", os.path.join(os.path.dirname(__file__), "01_screen.py"))
scr = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(scr)
OUT = os.path.join(ROOT, "work", "muse_lmcflares", "results")
CACHE = os.path.join(ROOT, "work", "muse_lmcflares", "cache")
AMPS = [0.05, 0.15, 0.5]
THS = [0.5, 1.0, 2.0]
NPER = 200

def main():
    det, date = sys.argv[1], int(sys.argv[2])
    t0 = time.time(); tag = det + "_d" + str(date)
    ens = pickle.load(open(os.path.join(CACHE, tag + "_ens.pkl"), "rb"))
    S = T.load_set("lmc", det, date, names=("psf", "ap02", "dx", "dy", "iflag", "pflag"))
    ref, inf = S["ref"], S["inf"]
    Fp_all = T.valid_flux(S, "psf"); ne = Fp_all.shape[1]
    Fa_all = T.valid_flux(S, "ap02"); Fa_all[~np.isfinite(Fp_all)] = np.nan
    mjd = inf.mjd_mid.values.astype("f8"); tsec = (mjd - mjd[0]) * 86400.0
    cad = ens["cad"]; texp = float(np.nanmedian(inf.exptime.values))
    cad_ok = (np.diff(mjd) * 86400.0 <= 2.5 * cad)
    D = dict(S=S, ref=ref, inf=inf, decor=ens["decor"], F_psf=Fp_all, F_ap02=Fa_all,
             E_psf=ens["E_psf"], E_ap02=ens["E_ap02"], sexp_psf=ens["sexp_psf"], bad_psf=ens["bad_psf"],
             sexp_ap02=ens["sexp_ap02"], bad_ap02=ens["bad_ap02"])
    # quality rows recomputed cheaply from ensemble medians (same formula as 01)
    med0 = np.nanmedian(Fp_all, axis=1); mag0 = T.ab_mag(np.where(med0 > 0, med0, np.nan))
    nvalid0 = np.isfinite(Fp_all).sum(1)
    ifl = np.asarray(S["iflag"]); sat_frac = ((ifl >> 1) & 1).mean(1)
    x = ref.x_psf.values; y = ref.y_psf.values
    qual = (nvalid0 >= 0.5 * ne) & np.isfinite(med0) & (med0 > 0) & (mag0 >= 16.0) & (sat_frac <= 0.1) & (x >= 20) & (x <= 4067) & (y >= 20) & (y <= 4067)
    qrows = np.flatnonzero(qual)
    rng = np.random.default_rng(zlib.crc32(("muse_lmcflares" + tag).encode()))
    recs = []
    for A in AMPS:
        for th in THS:
            rows = np.sort(rng.choice(qrows, NPER, replace=True))
            ipk = rng.integers(10, ne - 10, NPER)
            g = L.tmpl(tsec[None, :] - tsec[ipk][:, None], th * cad, 0.5 * texp, "flare", nsub=5).astype("f4")
            Fp = Fp_all[rows]; Fa = Fa_all[rows]
            mp = np.nanmedian(Fp, axis=1); ma = np.nanmedian(Fa, axis=1)
            Fpi = Fp + (mp * A)[:, None] * g; Fai = Fa + (ma * A)[:, None] * g
            Dz = L.detrend_rows(D, "psf", rows, F=Fpi)
            Da = L.detrend_rows(D, "ap02", rows, F=Fai)
            hits = scr.scan_pairs(Dz["z"], Dz["r"], cad_ok)
            hitset = {}
            for h in hits: hitset.setdefault(h["row"], []).append(h)
            for k in range(NPER):
                run3 = False
                zs = Dz["z"][k]
                seg = zs[max(0, ipk[k]-2):ipk[k]+4]
                # maximal run>=2.5sigma overlapping the injected peak window
                runlen = 0; mx = 0; cur = 0
                for v in zs:
                    if np.isfinite(v) and v >= 2.5: cur += 1; mx = max(mx, cur)
                    elif np.isfinite(v): cur = 0
                cand = [h for h in hitset.get(k, []) if abs(h["j"] - ipk[k]) <= 1 or abs(h["j1"] - ipk[k]) <= 1]
                stageB = False
                if cand:
                    h = cand[0]; ja, jb = h["j"], h["j1"]
                    za1, za2 = float(Da["z"][k, ja]), float(Da["z"][k, jb])
                    ra1, ra2 = float(Da["r"][k, ja]), float(Da["r"][k, jb])
                    mr = 0.5 * (h["r_j"] + h["r_j1"]); mra = 0.5 * (ra1 + ra2)
                    ratio = mra / mr if mr != 0 else np.nan
                    stageB = bool(min(za1, za2) >= 2.5 and 0.35 <= ratio <= 2.5)
                recs.append(dict(det=det, date=date, row_inj=k, star_row=int(rows[k]), sid=int(ref.sid.values[rows[k]]),
                                 A=A, th_cad=th, ipk=int(ipk[k]), mag=float(mag0[rows[k]]),
                                 recovered=bool(cand), recovered_stageB=bool(stageB), maxrun_2p5=int(mx)))
            print(tag, "A", A, "th", th, "rec", sum(r["recovered"] for r in recs[-NPER:]),
                  "B", sum(r["recovered_stageB"] for r in recs[-NPER:]), round(time.time() - t0), flush=True)
    df = pd.DataFrame(recs); df.to_csv(os.path.join(OUT, tag + "_inj.csv"), index=False)
    print(tag, "INJ DONE", round(time.time() - t0), flush=True)

if __name__ == "__main__":
    main()
