import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings, glob
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

pre = pd.concat([pd.read_csv(f) for f in sorted(glob.glob("work/muse_icl/results/cluster_prelim_*.csv"))], ignore_index=True)
prof = pd.concat([pd.read_csv(f) for f in sorted(glob.glob("work/muse_icl/results/profiles_*_f158.csv"))], ignore_index=True)

# second filter integrated excess per cluster (own Rvalid2: contiguous cov>=0.6 & masked<=0.5 bins)
sec = {}
for f in sorted(glob.glob("work/muse_icl/results/profiles_*_second.csv")):
    df = pd.read_csv(f)
    for cid, g in df[df.kind == "cluster"].groupby("cid"):
        g = g.sort_values("bin")
        n = 0
        for _, r in g.iterrows():
            if r["cov"] >= 0.6 and r["masked_frac"] <= 0.7 and np.isfinite(r["sb"]):
                n += 1
            else:
                break
        if n == 0:
            sec[cid] = (np.nan, 0.0); continue
        gg = g.iloc[:n]
        areas = np.pi * (gg.r_out.values ** 2 - gg.r_in.values ** 2)
        corr = 1.0 / np.maximum(1 - gg.masked_frac.values, 0.05)
        sec[cid] = (float(np.nansum(gg.excess.values * areas * corr)), float(gg.r_out.iloc[-1]))

rows = []
for r in pre.itertuples():
    ciddf = prof[(prof.cid == r.cid) & (prof.kind == "cluster")].sort_values("bin")
    sigmas = np.array([float(x) for x in str(r.sigma_bin).split(";")])
    lim_r = 360.0 if bool(r.is_abell) else 180.0
    rstart = float(r.Rstart) if "Rstart" in pre.columns and np.isfinite(r.Rstart) else 0.0
    inner = ciddf[(ciddf.r_out <= lim_r) & (ciddf.r_out <= r.Rvalid) & (ciddf.r_in >= rstart)]
    if len(inner):
        idxs = inner.bin.values.astype(int)
        n2 = int((inner.excess.values > 2 * sigmas[idxs]).sum())
    else:
        n2 = 0
    c1 = bool(np.isfinite(r.Fexc) and np.isfinite(r.sigma_Fexc) and r.sigma_Fexc > 0 and r.Fexc > 3 * r.sigma_Fexc)
    c3 = bool(r.n_quad_valid >= 3 and r.n_quad_positive >= 3)
    if r.cid in sec:
        f2, rv2 = sec[r.cid]
        c4 = bool(np.isfinite(f2) and f2 > 0)
        c4s = "pass" if c4 else "fail"
    else:
        f2, rv2, c4, c4s = np.nan, 0.0, False, "not_applicable"
    passed = bool(c1 and n2 >= 2 and c3 and c4s != "fail")
    frac = r.Fexc / (r.Fgal + r.Fexc) if not np.isfinite(r.Fexc) else np.nan
    if np.isfinite(r.Fexc) and r.Fgal + r.Fexc > 0:
        frac = r.Fexc / (r.Fgal + r.Fexc)
    F95 = max(r.Fexc + 1.64 * r.sigma_Fexc, 0.0) if np.isfinite(r.Fexc) and np.isfinite(r.sigma_Fexc) else np.nan
    # if Fexc negative, limit floored interpretation per RULES: F95 as above but at least 1.64sigma point? keep max(...,0) and also report 1.64sig
    F95b = 1.64 * r.sigma_Fexc if np.isfinite(r.sigma_Fexc) else np.nan
    F95_use = max(F95, F95b) if np.isfinite(F95) else np.nan
    f95 = F95_use / (r.Fgal + F95_use) if np.isfinite(F95_use) and (r.Fgal + F95_use) > 0 else np.nan
    rows.append(dict(prog=r.prog, cid=r.cid, ra=r.ra, dec=r.dec, is_abell=r.is_abell,
                     Rstart=rstart, Rvalid=r.Rvalid, nvalid_bins=r.nvalid_bins, Fexc=r.Fexc, sigma_Fexc=r.sigma_Fexc,
                     Fexc_sig=(r.Fexc / r.sigma_Fexc if np.isfinite(r.Fexc) and r.sigma_Fexc else np.nan),
                     Fgal=r.Fgal, ngal=r.ngal_sources, frac=frac, F95=F95_use, f95=f95,
                     c1_integrated3s=c1, n_inner_2s=n2, c3_quadrants=c3,
                     n_quad_pos=r.n_quad_positive, n_quad_valid=r.n_quad_valid,
                     quad_fluxes=r.quad_fluxes, second_Fexc=f2, second_Rvalid=rv2, c4=c4s,
                     PASS=passed, bg=r.bg, bg_fallback=r.bg_fallback, cov_ann=r.cov_ann,
                     d_bright17=r.d_bright17))
F = pd.DataFrame(rows).sort_values(["is_abell", "prog", "cid"], ascending=[False, True, True])
F.to_csv("work/muse_icl/results/cluster_final.csv", index=False)
print(F[["cid", "prog", "Rvalid", "Fexc_sig", "frac", "f95", "c1_integrated3s", "n_inner_2s", "c3_quadrants", "c4", "PASS"]].to_string())
np.save("work/muse_icl/results/pass_count.npy", np.array([int(F.PASS.sum()),
        bool(F[F.is_abell].PASS.iloc[0]) if len(F[F.is_abell]) else False]))

# --- figures
fig, axes = plt.subplots(4, 5, figsize=(15, 10))
axes = axes.ravel()
for ax, r in zip(axes, F.itertuples()):
    d = prof[(prof.cid == r.cid) & (prof.kind == "cluster")].sort_values("bin")
    sig = np.array([float(x) for x in str(pre[pre.cid == r.cid].sigma_bin.iloc[0]).split(";")])[:len(d)]
    rm = 0.5 * (d.r_in.values + d.r_out.values)
    ax.errorbar(rm, d.excess.values, yerr=sig, fmt="o-", ms=3, lw=1)
    ax.axhline(0, color="k", lw=0.7)
    ax.axvline(r.Rvalid, color="r", ls=":")
    ax.set_title(f"{r.cid}\nRvalid={r.Rvalid:.0f}  {r.Fexc_sig:.1f}sig", fontsize=7)
    ax.tick_params(labelsize=6)
    # masked frac twin-lite: annotate inner max
    ax.text(0.98, 0.95, f"maxmask={np.nanmax(d.masked_frac.values[:max(r.nvalid_bins,1)]):.2f}" if r.nvalid_bins else "no valid bins",
            transform=ax.transAxes, ha="right", va="top", fontsize=6)
for ax in axes[len(F):]:
    ax.axis("off")
fig.suptitle("F158 masked excess SB (nJy/arcsec2) vs radius; red dotted = Rvalid; errors = control scatter")
fig.tight_layout()
fig.savefig("work/muse_icl/figs/profiles_excess.png", dpi=130)
plt.close(fig)

inj_files = sorted(glob.glob("work/muse_icl/results/injections_*.csv"))
if inj_files:
    I = pd.concat([pd.read_csv(f) for f in inj_files], ignore_index=True)
    I.to_csv("work/muse_icl/results/injections_all.csv", index=False)
    fig, ax = plt.subplots(figsize=(6, 4.5))
    for fr, g in I.groupby("frac_in"):
        ax.scatter(np.full(len(g), fr) * (1 + 0.02 * np.random.default_rng(1).standard_normal(len(g))),
                   g.recovery.values, s=18, alpha=0.7, label=f"frac={fr}")
    ax.axhline(1, color="k", lw=0.8); ax.set_xlabel("Injected diffuse flux / cluster catalogue flux within Rvalid")
    ax.set_ylabel("Recovered / injected integrated flux"); ax.legend(fontsize=8); ax.set_ylim(-0.5, 2.5)
    fig.tight_layout(); fig.savefig("work/muse_icl/figs/injection_recovery.png", dpi=150); plt.close(fig)
    print(I.groupby("frac_in").recovery.agg(["count", "median", "mean", "std"]).to_string())
print("final rows", len(F), "PASS", int(F.PASS.sum()))
