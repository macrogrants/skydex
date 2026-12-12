"""Ring test (amendment AM2(c) of TESTS_2026-12-12.txt; method of p1084_roll.py): the forced 0.2 arcsec measurement repeated at 12
points on a circle of radius 1.5 arcsec around each position, on every saved cutout; per filter the change-date mean minus the
reference-date mean at each ring point and at the position itself.  A diffraction spike or scattered-light gradient crossing the
position changes the ring points as well; a point source changes only the centre.  No network.
usage: p1084b_ring.py -> work/transients2/p1084_b/<id>/ring.csv; work/transients2/p1084_b/ring.csv, ring.txt"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p1084b_lib as B, cls_measure as cm
S = []; L = []; P = lambda s: (L.append(s), print(s))
for cid in B.IDS:
    sense, rr, cr = B.CFG[cid]; f = B.forced(cid); f["is_ref"] = B.in_range(f.epoch, rr); f["is_chg"] = B.in_range(f.epoch, cr); rows = []
    for r in f[f.is_ref | f.is_chg].itertuples():
        p = None
        for t in B.TAGS:
            q = B.W + "cls/%s/cut/%s/%s.npz" % (t, cid, r.name)
            if os.path.exists(q): p = q; break
        if p is None: continue
        z = np.load(p, allow_pickle=True); Ji = np.linalg.inv(z["J"]); img = z["data"].astype(float); bad = ((z["dq"] & cm.BADBITS) > 0) | ~np.isfinite(img); imf = np.where(bad, np.median(img[~bad]), img)
        x0 = cm.HALF + (z["xy"][0] - z["x0y0"][0]); y0 = cm.HALF + (z["xy"][1] - z["x0y0"][1])
        for az in [-1] + list(range(0, 360, 30)):
            dx, dy = (0.0, 0.0) if az < 0 else Ji @ np.array([1.5 * np.sin(np.radians(az)), 1.5 * np.cos(np.radians(az))])
            # the aperture sum of cls_measure (same aperture, same annulus background) with the blank-sky zero level, aperture correction and zero point of this exposure's own forced measurement
            sm, w, (ya, yb, xa, xb) = cm.apflux(imf, x0 + dx, y0 + dy, cm.R2); bk = cm.bkg_at(imf, x0 + dx, y0 + dy)
            if not np.isfinite(bk) or bad[ya:yb, xa:xb][w > 0].any(): continue
            F = (sm - bk * w.sum() - r.sky_ap02) * r.apc02 * r.zp_used; rows.append(dict(name=r.name, filt=r.filt, chg=bool(r.is_chg), az=az, F=F, E=float(np.hypot(r.E_ap02, B.FLOOR * abs(F)))))
    t = pd.DataFrame(rows)
    if not len(t): continue
    def wm(q): w = 1 / q.E ** 2; return pd.Series(dict(flux=(q.F * w).sum() / w.sum(), err=w.sum() ** -0.5, n=len(q)))
    g = t.groupby(["filt", "az", "chg"])[["F", "E"]].apply(wm).reset_index(); a = g[~g.chg].set_index(["filt", "az"]); b = g[g.chg].set_index(["filt", "az"])
    o = b.join(a, lsuffix="_chg", rsuffix="_ref", how="inner").reset_index(); o["gain"] = o.flux_chg - o.flux_ref; o["gain_err"] = np.hypot(o.err_chg, o.err_ref); o["gain_sigma"] = o.gain / o.gain_err
    os.makedirs(B.OUT + cid, exist_ok=True); o.drop(columns=["chg_chg", "chg_ref"], errors="ignore").round(3).to_csv(B.OUT + cid + "/ring.csv", index=False)
    for filt, q in o.groupby("filt"):
        c = q[q.az == -1]; ring = q[q.az >= 0]
        if not len(c) or len(ring) < 3: continue
        c = c.iloc[0]; rms = float(ring.gain.std()); mean = float(ring.gain.mean()); se = rms / np.sqrt(len(ring))
        ok = bool(len(ring) >= 8 and abs(mean) <= 3 * se and c.gain >= 5 * rms)
        S.append(dict(id=cid, filt=filt, own_change=round(c.gain, 1), own_err=round(c.gain_err, 1), n_ring=len(ring), ring_mean=round(mean, 1), ring_rms=round(rms, 1), ring_mean_over_se=round(mean / se, 1), own_over_rms=round(c.gain / rms, 1),
                      ring_max_abs_sigma=round(float(ring.gain_sigma.abs().max()), 1), ring_changes=" ".join("%+.0f" % v for v in ring.gain), AM2c=ok))
S = pd.DataFrame(S); S.to_csv(B.OUT + "ring.csv", index=False); pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 80); P(S.to_string(index=False)); open(B.OUT + "ring.txt", "w").write("\n".join(L) + "\n")
