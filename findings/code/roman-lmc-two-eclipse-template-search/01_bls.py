import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
"""Main two-eclipse screen + exact gates E1/E2/E3/E6 and split E4 on the
lmcvar searched date-B parent. Exact trigger SR2>=20 (computing rule).
Usage: 01_bls.py [wfi01,wfi02 ...] (default all)."""
import sys, json, time
sys.path.insert(0, "code/muse_lmcebls")
import numpy as np, pandas as pd
import blslib2 as B
from common2 import *

dets = sys.argv[1].split(",") if len(sys.argv) > 1 else DETS
counts = {}
for det in dets:
    t0 = time.time()
    st = load_stars(det, 1); mjd, good = load_meta(det, 1); rmm = load_r(det, 1)
    t = mjd.astype(float)
    freqs, df, T = B.freq_grid(t)
    sidx = np.where(st.searched.values)[0]
    sigy = sigma_y(st.sig.values.astype(float))
    exact_rows = []
    n_screen = 0
    for a in range(0, len(sidx), 4000):
        rows = sidx[a:a + 4000]
        rblk = np.asarray(rmm[rows], dtype=np.float64)
        Y = to_mag(rblk)
        valid = good[None, :] & np.isfinite(Y)
        Y = np.where(valid, Y, np.nan)
        Wm = np.where(valid, 1.0 / np.where(sigy[rows] > 0, sigy[rows], np.nan)[:, None] ** 2, 0.0)
        Wm = np.nan_to_num(Wm)
        SR, fb, qb, stb, _ = B.batch_coarse2(Y, Wm, t, freqs)
        trig = np.where(SR >= 20)[0]
        n_screen += int(len(trig))
        if len(trig) == 0:
            continue
        res = B.process_rows(Y[trig], Wm[trig], t, freqs, df,
                             stage=(SR[trig], fb[trig], qb[trig], stb[trig]))
        for j, li in enumerate(trig):
            sid = int(rows[li])
            rec = dict(det=det, sid=sid, row=sid, ra=float(st.ra.values[sid]), dec=float(st.dec.values[sid]),
                       mag=float(st.mag.values[sid]), sig=float(st.sig.values[sid]),
                       SR2=float(res["SR2"][j]), f_best=float(res["f_best"][j]), P_best=float(res["P_best"][j]),
                       q=float(res["q"][j]), startbin=float(res["startbin"][j]),
                       D1=float(res["D1"][j]), sigma_D1=float(res["sigma_D1"][j]),
                       D2=float(res["D2"][j]), sigma_D2=float(res["sigma_D2"][j]),
                       dchi2=float(res["dchi2"][j]), n_in1=int(res["n_in1"][j]), n_in2=int(res["n_in2"][j]),
                       cyc1=int(res["cyc1"][j]), cyc2=int(res["cyc2"][j]),
                       E1=bool(res["E1"][j]), E2=bool(res["E2"][j]), E3=bool(res["E3"][j]), E6=bool(res["E6"][j]))
            rec["E1236"] = bool(rec["E1"] and rec["E2"] and rec["E3"] and rec["E6"])
            rec["SECONDARY_DOMINATED"] = bool(rec["D1"] > 0 and rec["D2"] > 2.5 * rec["D1"])
            exact_rows.append(rec)
    ex = pd.DataFrame(exact_rows)
    # E4 split for E1236 passers
    ex["E4"] = False; ex["split_D1a"] = np.nan; ex["split_D1b"] = np.nan
    ex["split_D2a"] = np.nan; ex["split_D2b"] = np.nan
    if len(ex):
        pas = ex[ex.E1236]
        for idxr, rec in pas.iterrows():
            sid = int(rec.sid)
            Y = to_mag(np.asarray(rmm[sid], dtype=np.float64))
            valid = good & np.isfinite(Y)
            Y = np.where(valid, Y, np.nan)
            wrow = np.where(valid, 1.0 / sigy[sid] ** 2, 0.0)
            ok4, halves = B.split_gate(t, Y, wrow, float(rec.f_best), float(rec.q), float(rec.startbin) / B.NB)
            ex.loc[idxr, "E4"] = ok4
            ex.loc[idxr, "split_D1a"] = halves[0]["D1"]; ex.loc[idxr, "split_D1b"] = halves[1]["D1"]
            ex.loc[idxr, "split_D2a"] = halves[0]["D2"]; ex.loc[idxr, "split_D2b"] = halves[1]["D2"]
    ex["Epreaper"] = ex.get("E1236", False) & ex.get("E4", False) if len(ex) else []
    fn = os.path.join(W, f"exact_{det}.parquet")
    ex.to_parquet(fn)
    c = dict(searched=len(sidx), SRge20=n_screen, exact=len(ex),
             E1=int(ex.E1.sum()) if len(ex) else 0, E12=int((ex.E1 & ex.E2).sum()) if len(ex) else 0,
             E1236=int(ex.E1236.sum()) if len(ex) else 0, E4=int(ex.E4.sum()) if len(ex) else 0,
             Epreaper=int(ex.Epreaper.sum()) if len(ex) else 0, seconds=time.time() - t0,
             nfreq=len(freqs), df=float(df), T=float(T))
    counts[det] = c
    print(det, c, flush=True)
    json.dump(counts, open(os.path.join(W, "counts_bls.json"), "w"), indent=1)
print("DONE01")
