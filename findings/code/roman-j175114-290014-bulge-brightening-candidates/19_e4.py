"""A third date for two-date candidates from the 10-12 visit (F106/F129/F158 only, no second date in those filters).
For achromatic lensing the star keeps its colours, so its F158 flux on 10-12 can be compared with the F158 flux
predicted from its own F184 flux on 10-08 and the local colour-colour relation of the comparison stars in the same
22-arcsec stamp:   c = m158(10-12) - m184(10-08)  against  x = m184(10-08) - m213(10-08)   (straight line, robust fit)
  d43 = c_target - c_relation(x_target)  = magnitude change 10-08 -> 10-12 if the change is achromatic
  null = robust scatter of the comparison stars about the relation (they are constant, so this is the SED scatter)
The same is done against 10-19 (d45 = change 10-19 -> 10-12; lensing needs d43 - d45 = D(10-08 -> 10-19)) and with
F129 as a check.  Aperture radius 0.2 arcsec.  Needs forced photometry run with FORCED_DIR=forced_e4 and filters
F158,F129,F184,F213 (06_forced.py).
Usage: 19_e4.py final.csv out.csv"""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
FOR = os.path.join(WORK, "forced_e4")


def med(z, filt, ep, key="F02"):
    f = np.array([str(x) for x in z["filt"]]); e = np.array([str(x) for x in z["ep"]]); k = (f == filt) & (e == ep)
    if not k.any():
        return None, np.nan
    with np.errstate(all="ignore"):
        return np.nanmedian(z[key][k], 0), float(np.mean(np.array(z["mjd"], float)[k]))


def rel(z, fa, ea, fb="F184", eb="E3"):
    """Residual of the target (index 0) from the colour-colour relation, null scatter, number of comparison stars."""
    A, tA = med(z, fa, ea); B, tB = med(z, fb, eb); K, _ = med(z, "F213", eb)
    if A is None or B is None or K is None:
        return None
    with np.errstate(all="ignore"):
        c = -2.5 * np.log10(A / B); x = -2.5 * np.log10(B / K)
    ok = np.isfinite(c) & np.isfinite(x) & (z["dist"] > 0.6) & (B > 0.2 * B[0]) & (B < 20 * B[0]); ok[0] = False
    if ok.sum() < 8 or not (np.isfinite(c[0]) and np.isfinite(x[0])):
        return None
    p = np.polyfit(x[ok], c[ok], 1)
    for it in range(3):
        r = c - np.polyval(p, x); s = 1.4826 * np.nanmedian(np.abs(r[ok] - np.nanmedian(r[ok]))); kk = ok & (np.abs(r) < 3 * max(s, 0.02))
        if kk.sum() >= 8:
            p = np.polyfit(x[kk], c[kk], 1)
    r = c - np.polyval(p, x); s = 1.4826 * np.nanmedian(np.abs(r[ok] - np.nanmedian(r[ok])))
    return dict(d=float(r[0]), null=float(s), n=int(ok.sum()), x_target=float(x[0]), x_lo=float(np.nanpercentile(x[ok], 5)), x_hi=float(np.nanpercentile(x[ok], 95)), mjd=tA)


if __name__ == "__main__":
    C = pd.read_csv(sys.argv[1]); rows = []
    for c in C.itertuples():
        p = os.path.join(FOR, f"{c.id}.npz"); r = dict(id=c.id)
        if not os.path.exists(p):
            r["status"] = "no E4 pixel data"; rows.append(r); continue
        z = np.load(p, allow_pickle=True)
        for f in ("F158", "F129"):
            for eb in ("E3", "E5"):
                q = rel(z, f, "E4", "F184", eb)
                if q:
                    r[f"d_{f}_E4_minus_{eb}"] = q["d"]; r[f"null_{f}_{eb}"] = q["null"]; r[f"n_{f}_{eb}"] = q["n"]; r["mjd_E4"] = q["mjd"]
                    r[f"x_in_range_{eb}"] = bool(q["x_lo"] - 0.1 <= q["x_target"] <= q["x_hi"] + 0.1)
        # control on constant dates: F184(E5) predicted from F184(E3) is what the pipeline already measures, so here only
        # the internal consistency  d(E4-E3) - d(E4-E5)  against the measured E3->E5 change is reported
        if "d_F158_E4_minus_E3" in r and "d_F158_E4_minus_E5" in r:
            r["implied_E3E5_F158"] = r["d_F158_E4_minus_E3"] - r["d_F158_E4_minus_E5"]
        r["status"] = "ok" if "d_F158_E4_minus_E3" in r or "d_F158_E4_minus_E5" in r else "no usable F158 relation"
        rows.append(r)
    T = pd.DataFrame(rows); T.to_csv(sys.argv[2], index=False)
    pd.set_option("display.width", 250); print(T.round(3).to_string(index=False))
