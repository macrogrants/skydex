"""Orphan-afterglow test (rule A5 of work/grb/trackA_rules.txt) on the fading sources of the transient agents.

For each fading source with photometry at >= 3 epochs in one filter: fit F = A (t - t0)^-alpha (weighted least squares,
A solved analytically, grid over alpha 0..4 and t0 from first epoch - 60 d to first epoch - 0.05 d). "Afterglow-like"
if 0.7 <= alpha <= 2.5 and chi2/dof < 3. Reported for comparison only (not a rule): a straight line in flux and the same
power law plus a constant (a host or blend contributes constant flux).  Two-epoch sources: "not testable".
Fluxes are taken as published by the other agents (read-only): vet_p1084_multiepoch.csv (lc_<filter> strings, nJy),
cls/vet2/lc_<id>.csv and cls/vet4/lc_<id>.csv (flux_nJy).
Outputs: work/grb/orphan_fits.csv
Run    : sh code/grb/gate.sh .venv/bin/python code/grb/15_orphan.py
"""
import os, sys, re, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fp import *
T2 = os.path.join(ROOT, "work/transients2")
IDS = ["P1084_F00", "P1084_F03", "P1084_F10", "P1084_F21", "C1020_F02", "C1049_F00", "C1049_T11", "D1062_039"]
lcs = {}
for f in glob.glob(os.path.join(T2, "summary/vet_*multiepoch.csv")):
    d = pd.read_csv(f)
    for r in d.itertuples():
        if r.id not in IDS: continue
        for c in d.columns:
            if c.startswith("lc_") and isinstance(getattr(r, c), str):
                pts = re.findall(r"(\d\d)-(\d\d):(-?[\d.]+)\(([\d.]+)\)", getattr(r, c))
                t = [Time("2026-%s-%sT12:00:00" % (m, dd)).mjd for m, dd, _, _ in pts]
                lcs.setdefault((r.id, c[3:]), (np.array(t), np.array([float(p[2]) for p in pts]), np.array([float(p[3]) for p in pts]), os.path.basename(f)))
for i in IDS:
    for f in sorted(glob.glob(os.path.join(T2, "cls/*/lc_%s.csv" % i))):
        d = pd.read_csv(f)
        for filt, g in d.groupby("filt"):
            g = g[pd.to_numeric(g.flux_nJy, errors="coerce").notna()]
            lcs.setdefault((i, filt), (g.mjd.values.astype(float), g.flux_nJy.values.astype(float), g.err_nJy.values.astype(float), os.path.relpath(f, T2)))
AL = np.arange(0.0, 4.001, 0.01)


def fit(t, F, E, const=False):
    best = (np.inf, None)
    for t0 in np.arange(t.min() - 60.0, t.min() - 0.05, 0.25):
        X = (t - t0)[None, :] ** (-AL[:, None]); w = 1 / E ** 2
        if not const:
            A = (X * F * w).sum(1) / (X * X * w).sum(1); c2 = ((F - A[:, None] * X) ** 2 * w).sum(1); k = np.argmin(c2)
            if c2[k] < best[0]: best = (c2[k], dict(alpha=AL[k], t0=t0, A=A[k]))
        else:
            for k, a in enumerate(AL):
                M = np.c_[X[k], np.ones_like(t)]; Wm = M * w[:, None]; p = np.linalg.lstsq(Wm.T @ M, Wm.T @ F, rcond=None)[0]; c2 = (((F - M @ p) ** 2) * w).sum()
                if c2 < best[0]: best = (c2, dict(alpha=a, t0=t0, A=p[0], C=p[1]))
    return best


rows = []
for i in IDS:
    keys = [k for k in lcs if k[0] == i]
    if not keys: rows.append(dict(id=i, filt="", n=0, verdict="no multi-epoch photometry found")); continue
    for k in keys:
        t, F, E, src = lcs[k]; o = np.argsort(t); t, F, E = t[o], F[o], E[o]; n = len(t)
        rec = dict(id=i, filt=k[1], n=n, src=src, first=Time(t[0], format="mjd").isot[:10], last=Time(t[-1], format="mjd").isot[:10], F_first=F[0], F_last=F[-1])
        if n < 3: rec["verdict"] = "not testable (two epochs)"; rows.append(rec); continue
        c2, p = fit(t, F, E); dof = n - 3; rec.update(alpha=p["alpha"], t0_before_first_d=t[0] - p["t0"], chi2=c2, dof=dof, chi2_dof=c2 / dof if dof > 0 else np.nan)
        lin = np.polyfit(t, F, 1, w=1 / E); rec["chi2_linear"] = float((((F - np.polyval(lin, t)) / E) ** 2).sum())
        if n >= 4:
            c2c, pc = fit(t, F, E, const=True); rec.update(alpha_plusconst=pc["alpha"], const_nJy=pc["C"], chi2_plusconst=c2c)
        good = (0.7 <= p["alpha"] <= 2.5) and dof > 0 and c2 / dof < 3
        rec["verdict"] = ("afterglow-like" if good else "not afterglow-like") if dof > 0 else "not testable (three epochs, three parameters)"; rows.append(rec)
R = pd.DataFrame(rows); R.to_csv(os.path.join(W, "orphan_fits.csv"), index=False); pd.set_option("display.width", 250); print(R.round(2).to_string(index=False))
