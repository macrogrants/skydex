#!/usr/bin/env python
"""Step 8: light-curve shape features of the periodic survivors (date B), all with the pointing nuisance model
fitted jointly (projected basis):
  * refined frequency (3-harmonic fit maximised on a fine grid within +-0.6/T) and its uncertainty
    sigma_f = sqrt(6)/(pi T) * sigma_res / (A sqrt(N));
  * 4-harmonic Fourier fit at P = 1/f: A1..A4, R21, R31, phi21, phi31 (cosine series, phi_k1 = phi_k - k phi_1),
    peak-to-peak amplitude of the model (fraction and mag), rise fraction (minimum -> maximum), fraction of the
    cycle spent below mid-level (w50);
  * the same at 2P (frequencies f/2, f, 3f/2, 2f, 5f/2, 3f): F-test for the odd terms (unequal alternate minima or
    maxima => orbital period is 2P), depths of the two minima, difference of the two maxima (O'Connell), w50;
  * residual scatter, and the detrended light curve with the fitted nuisance model removed (saved for plots).
Output: work/lmcvar/sel/features.parquet, work/lmcvar/sel/cand_lc.npz
"""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V

S1 = os.path.join(V.W, "s1"); SEL = os.path.join(V.W, "sel")


def fit_proj(t, y, freqs, Q):
    """y (n, N) projected series; freqs (n, k) per-star frequencies; fits cos/sin at each -> coef (n, 2k), rss, n."""
    n, N = y.shape; k = freqs.shape[1]
    cols = []
    for j in range(k):
        ph = 2 * np.pi * freqs[:, j][:, None] * t[None]
        cols += [np.cos(ph) @ Q, np.sin(ph) @ Q]
    M = np.stack(cols, -1)
    ok = np.isfinite(y); y0 = np.where(ok, y, 0.0); Mw = M * ok[..., None]
    A = np.einsum("nek,nel->nkl", Mw, M); b = np.einsum("nek,ne->nk", Mw, y0)
    A += 1e-9 * np.eye(2 * k)[None] * np.maximum(np.trace(A, axis1=1, axis2=2), 1e-12)[:, None, None]
    c = np.linalg.solve(A, b[..., None])[..., 0]
    rss = (np.where(ok, y0 - np.einsum("nek,nk->ne", M, c), 0) ** 2).sum(1)
    return c, rss, ok.sum(1)


def model_curve(c, mult, nph=200):
    """Evaluate sum_j c_j cos/sin(2 pi mult_j phase) on a phase grid (unprojected)."""
    ph = np.arange(nph) / nph
    m = np.zeros((len(c), nph))
    for j, mu in enumerate(mult):
        m += c[:, 2 * j][:, None] * np.cos(2 * np.pi * mu * ph)[None] + c[:, 2 * j + 1][:, None] * np.sin(2 * np.pi * mu * ph)[None]
    return m


def shape_stats(m):
    """peak-to-peak, rise fraction (min -> next max), fraction below mid-level."""
    nph = m.shape[1]
    imin = m.argmin(1); imax = m.argmax(1)
    rise = ((imax - imin) % nph) / nph
    mid = (m.max(1) + m.min(1)) / 2
    return m.max(1) - m.min(1), rise, (m < mid[:, None]).mean(1)


if __name__ == "__main__":
    C = pd.read_parquet(os.path.join(SEL, "cand_periodic.parquet"))
    out = []; LCS = {}
    for det in V.DETS:
        ci = np.where(C.det.values == det)[0]
        if not len(ci): continue
        mt = np.load(os.path.join(S1, f"{det}_d1_meta.npz")); t = mt["t"]; good = mt["good"]; T = float(mt["T"]); tg = t[good]
        inf = pd.read_csv(os.path.join(V.LC, f"{det}_d1_exposures.csv")); nu = V.Nuisance(inf, good); Q = nu.Q
        a = pd.read_parquet(os.path.join(S1, f"{det}_d1_stars.parquet"), columns=["sid"]); row = {s: i for i, s in enumerate(a.sid.values)}
        r = np.load(os.path.join(S1, f"{det}_d1_r.npy"), mmap_mode="r")
        order = np.argsort([row[s] for s in C.sid.values[ci]]); ci = ci[order]
        y = np.array(r[[row[s] for s in C.sid.values[ci]]], "f8")[:, good]
        f0 = C.f.values[ci]; n = len(ci)
        # refine frequency with a 3-harmonic model
        best = np.full(n, np.inf); fb = f0.copy()
        for d in np.linspace(-0.6, 0.6, 49) / T:
            ft = f0 + d
            _, rss, _ = fit_proj(tg, y, np.c_[ft, 2 * ft, 3 * ft], Q)
            up = rss < best; best[up] = rss[up]; fb[up] = ft[up]
        yy = np.nansum(y ** 2, axis=1)
        # 4 harmonics at P
        c4, rss4, nn = fit_proj(tg, y, fb[:, None] * np.arange(1, 5)[None], Q)
        A = np.hypot(c4[:, 0::2], c4[:, 1::2]); phi = np.arctan2(-c4[:, 1::2], c4[:, 0::2])           # a cos + b sin = A cos(x + phi)
        m1 = model_curve(c4, [1, 2, 3, 4]); p2p, rise, w50 = shape_stats(m1)
        dof = nn - nu.npar - 8; sres = np.sqrt(rss4 / np.maximum(dof, 1))
        sig_f = np.sqrt(6) / (np.pi * T) * sres / (np.maximum(A[:, 0], 1e-9) * np.sqrt(nn))
        # double period: f/2 .. 3f  (6 terms), odd terms = f/2, 3f/2, 5f/2
        mult = np.array([0.5, 1, 1.5, 2, 2.5, 3])
        c6, rss6, _ = fit_proj(tg, y, fb[:, None] * mult[None], Q)
        c3e, rss3e, _ = fit_proj(tg, y, fb[:, None] * np.array([1, 2, 3])[None], Q)
        Fodd = ((rss3e - rss6) / 6) / (rss6 / np.maximum(nn - nu.npar - 12, 1))
        m2 = model_curve(c6, [1, 2, 3, 4, 5, 6])              # phase in units of 2P
        nph = m2.shape[1]; h = nph // 2
        # align: primary minimum = global min; secondary = min of the other half-cycle window
        imin = m2.argmin(1)
        roll = np.array([np.roll(m2[i], -imin[i]) for i in range(n)])
        q = nph // 4
        min1 = roll[:, 0]; min2 = roll[:, q:3 * q].min(1); max1 = roll[:, :h].max(1); max2 = roll[:, h:].max(1)
        top = np.maximum(max1, max2)
        p2p2, _, w50_2 = shape_stats(m2)
        res = pd.DataFrame(dict(det=det, sid=C.sid.values[ci], f_ref=fb, sig_f=sig_f, A1=A[:, 0], R21=A[:, 1] / A[:, 0], R31=A[:, 2] / A[:, 0], R41=A[:, 3] / A[:, 0],
                                phi21=(phi[:, 1] - 2 * phi[:, 0]) % (2 * np.pi), phi31=(phi[:, 2] - 3 * phi[:, 0]) % (2 * np.pi),
                                p2p=p2p, rise=rise, w50=w50, sres=sres, Fodd=Fodd, depth1=top - min1, depth2=top - min2, dmax=np.abs(max1 - max2),
                                p2p_2P=p2p2, w50_2P=w50_2, chi_red4=rss4 / np.maximum(dof, 1) / np.maximum(C.sig.values[ci] ** 2, 1e-12),
                                frac_var=1 - rss4 / np.maximum(yy, 1e-30)))
        out.append(res)
        for k, s in enumerate(C.sid.values[ci]): LCS[f"{det}_{s}"] = y[k].astype("f4")
        LCS["t_" + det] = tg.astype("f8")
        print(det, n, flush=True)
    Fz = pd.concat(out, ignore_index=True)
    Fz["P_ref_d"] = 1 / Fz.f_ref; Fz["sig_P_d"] = Fz.sig_f / Fz.f_ref ** 2
    with np.errstate(all="ignore"):
        Fz["amp_mag"] = 2.5 * np.log10((1 + Fz.p2p / 2) / np.maximum(1 - Fz.p2p / 2, 1e-3))
    Fz.to_parquet(os.path.join(SEL, "features.parquet"))
    np.savez_compressed(os.path.join(SEL, "cand_lc.npz"), **LCS)
    print(Fz.describe().T.round(4).to_string())
