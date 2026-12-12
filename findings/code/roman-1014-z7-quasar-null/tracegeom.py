"""Trace geometry measurement (adapted from code/highz/44_spec_geom.py, read-only reference).
Copy of the measurement logic, self-contained, using ./speclib.py."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, numpy as np, pandas as pd
sys.path.insert(0, "."); import speclib as L
from scipy.ndimage import median_filter
GEO = dict(GRISM=dict(T0=-650, T1=750, P0=-300, P1=400, WIN=(-35, 35), CH=40), PRISM=dict(T0=-330, T1=380, P0=-40, P1=110, WIN=(-55, 105), CH=16))
KG = dict(GRISM=np.arange(0.98, 1.1201, 0.005), PRISM=np.arange(0.90, 1.0601, 0.005)); TG = dict(GRISM=np.arange(-650, -150.1, 1.0), PRISM=np.arange(40, 160.1, 0.5))
def wavefit(one, t, mags, element, sca):
    y = median_filter(np.nan_to_num(one), 5); ok = np.isfinite(one); best = (np.inf, np.nan, np.nan, np.nan); yo = y[ok]; to = t[ok]
    lg = np.arange(700.0, 2000.1, 1.0); w, a = L.aeff(sca, element); R = L.PHOT * L.fnu_njy(mags, lg) * np.interp(lg, w, a, left=0, right=0) / lg
    def scan(ks, trs, best):
        for k in ks:
            for tr in trs:
                lam = L.lam_of_t(element, to, tr, k); m = np.interp(lam, lg, R, left=0, right=0) * np.abs(L.dlam_dt(element, to, tr, k)) if element == "PRISM" else np.interp(lam, lg, R, left=0, right=0) * k
                m = np.nan_to_num(m); den = (m * m).sum()
                if den <= 0: continue
                K = (m * yo).sum() / den; c = ((yo - K * m) ** 2).sum()
                if c < best[0]: best = (c, tr, k, K)
        return best
    best = scan(KG[element][::2], TG[element][::4], best)
    if np.isfinite(best[0]): best = scan(np.arange(best[2] - 0.01, best[2] + 0.0101, 0.0025), np.arange(best[1] - 4, best[1] + 4.01, 0.5), best)
    c, tr, k, K = best; edge = bool(not np.isfinite(c) or tr <= TG[element][0] + 1 or tr >= TG[element][-1] - 1 or k <= KG[element][0] + 1e-9 or k >= KG[element][-1] - 1e-9)
    return dict(t_ref=tr, k=k, K=K, wrms=float(np.sqrt(c / max(ok.sum(), 1)) / max(np.percentile(yo, 90), 1e-9)) if np.isfinite(c) and ok.sum() > 50 else np.nan, wedge=edge)
def measure(d, x0, y0, mags, element, sca, T0, T1, P0, P1, WIN, CH=40, half=None):
    half = max(abs(WIN[0]), abs(WIN[1])) + 30
    H, Wd = d.shape; xi = int(round(x0)); ys = np.arange(max(int(round(y0)) + T0, 4), min(int(round(y0)) + T1, H - 4)); xs = np.arange(xi - half, xi + half + 1)
    if xs[0] < 4 or xs[-1] > Wd - 5 or len(ys) < 300: return None
    s = d[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1].astype(np.float64); dx = xs - x0; t = ys - y0
    pr = (t >= P0) & (t <= P1); prof = np.nanmedian(s[pr] - np.nanmedian(s[pr], axis=1)[:, None], axis=0); prof = np.where((dx >= WIN[0]) & (dx <= WIN[1]), median_filter(np.nan_to_num(prof), 3), -np.inf); a0 = dx[int(np.argmax(prof))]
    s = s - np.nanmedian(np.where(np.abs(dx - a0)[None, :] > 25, s, np.nan), axis=1)[:, None]
    a, b = a0, 0.0; cen = []
    for it in range(2):
        cen = []
        for j in range(0, len(ys) - CH, CH):
            tt = t[j:j + CH].mean(); c0 = a + b * tt; w = np.abs(dx - c0) <= 4.5; p = np.nansum(s[j:j + CH][:, w], axis=0); p = np.clip(p, 0, None)
            if p.sum() > 0 and np.isfinite(p).all(): cen.append((tt, (p * dx[w]).sum() / p.sum(), p.sum()))
        c = np.array(cen)
        if len(c) < 6: return None
        good = c[:, 2] > 0.3 * np.percentile(c[:, 2], 80)
        if good.sum() < 6: return None
        b, a = np.polyfit(c[good, 0], c[good, 1], 1)
    scat = float(1.4826 * np.median(np.abs(c[good, 1] - (a + b * c[good, 0]))))
    xc = a + b * t; one = np.array([np.nansum(s[i][np.abs(dx - xc[i]) <= 4.5]) for i in range(len(t))]); sm = median_filter(np.nan_to_num(one), 21); pl = np.percentile(sm, 90)
    if pl <= 0: return None
    on = np.where(sm > 0.5 * pl)[0]
    if len(on) < 50: return None
    tt = t[on]; sm_sub = np.nanmedian(s[on], axis=0)
    mask = np.abs(dx - a) <= 6
    sig = float(np.sqrt(max(np.nansum(sm_sub[mask] * (dx[mask] - a) ** 2) / max(np.nansum(sm_sub[mask]), 1e-9), 0)))
    wf = wavefit(one, t, mags, element, sca)
    return dict(a=a, b=b, scat=scat, sig=sig, **wf, t_lo=float(t[on[0]]), t_hi=float(t[on[-1]]), plateau=float(pl), in_strip=bool(on[0] > 15 and on[-1] < len(t) - 15))
