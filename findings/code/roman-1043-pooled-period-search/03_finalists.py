import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
"""L2-L4 refits, Baluev FAP, drop-one test, alias families, ranking/cap.
Input ls_top.csv (L1 = pow0>=18). Output finalists.csv (all L1 passers with gate columns), counts."""
import sys, json, warnings
sys.path.insert(0, "code")
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from astropy.timeseries import LombScargle

W = "work/muse_1043deepvar"
d = np.load(f"{W}/matrices.npz", allow_pickle=True)
rc, sig, z = d["rc"].astype(float), d["sig"].astype(float), d["z"].astype(float)
rca, siga = d["rca"].astype(float), d["siga"].astype(float)
sids, t, filt = d["sids"], d["t"], d["filt"].astype(str)
sig_eff = np.maximum(sig, 0.005)
is62 = filt == "f062"

def wfit(y, s, cols):
    """cols: list of basis vectors (same length). Returns coef, cov, chi2."""
    X = np.column_stack(cols); ok = np.isfinite(y) & np.isfinite(s)
    X, y, s = X[ok], y[ok], s[ok]
    w = 1.0 / s**2
    XtW = X.T * w
    try:
        cov = np.linalg.inv(XtW @ X); coef = cov @ (XtW @ y)
    except np.linalg.LinAlgError:
        return None, None, np.inf, ok
    resid = y - X @ coef
    return coef, cov, float((w * resid**2).sum()), ok

def amp_sig(coef, cov):
    a, b = coef[0], coef[1]; amp = float(np.hypot(a, b))
    if amp <= 0: return amp, np.inf
    var = (a*a*cov[0, 0] + b*b*cov[1, 1] + 2*a*b*cov[0, 1]) / (amp*amp)
    return amp, float(np.sqrt(max(var, 0)))

def single_pow(zz_row, td, fgrid):
    ok = np.isfinite(zz_row)
    y = zz_row[ok]; tt = td[ok]
    y = y - y.mean()
    var = np.maximum((y*y).sum() / len(y), 1e-12)
    arg = 2 * np.pi * np.outer(tt - tt.mean(), fgrid)
    C = np.cos(arg); S = np.sin(arg)
    c = y @ C; s = y @ S; cc = (C*C).sum(0); ss = (S*S).sum(0)
    P = 0.5 * (c*c/np.maximum(cc, 1e-9) + s*s/np.maximum(ss, 1e-9)) / var
    return float(P.max())

top = pd.read_csv(f"{W}/ls_top.csv")
l1 = top[top.pow0 >= 18.0].copy()
# ls_top catalogue columns were misjoined in the first 02 run (freq/power/row/sid were correct);
# rejoin catalogue data by sid from varstats here (amendment 2026-12-13, before gates ran).
vs0 = pd.read_csv(f"{W}/varstats.csv", index_col=0)
for c in ["ra", "dec", "mag_f062", "mag_f158", "n_f062", "n_f158", "n_dates", "chi2red", "p90p10"]:
    l1[c] = l1.sid.map(vs0[c])
print("L1 passers", len(l1), flush=True)
T = t.max() - t.min(); df = 1.0 / (5 * T); fgrid = np.arange(0.02, 20.0, df)
rows = []
for r in l1.itertuples():
    i = int(r.row); f0 = float(r.freq0); per0 = float(r.per0)
    ph = 2 * np.pi * f0 * t
    coef, cov, chi2f, ok = wfit(rc[i], sig_eff[i], [np.cos(ph), np.sin(ph), is62.astype(float), (~is62).astype(float)])
    if coef is None: continue
    amp, eamp = amp_sig(coef, cov)
    # per-filter
    fa = {}
    for nm, m in (("62", is62), ("158", ~is62)):
        c2, cv2, _, _ = wfit(np.where(m, rc[i], np.nan), sig_eff[i], [np.cos(ph), np.sin(ph), np.ones_like(t)])
        a2, ea2 = amp_sig(c2, cv2) if c2 is not None else (np.nan, np.inf)
        fa[nm] = (a2, ea2)
    # aper02 confirmation at same freq
    ca, cva, _, _ = wfit(rca[i], np.maximum(siga[i], 0.005), [np.cos(ph), np.sin(ph), is62.astype(float), (~is62).astype(float)])
    ampa, eampa = amp_sig(ca, cva) if ca is not None else (np.nan, np.inf)
    # drop-one: remove max |z| point, recompute batch-style power
    zi = z[i].copy(); jbad = int(np.nanargmax(np.abs(zi))); zi2 = zi.copy(); zi2[jbad] = np.nan
    pdrop = single_pow(zi2, t, fgrid)
    # Baluev FAP on pooled rc at best freq (astropy standard power)
    okm = np.isfinite(rc[i]) & np.isfinite(sig_eff[i])
    try:
        ls = LombScargle(t[okm], rc[i][okm], sig_eff[i][okm])
        pw = float(ls.power(f0, normalization="standard"))
        fap = float(ls.false_alarm_probability(pw, method="baluev"))
    except Exception as e:
        pw, fap = np.nan, np.nan
    L2 = (amp >= 0.03) and (amp >= 4 * eamp)
    L3 = (0.05 < per0 < 50.0) and (pdrop >= 12.0)
    L4 = (fa["62"][0] >= 2 * fa["62"][1]) and (fa["158"][0] >= 2 * fa["158"][1]) and np.isfinite(fa["62"][0])
    alias_only = float(r.pow1) >= 0.9 * float(r.pow0) if np.isfinite(r.pow1) else False
    rows.append(dict(row=i, sid=int(r.sid), ra=r.ra, dec=r.dec, mag_f062=r.mag_f062, mag_f158=r.mag_f158,
                     n_f062=int(r.n_f062), n_f158=int(r.n_f158), n_dates=int(r.n_dates), chi2red=r.chi2red, p90p10=r.p90p10,
                     per0=per0, pow0=float(r.pow0), per1=float(r.per1), pow1=float(r.pow1), per2=float(r.per2), pow2=float(r.pow2),
                     amp=amp, eamp=eamp, amp62=fa["62"][0], eamp62=fa["62"][1], amp158=fa["158"][0], eamp158=fa["158"][1],
                     ampa=ampa, eampa=eampa, pdrop=pdrop, fap_baluev=fap, ls_std_power=pw,
                     L2=bool(L2), L3=bool(L3), L4=bool(L4), alias_only=bool(alias_only),
                     pass_L1L4=bool(L2 and L3 and L4)))
    print(int(r.sid), f"P={per0:.4f}d pow={r.pow0:.1f} amp={amp:.3f} L2={L2} L3={L3} L4={L4} ap={ampa:.3f}", flush=True)

fin = pd.DataFrame(rows)
fin.to_csv(f"{W}/finalists_all_L1.csv", index=False)
elig = fin[fin.pass_L1L4].sort_values(["pow0", "sid"], ascending=[False, True]).copy()
elig["rank"] = np.arange(1, len(elig) + 1)
elig["pixel_cap"] = elig["rank"] <= 16
elig.to_csv(f"{W}/finalists_L1L4.csv", index=False)
counts = dict(L1=int(len(fin)), L1L4=int(len(elig)), cap16=int(elig.pixel_cap.sum()),
             L2=int(fin.L2.sum()) if len(fin) else 0, L3=int(fin.L3.sum()) if len(fin) else 0, L4=int(fin.L4.sum()) if len(fin) else 0)
json.dump(counts, open(f"{W}/counts_finalists.json", "w"), indent=1)
print(counts)
print(elig.head(30).to_string())
