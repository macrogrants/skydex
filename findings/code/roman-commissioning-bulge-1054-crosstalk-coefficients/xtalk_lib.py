"""muse_bulgecrosstalk library: frozen readout geometry and victim measurement.

Geometry (frozen in RULES.md, from the program-1062 vetting code): 32 output
channels of 128 raw columns per detector; raw column = science column + 4;
channel ca = raw // 128, offset o = raw % 128. Simultaneously read victim
columns in channel cv: "same" raw_v = 128*cv + o (neighbouring channels read
in opposite directions, so same-instant pairing is the "mirror" mapping for
odd channel parity in the hardware; BOTH mappings are measured for every
pair and labelled same/mirror exactly as defined here, so no parity
assumption is baked into the headline table).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np
from scipy.spatial import cKDTree

W_DET = 4088
H_DET = 4088


def channel_of(x):
    raw = int(x) + 4
    return raw // 128, raw % 128


def victim_x(x_agg, cv, kind):
    """Science victim column for aggressor science column x_agg, victim channel cv."""
    _, o = channel_of(x_agg)
    raw_v = 128 * cv + (o if kind == "same" else 127 - o)
    return raw_v - 4


def victim_x_offset(x_agg, cv, kind, doff=16):
    """Control victim column: offset-in-channel shifted by doff (not simultaneous)."""
    _, o = channel_of(x_agg)
    o2 = (o + doff) % 128
    raw_v = 128 * cv + (o2 if kind == "same" else 127 - o2)
    return raw_v - 4


def catalogue_arrays(cat):
    def col(n):
        return cat.column(n).to_numpy().astype(float) if n in cat.column_names else np.full(cat.num_rows, np.nan)
    x, y, pf = col("x_psf"), col("y_psf"), col("psf_flux")
    ok = np.isfinite(x) & np.isfinite(y)
    tree = cKDTree(np.column_stack([x[ok], y[ok]])) if ok.any() else None
    return x, y, pf, tree, ok


def select_aggressors(x, y, pf, tree, ok, ab_max=17.0, r_innov=12.0, frac=0.01, nmax=40, lo=60.0, hi=4028.0):
    """Frozen bright isolated aggressor selection. Returns index array into catalogue rows."""
    with np.errstate(invalid="ignore", divide="ignore"):
        ab = np.where(pf > 0, 31.4 - 2.5 * np.log10(np.where(pf > 0, pf, 1.0)), np.inf)
    cand = np.flatnonzero(ok & np.isfinite(ab) & (ab <= ab_max) & (x >= lo) & (x <= hi) & (y >= lo) & (y <= hi))
    if len(cand) == 0 or tree is None:
        return cand
    pts_ok = np.column_stack([x[ok], y[ok]])
    pf_ok = pf[ok]
    # map from catalogue row index to position in the ok-compressed arrays
    pos_in_ok = -np.ones(len(x), dtype=int)
    pos_in_ok[np.flatnonzero(ok)] = np.arange(int(ok.sum()))
    keep = []
    balls = tree.query_ball_point(np.column_stack([x[cand], y[cand]]), r=r_innov)
    for j, idx in enumerate(cand):
        neigh = balls[j]
        if len(neigh) <= 1:
            keep.append(idx)
            continue
        thr = frac * pf[idx]
        bad = False
        for q in neigh:
            if q == pos_in_ok[idx]:
                continue
            if np.isfinite(pf_ok[q]) and pf_ok[q] > thr:
                bad = True
                break
        if not bad:
            keep.append(idx)
    keep = np.array(keep, dtype=int)
    if len(keep) == 0:
        return keep
    order = keep[np.argsort(-pf[keep])]
    return order[:nmax]


# annulus 5-9 px offsets
_dy, _dx = np.mgrid[-9:10, -9:10]
_r2 = _dx ** 2 + _dy ** 2
ANN = np.column_stack([_dx[(_r2 >= 25) & (_r2 <= 81)].ravel(), _dy[(_r2 >= 25) & (_r2 <= 81)].ravel()])


def backgrounds(img, dq, tree, pts):
    """Median background and usable count at each point (x,y): annulus 5-9 px,
    DQ==0, >=3 px from any catalogue source. pts: (N,2) float array."""
    n = len(pts)
    bg = np.full(n, np.nan)
    cnt = np.zeros(n, dtype=int)
    if n == 0:
        return bg, cnt
    coords = (pts[:, None, :] + ANN[None, :, :]).reshape(-1, 2)
    xi = np.round(coords[:, 0]).astype(int)
    yi = np.round(coords[:, 1]).astype(int)
    inb = (xi >= 0) & (xi < img.shape[1]) & (yi >= 0) & (yi < img.shape[0])
    vals = np.full(len(coords), np.nan)
    if inb.any():
        xs, ys = xi[inb], yi[inb]
        v = img[ys, xs].astype(float)
        good = np.isfinite(v) & (dq[ys, xs] == 0)
        if tree is not None and good.any():
            dmin, _ = tree.query(coords[inb][good])
            g2 = np.flatnonzero(good)
            g2 = g2[dmin >= 3.0]
            vals[np.flatnonzero(inb)[g2]] = v[good][dmin >= 3.0]
        else:
            vals[np.flatnonzero(inb)[good]] = v[good]
    vals = vals.reshape(n, -1)
    cnt = np.sum(np.isfinite(vals), axis=1)
    with np.errstate(all="ignore"):
        bg = np.nanmedian(vals, axis=1)
    return bg, cnt


def ap3(img, dq, pts, bg):
    """3x3 aperture sum minus 9*bg at each point; NaN if any DQ in 3x3 or off-detector."""
    out = np.full(len(pts), np.nan)
    for i, (xf, yf) in enumerate(pts):
        x, y = int(round(xf)), int(round(yf))
        if not (1 <= x < img.shape[1] - 1 and 1 <= y < img.shape[0] - 1):
            continue
        box = img[y - 1:y + 2, x - 1:x + 2].astype(float)
        if not np.isfinite(box).all() or (dq[y - 1:y + 2, x - 1:x + 2] != 0).any():
            continue
        out[i] = float(box.sum() - 9.0 * bg[i])
    return out


def measure_frame(img, dq, x, y, pf, tree, ok, meta, forced_sel=None):
    """Measure all victim/control points for one detector-exposure.

    Returns (rows, diag). rows: list of dicts, one per usable victim point.
    diag: exclusion/selection counts (metrics only, frozen categories)."""
    diag = dict(ncat=int(ok.sum()), n_sel=0, n_agg_valid=0, n_victim_pts=0,
                ex_victim_offdet=0, ex_victim_cat=0, ex_victim_dq=0, ex_victim_bg=0,
                ex_no_control=0, n_rows=0)
    sel = select_aggressors(x, y, pf, tree, ok) if forced_sel is None else np.asarray(forced_sel)
    diag["n_sel"] = int(len(sel))
    if len(sel) == 0:
        return [], diag
    # aggressor peaks
    aggs = []
    for idx in sel:
        xc, yc = int(round(x[idx])), int(round(y[idx]))
        x0, x1 = max(xc - 2, 0), min(xc + 3, img.shape[1])
        y0, y1 = max(yc - 2, 0), min(yc + 3, img.shape[0])
        box = img[y0:y1, x0:x1].astype(float)
        if not np.isfinite(box).any():
            continue
        j = int(np.nanargmax(box))
        dy, dx = np.unravel_index(j, box.shape)
        xp, yp = x0 + int(dx), y0 + int(dy)
        ca, o = channel_of(xp)
        aggs.append(dict(idx=int(idx), xp=xp, yp=yp, ca=int(ca), o=int(o),
                         psf_flux=float(pf[idx]),
                         sat_peak=bool((int(dq[yp, xp]) & 2) != 0)))
    if not aggs:
        return [], diag
    # build all points: aggressor centres first, then victim/control per (agg, cv, kind)
    pts = [(a["xp"], a["yp"]) for a in aggs]
    recs = []  # (agg_i, cv, kind, vic_pt_idx, [ctrl_pt_idx...], offdet flag per point handled later)
    for i, a in enumerate(aggs):
        for cv in range(32):
            if cv == a["ca"]:
                continue
            for kind in ("same", "mirror"):
                xv = victim_x(a["xp"], cv, kind)
                vic = len(pts); pts.append((xv, a["yp"]))
                c1 = len(pts); pts.append((xv, a["yp"] + 37))
                c2 = len(pts); pts.append((xv, a["yp"] - 37))
                xv3 = victim_x_offset(a["xp"], cv, kind, 16)
                c3 = len(pts); pts.append((xv3, a["yp"]))
                recs.append((i, cv, kind, vic, (c1, c2, c3)))
    pts_arr = np.array(pts, dtype=float)
    diag["n_victim_pts"] = int(len(recs))
    bg, bgcnt = backgrounds(img, dq, tree, pts_arr)
    if tree is not None:
        dmin_all, _ = tree.query(pts_arr)
    else:
        dmin_all = np.full(len(pts), np.inf)
    xi = np.round(pts_arr[:, 0]).astype(int)
    yi = np.round(pts_arr[:, 1]).astype(int)
    inb = (xi >= 0) & (xi < img.shape[1]) & (yi >= 0) & (yi < img.shape[0])
    dq_at = np.full(len(pts), 1, dtype=int)
    dq_at[inb] = dq[yi[inb], xi[inb]]
    val = np.full(len(pts), np.nan)
    val[inb] = img[yi[inb], xi[inb]].astype(float)
    bgsub = val - bg
    usable = inb & (dq_at == 0) & (dmin_all >= 3.0) & (bgcnt >= 20) & np.isfinite(bgsub)
    # aggressor regressors
    agg_x = {}
    agg_ap3 = {}
    for i, a in enumerate(aggs):
        if np.isfinite(bgsub[i]) and bgsub[i] > 0:
            agg_x[i] = float(bgsub[i])
    if agg_x:
        ap_all = ap3(img, dq, pts_arr, bg)
    else:
        ap_all = np.full(len(pts), np.nan)
    diag["n_agg_valid"] = int(len(agg_x))
    rows = []
    for (i, cv, kind, vic, ctrls) in recs:
        if i not in agg_x:
            continue
        if not inb[vic]:
            diag["ex_victim_offdet"] += 1; continue
        if dmin_all[vic] < 3.0:
            diag["ex_victim_cat"] += 1; continue
        if dq_at[vic] != 0:
            diag["ex_victim_dq"] += 1; continue
        if bgcnt[vic] < 20 or not np.isfinite(bgsub[vic]):
            diag["ex_victim_bg"] += 1; continue
        clean = [c for c in ctrls if usable[c]]
        if not clean:
            diag["ex_no_control"] += 1; continue
        ctrl_mean = float(np.mean([bgsub[c] for c in clean]))
        a = aggs[i]
        rows.append(dict(
            exp=meta.get("exp", ""), det=meta.get("det", ""), filt=meta.get("filt", ""),
            date=meta.get("date", ""), agg_i=i, agg_idx=a["idx"], xp=a["xp"], yp=a["yp"],
            ca=a["ca"], cv=cv, kind=kind, dist=abs(cv - a["ca"]),
            sat_peak=int(a["sat_peak"]), x_agg=agg_x[i], agg_ap3=float(ap_all[i]) if np.isfinite(ap_all[i]) else np.nan,
            vic=float(bgsub[vic]), ctrl_mean=ctrl_mean, d=float(bgsub[vic] - ctrl_mean),
            vic_ap3=float(ap_all[vic]) if np.isfinite(ap_all[vic]) else np.nan,
            n_ctrl=len(clean),
        ))
    diag["n_rows"] = int(len(rows))
    return rows, diag


def clipped_origin(xv, yv, niter=3, clip=4.0):
    """Iterative sigma-clipped LS through the origin. Returns c, se, n_kept, n_total."""
    xv = np.asarray(xv, float); yv = np.asarray(yv, float)
    m = np.isfinite(xv) & np.isfinite(yv)
    xv, yv = xv[m], yv[m]
    n_tot = len(xv)
    if n_tot < 5 or np.sum(xv ** 2) <= 0:
        return np.nan, np.nan, 0, n_tot
    keep = np.ones(n_tot, dtype=bool)
    c = se = np.nan
    for _ in range(niter):
        xk, yk = xv[keep], yv[keep]
        if len(xk) < 5 or np.sum(xk ** 2) <= 0:
            break
        c = float(np.sum(xk * yk) / np.sum(xk * xk))
        resid = yv - c * xv
        rk = resid[keep]
        mad = np.median(np.abs(rk - np.median(rk)))
        scale = 1.4826 * mad
        if not np.isfinite(scale) or scale <= 0:
            break
        new_keep = np.abs(resid - np.median(rk)) <= clip * scale
        if int(new_keep.sum()) < 5:
            break
        if int((new_keep & keep).sum()) == int(keep.sum()) and int(new_keep.sum()) == int(keep.sum()):
            keep = new_keep
            break
        keep = new_keep
    xk, yk = xv[keep], yv[keep]
    if len(xk) >= 5 and np.sum(xk ** 2) > 0:
        c = float(np.sum(xk * yk) / np.sum(xk * xk))
        resid = yk - c * xk
        dof = max(len(xk) - 1, 1)
        se = float(np.sqrt(np.sum(resid ** 2) / dof / np.sum(xk ** 2)))
    return c, se, int(keep.sum()), n_tot
