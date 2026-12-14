import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
"""Two-eclipse (primary+secondary at phase 0.5) BLS machinery for muse_lmcebls.
Adapted from code/muse_1043ebls/blslib.py (coarse binned BLS, exact fits,
local frequency refinement; provenance stated in RULES.md). The template
here fits TWO faintward depths (primary window and the window half a cycle
later, same duration fraction q); the coarse score is SR1+SR2sec with both
windows required faintward."""
import numpy as np

NB = 20
QBINS = (1, 2, 3)  # q = 0.05, 0.10, 0.15 per eclipse
FMIN, FMAX = 2.22, 25.0

def freq_grid(t):
    T = float(np.max(t) - np.min(t))
    df = 1.0 / (6.0 * T)
    return np.arange(FMIN, FMAX + 0.5 * df, df), df, T

def demean_rows(Y, W):
    Y0 = np.where(np.isfinite(Y), Y, 0.0); W0 = np.where(np.isfinite(Y) & (W > 0), W, 0.0)
    wm = W0.sum(1); safe = np.where(wm > 0, wm, 1.0)
    ym = (W0 * Y0).sum(1) / safe
    return np.where(W0 > 0, Y0 - ym[:, None], 0.0), W0

def batch_coarse2(Y, W, t, freqs):
    """Y (n,ncol) mag (nan invalid), W weights (0 invalid). Returns
    bestSR2, f_best, q_best, startbin_best, nin1_best."""
    n = Y.shape[0]
    yd, W0 = demean_rows(Y.astype(np.float64), W.astype(np.float64))
    wy = (W0 * yd).astype(np.float32); Wf = W0.astype(np.float32)
    mask = (Wf > 0).astype(np.float32)
    Wtot = Wf.sum(1).astype(np.float64)
    bestSR = np.full(n, -1.0); bestf = np.full(n, np.nan); bestq = np.full(n, np.nan)
    beststart = np.zeros(n, dtype=int); bestnin = np.zeros(n, dtype=int)
    cols = np.arange(len(t)); half = NB // 2
    for f in freqs:
        b = (((t * f) % 1.0) * NB).astype(int) % NB
        B = np.zeros((len(t), NB), dtype=np.float32); B[cols, b] = 1.0
        S = wy @ B; R = Wf @ B; C = mask @ B
        S2 = np.concatenate([np.zeros((n, 1), np.float32), np.cumsum(np.concatenate([S, S], axis=1), axis=1)], axis=1)
        R2 = np.concatenate([np.zeros((n, 1), np.float32), np.cumsum(np.concatenate([R, R], axis=1), axis=1)], axis=1)
        C2 = np.concatenate([np.zeros((n, 1), np.float32), np.cumsum(np.concatenate([C, C], axis=1), axis=1)], axis=1)
        srs = []
        for qb in QBINS:
            s1 = S2[:, qb:qb + NB] - S2[:, :NB]; r1 = R2[:, qb:qb + NB] - R2[:, :NB]; c1 = C2[:, qb:qb + NB] - C2[:, :NB]
            idx2 = (np.arange(NB) + half) % NB
            s2v = s1[:, idx2]; r2v = r1[:, idx2]; c2v = c1[:, idx2]
            d1 = r1 * (1.0 - r1 / np.maximum(Wtot[:, None], 1e-30)); d2 = r2v * (1.0 - r2v / np.maximum(Wtot[:, None], 1e-30))
            ok = (d1 > 1e-30) & (d2 > 1e-30) & (r1 > 0) & (r2v > 0) & (c1 >= 2) & (c2v >= 2) & (s1 > 0) & (s2v > 0) \
                 & (r1 / np.maximum(Wtot[:, None], 1e-30) < 0.9) & (r2v / np.maximum(Wtot[:, None], 1e-30) < 0.9)
            sr = np.where(ok, s1 * s1 / np.where(ok, d1, 1.0) + s2v * s2v / np.where(ok, d2, 1.0), 0.0).astype(np.float32)
            srs.append(sr)
        SRall = np.concatenate(srs, axis=1)
        j = SRall.argmax(1); jv = SRall[np.arange(n), j]
        upd = jv > bestSR
        if upd.any():
            qi = j[upd] // NB; st = j[upd] % NB
            bestSR[upd] = jv[upd]; bestf[upd] = f
            bestq[upd] = [QBINS[q] / NB for q in qi]; beststart[upd] = st
            rows_upd = np.where(upd)[0]
            for qii, qb in enumerate(QBINS):
                sel = qi == qii
                if sel.any():
                    rr = rows_upd[sel]; ss = st[sel]
                    bestnin[rr] = (C2[rr, qb + ss] - C2[rr, ss]).astype(int)
    return bestSR, bestf, bestq, beststart, bestnin

def _solve2(Yd, W0, I1, I2):
    valid = W0 > 0
    wm = W0.sum(1); safe = np.where(wm > 0, wm, 1.0)
    i1 = np.where(valid, I1 - (W0 * I1).sum(1)[:, None] / safe[:, None], 0.0)
    i2 = np.where(valid, I2 - (W0 * I2).sum(1)[:, None] / safe[:, None], 0.0)
    yd = np.where(valid, Yd, 0.0)
    a = (W0 * i1 * i1).sum(1); b = (W0 * i1 * i2).sum(1); c = (W0 * i2 * i2).sum(1)
    r1 = (W0 * yd * i1).sum(1); r2 = (W0 * yd * i2).sum(1)
    det = a * c - b * b
    ok = det > 1e-300
    D1 = np.where(ok, (c * r1 - b * r2) / np.where(ok, det, 1.0), 0.0)
    D2 = np.where(ok, (a * r2 - b * r1) / np.where(ok, det, 1.0), 0.0)
    s1 = np.where(ok, np.sqrt(np.maximum(c / np.where(ok, det, 1.0), 0.0)), np.inf)
    s2 = np.where(ok, np.sqrt(np.maximum(a / np.where(ok, det, 1.0), 0.0)), np.inf)
    dchi2 = D1 * r1 + D2 * r2
    return D1, s1, D2, s2, dchi2

def exact_rows2(Y, W, t, freqs_row, q_row, start_row):
    """Vectorised exact two-depth fit. start_row in bins (float ok)."""
    yd, W0 = demean_rows(Y.astype(np.float64), W.astype(np.float64))
    phase = (t[None, :] * np.asarray(freqs_row)[:, None]) % 1.0
    start = np.asarray(start_row, dtype=float) / NB
    q = np.asarray(q_row)[:, None]
    I1 = (((phase - start[:, None]) % 1.0) < q).astype(float)
    I2 = (((phase - start[:, None] - 0.5) % 1.0) < q).astype(float)
    D1, s1, D2, s2, dchi2 = _solve2(yd, W0, I1, I2)
    valid = W0 > 0
    in1 = (I1 > 0) & valid; in2 = (I2 > 0) & valid
    return D1, s1, D2, s2, dchi2, in1, in2

def cycle_counts(t, f_row, start_row, inmask, offset):
    """Distinct cycles among inmask points per row (vectorised over a
    bounded cycle span; t*f-start cycle index)."""
    C = np.floor(t[None, :] * np.asarray(f_row)[:, None] - np.asarray(start_row, dtype=float)[:, None] / NB - offset)
    big = np.where(inmask, C, np.inf)
    base = big.min(1)
    cnt = np.zeros(len(C), dtype=int)
    span = 30
    for d in range(span + 1):
        cnt += (inmask & (C == base[:, None] + d)).any(1)
    return np.where(np.isfinite(base), cnt, 0)

def process_rows(Y, W, t, freqs, df, stage=None):
    """Coarse screen + exact refinement (k=-10..10 steps of df/10) + gates
    E1,E2,E3,E6 (no split/aperture). Returns dict of per-row arrays.
    stage optionally = (SR, f_best, q_best, startbin) from a prior screen."""
    if stage is None:
        SR, fb, qb, stb, _ = batch_coarse2(Y, W, t, freqs)
    else:
        SR, fb, qb, stb = stage
    n = Y.shape[0]
    D1 = np.zeros(n); s1 = np.full(n, np.inf); D2 = np.zeros(n); s2 = np.full(n, np.inf)
    dchi2 = np.zeros(n); fbest = fb.copy(); bestscore = np.full(n, -np.inf)
    for k in range(-10, 11):
        fk = fb + k * df / 10.0
        a, sa, b, sb, dc, _, _ = exact_rows2(Y, W, t, fk, qb, stb)
        score = np.where(a > 0, dc, dc - 1e18)
        upd = score > bestscore
        D1[upd] = a[upd]; s1[upd] = sa[upd]; D2[upd] = b[upd]; s2[upd] = sb[upd]; dchi2[upd] = dc[upd]
        bestscore[upd] = score[upd]; fbest[upd] = fk[upd]
    _, _, _, _, _, in1, in2 = exact_rows2(Y, W, t, fbest, qb, stb)
    n1 = in1.sum(1); n2 = in2.sum(1)
    cyc1 = cycle_counts(t, fbest, stb, in1, 0.0)
    cyc2 = cycle_counts(t, fbest, stb, in2, 0.5)
    P = 1.0 / fbest
    E1 = (dchi2 >= 50) & (D1 >= 0.15) & (D1 / s1 >= 6)
    E2 = (D2 >= 0.05) & (D2 / s2 >= 3) & (D2 <= 2.5 * np.maximum(D1, 0.0)) & (D1 > 0)
    E3 = (n1 >= 4) & (n2 >= 4) & (cyc1 >= 2) & (cyc2 >= 2)
    E6 = (P > 0.040) & (P < 0.450)
    return dict(SR2=SR, f_best=fbest, P_best=P, q=qb, startbin=stb, D1=D1, sigma_D1=s1,
                D2=D2, sigma_D2=s2, dchi2=dchi2, n_in1=n1, n_in2=n2, cyc1=cyc1, cyc2=cyc2,
                E1=E1, E2=E2, E3=E3, E6=E6)

def exact_single2(t, y, w, f, qfrac, startfrac):
    ok = np.isfinite(y) & np.isfinite(w) & (w > 0)
    if ok.sum() < 5:
        return dict(D1=0.0, sigma_D1=np.inf, D2=0.0, sigma_D2=np.inf, dchi2=0.0, n1=0, n2=0,
                    in1=np.zeros(len(y), bool), in2=np.zeros(len(y), bool), cyc1=0, cyc2=0)
    tt, yy, ww = t[ok], y[ok], w[ok]
    phase = (tt * f) % 1.0
    m1 = ((phase - startfrac) % 1.0) < qfrac
    m2 = ((phase - startfrac - 0.5) % 1.0) < qfrac
    yd = yy.copy(); i1 = m1.astype(float); i2 = m2.astype(float)
    wm = ww.sum()
    yd = yy - (ww * yy).sum() / wm; i1 = i1 - (ww * i1).sum() / wm; i2 = i2 - (ww * i2).sum() / wm
    M = np.array([[float((ww * i1 * i1).sum()), float((ww * i1 * i2).sum())],
                  [float((ww * i1 * i2).sum()), float((ww * i2 * i2).sum())]])
    rhs = np.array([float((ww * yd * i1).sum()), float((ww * yd * i2).sum())])
    det = M[0, 0] * M[1, 1] - M[0, 1] ** 2
    if det <= 1e-300:
        return dict(D1=0.0, sigma_D1=np.inf, D2=0.0, sigma_D2=np.inf, dchi2=0.0, n1=int(m1.sum()), n2=int(m2.sum()),
                    in1=_full(ok, m1, len(y)), in2=_full(ok, m2, len(y)), cyc1=0, cyc2=0)
    cov = np.linalg.inv(M); D = cov @ rhs
    in1 = _full(ok, m1, len(y)); in2 = _full(ok, m2, len(y))
    cyc1 = len(np.unique(np.floor(tt[m1] * f - startfrac))) if m1.any() else 0
    cyc2 = len(np.unique(np.floor(tt[m2] * f - startfrac - 0.5))) if m2.any() else 0
    return dict(D1=float(D[0]), sigma_D1=float(np.sqrt(cov[0, 0])), D2=float(D[1]), sigma_D2=float(np.sqrt(cov[1, 1])),
                dchi2=float(D @ rhs), n1=int(m1.sum()), n2=int(m2.sum()), in1=in1, in2=in2,
                cyc1=int(cyc1), cyc2=int(cyc2))

def _full(ok, m, N):
    out = np.zeros(N, bool); out[np.where(ok)[0]] = m; return out

def split_gate(t, y, w, f, qfrac, startfrac):
    """E4: each time-half (by valid points) must show D1>0.05 & >=2sigma and D2>0."""
    ok = np.isfinite(y) & np.isfinite(w) & (w > 0)
    idx = np.where(ok)[0]; h = len(idx) // 2
    halves = []
    for sel in (idx[:h], idx[h:]):
        keep = np.zeros(len(y), bool); keep[sel] = True
        yy = np.where(keep, y, np.nan); ww = np.where(keep, w, 0.0)
        halves.append(exact_single2(t, yy, ww, f, qfrac, startfrac))
    okall = all((hh["D1"] > 0.05) and (hh["D1"] / hh["sigma_D1"] >= 2) and (hh["D2"] > 0) for hh in halves)
    return bool(okall), halves

def top_peaks2_single(t, y, w, freqs, npeak=5):
    """Per-frequency coarse SR2 for one source; top peaks >=5*df apart."""
    ok = np.isfinite(y) & np.isfinite(w) & (w > 0)
    tt, yy, ww = t[ok], y[ok], w[ok]
    yd, W0 = demean_rows(yy[None, :], ww[None, :]); yd = yd[0]
    Wtot = ww.sum(); wy = ww * yd; half = NB // 2
    per = np.zeros(len(freqs))
    for fi, f in enumerate(freqs):
        b = (((tt * f) % 1.0) * NB).astype(int) % NB
        bw = np.bincount(b, weights=ww, minlength=NB); by = np.bincount(b, weights=wy, minlength=NB)
        bc = np.bincount(b, minlength=NB).astype(float)
        def wins(v, qb):
            v2 = np.concatenate([[0.0], np.cumsum(np.concatenate([v, v]))])
            return v2[qb:qb + NB] - v2[:NB]
        fb = 0.0
        for qb in QBINS:
            s1 = wins(by, qb); r1 = wins(bw, qb); c1 = wins(bc, qb)
            idx2 = (np.arange(NB) + half) % NB
            s2v = s1[idx2]; r2v = r1[idx2]; c2v = c1[idx2]
            d1 = r1 * (1 - r1 / Wtot); d2 = r2v * (1 - r2v / Wtot)
            good = (d1 > 1e-300) & (d2 > 1e-300) & (c1 >= 2) & (c2v >= 2) & (s1 > 0) & (s2v > 0)
            sr = np.where(good, s1 * s1 / np.where(good, d1, 1.0) + s2v * s2v / np.where(good, d2, 1.0), 0.0)
            fb = max(fb, float(sr.max()) if len(sr) else 0.0)
        per[fi] = fb
    df = freqs[1] - freqs[0] if len(freqs) > 1 else 0.19
    order = np.argsort(per)[::-1]; ch = []
    for i in order:
        if all(abs(freqs[i] - freqs[j]) >= 5 * df for j in ch): ch.append(int(i))
        if len(ch) >= npeak: break
    return [(float(freqs[i]), float(1.0 / freqs[i]), float(per[i])) for i in ch]
