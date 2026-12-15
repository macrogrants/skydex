"""Temporary-capture classifier on a Jovicentric trajectory (t, x, v):
  - capture region: r < 3 R_H (Qi & de Ruiter 2018; Wang et al. MNRAS 2024/2025 criterion)
  - TC: enter, exit, >= 2 Jovicentric pericentres (local minima of r) while inside
  - also report time with E_J < 0 inside R_H (classic Carusi-Valsecchi TSC) and rmin."""
import numpy as np
MUJ = 2.9591220828559115e-4 * 126712764.1 / 1.32712440041279419e11
RH = 0.35483


def episodes(t, x, v, rfac=3.0):
    r = np.linalg.norm(x, axis=1)
    E = 0.5 * (v ** 2).sum(1) - MUJ / r
    inside = r < rfac * RH
    idx = np.nonzero(inside)[0]
    out = []
    if not len(idx):
        return out
    for s in np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1):
        if s[0] == 0 or s[-1] == len(r) - 1:
            closed = False
        else:
            closed = True
        rr = r[s]
        # pericentres: interior local minima, using rdot sign change (robust to sampling)
        rdot = (x[s] * v[s]).sum(1)
        nper = int(np.sum((rdot[:-1] < 0) & (rdot[1:] >= 0)))
        inner = (rr < RH) & (E[s] < 0)
        dt = np.median(np.diff(t))
        out.append(dict(yr0=2000 + (t[s[0]] - 2451545) / 365.25, yr1=2000 + (t[s[-1]] - 2451545) / 365.25,
                        dur=(t[s[-1]] - t[s[0]]) / 365.25, nper=nper, rmin=float(rr.min()), closed=closed,
                        tsc_yr=float(inner.sum() * dt / 365.25), Emin=float(E[s].min())))
    return out
