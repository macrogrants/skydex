#!/usr/bin/env python
"""Exactly-2-point within-visit brightening screen for LMC 1018 (RULES frozen 2026-12-13T02:40Z).
Usage: 01_screen.py <det> <date>. Detrending identical to PR636 via code/flare/flib.py (read-only)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, time, zlib, pickle
import numpy as np, pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "code", "flare"))
import flib as L
from flib import T
OUT = os.path.join(ROOT, "work", "muse_lmcflares", "results")
CACHE = os.path.join(ROOT, "work", "muse_lmcflares", "cache")
os.makedirs(OUT, exist_ok=True); os.makedirs(CACHE, exist_ok=True)

def scan_pairs(z, r, cad_ok):
    """Maximal exactly-2 runs at 2.5sig with strength cuts (RULES sec.2). z,r mode-transformed."""
    ne = z.shape[1]
    valid = np.isfinite(z) & np.isfinite(r)
    hi = valid & (z >= 2.5)
    hits = []
    chunk = 4000
    for s in range(0, z.shape[0], chunk):
        zz = z[s:s+chunk]; rr = r[s:s+chunk]; vv = valid[s:s+chunk]; hh = hi[s:s+chunk]
        pair = hh[:, :-1] & hh[:, 1:] & cad_ok[None, :]
        minz = np.minimum(zz[:, :-1], zz[:, 1:]); maxz = np.maximum(zz[:, :-1], zz[:, 1:])
        minr = np.minimum(rr[:, :-1], rr[:, 1:]); maxr = np.maximum(rr[:, :-1], rr[:, 1:])
        mask = pair & (minz >= 5.0) & (maxz >= 8.0) & (maxr >= 0.04) & (minr >= 0.015)
        for a, j in np.argwhere(mask):
            j = int(j)
            def neigh(jj):
                if jj < 0 or jj >= ne: return ("edge", np.nan)
                if not vv[a, jj]: return ("invalid", np.nan)
                return ("ok", float(zz[a, jj]))
            ls, lv = neigh(j-1); rs, rv = neigh(j+2)
            if ls == "ok" and lv >= 2.5: continue
            if rs == "ok" and rv >= 2.5: continue
            bpre = np.nan; bpost = np.nan
            for jj in range(j-1, max(-1, j-21), -1):
                if vv[a, jj] and abs(zz[a, jj]) < 1.0: bpre = jj; break
            for jj in range(j+2, min(ne, j+22)):
                if vv[a, jj] and abs(zz[a, jj]) < 1.0: bpost = jj; break
            hits.append(dict(row=s+int(a), j=j, j1=j+1, z_j=float(zz[a, j]), z_j1=float(zz[a, j+1]),
                             r_j=float(rr[a, j]), r_j1=float(rr[a, j+1]),
                             peak_j=j if zz[a, j] >= zz[a, j+1] else j+1,
                             neigh_pre=ls, neigh_post=rs, base_pre_j=float(bpre), base_post_j=float(bpost)))
    return hits

def simultaneity(hits):
    if not hits: return hits
    pk = np.array([h["peak_j"] for h in hits]); spk = np.sort(pk)
    for h in hits:
        lo = np.searchsorted(spk, h["peak_j"]-2); hi_ = np.searchsorted(spk, h["peak_j"]+2, side="right")
        h["simult_n"] = int(hi_-lo-1)
    return hits

def main():
    det, date = sys.argv[1], int(sys.argv[2])
    t0 = time.time(); tag = det + "_d" + str(date)
    D = L.detrend_set("lmc", det, date)
    S_, ref, inf = D["S"], D["ref"], D["inf"]
    n, ne = D["F_psf"].shape
    mjd = inf.mjd_mid.values.astype("f8"); exp = inf.exp.values.astype(str)
    tsec = (mjd - mjd[0]) * 86400.0; cad = float(np.median(np.diff(tsec)))
    cad_ok = (np.diff(mjd) * 86400.0 <= 2.5 * cad)
    Dz = L.detrend_rows(D, "psf", np.arange(n))
    z = Dz["z"]; r = Dz["r"]; med = Dz["med"]; sigma = Dz["sigma"]
    mag = T.ab_mag(np.where(med > 0, med, np.nan))
    bad = D["bad_psf"]; nok = int((~bad).sum())
    nvalid = np.isfinite(z).sum(1)
    ifl = np.asarray(S_["iflag"]); sat_frac = ((ifl >> 1) & 1).mean(1).astype("f4")
    x = ref.x_psf.values; y = ref.y_psf.values
    usable = (np.isfinite(D["F_psf"]).sum(1) >= 0.5 * ne) & np.isfinite(med) & (med > 0)
    qual = (usable & (nvalid >= 0.9 * nok) & np.isfinite(sigma) & (sigma > 0) & (mag >= 16.0) & (sat_frac <= 0.1)
            & (x >= 20) & (x <= 4067) & (y >= 20) & (y <= 4067))
    qrows = np.flatnonzero(qual)
    perm = np.random.default_rng(zlib.crc32(("lmc" + tag).encode())).permutation(ne)
    modes = {"real": (z, r), "inv": (-z, -r), "scr": (z[:, perm], r[:, perm])}
    with open(os.path.join(CACHE, tag + "_ens.pkl"), "wb") as f:
        pickle.dump(dict(E_psf=D["E_psf"], E_ap02=D["E_ap02"], sexp_psf=D["sexp_psf"], bad_psf=D["bad_psf"],
                         sexp_ap02=D["sexp_ap02"], bad_ap02=D["bad_ap02"], decor=D["decor"], perm=perm, cad=cad), f)
    allrows = []; counts = {}
    for mode, (zm, rm) in modes.items():
        hits = scan_pairs(zm[qrows], rm[qrows], cad_ok)
        for h in hits: h["row"] = int(qrows[h["row"]]); h["mode"] = mode
        hits = simultaneity(hits)
        n_pair = len(hits)
        hits_s = [h for h in hits if h["simult_n"] < 3]
        if hits_s:
            urows = np.unique([h["row"] for h in hits_s]); pos = {int(v): k for k, v in enumerate(urows)}
            Da = L.detrend_rows(D, "ap02", urows); zap0 = Da["z"]; rap0 = Da["r"]
            if mode == "inv": zap, rap = -zap0, -rap0
            elif mode == "scr": zap, rap = zap0[:, perm], rap0[:, perm]
            else: zap, rap = zap0, rap0
            for h in hits_s:
                k = pos[h["row"]]; ja, jb = h["j"], h["j1"]
                za1, za2 = float(zap[k, ja]), float(zap[k, jb]); ra1, ra2 = float(rap[k, ja]), float(rap[k, jb])
                meanr = 0.5 * (h["r_j"] + h["r_j1"]); meanra = 0.5 * (ra1 + ra2)
                ratio = float(meanra / meanr) if meanr != 0 else np.nan
                h.update(zap_j=za1, zap_j1=za2, rap_j=ra1, rap_j1=ra2, ap_ratio=ratio,
                         stageB=bool(min(za1, za2) >= 2.5 and 0.35 <= ratio <= 2.5))
        for h in hits_s: h.setdefault("stageB", False)
        counts[mode] = dict(pairs=int(n_pair), after_simult=int(len(hits_s)),
                            stageB=int(sum(1 for h in hits_s if h.get("stageB", False))))
        for h in hits_s:
            if mode == "real":
                h.update(exp_j=str(exp[h["j"]]), exp_j1=str(exp[h["j1"]]),
                         mjd_j=float(mjd[h["j"]]), mjd_j1=float(mjd[h["j1"]]),
                         exp_pre=(str(exp[int(h["base_pre_j"])]) if np.isfinite(h["base_pre_j"]) else ""),
                         exp_post=(str(exp[int(h["base_post_j"])]) if np.isfinite(h["base_post_j"]) else ""),
                         pre_j=int(h["base_pre_j"]) if np.isfinite(h["base_pre_j"]) else -1,
                         post_j=int(h["base_post_j"]) if np.isfinite(h["base_post_j"]) else -1)
            h.update(sid=int(ref.sid.values[h["row"]]), ra=float(ref.ra.values[h["row"]]),
                     dec=float(ref.dec.values[h["row"]]), x=float(x[h["row"]]), y=float(y[h["row"]]),
                     mag=float(mag[h["row"]]), med=float(med[h["row"]]), sigma=float(sigma[h["row"]]),
                     det=det, date=date)
            allrows.append(h)
        print(tag, mode, counts[mode], round(time.time() - t0), flush=True)
    pd.DataFrame(allrows).to_csv(os.path.join(OUT, tag + "_pairs.csv"), index=False)
    span_h = float((tsec[-1] - tsec[0] + cad) / 3600.0)
    summ = dict(det=det, date=date, nstar=int(n), nqual=int(len(qrows)), nexp=int(ne), nok=nok, cad_s=cad,
                span_h=span_h, star_hours_qual=float(len(qrows) * span_h), counts=counts,
                seconds=float(time.time() - t0))
    json.dump(summ, open(os.path.join(OUT, tag + "_summary.json"), "w"), indent=1, sort_keys=True)
    print(tag, "DONE", json.dumps(summ), flush=True)

if __name__ == "__main__":
    main()
