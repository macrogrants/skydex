"""Stage B assessment from the forced photometry (20_forced.py): rules B1-B6, SED fit, type range, distance, and a contact sheet
of cutouts per candidate. The displaced blank positions go through the same rules (control d).
usage: 21_assess.py <field> <tag> [--sheets]
Output: work/ucd/<field>/stageB_<tag>.csv (candidates), stageB_<tag>_disp.csv (displaced control), stageB_<tag>_phot.csv
(per filter), sheets_<tag>/<name>.png"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
import json, glob, sedfit
args = sys.argv[1:]; sheets = "--sheets" in args; args = [a for a in args if a != "--sheets"]
field, tag = args[:2]; D = W + "/" + field
F = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(D + "/forced_%s*.parquet" % tag))], ignore_index=True)
F = F.drop_duplicates(["name", "ie", "det"])
FILT = [f for f in RFILT if f in set(F.filt)]


from stageb import assess, R, AB

rows = {"cand": [], "disp": []}; phot = []
F["kind2"] = F.kind.replace({"blank": "disp"})
for (kind, name), g in F[F.kind2.isin(["cand", "disp"])].groupby(["kind2", "name"]):
    rec, fl, er = assess(g, FILT); rec["name"] = name; rows[kind].append(rec)
    if kind == "cand":
        for f, a, b in zip(FILT, fl, er): phot.append(dict(name=name, filt=f, flux_njy=a, err_njy=b, sn=a / b if b > 0 else np.nan, mag=abmag(a) if a > 0 else np.nan, mag_2sig_limit=abmag(max(a, 0) + 2 * b) if np.isfinite(b) else np.nan, nexp=int((g.filt == f).sum())))
C = pd.DataFrame(rows["cand"]); Dp = pd.DataFrame(rows["disp"])
first = ["name", "pass_B", "B1", "B2", "B3", "B4", "B5", "B6", "type_best", "spt_lo", "spt_hi", "teff_lo", "teff_hi", "d_pc", "d_lo", "d_hi", "dchi2", "hardest", "chi2red_TY", "morph", "conc", "conc_err"]
for X_, fn in ((C, "stageB_%s.csv" % tag), (Dp, "stageB_%s_disp.csv" % tag)):
    if len(X_): X_[[c for c in first if c in X_] + [c for c in X_.columns if c not in first]].to_csv(D + "/" + fn, index=False)
pd.DataFrame(phot).to_csv(D + "/stageB_%s_phot.csv" % tag, index=False)
lines = ["field %s tag %s: candidates measured %d" % (field, tag, len(C))]
if len(C):
    k = np.ones(len(C), bool)
    for b in ("B1", "B2", "B3", "B4", "B5", "B6"):
        k &= C[b].values.astype(bool); lines.append("  after %s: %d" % (b, k.sum()))
if len(Dp):
    lines.append("displaced positions: %d measured, %d of them on a catalogued object (excluded below)" % (len(Dp), Dp.on_catalogued.sum())); Dp = Dp[~Dp.on_catalogued]
    lines.append("displaced control: %d blank positions measured; passing B1: %d; B1+B2: %d; all of B1-B6: %d" % (len(Dp), Dp.B1.sum(), (Dp.B1 & Dp.B2).sum(), Dp.pass_B.sum()))
    sn = Dp.get("sn_f129"); lines.append("  forced S/N(F129) at blank positions: median %.2f, MAD-sigma %.2f, fraction above 3: %.3f" % (np.nanmedian(sn), mad_sigma(sn), np.nanmean(sn > 3)))
open(D + "/stageB_%s_summary.txt" % tag, "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if sheets and len(C):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    os.makedirs(D + "/sheets_" + tag, exist_ok=True)
    cuts = {}
    for f in sorted(glob.glob(D + "/cut_%s*.npz" % tag)):
        z = np.load(f); cuts.update({k: z[k] for k in z.files})
    E = pd.read_csv(D + "/exposures.csv").set_index("ie")
    for _, c in C.iterrows():
        g = F[(F.name == c["name"]) & (F.kind == "cand")]
        nmax = max(g.groupby("filt").size().max(), 1); ncol = min(nmax, 8) + 1
        fig, ax = plt.subplots(len(FILT), ncol, figsize=(1.6 * ncol, 1.65 * len(FILT)), squeeze=False)
        for i, f in enumerate(FILT):
            q = g[g.filt == f].sort_values("mjd").head(8); st = []
            for j in range(ncol):
                a = ax[i][j]; a.set_xticks([]); a.set_yticks([])
                if j < len(q):
                    r = q.iloc[j]; v = cuts.get("%s|%d|%d" % (c["name"], r.ie, r.det))
                    if v is None: continue
                    im = v[:41 * 41].reshape(41, 41); sg = r.sig_pix if np.isfinite(r.sig_pix) and r.sig_pix > 0 else np.nanstd(im)
                    med = np.nanmedian(im); st.append(im - med)
                    a.imshow(im - med, origin="lower", cmap="gray_r", vmin=-2 * sg, vmax=8 * sg, interpolation="nearest")
                    a.plot([v[41 * 41] - 6, v[41 * 41] - 3], [v[41 * 41 + 1]] * 2, "r-", lw=0.8); a.plot([v[41 * 41]] * 2, [v[41 * 41 + 1] - 6, v[41 * 41 + 1] - 3], "r-", lw=0.8)
                    a.set_title("%s d%02d S/N %.1f" % (str(E.loc[r.ie, "t0"])[5:10], r.det, r.f02 / r.e02), fontsize=6, pad=1)
                elif j == ncol - 1 and st:
                    s_ = np.nanmedian(np.array(st), axis=0) if len(st) > 1 else st[0]; sg = mad_sigma(s_)
                    a.imshow(s_, origin="lower", cmap="gray_r", vmin=-2 * sg, vmax=8 * sg, interpolation="nearest"); a.set_title("median (not aligned)", fontsize=6, pad=1)
                else: a.axis("off")
            ax[i][0].set_ylabel("%s\nS/N %.1f" % (f.upper(), c.get("sn_" + f, np.nan)), fontsize=7)
        fig.suptitle("%s  %s  type %s [%s-%s]  dchi2 %.1f vs %s  conc %.2f+/-%.2f  pass %s" % (c["name"], field, c.get("type_best"), c.get("spt_lo"), c.get("spt_hi"), c.get("dchi2", np.nan), c.get("hardest"), c.get("conc", np.nan), c.get("conc_err", np.nan), c.pass_B), fontsize=7)
        fig.tight_layout(rect=(0, 0, 1, 0.97)); fig.savefig(D + "/sheets_%s/%s.png" % (tag, c["name"].replace(" ", "_")), dpi=110); plt.close(fig)
