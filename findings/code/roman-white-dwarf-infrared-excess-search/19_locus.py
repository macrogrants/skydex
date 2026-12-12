"""Rule M3: empirical cross-check that does not use any model. For each Roman filter, the colour G(AB) - m_f of every searchable white dwarf
(not crowded, no neighbour) against Gaia BP-RP: running median and robust scatter in BP-RP; z_locus = (colour - locus) / robust scatter
(positive = redder than the locus = more infrared flux). -> work/wd/locus.csv (object x filter), work/wd/locus_curves.csv, figure locus.png"""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import pandas as pd
from wdmodel import V2AB
def rsd(x): x = np.asarray(x, float); x = x[np.isfinite(x)]; return 1.4826 * np.median(np.abs(x - np.median(x))) if len(x) else np.nan
T = pd.read_csv(W + "/wd_table.csv"); F = pd.read_csv(W + "/wd_filter.csv").merge(T[["iwd", "G", "bprp", "crowded", "neighbour", "sample", "meanAV", "v7", "s2_not_wd"]], on="iwd")
F["col"] = (F.G + V2AB["G"]) - F.ab; F["ok"] = ~F.crowded & ~F.neighbour & np.isfinite(F.bprp) & ~F.v7 & ~F.s2_not_wd; out = []; curves = []
for f, t in F.groupby("filt"):
    u = t[t.ok & (t.sample != "simbad")].sort_values("bprp")
    if len(u) < 20: continue
    # running median with a window of 25 objects (at least +-0.05 mag)
    xs = np.quantile(u.bprp, np.linspace(0.02, 0.98, 25)); med = []; sc = []
    for x in xs:
        d = np.abs(u.bprp.values - x); k = np.argsort(d)[:max(25, int((d < 0.05).sum()))]; med.append(np.median(u.col.values[k])); sc.append(rsd(u.col.values[k]))
    med = np.array(med); sc = np.array(sc); curves += [dict(filt=f, bprp=a, locus=b, rsd=c) for a, b, c in zip(xs, med, sc)]
    loc = np.interp(t.bprp, xs, med); s = np.interp(t.bprp, xs, sc); tt = t.assign(locus=loc, locus_rsd=s, z_locus=(t.col - loc) / np.hypot(s, 1.0857 * t.err / t.flux), outside=(t.bprp < xs[0]) | (t.bprp > xs[-1])); out.append(tt)
L = pd.concat(out); L[["iwd", "wd", "filt", "col", "bprp", "locus", "locus_rsd", "z_locus", "outside", "ok", "A", "B"]].to_csv(W + "/locus.csv", index=False); pd.DataFrame(curves).to_csv(W + "/locus_curves.csv", index=False)
print(L[L.ok].groupby("filt").agg(n=("z_locus", "size"), z_rsd=("z_locus", rsd), n_gt3=("z_locus", lambda x: int((x > 3).sum())), n_lt_m3=("z_locus", lambda x: int((x < -3).sum())), locus_rsd=("locus_rsd", "median")).to_string())
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fl = [f for f in FILTS if f in set(L.filt)]; fig, ax = plt.subplots(2, 4, figsize=(15, 7)); C = pd.DataFrame(curves)
for a, f in zip(ax.ravel(), fl):
    t = L[(L.filt == f) & L.ok]; a.plot(t.bprp, t.col, ".", ms=2, color="0.4"); c = C[C.filt == f]; a.plot(c.bprp, c.locus, "r-", lw=1); a.plot(c.bprp, c.locus + 3 * c.rsd, "r:", lw=0.8)
    a.set_title(f.upper() + "  n=%d" % len(t), fontsize=9); a.set_xlabel("Gaia BP-RP"); a.set_ylabel("G(AB) - %s(AB)" % f.upper()); a.set_xlim(-0.6, 1.6); lo, hi = np.nanpercentile(t.col, [1, 99]); a.set_ylim(lo - 0.5, hi + 1.0)
fig.tight_layout(); fig.savefig(W + "/locus.png", dpi=100)
