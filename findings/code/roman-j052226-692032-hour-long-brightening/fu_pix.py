"""Pixel-level tools for the follow-up of individual events (steps 13-17).

A `Series` holds the 121x121 pixel cutouts of every exposure of one detector/date around a target
(12_fu_cutouts.py) together with the frame registration of the search.  Difference images are made
against a weighted combination of reference exposures (integer shifts only); the weights are the
minimum-norm solution with sum 1 and zero mean sub-pixel offset in x and y, which cancels the
first-order dipole that a mis-registered reference would leave under every star.
"""
import os, sys, json
import numpy as np, pandas as pd
from scipy.optimize import least_squares
from scipy import ndimage
sys.path.insert(0, os.path.dirname(__file__))
from lcsearch import *

FU = os.path.join(WORK, "followup"); CUT = os.path.join(FU, "cut"); SEARCH = os.path.join(WORK, "search")
RULES = json.load(open(os.path.join(os.path.dirname(__file__), "followup_rules.json")))
PIX = 0.11                      # arcsec per pixel (nominal)
DT_H = 1.9466 / 60
BADDQ = 1 | (1 << 1) | (1 << 10) | (1 << 30)


def ap_weights(n, cx, cy, r, sub=5):
    o = (np.arange(sub) + 0.5) / sub - 0.5
    yy, xx = np.mgrid[0:n, 0:n]; w = np.zeros((n, n))
    for dy in o:
        for dx in o:
            w += ((xx + dx - cx) ** 2 + (yy + dy - cy) ** 2) <= r * r
    return w / sub ** 2


def gauss_fit(im, x0, y0, sig, half=3, free_pos=True):
    """Gaussian of fixed sigma + constant fitted in a (2half+1)^2 window around (x0, y0).
    Returns amplitude-integrated flux, x, y (cutout pixel coordinates)."""
    ix, iy = int(round(x0)), int(round(y0))
    sl = (slice(iy - half, iy + half + 1), slice(ix - half, ix + half + 1))
    sub = im[sl]
    if sub.shape != (2 * half + 1, 2 * half + 1) or not np.isfinite(sub).all(): return np.nan, np.nan, np.nan
    yy, xx = np.mgrid[iy - half:iy + half + 1, ix - half:ix + half + 1]

    def model(p):
        g = np.exp(-0.5 * ((xx - p[1]) ** 2 + (yy - p[2]) ** 2) / sig ** 2)
        return p[0] * g + p[3]
    b0 = np.median(sub); a0 = sub[half, half] - b0
    try:
        r = least_squares(lambda p: (model(p) - sub).ravel(), [a0, x0, y0, b0],
                          bounds=([-np.inf, x0 - 2.0, y0 - 2.0, -np.inf], [np.inf, x0 + 2.0, y0 + 2.0, np.inf]), max_nfev=60)
    except Exception:
        return np.nan, np.nan, np.nan
    return float(r.x[0] * 2 * np.pi * sig ** 2), float(r.x[1]), float(r.x[2])


class Series:
    def __init__(self, name, date=1):
        self.name, self.date = name, date
        T = RULES["targets"][name]
        C = np.load(os.path.join(CUT, f"big_{name}_d{date}.npz"), allow_pickle=True)
        self.det = str(C["det"]); self.data = np.array(C["data"], "f4"); self.dq = C["dq"]
        self.x0 = C["x0"].astype(float); self.y0 = C["y0"].astype(float); self.zp = C["zp"].astype(float)
        self.t = C["t_h"].astype(float); self.mjd = C["mjd"].astype(float); self.exp = C["exp"]
        self.n, self.S, _ = self.data.shape; self.c0 = self.S // 2
        S = load_set(self.det, date, names=("psf", "ap02", "ap04", "dx", "dy", "iflag", "pflag", "bkg"))
        self.set = S; self.ref = S["ref"]; self.inf = S["inf"]
        ep = pd.read_csv(os.path.join(SEARCH, f"{self.det}_d{date}_epochs.csv"))
        self.cm = 1 + ep.cm.values; self.ok = ~ep.bad.values & np.isfinite(self.zp) & (np.isnan(self.data).mean(axis=(1, 2)) < 0.02)    # NaN pixels are masked like flagged ones
        self.xref, self.yref = float(C["xref"]), float(C["yref"])
        d = np.hypot(self.ref.x_psf.values - self.xref, self.ref.y_psf.values - self.yref)
        self.near = np.where(d < 95)[0]                       # reference stars possibly inside the cutout
        k = int(np.argmin(d)); self.row = k if d[k] < 0.5 else None
        self.tx, self.ty = self.xy(self.xref, self.yref)      # target position inside each cutout
        if self.row is not None:
            self.tx = self.tx + np.nanmedian(np.array(S["dx"][self.row], "f8")); self.ty = self.ty + np.nanmedian(np.array(S["dy"][self.row], "f8"))
        self.norm = self.data / self.cm[:, None, None]

    def xy(self, xr, yr):
        inf = self.inf
        X = (inf.sx.values + 2044) + inf.axx.values * (xr - 2044) + inf.axy.values * (yr - 2044)
        Y = (inf.sy.values + 2044) + inf.ayx.values * (xr - 2044) + inf.ayy.values * (yr - 2044)
        return X - self.x0, Y - self.y0

    def star_xy(self, row):
        x, y = self.xy(float(self.ref.x_psf.values[row]), float(self.ref.y_psf.values[row]))
        return x + np.nanmedian(np.array(self.set["dx"][row], "f8")), y + np.nanmedian(np.array(self.set["dy"][row], "f8"))

    def stars(self):
        """Reference stars inside the cutout: DataFrame with row, sid, mag, offsets from the target (pixels), nn distance."""
        rows = []
        for r in self.near:
            dxp = float(self.ref.x_psf.values[r] - self.xref); dyp = float(self.ref.y_psf.values[r] - self.yref)
            if max(abs(dxp), abs(dyp)) > self.c0 - 1: continue
            F = np.array(self.set["psf"][r], "f8")
            rows.append(dict(row=int(r), sid=int(self.ref.sid.values[r]), mag=float(ab_mag(np.nanmedian(F))), dx=dxp, dy=dyp,
                             nn=float(self.ref.nn_distance.values[r]), nvalid=int(np.isfinite(F).sum())))
        return pd.DataFrame(rows)

    # ---------------------------------------------------------------- reference weights
    def ref_weights(self, i, pool, px, py, kmax=10, tol=0.2):
        """Reference exposures j (subset of boolean `pool`), integer shifts (sx, sy) that bring j onto i, and weights with
        sum 1 and zero mean residual sub-pixel offset.  Returns (j, sx, sy, w, flag); flag False = plain mean was used."""
        cand = np.where(pool & self.ok)[0]; cand = cand[cand != i]
        ddx = px[cand] - px[i]; ddy = py[cand] - py[i]
        sx = np.round(ddx).astype(int); sy = np.round(ddy).astype(int)
        rx = ddx - sx; ry = ddy - sy
        d = np.hypot(rx, ry); o = np.argsort(d)[:kmax]; o = o[d[o] < tol]
        if len(o) < 3: return None
        j, sx, sy, rx, ry = cand[o], sx[o], sy[o], rx[o], ry[o]
        A = np.vstack([np.ones(len(j)), rx, ry]); b = np.array([1.0, 0.0, 0.0])
        try:
            w = A.T @ np.linalg.solve(A @ A.T + 1e-12 * np.eye(3), b); flag = True
            if np.abs(w).max() > 1.0 or not np.isfinite(w).all(): raise ValueError
        except Exception:
            w = np.ones(len(j)) / len(j); flag = False
        return j, sx, sy, w, flag

    def shifted(self, im, sx, sy):
        S = self.S; out = np.full((S, S), np.nan, "f4")
        ys = slice(max(0, sy), min(S, S + sy)); yd = slice(max(0, -sy), min(S, S - sy))
        xs = slice(max(0, sx), min(S, S + sx)); xd = slice(max(0, -sx), min(S, S - sx))
        out[yd, xd] = im[ys, xs]
        return out

    def difference(self, pool, data=None, px=None, py=None):
        """Difference cube aligned (integer shifts) so that the anchor position (px, py) is at the cutout centre + its
        fractional part.  Returns D (n,S,S), frac offsets (fx, fy), list of reference info per exposure."""
        data = self.norm if data is None else data
        px = self.tx if px is None else px; py = self.ty if py is None else py
        D = np.full((self.n, self.S, self.S), np.nan, "f4"); info = [None] * self.n
        # pixels flagged DO_NOT_USE / saturated / dead / other-bad (hot pixels are DO_NOT_USE) are excluded from target and reference
        data = np.where((self.dq & BADDQ) > 0, np.nan, data).astype("f4")
        for i in range(self.n):
            if not self.ok[i]: continue
            rw = self.ref_weights(i, pool, px, py)
            if rw is None: continue
            j, sx, sy, w, flag = rw
            R = np.zeros((self.S, self.S), "f8")
            for jj, a, b, ww in zip(j, sx, sy, w): R += ww * self.shifted(data[jj], a, b)
            d = data[i] - R
            d = d - np.nanmedian(d)
            D[i] = self.shifted(d, int(np.round(px[i])) - self.c0, int(np.round(py[i])) - self.c0)
            info[i] = (j, w, flag)
        return D, px - np.round(px), py - np.round(py), info

    # ---------------------------------------------------------------- measurements
    def psf_sigma(self):
        """Gaussian sigma (pixels) that best fits bright isolated stars of the cutout (median over stars and 40 exposures)."""
        st = self.stars(); st = st[(st.mag > 17.5) & (st.mag < 20.8) & (st.nn > 0.6) & (np.maximum(st.dx.abs(), st.dy.abs()) < self.c0 - 12)].sort_values("mag")
        sig = []
        for _, s in st.head(8).iterrows():
            x, y = self.star_xy(int(s.row))
            for i in np.where(self.ok)[0][::max(1, self.n // 40)]:
                im = self.data[i]; ix, iy = int(round(x[i])), int(round(y[i])); sub = im[iy - 3:iy + 4, ix - 3:ix + 4]
                if sub.shape != (7, 7) or (self.dq[i][iy - 3:iy + 4, ix - 3:ix + 4] & BADDQ).any(): continue
                yy, xx = np.mgrid[iy - 3:iy + 4, ix - 3:ix + 4]
                try:
                    r = least_squares(lambda p: (p[0] * np.exp(-0.5 * ((xx - p[1]) ** 2 + (yy - p[2]) ** 2) / p[3] ** 2) + p[4] - sub).ravel(),
                                      [sub.max(), x[i], y[i], 0.7, np.median(sub)], max_nfev=80)
                    if 0.3 < abs(r.x[3]) < 1.5: sig.append(abs(r.x[3]))
                except Exception:
                    pass
        return float(np.median(sig)) if len(sig) > 10 else 0.65

    def bright_stamp(self, exclude_xy=(), half=6):
        """Per-exposure normalised stamps (n, 2h+1, 2h+1) of the brightest usable isolated star of the cutout and its sub-pixel
        positions; used as an empirical PSF for injections."""
        st = self.stars()
        st = st[(st.mag > 17.3) & (st.mag < 20.8) & (st.nn > 0.8) & (np.maximum(st.dx.abs(), st.dy.abs()) < self.c0 - 14) & (st.nvalid > 0.95 * self.n)]
        for ex, ey in exclude_xy: st = st[np.hypot(st.dx - ex, st.dy - ey) > 10]
        st = st.sort_values("mag")
        for _, s in st.iterrows():
            x, y = self.star_xy(int(s.row)); stamps = np.zeros((self.n, 2 * half + 1, 2 * half + 1)); good = True; nb = 0
            for i in range(self.n):
                ix, iy = int(round(x[i])), int(round(y[i]))
                sub = self.data[i][iy - half:iy + half + 1, ix - half:ix + half + 1].astype(float)
                if sub.shape != (2 * half + 1,) * 2: good = False; break
                if (self.dq[i][iy - 2:iy + 3, ix - 2:ix + 3] & (1 << 1)).any(): nb += 1
                yy, xx = np.mgrid[-half:half + 1, -half:half + 1]; rr = np.hypot(xx, yy)
                sub = sub - np.nanmedian(sub[rr > half - 1.5]); tot = np.nansum(sub[rr <= half - 1])
                stamps[i] = sub / tot if tot > 0 else 0
            if good and nb < 0.02 * self.n:
                bad = ~np.isfinite(stamps); ms = np.nanmean(np.where(bad, np.nan, stamps), axis=0)
                stamps = np.where(bad, ms[None], stamps)                      # NaN pixels of a stamp are replaced by the mean stamp
                return dict(row=int(s.row), sid=int(s.sid), mag=float(s.mag), x=x, y=y, stamps=stamps, half=half)
        return None

    def inject(self, data, stamp, qx, qy, flux_njy):
        """Add a point source of flux flux_njy[i] at cutout position (qx[i], qy[i]) to a copy of `data` (normalised cube)."""
        out = data.copy(); h = stamp["half"]
        for i in range(self.n):
            if not np.isfinite(flux_njy[i]) or flux_njy[i] == 0: continue
            fx_b = stamp["x"][i] - np.round(stamp["x"][i]); fy_b = stamp["y"][i] - np.round(stamp["y"][i])
            tx = qx[i] - fx_b; ty = qy[i] - fy_b                # where the stamp centre pixel has to land
            ix, iy = int(np.round(tx)), int(np.round(ty))
            st = ndimage.shift(stamp["stamps"][i], (ty - iy, tx - ix), order=3, mode="constant", cval=0.0)
            y1, y2, x1, x2 = iy - h, iy + h + 1, ix - h, ix + h + 1
            if y1 < 0 or x1 < 0 or y2 > self.S or x2 > self.S: continue
            out[i, y1:y2, x1:x2] += (flux_njy[i] / self.zp[i] / self.cm[i]) * st
        return out
