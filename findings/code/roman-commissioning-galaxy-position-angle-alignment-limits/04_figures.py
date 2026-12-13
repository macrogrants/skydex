import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = "work/muse_paalign/results"; W = "work/muse_paalign"
PR = pd.read_csv(f"{R}/pair_profiles.csv", dtype={"prog":str})
PC = pd.read_csv(f"{R}/psf_compare.csv", dtype={"prog":str})
SHF = pd.read_csv(f"{R}/pa_noise_splithalf.csv", dtype={"prog":str})
SHU = pd.read_csv(f"{R}/shuffle_summary.csv", dtype={"scope":str})
EDGES = np.array([30.,60.,120.,240.,480.,960.])
def shrink(p):
    print(p, os.path.getsize(p), flush=True)
    if os.path.getsize(p) > 140000:
        from PIL import Image
        im = Image.open(p); im.thumbnail((1100,1100)); im.convert("P", palette=1, colors=128).save(p, optimize=True)
        print(" downscaled", os.path.getsize(p), flush=True)
fig, axes = plt.subplots(1,2, figsize=(11,4.2))
ax = axes[0]
progs = ["1049","1062","1084"]
xpos = {"1049":0,"1062":1,"1084":2}
for sample, pa, c, lab, mk, off in [("galaxy_primary","pa_raw","#b03030","galaxies raw PA vs PSF","o",-0.18),("galaxy_primary","pa_corr","#3060b0","galaxies PSF-corrected PA vs PSF","s",0.0),("star","pa_raw","#60a060","stars raw PA vs PSF (reference)","^",0.18)]:
    g = PC[(PC["sample"]==sample)&(PC.pa==pa)]
    assert len(g)==3, (sample,pa,len(g))
    xs = np.array([xpos[str(p)]+off for p in g.prog.values])
    ax.errorbar(xs, g.C.values, yerr=g.C_sig.values, fmt=mk+"-", color=c, label=lab, ms=5)
ax.axhline(0,color="k",lw=0.8); ax.set_xticks([0,1,2]); ax.set_xticklabels(progs)
ax.set_xlabel("field (program)"); ax.set_ylabel("mean cos2(PA - PA_PSF)")
ax.set_title("C = mean cos2(deltaPA to local PSF)"); ax.legend(fontsize=7); ax.grid(alpha=0.3)
ax = axes[1]
for prog, c in [("1049","#b03030"),("1062","#3060b0"),("1084","#60a060")]:
    g = SHF[SHF.prog==prog].sort_values("ell_lo")
    assert len(g)==4, (prog,len(g))
    mid = (g.ell_lo.values+g.ell_hi.values)/2
    ax.plot(mid, g.median_abs_dpa_split_deg.values, "o-", color=c, label=prog, ms=5)
ax.axhline(25,color="k",lw=0.8,ls="--"); ax.axhline(20,color="k",lw=0.8,ls=":")
ax.set_xlabel("median ellipticity bin centre"); ax.set_ylabel("median |dPA| split-half (deg)")
ax.set_title("PA repeatability (split-half) vs ellipticity; dashed=25deg gate"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(f"{W}/fig_pa_psf.png", dpi=110); plt.close(fig)
shrink(f"{W}/fig_pa_psf.png")
fig, axes = plt.subplots(1,2, figsize=(11,4.2))
ax = axes[0]
for prog, c in [("1049","#b03030"),("1062","#3060b0"),("1084","#60a060"),("pooled","#000000")]:
    g = PR[(PR.kind=="primary_corr")&(PR.prog==prog)].sort_values("bin")
    assert len(g)==5, (prog,len(g))
    ax.errorbar(g.theta_mid.values, g.A.values, yerr=g.A_jk.values, fmt="o-", color=c, label=prog, ms=5)
ax.axhline(0,color="k",lw=0.8); ax.set_xscale("log")
ax.set_xlabel("pair separation theta (arcsec, geometric centre)"); ax.set_ylabel("A(r)=mean cos2(dPA) corr")
ax.set_title("Pairwise PA alignment, PSF-corrected"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
ax = axes[1]
g = PR[(PR.kind=="primary_corr")&(PR.prog=="pooled")].sort_values("bin")
ax.errorbar(g.theta_mid.values, g.A.values, yerr=g.A_jk.values, fmt="o-", color="#3060b0", label="pooled corr", ms=5)
g2 = PR[(PR.kind=="primary_raw")&(PR.prog=="pooled")].sort_values("bin")
assert len(g2)==5
ax.errorbar(g2.theta_mid.values, g2.A.values, yerr=g2.A_jk.values, fmt="s--", color="#b03030", label="pooled raw", ms=5)
g3 = PR[(PR.kind=="star_raw")&(PR.prog=="pooled")].sort_values("bin")
if len(g3):
    ax.errorbar(g3.theta_mid.values, g3.A.values, yerr=g3.A_jk.values, fmt="^-", color="#60a060", label="star-star raw", ms=5)
su = SHU[SHU.scope=="pooled"].sort_values("bin")
assert len(su)==5
tm = g.theta_mid.values
ax.fill_between(tm, su.trial_mean.values-su.trial_std.values, su.trial_mean.values+su.trial_std.values, color="#808080", alpha=0.25, label="PA shuffle 1sigma band")
ax.axhline(0,color="k",lw=0.8); ax.set_xscale("log")
ax.set_xlabel("pair separation theta (arcsec)"); ax.set_ylabel("A(r) pooled")
ax.set_title("Pooled alignment vs raw/star/shuffle nulls"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(f"{W}/fig_pairwise.png", dpi=110); plt.close(fig)
shrink(f"{W}/fig_pairwise.png")
for f in ["fig_pa_psf.png","fig_pairwise.png"]:
    from PIL import Image
    im = Image.open(f"{W}/{f}").convert("L")
    a = np.asarray(im)
    print(f, im.size, "nonwhite_frac", float(np.mean(a<245)), flush=True)
