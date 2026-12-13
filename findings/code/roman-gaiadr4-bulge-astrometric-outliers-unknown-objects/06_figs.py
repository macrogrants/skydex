import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json, numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
G = pd.read_parquet("work/muse_gaiadr4bulgepm/tables/gaia_matched.parquet")
S = json.load(open("work/muse_gaiadr4bulgepm/tables/match_summary.json"))
V = pd.read_csv("work/muse_gaiadr4bulgepm/tables/candidates_tier1_simbad.csv") if os.path.exists("work/muse_gaiadr4bulgepm/tables/candidates_tier1_simbad.csv") else pd.DataFrame()
os.makedirs("work/muse_gaiadr4bulgepm/figs", exist_ok=True)
# F1 sky map
fig, ax = plt.subplots(figsize=(8, 6))
infp = G.in_footprint.values
ax.scatter(G.ra.values[infp], G.dec.values[infp], s=0.4, alpha=0.25, color="grey", label=f"DR4 union in footprint ({int(infp.sum())})")
_col = "headline_capped" if (len(V) and "headline_capped" in V.columns) else "tier1"
a1 = V[V[_col] & (V.cls=="a_highPM")] if len(V) else pd.DataFrame()
b1 = V[V[_col] & (V.cls=="b_highRUWE")] if len(V) else pd.DataFrame()
if len(a1): ax.scatter(a1.ra, a1.dec, s=70, marker="o", facecolors="none", edgecolors="red", label=f"(a) Tier1 n={len(a1)}")
if len(b1): ax.scatter(b1.ra, b1.dec, s=70, marker="s", facecolors="none", edgecolors="blue", label=f"(b) Tier1 n={len(b1)}")
ax.set_xlabel("RA (deg)"); ax.set_ylabel("Dec (deg)"); ax.set_title("Gaia DR4 bulge cones vs Roman 1054 footprint union")
ax.set_xlim(264.2, 269.7); ax.set_ylim(-31.7, -26.7); ax.legend(markerscale=2, fontsize=8)
fig.tight_layout(); fig.savefig("work/muse_gaiadr4bulgepm/figs/fig1_sky.png", dpi=160); plt.close(fig)
# F2 support planes
fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
pa = G[(G.tier_match=="PRIMARY") & np.isfinite(G.pmtot) & (G.pmtot>100)]
axes[0].scatter(pa.pmtot, pa.plx_snr, s=3, alpha=0.5)
axes[0].axhline(5, color="red", lw=1); axes[0].axhline(3, color="orange", lw=1)
axes[0].set_xscale("log"); axes[0].set_xlabel("PMtot (mas/yr)"); axes[0].set_ylabel("parallax / parallax_error")
axes[0].set_title(f"(a) PRIMARY PMtot>100 (n={len(pa)})"); axes[0].set_ylim(-2, 30)
pb = G[(G.tier_match=="PRIMARY") & np.isfinite(G.ruwe) & np.isfinite(G.phot_g_mean_mag) & np.isfinite(G.roman_ref_F213)]
axes[1].scatter(pb.roman_ref_F213, pb.phot_g_mean_mag, s=2, alpha=0.35)
off = S.get("flux_offset_G_minus_F213_median_primary", np.nan)
xx = np.linspace(pb.roman_ref_F213.min(), pb.roman_ref_F213.max(), 10)
axes[1].plot(xx, xx + off, color="red", lw=1, label=f"median offset {off:.2f}")
axes[1].set_xlabel("Roman ref_F213 (AB)"); axes[1].set_ylabel("Gaia G"); axes[1].legend(fontsize=8)
axes[1].set_title(f"PRIMARY G vs F213 (n={len(pb)})")
fig.tight_layout(); fig.savefig("work/muse_gaiadr4bulgepm/figs/fig2_support.png", dpi=160); plt.close(fig)
# F3 real vs shifted
ctrl = S["controls_primary_mutual_le1"]
labels = ["ALL", "Q1", "Q2", "Q3"]
shifts = list(ctrl.keys())
x = np.arange(len(labels)); w = 0.16
fig, ax = plt.subplots(figsize=(9, 4.5))
real = [S.get(f"real_primary_{l}", S.get("real_primary_ALL", 0)) if l != "ALL" else S["real_primary_ALL"] for l in labels]
ax.bar(x - w*2.5, real, w*2, label="REAL")
for i, sh in enumerate(shifts):
    ax.bar(x + w*(i-0.5), [ctrl[sh].get(l, 0) for l in labels], w*2, label=f"shift {sh}")
ax.set_xticks(x); ax.set_xticklabels(labels)  # labels len 4
ax.set_xticklabels(labels)
ax.set_ylabel("PRIMARY mutual matches <=1 arcsec"); ax.set_title("Real vs shifted-Roman controls (identical matching)")
ax.legend(fontsize=7, ncol=2); ax.set_yscale("symlog", linthresh=10)
for xi, rv in zip(x, real): ax.text(xi - w*2.5, max(rv,1)*1.15, str(rv), fontsize=8, ha="center")
fig.tight_layout(); fig.savefig("work/muse_gaiadr4bulgepm/figs/fig3_controls.png", dpi=160); plt.close(fig)
print("FIGS DONE", flush=True)
