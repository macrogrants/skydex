#!/usr/bin/env python3
"""Motion confirmation on yearly unWISE slices (annual.py) with the static neighbours modelled.
1. statics(): static sources are located on the deep W1 stamp (a cold brown dwarf is nearly absent in W1 and its trail is smeared).
2. fit_track(): all W2 slices are fitted together: static sources at fixed positions with constant W2 flux, one source in linear
   motion with constant flux, one sky level per slice.  Also fitted: the same without the mover, and with a non-moving source
   whose flux may change every year (the 'variable star in a blend' alternative).
3. free positions: with the static fluxes fixed, the mover's position is fitted in every slice separately."""
import numpy as np
from scipy import ndimage as ndi
from scipy.optimize import least_squares
import planediff as pdf
import annual as an

def _stamp(im, x0, y0, H):
    xc, yc = int(round(x0)), int(round(y0)); return im[yc - H:yc + H + 1, xc - H:xc + H + 1], xc, yc

def statics(deep_w1, x0, y0, H=9, nsig=5.0, maxn=8):
    st, xc, yc = _stamp(deep_w1, x0, y0, H); md = np.nanmedian(st); sd = 1.4826 * np.nanmedian(abs(st - md)) + 1e-9
    sm = ndi.gaussian_filter(st - md, 0.8); pk = (sm == ndi.maximum_filter(sm, 3)) & (sm > nsig * sd * 0.45)
    yy, xx = np.nonzero(pk); o = np.argsort(-sm[yy, xx])[:maxn]; p0 = []
    for j in o: p0 += [st[yy[j], xx[j]] - md, xx[j] - H, yy[j] - H]
    Y, X = np.mgrid[-H:H + 1, -H:H + 1].astype(float); n = len(o)
    def f(p):
        m = np.full(st.shape, p[-1])
        for j in range(n): m = m + p[3 * j] * pdf.psf(X, Y, p[3 * j + 1], p[3 * j + 2], "w1")
        return ((m - st) / sd).ravel()
    lo = []; hi = []
    for j in range(n): lo += [0, p0[3 * j + 1] - 1.5, p0[3 * j + 2] - 1.5]; hi += [np.inf, p0[3 * j + 1] + 1.5, p0[3 * j + 2] + 1.5]
    r = least_squares(f, p0 + [md], bounds=(lo + [-np.inf], hi + [np.inf]))
    return [(r.x[3 * j + 1], r.x[3 * j + 2], r.x[3 * j]) for j in range(n)]      # stamp-centred pixel offsets, W1 peak

def fit_track(A, x0, y0, guess, H=9, band="w2", tref=2017.5, drop=()):
    """guess = (x, y, vx, vy) in stamp-centred pixels and pix/yr at tref.  Returns a dict of results."""
    T = np.array(an.YEARS); use = [k for k in range(len(T)) if k not in drop]
    S = []; sg = []
    for k in use:
        st, xc, yc = _stamp(A[band][0][k], x0, y0, H); S.append(st); sg.append(1.4826 * np.nanmedian(abs(st - np.nanmedian(st))) + 1e-9)
    S = np.array(S); sg = np.array(sg); t = T[use] - tref; n = len(use)
    stat = statics(A["deep"]["w1"], x0, y0, H); ns = len(stat); Y, X = np.mgrid[-H:H + 1, -H:H + 1].astype(float)
    P = [pdf.psf(X, Y, sx, sy, band) for sx, sy, _ in stat]
    ok = np.isfinite(S)
    def model(p, mover=True):
        fs = p[:ns]; F, x, y, vx, vy = p[ns:ns + 5]; c = p[ns + 5:]
        base = sum(fs[j] * P[j] for j in range(ns)) if ns else 0.0
        return np.array([base + c[i] + (F * pdf.psf(X, Y, x + vx * t[i], y + vy * t[i], band) if mover else 0.0) for i in range(n)])
    def res(p, mover=True): return (((model(p, mover) - S) / sg[:, None, None])[ok]).ravel()
    c0 = [np.nanmedian(s) for s in S]; F0 = max(np.nanmax(S[0]) - c0[0], sg[0])
    p0 = np.array([max(a, 0) * 0.5 for _, _, a in stat] + [F0, *guess] + c0)
    lo = np.array([0] * ns + [0, guess[0] - 4, guess[1] - 4, -1.5, -1.5] + [-np.inf] * n); hi = np.array([np.inf] * ns + [np.inf, guess[0] + 4, guess[1] + 4, 1.5, 1.5] + [np.inf] * n)
    r = least_squares(res, p0, bounds=(lo, hi), x_scale=np.array([F0] * ns + [F0, 1, 1, 0.1, 0.1] + [sg.mean()] * n))
    chi = float(r.fun @ r.fun); dof = ok.sum() - len(p0); sc = max(1.0, chi / dof)
    C = np.linalg.pinv(r.jac.T @ r.jac) * sc; e = np.sqrt(np.diag(C))
    # no mover at all
    pn = r.x.copy(); pn[ns] = 0
    rn = least_squares(lambda q: res(np.concatenate([q[:ns], [0, 0, 0, 0, 0], q[ns:]]), False), np.concatenate([r.x[:ns], r.x[ns + 5:]]))
    chi_none = float(rn.fun @ rn.fun)
    # one non-moving extra source with a free flux each year
    def resv(q):
        fs = q[:ns]; x, y = q[ns:ns + 2]; fk = q[ns + 2:ns + 2 + n]; c = q[ns + 2 + n:]
        base = sum(fs[j] * P[j] for j in range(ns)) if ns else 0.0; pp = pdf.psf(X, Y, x, y, band)
        m = np.array([base + c[i] + fk[i] * pp for i in range(n)]); return (((m - S) / sg[:, None, None])[ok]).ravel()
    q0 = np.concatenate([r.x[:ns], r.x[ns + 1:ns + 3], [r.x[ns]] * n, r.x[ns + 5:]])
    rv = least_squares(resv, q0, bounds=(np.concatenate([[0] * ns, [r.x[ns + 1] - 4, r.x[ns + 2] - 4], [0] * n, [-np.inf] * n]), np.concatenate([[np.inf] * ns, [r.x[ns + 1] + 4, r.x[ns + 2] + 4], [np.inf] * n, [np.inf] * n])))
    chi_var = float(rv.fun @ rv.fun)
    # free position in each slice, statics fixed
    free = []
    for i in range(n):
        def rf(q, i=i):
            m = sum(r.x[j] * P[j] for j in range(ns)) + q[3] + q[0] * pdf.psf(X, Y, q[1], q[2], band); return (((m - S[i]) / sg[i])[ok[i]]).ravel()
        xi, yi = r.x[ns + 1] + r.x[ns + 3] * t[i], r.x[ns + 2] + r.x[ns + 4] * t[i]
        ri = least_squares(rf, [r.x[ns], xi, yi, r.x[ns + 5 + i]], bounds=([0, xi - 3, yi - 3, -np.inf], [np.inf, xi + 3, yi + 3, np.inf]))
        Ci = np.linalg.pinv(ri.jac.T @ ri.jac) * max(1.0, (ri.fun @ ri.fun) / (ok[i].sum() - 4)); ei = np.sqrt(np.diag(Ci))
        free.append((T[use][i], ri.x[1], ri.x[2], ei[1], ei[2], ri.x[0], ei[0]))
    return dict(stat=stat, fs=r.x[:ns], F=r.x[ns], eF=e[ns], x=r.x[ns + 1], y=r.x[ns + 2], vx=r.x[ns + 3], vy=r.x[ns + 4], ex=e[ns + 1], ey=e[ns + 2], evx=e[ns + 3], evy=e[ns + 4],
                chi=chi, dof=int(dof), chi_none=chi_none, chi_var=chi_var, npar_var=len(q0), npar=len(p0), free=np.array(free), tref=tref, sg=sg, model=model(r.x), data=S, H=H, t=T[use])
