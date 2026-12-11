#!/usr/bin/env python
"""Step 7: pixel-level verification of the stars in the downloaded strips (06_pixphot.py).

For every strip file work/lmcvar/pix/{det}_c{k}.npz:
  * aperture (r = 1.5 px) light curves of all stars in the strip -> fractional residuals, per-exposure common
    mode from quiet stars (4 magnitude bins x 4 x-cells), the same pointing-position nuisance model as the
    catalogue analysis;
  * for each target: Z_pix = best sinusoid fit within f_cat +- 1/T; an empirical p-value from the same test on
    up to 300 quiet (catalogue Z < 12, not a candidate) stars of the nearest magnitude in the same strip;
    VAR confirmed if p <= 0.01 and the fitted aperture amplitude is 0.3-2 x the catalogue amplitude;
  * localisation: every pixel of the target's 15x15 stamps is regressed on the nuisance model plus the
    sinusoid; the map of the in-phase amplitude is centroided (5x5 window at its smoothed maximum).  LOC confirmed
    if the map's peak has S/N >= 5 and its centroid lies within 0.8 px of the target's predicted position and no
    other reference star is closer to it.  S/N < 5: 'inconclusive'.
Output: work/lmcvar/pix/verify.csv (one row per target), work/lmcvar/pix/maps_{det}_c{k}.npz (amplitude maps)
"""
import os, sys, glob
import numpy as np, pandas as pd
from scipy.ndimage import uniform_filter
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V

PIX = os.path.join(V.W, "pix"); S1 = os.path.join(V.W, "s1"); H = 7


def strip_lc(z, st, inf):
    """Detrended aperture residuals (n, ne) for all strip stars; returns r, nuisance, t."""
    A = z["a15"].astype("f4"); A[~np.isfinite(A) | (A <= 0)] = np.nan
    med = np.nanmedian(A, axis=1); r = A / med[:, None] - 1
    mag = st.mag.values; x = st.x.values
    quiet = np.isfinite(mag) & (np.isfinite(r).mean(1) > 0.9) & (st.Z.fillna(99).values < 12)
    s = V.mad(r, axis=1)
    mb = np.digitize(np.nan_to_num(mag, nan=22), [20.0, 21.0, 22.0]); xb = np.clip((x / V.NPIX * 4).astype(int), 0, 3)
    for b in range(4):
        m = quiet & (mb == b)
        if m.any(): quiet[m] = s[m] < 2 * np.nanmedian(s[m])
    cm = np.zeros_like(r)
    for b in range(4):
        allb = np.nanmedian(r[quiet & (mb == b)], axis=0) if (quiet & (mb == b)).sum() > 20 else np.zeros(r.shape[1])
        for c in range(4):
            m = quiet & (mb == b) & (xb == c)
            cm[(mb == b) & (xb == c)] = np.nanmedian(r[m], axis=0) if m.sum() >= 25 else allb
    r = r - np.nan_to_num(cm)
    good = np.isfinite(np.nanmedian(r[quiet], axis=0))
    zz = r[quiet] / V.mad(r[quiet], axis=1, keepdims=True); sexp = 1.4826 * np.nanmedian(np.abs(zz), axis=0)
    good &= sexp < 2 * np.nanmedian(sexp)
    r[:, ~good] = np.nan
    nu = V.Nuisance(inf, good)
    for s0 in range(0, len(r), 10000): r[s0:s0 + 10000] = nu.proj(r[s0:s0 + 10000])
    return r, nu, good, quiet, np.nanmedian(np.nan_to_num(cm), axis=0)


def zwin(t, r, f, nu, T):
    """Best projected-sinusoid Z, amplitude, coefficients within f +- 1/T for each row."""
    best = np.full(len(r), -1.0); amp = np.zeros(len(r)); co = np.zeros((len(r), 2)); bf = np.zeros(len(r))
    yy = np.nansum(r.astype("f8") ** 2, axis=1)
    for k in range(-8, 9):
        ft = f + k / (8 * T)
        c, _, rss, n = V.sinfit(t, r, ft, Q=nu.Q)
        p = 1 - rss / np.maximum(yy, 1e-30); Z = (n - nu.npar - 2) / 2.0 * p / np.maximum(1 - p, 1e-9)
        up = Z > best; best[up] = Z[up]; amp[up] = np.hypot(c[up, 1], c[up, 2]); co[up] = c[up, 1:3]; bf[up] = ft[up]
    return best, amp, co, bf


if __name__ == "__main__":
    tg_all = pd.read_csv(os.path.join(PIX, "targets.csv"))
    rows = []
    vf = os.path.join(PIX, "verify.csv")
    old = pd.read_csv(vf) if (os.path.exists(vf) and "--all" not in sys.argv) else None     # strips already done are kept
    for fn in sorted(glob.glob(os.path.join(PIX, "wfi??_c*.npz"))):
        if os.path.basename(fn).startswith("maps_"): continue
        tag = os.path.basename(fn)[:-4]; det = tag[:5]
        if old is not None and (old.strip == tag).any(): continue
        z = dict(np.load(fn))            # load every array once (npz members are re-read on each access)
        inf = pd.read_csv(os.path.join(V.LC, f"{det}_d1_exposures.csv")).iloc[z["use"]].reset_index(drop=True)
        t = inf.mjd_mid.values - inf.mjd_mid.values[0]; T = t.max() - t.min()
        st = pd.read_parquet(os.path.join(S1, f"{det}_d1_stars.parquet")).set_index("sid").loc[z["sid"]].reset_index()
        r, nu, good, quiet, cmexp = strip_lc(z, st, inf)
        tg = tg_all[(tg_all.strip == tag) & tg_all.sid.isin(z["tsid"])].reset_index(drop=True)
        pos = {s: i for i, s in enumerate(z["sid"])}; tpos = {s: i for i, s in enumerate(z["tsid"])}
        candset = set(tg_all[(tg_all.det == det) & (tg_all.kind != "quiet")].sid)
        ctl_pool = np.where(quiet & ~np.isin(z["sid"], list(candset)) & (np.isfinite(r).mean(1) > 0.8))[0]
        ti = np.array([pos[s] for s in tg.sid]); f = tg.f.values
        Zt, At, Ct, Ft = zwin(t[good], r[ti][:, good], f, nu, T)
        maps = {}
        Xp, Yp = V.pix_pos(pd.read_parquet(os.path.join(V.LC, f"{det}_d1_ref.parquet"), columns=["sid", "x_psf", "y_psf"]).set_index("sid").loc[z["sid"]].reset_index(), inf, np.arange(len(z["sid"])))
        xm = Xp.mean(1); ym = Yp.mean(1)
        for n in range(len(tg)):
            i = ti[n]
            # control p-value at the same frequency
            near = ctl_pool[np.argsort(np.abs(st.mag.values[ctl_pool] - st.mag.values[i]))[:300]]
            Zc, _, _, _ = zwin(t[good], r[near][:, good], np.full(len(near), f[n]), nu, T)
            pval = (1 + (Zc >= Zt[n]).sum()) / (1 + len(near))
            # localisation
            S = z["stamps"][tpos[tg.sid[n]]].astype("f8") - z["sky"][i][:, None, None]
            S = S / (1 + cmexp)[:, None, None]
            S = S[good].reshape(good.sum(), -1); okp = np.isfinite(S)
            S = np.where(okp, S, 0); S = nu.Q @ S
            ph = 2 * np.pi * Ft[n] * t[good]; B = nu.Q @ np.c_[np.cos(ph), np.sin(ph)]
            coef, *_ = np.linalg.lstsq(B, S, rcond=None)                       # (2, npix)
            u = Ct[n] / max(np.hypot(*Ct[n]), 1e-12)
            D = (coef[0] * u[0] + coef[1] * u[1]).reshape(2 * H + 1, 2 * H + 1)
            res = S - B @ coef; noise = res.std(0).reshape(2 * H + 1, 2 * H + 1) / np.sqrt((B ** 2).sum() / 2)
            Dn = D / np.maximum(noise, 1e-9)
            sm = uniform_filter(D, 3)
            sm[:2] = sm[-2:] = -np.inf; sm[:, :2] = sm[:, -2:] = -np.inf
            jy, jx = np.unravel_index(np.argmax(sm), sm.shape)
            w = np.clip(D[jy - 2:jy + 3, jx - 2:jx + 3], 0, None); yy_, xx_ = np.mgrid[jy - 2:jy + 3, jx - 2:jx + 3]
            cx = (w * xx_).sum() / max(w.sum(), 1e-12); cy = (w * yy_).sum() / max(w.sum(), 1e-12)
            snr = float(D[jy - 1:jy + 2, jx - 1:jx + 2].sum() / np.sqrt((noise[jy - 1:jy + 2, jx - 1:jx + 2] ** 2).sum()))
            offx = float(np.nanmean(z["off"][tpos[tg.sid[n]], :, 0])); offy = float(np.nanmean(z["off"][tpos[tg.sid[n]], :, 1]))
            dx = cx - (H + offx); dy = cy - (H + offy)
            # nearest reference star to the variability centroid (detector coordinates, mean over exposures)
            gx = xm[i] + dx; gy = ym[i] + dy
            dd = np.hypot(xm - gx, ym - gy); jn = int(np.argmin(dd))
            mean_img = np.nanmean(z["stamps"][tpos[tg.sid[n]]].astype("f8") - z["sky"][i][:, None, None], axis=0)
            maps[str(tg.sid[n])] = np.stack([D, Dn, mean_img]).astype("f4")
            rows.append(dict(det=det, strip=tag, sid=int(tg.sid[n]), kind=tg.kind[n], f_cat=f[n], f_pix=Ft[n], Z_pix=Zt[n], amp_pix=At[n], amp_cat=tg.amp[n], pval=pval, n_ctl=len(near),
                             loc_snr=snr, loc_dx=dx, loc_dy=dy, loc_off=float(np.hypot(dx, dy)), nearest_is_target=bool(jn == i), nearest_sid=int(z["sid"][jn]),
                             nearest_dist=float(dd[jn]), mag=float(st.mag.values[i]), n_exp=int(good.sum())))
        np.savez_compressed(os.path.join(PIX, f"maps_{tag}.npz"), **maps)
        print(tag, len(tg), "targets", flush=True)
    R = pd.DataFrame(rows)
    if old is not None: R = pd.concat([old.drop(columns=["var_ok", "loc", "confirmed"], errors="ignore"), R], ignore_index=True)
    R["var_ok"] = (R.pval <= 0.01) & (R.amp_pix / R.amp_cat >= 0.3) & (R.amp_pix / R.amp_cat <= 2.0)
    R["loc"] = np.where(R.loc_snr < 5, "inconclusive", np.where((R.loc_off <= 0.8) & R.nearest_is_target, "on_target", "off_target"))
    R["confirmed"] = R.var_ok & (R["loc"] == "on_target")
    R.to_csv(os.path.join(PIX, "verify.csv"), index=False)
    print(R.groupby("kind")[["var_ok", "confirmed"]].agg(["mean", "sum", "size"]).to_string())
    print(R.groupby(["kind", "loc"]).size().unstack(fill_value=0).to_string())
