"""Fit native-cadence trapezoids and check baseline variation and nearby sources."""

import h5py
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from scipy.spatial import cKDTree

from binning import centers, mad, masks, mjd, out, root
from binning import hours as t
from scan import read


def profile(x, c, d, f):
    return np.clip((0.5 - np.abs(x - c) / d) / f, 0, 1)


def getmodel(x, p):
    base, slope, depth, width, f, *times = p
    return (
        base + slope * (x - 10.0) - depth * sum(profile(x, c, width, f) for c in times)
    )


def huber(r):
    return np.sum(np.where(abs(r) < 2.5, r * r, 5 * abs(r) - 6.25))


def fitcurve(y, raw, ts, w, depth):
    valid = np.isfinite(y)
    x = t[valid]
    z = y[valid]
    err = max(mad(np.diff(y)) / np.sqrt(2), 0.00001)
    scale = max(1e-6, depth)
    start = [0, 0, scale, w * 1.22, 0.17, *ts]
    tol = min(1.25, w * 0.25 + 0.32)
    lower = [-np.inf, -np.inf, 0, max(0.22, w * 0.55), 0.025, *[c - tol for c in ts]]
    upper = [np.inf, np.inf, np.inf, min(8.0, 2.45 * w), 0.5, *[c + tol for c in ts]]

    def optim(start):
        return least_squares(
            lambda p: (getmodel(x, p) - z) / err,
            start,
            bounds=(lower, upper),
            loss="huber",
            f_scale=2.5,
            max_nfev=70,
            ftol=1.0e-7,
        )

    a = optim(start)
    if a.x[4] > 0.35 or a.x[4] < 0.065:
        alt = optim([0, 0, scale, w * 1.4, 0.30, *ts])
        if alt.cost < a.cost:
            a = alt
    if depth < 0.05:
        # Guard against local optima when contact times fall between samples.
        for contact in [0.065, 0.26, 0.475]:
            alt = optim([0, 0, scale, min(7.99, w / (1 - contact)), contact, *ts])
            if alt.cost < a.cost:
                a = alt
    base, slope, dp, d, f, *ts = a.x
    prof = np.array([profile(t, c, d, f) for c in ts])
    box = prof.sum(0)
    model = getmodel(t, a.x)
    resid = y - model
    off = valid & (box == 0)
    X = np.array([np.ones_like(t), (t - 10) / 10, *prof]).T
    # Native independent depth estimates and projection onto the raw series.
    good = valid & np.isfinite(raw)

    def linear(data, X, good):
        m = X[good]
        v = data[good]
        p = np.linalg.lstsq(m, v, rcond=None)[0]
        for _ in range(3):
            r = v - m @ p
            weight = np.minimum(1, 2.5 * max(mad(r), err) / np.maximum(abs(r), 1.0e-12))
            p = np.linalg.lstsq(m * weight[:, None], v * weight, rcond=None)[0]
        return p

    co = linear(y, X, valid)
    rawco = linear(raw, X, good)
    stdev = max(err, mad(resid[off]))
    cov = np.linalg.pinv(X[valid].T @ X[valid]) * stdev**2
    indep = -co[2:]
    sig = np.sqrt(np.maximum(1.0e-12, np.diag(cov)[2:]))
    diff = (
        abs(indep[0] - indep[-1])
        / np.sqrt(max(1.0e-14, cov[2, 2] + cov[-1, -1] - 2 * cov[2, -1]))
        if len(ts) > 1
        else 0.0
    )

    def shape(fixed):
        # Refit contact times for the triangular alternative
        def cost(p):
            return (getmodel(x, np.insert(p, 4, fixed)) - z) / err

        ans = least_squares(
            cost,
            np.delete(a.x, 4),
            bounds=(np.delete(lower, 4), np.delete(upper, 4)),
            loss="huber",
            f_scale=2.5,
            max_nfev=35,
        )
        return 2 * (ans.cost - a.cost)

    resid = np.clip(resid, -4 * stdev, 4 * stdev)
    # Residual excess in 30, 60, 120 and 180 minute sliding windows
    V = np.r_[0, valid.astype(int).cumsum()]
    R = np.r_[0, np.nancumsum(resid)]
    high = low = 0
    beta = 1.0
    for m in [14, 27, 54, 80]:
        n = V[m:] - V[:-m]
        near = (n > 0.65 * m) & (t[m - 1 :] - t[: len(t) - m + 1] < m * 0.05)
        zwin = (R[m:] - R[:-m])[near] / np.sqrt(n[near]) / stdev
        if len(zwin):
            low = max(low, -zwin.min())
            high = max(high, zwin.max())
            beta = max(beta, mad(zwin))
    left = ts[0] - d / 2
    right = ts[-1] + d / 2
    ncore = [int(np.sum((p > 0.5) & valid)) for p in prof]
    quality = min(
        [
            ((np.abs(t - c) < d / 2) & valid).sum()
            / max(1, (np.abs(t - c) < d / 2).sum())
            for c in ts
        ]
    )
    score = (
        dp * np.sqrt(np.sum(box[valid] ** 2) - np.sum(box[valid]) ** 2 / len(x)) / stdev
    )
    ret = dict(
        t1=ts[0],
        t2=ts[-1] if len(ts) > 1 else np.nan,
        mjd1=mjd[0] + ts[0] / 24,
        mjd2=mjd[0] + ts[-1] / 24 if len(ts) > 1 else np.nan,
        duration=d,
        ingress_frac=f,
        flat_h=d * (1 - 2 * f),
        depth=dp / (1 + base),
        raw_depth=-rawco[2:].mean(),
        trend=20 * slope,
        offset=base,
        amplitude=dp,
        dep1=indep[0],
        dep2=indep[-1] if len(ts) > 1 else np.nan,
        depth_diff_sigma=diff,
        min_snr=np.min(indep / sig),
        snr=score,
        red_factor=beta,
        snr_red=score / beta,
        noise=stdev,
        tri_delta=shape(0.499),
        resid_dip=low,
        resid_peak=high,
        cover=quality,
        min_points=min(ncore),
        pre=int(np.sum(valid & (t < left))),
        post=int(np.sum(valid & (t > right))),
        margin=min(left, t[-1] - right),
    )
    return ret, box, valid


def run():
    s = pd.read_csv(root / "sources.csv")
    a = pd.read_csv(out / "box_search.csv")
    cat = pd.DataFrame({"label": []})  # unused ancillary tag
    binned, _ = read()
    norm = binned[:, ::2] / a.baseline.to_numpy()[:, None] - 1
    xy = s[["x", "y"]].to_numpy()
    ids = np.flatnonzero(
        (s.nobs > 520)
        & (s.baseline > 50)
        & (s.baseline < 2000)
        & (s.psf_flags == 0)
        & (s.mad / s.baseline < 0.04)
    )
    tree = cKDTree(xy[ids])
    ep = pd.read_csv(root / "epochs.csv")
    records = []
    with h5py.File(root / "lmc.h5") as h, h5py.File(root / "screen.h5") as g:
        for key, sign in [
            ("single", 1),
            ("pair", 1),
            ("bright", -1),
            ("brightpair", -1),
        ]:
            for i in np.flatnonzero(a[key + "_score"] >= 6):
                r = a.iloc[i]
                ts = [r[key + "_t1_h"]]
                if key.endswith("pair"):
                    ts.append(r[key + "_t2_h"])
                y = sign * (g["flux"][i].astype(float) / r.baseline - 1)
                raw = sign * (h["phot/flux"][i].astype(float) / r.baseline - 1)
                w = r[key + "_width_h"]
                rec, box, valid = fitcurve(
                    y, raw, ts, w, r[key + "_depth_dn_s"] / r.baseline
                )
                p = h["phot"]
                near = (box > 0.5) & valid
                other = (box == 0) & valid
                cov = p["coverage"][i]
                chi = p["chi2"][i]
                # Project neighbors and instrument regressors onto the same fitted shape
                controls = ids[tree.query(xy[i], k=121)[1]]
                controls = controls[controls != i][:120]
                event = np.array([box[q].mean() for q in masks[::2]])
                X = np.column_stack([np.ones(len(event)), centers[::2] - 10, -event])
                comp = sign * np.nanmedian(norm[controls], 0)
                contrast = np.linalg.lstsq(X, comp, rcond=None)[0][2]
                inst = np.array(
                    [
                        ep.dx,
                        ep.dy,
                        ep.jitter,
                        g["epochs/scale"][:],
                        ep.comparison_scatter,
                    ]
                )[:, valid]
                corr = np.corrcoef(np.vstack([box[valid], inst]))[0, 1:]
                rec.update(
                    row=i,
                    label=int(r.label),
                    kind=key,
                    box_score=r[key + "_score"],
                    baseline=r.baseline,
                    local_depth=contrast,
                    inst_r=np.nanmax(abs(corr)),
                    psf_ratio=np.median(chi[near]) / max(0.01, np.median(chi[other])),
                    coverage=np.median(cov[near]),
                    wing_frac=np.mean(p["wing"][i][valid]),
                    var=int(r.label in cat.label.values),
                )
                records.append(rec)
            print(key, len(records), flush=True)
    f = pd.DataFrame(records).merge(
        s[
            [
                "row",
                "ra",
                "dec",
                "nn_distance",
                "psf_flags",
                "is_extended",
                "nobs",
                "centroid_fallback",
            ]
        ],
        on="row",
    )
    f.to_csv(out / "native_fits.csv", index=False, float_format="%.10g")


if __name__ == "__main__":
    run()
