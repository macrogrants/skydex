"""D9 helpers: simple aperture photometry on TESSCut cubes, epoch scans, difference images."""
import numpy as np, lcm
PIX = 21.0
def aper_lc(t, F, xy, r=1):
    """Sum of the (2r+1)^2 pixels on the target pixel minus a per-frame background (median of the faintest 30 % pixels)."""
    xi, yi = int(round(float(xy[0]))), int(round(float(xy[1])))
    m = np.mean(F, axis=0); faint = m <= np.percentile(m, 30)
    bg = np.median(F[:, faint], axis=1)
    f = (F[:, yi - r:yi + r + 1, xi - r:xi + r + 1] - bg[:, None, None]).sum(axis=(1, 2))
    return t, f / np.nanmedian(f), bg
def scan(t, y, P, dur, t0, step=0.2):
    """Box depth S/N at fixed period for every epoch shift over one period. Returns shifts, snr, depth."""
    sh = np.arange(0, P, step * dur); S = np.zeros(len(sh)); Dp = np.zeros(len(sh))
    for i, s in enumerate(sh):
        d, e, n = lcm.box(t, y, P, t0 + s, dur)
        if d == d and n >= 3: S[i] = d / e; Dp[i] = d
    return sh, S, Dp
def diffimage(t, F, xy, P, t0, dur):
    m = np.mean(F, axis=0); F = F - np.median(F[:, m <= np.percentile(m, 30)], axis=1)[:, None, None]   # per-frame background
    ph = (t - t0 + 0.5 * P) % P - 0.5 * P; ep = np.round((t - t0) / P).astype(int)
    inn = np.abs(ph) < 0.3 * dur; pre = (ph < -0.75 * dur) & (ph > -2.5 * dur); post = (ph > 0.75 * dur) & (ph < 2.5 * dur)
    good = [e for e in np.unique(ep[inn]) if (pre & (ep == e)).sum() >= 2 and (post & (ep == e)).sum() >= 2]
    k = np.isin(ep, good)
    if not good or (inn & k).sum() < 2: return None
    diff = 0.5 * (np.mean(F[pre & k], axis=0) + np.mean(F[post & k], axis=0)) - np.mean(F[inn & k], axis=0)
    null = np.mean(F[pre & k], axis=0) - np.mean(F[post & k], axis=0)
    n = diff.shape[0]; sub = diff[2:n - 2, 2:n - 2]; yi, xi = np.unravel_index(np.argmax(sub), sub.shape); yi += 2; xi += 2
    gy, gx = np.mgrid[0:n, 0:n]; away = np.hypot(gy - yi, gx - xi) > 2.5           # noise: robust scatter of the difference image away from its peak
    noise = 1.4826 * np.median(np.abs(diff[away] - np.median(diff[away]))) + 1e-9
    yy, xx = np.mgrid[yi - 2:yi + 3, xi - 2:xi + 3]; s = np.clip(diff[yi - 2:yi + 3, xi - 2:xi + 3], 0, None)
    cx, cy = float((s * xx).sum() / s.sum()), float((s * yy).sum() / s.sum()); off = float(np.hypot(cx - xy[0], cy - xy[1]))
    ty, tx = int(round(float(xy[1]))), int(round(float(xy[0])))
    frac = float(diff[ty - 1:ty + 2, tx - 1:tx + 2].sum() / np.mean(F[(pre | post) & k], axis=0)[ty - 1:ty + 2, tx - 1:tx + 2].sum())
    return dict(frac_3x3=round(frac, 4), n_epochs=len(good), n_in=int((inn & k).sum()), off_pix=round(off, 2), off_arcsec=round(off * PIX, 1), peak_snr=round(float(diff[yi, xi] / noise), 1),
                diff=diff, mean=np.mean(F[(pre | post) & k], axis=0), cxy=(cx, cy), null=null)
