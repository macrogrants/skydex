"""Build the Skydex census entry's attachments, viewer data and figure from results/.

Writes skydex_census/code/*.csv|txt|py, skydex_census/viewer_data.yaml, skydex_census/assets/figure.webp,
and prints every number quoted in the entry body.
"""
import shutil
from pathlib import Path
import numpy as np, pandas as pd, yaml
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]; RES = ROOT / "results"
OUT = ROOT / "skydex_census"; CODE = OUT / "code"; ASSETS = OUT / "assets"
for d in (CODE, ASSETS): d.mkdir(parents=True, exist_ok=True)
KPC = 13.67  # kpc per degree at 783 kpc

X = pd.read_csv(RES / "census_xmatch.csv")
K = pd.read_csv(RES / "census_candidates_clean.csv")[["field", "src", "mw_star", "proj_kpc", "gaia_G", "gaia_plx_snr", "gaia_pm_snr"]]
X = X.drop(columns=[c for c in ("mw_star",) if c in X]).merge(K, on=["field", "src"], how="left")
X["mw_star"] = X.mw_star.astype(str).str.lower().eq("true")
X["final"] = X.clean & ~X.mw_star
X["kind"] = X.kind.str.replace("control_.*", "control", regex=True)
cols = ["kind", "final", "clean", "mw_star", "ra", "dec", "xi", "eta", "proj_kpc", "w1", "w2", "n1", "n2", "ratio1", "ratio2",
        "corr12", "rms1", "nn", "period_d", "ls_power", "scan_r2", "yearly_alias", "gaia_G", "gaia_plx_snr", "gaia_pm_snr",
        "field", "src", "vw_designation", "vw_vartype", "vw_period1", "vsx_name", "vsx_type", "lorenz_ngc", "lorenz_id",
        "lorenz_per", "dust_gal", "int_gal"]
# 2026-12-21 correction: periods from unTimely + NEOWISE to 2024 + Pan-STARRS (census_periods2.py). period_d (unTimely
# only, as first posted) is kept; period2_ratio >= 9 means "well constrained" (best period ahead of its best alias).
P2 = pd.read_csv(RES / "census_periods2.csv")[["field", "src", "P_all", "sec_all", "alt_all", "n_ps1"]].rename(
    columns=dict(P_all="period2_d", sec_all="period2_ratio", alt_all="period2_alias_d", n_ps1="n_ps1_epochs"))
n0 = len(X); X = X.merge(P2, on=["field", "src"], how="left"); assert len(X) == n0
cols += ["period2_d", "period2_ratio", "period2_alias_d", "n_ps1_epochs"]
# 2026-12-24 update: periods that also use UKIRT (UHS DR3) J/H/K single epochs (census_periods3.py); same >= 9 threshold.
P3 = pd.read_csv(RES / "census_periods3.csv")[["field", "src", "P3", "sec3", "alt3"]].rename(columns=dict(P3="period3_d", sec3="period3_ratio", alt3="period3_alias_d"))
X = X.merge(P3, on=["field", "src"], how="left"); assert len(X) == n0
cols += ["period3_d", "period3_ratio", "period3_alias_d"]
# 2026-12-25 update: periods that also use the 2005-2013 UKIRT open-time epochs (census_periods4.py); same >= 9 threshold.
P4 = pd.read_csv(RES / "census_periods4.csv")[["field", "src", "P4", "sec4", "alt4", "robust", "n_new"]].rename(columns=dict(P4="period4_d", sec4="period4_ratio", alt4="period4_alias_d", robust="period4_robust", n_new="n_ukirt_2005_13"))
X = X.merge(P4, on=["field", "src"], how="left"); assert len(X) == n0
cols += ["period4_d", "period4_ratio", "period4_alias_d", "period4_robust", "n_ukirt_2005_13"]
cat = X[cols].copy()
for c, nd in (("ra", 6), ("dec", 6), ("xi", 4), ("eta", 4), ("proj_kpc", 2), ("w1", 3), ("w2", 3), ("ratio1", 3), ("ratio2", 3),
              ("corr12", 3), ("rms1", 3), ("nn", 1), ("period_d", 1), ("ls_power", 3), ("scan_r2", 3), ("gaia_G", 3),
              ("gaia_plx_snr", 2), ("gaia_pm_snr", 2), ("vw_period1", 1), ("lorenz_per", 1), ("period2_d", 1), ("period2_ratio", 2),
              ("period2_alias_d", 1), ("n_ps1_epochs", 0), ("period3_d", 1), ("period3_ratio", 2), ("period3_alias_d", 1),
              ("period4_d", 1), ("period4_ratio", 2), ("period4_alias_d", 1), ("n_ukirt_2005_13", 0)):
    cat[c] = pd.to_numeric(cat[c], errors="coerce").round(nd)
cat = cat.sort_values(["kind", "final", "proj_kpc"], ascending=[False, False, True])
cat.to_csv(CODE / "census_candidates.csv", index=False)

h = X[(X.kind == "halo") & X.final]; c = X[(X.kind == "control") & X.final]
S = pd.read_csv(RES / "census_summary.csv"); Fh = S[S.kind == "halo"]; Fc = S[S.kind.str.startswith("control")]
Comp = pd.read_csv(RES / "census_completeness.csv")
nums = {
    "halo_tiles": len(Fh), "halo_area": Fh.area_deg2.sum(), "ctrl_tiles": len(Fc), "ctrl_area": Fc.area_deg2.sum(),
    "raw_halo": int(((X.kind == "halo") & ~X.mw_star).sum()), "raw_ctrl": int(((X.kind == "control") & ~X.mw_star).sum()),
    "final_halo": len(h), "final_ctrl": len(c), "bg": len(c) / Fc.area_deg2.sum(),
    "P_med": h.period_d.median(), "P_250_700": ((h.period_d > 250) & (h.period_d < 700)).mean(),
    "w1_med": h.w1.median(), "frac_in_35kpc": (h.proj_kpc < 35).mean(), "n_beyond_35": int((h.proj_kpc >= 35).sum()),
    "varwise": int(h.vw_designation.notna().sum()), "varwise_agn": int((h.vw_vartype == "agn").sum()),
    "varwise_cv": int((h.vw_vartype == "cv").sum()), "vsx": int(h.vsx_name.fillna("").ne("").sum()),
    "dust": int(h.dust_gal.fillna("").ne("").sum()), "lorenz": int(h.lorenz_id.fillna("").astype(str).ne("").sum()),
    "comp_1.0_med": Comp[Comp.kind == "halo"]["comp_1.0"].median(),
    "comp_0.7_med": Comp[Comp.kind == "halo"]["comp_0.7"].median(),
    "comp_0.5_med": Comp[Comp.kind == "halo"]["comp_0.5"].median(),
}
# SE vs NW beyond 30 kpc along the minor axis (PA 128 +/- 45 deg is SE/NW? use position angle of the minor axis)
pa = np.degrees(np.arctan2(h.xi, h.eta)) % 360
minor_se = (np.abs(((pa - 128 + 180) % 360) - 180) < 45); minor_nw = (np.abs(((pa - 308 + 180) % 360) - 180) < 45)
far = h.proj_kpc.between(30, 80)
nums["se_30_80"] = int((far & minor_se).sum()); nums["nw_30_80"] = int((far & minor_nw).sum())
from scipy import stats
nums["pl_spearman"] = stats.spearmanr(np.log10(h.period_d), h.w1).statistic
d = h[h.period_d.between(250, 700)]; pred = -3.51 * (np.log10(d.period_d) - 2.38) - 7.15 + 24.45 - 0.5
nums["frac_110_145"] = float(h.period_d.between(110, 145).mean())
nums["pl_offset_med"] = float(np.median(d.w1 - pred)); nums["pl_slope"] = stats.linregress(np.log10(d.period_d), d.w1).slope
L = h[h.lorenz_id.fillna("").astype(str).ne("")]; rr = L.period_d / L.lorenz_per
nums["lorenz_same_P"] = int((abs(rr - 1) < 0.15).sum())
nums["lorenz_halfyr_alias"] = int((abs(1 / L.period_d - 1 / L.lorenz_per - 1 / 182.6) < 0.0006).sum() + (abs(1 / L.period_d - 1 / L.lorenz_per + 1 / 182.6) < 0.0006).sum())
# --- 2026-12-21 correction: new periods and DESI velocities
g = h[h.period2_ratio >= 9]; rel = lambda P: -3.51 * (np.log10(P) - 2.38) - 7.15 + 24.45 - 0.5
b = h[h.period_d.between(110, 145)]; ya = X[(X.kind == "halo") & X.yearly_alias & ~X.mw_star]; o = g[g.period2_d.between(250, 700)]
nums |= {"p2_n": len(g), "p2_250_700": len(o), "p2_med": g.period2_d.median(), "p2_changed_5pc": int((abs(g.period2_d / g.period_d - 1) > .05).sum()),
         "p2_126d_group": len(b), "p2_126d_moved": int(b.period2_d.between(250, 700).sum()), "p2_126d_secure": int((b.period2_ratio >= 9).sum()),
         "p2_126d_secure_moved": int(b[b.period2_ratio >= 9].period2_d.between(250, 700).sum()), "p2_yearly_rejected": len(ya),
         "p2_yearly_real": int(((ya.period2_ratio >= 9) & ya.period2_d.between(250, 700)).sum()), "p2_pl_offset": float((o.w1 - rel(o.period2_d)).median())}
# --- 2026-12-24 update: UKIRT periods and photometry
g3 = h[h.period3_ratio >= 9]; both = g3[g3.period2_ratio >= 9]; lost = g[~(g.period3_ratio >= 9)]
nums |= {"p3_n": len(g3), "p3_med": g3.period3_d.median(), "p3_250_700": int(g3.period3_d.between(250, 700).sum()), "p3_changed_5pc_vs_first": int((abs(g3.period3_d / g3.period_d - 1) > .05).sum()),
         "p3_both": len(both), "p3_both_agree_5pc": int((abs(both.period3_d / both.period2_d - 1) < .05).sum()), "p3_lost": len(lost), "p3_lost_same_period": int((abs(lost.period3_d / lost.period2_d - 1) < .05).sum()),
         "p3_126d_moved": int(b.period3_d.between(250, 700).sum()), "p3_yearly_real": int(((ya.period3_ratio >= 9) & ya.period3_d.between(250, 700)).sum()), "p3_not_constrained": int((~(h.period3_ratio >= 9)).sum())}
g4 = h[h.period4_ratio >= 9]; l4 = g3[~(g3.period4_ratio >= 9)]; b4 = g4[g4.period3_ratio >= 9]; L4 = h[h.lorenz_id.fillna("").astype(str).ne("") & (h.period4_ratio >= 9)]
nums |= {"p4_n": len(g4), "p4_med": g4.period4_d.median(), "p4_250_700": int(g4.period4_d.between(250, 700).sum()), "p4_robust": int(g4.period4_robust.astype(bool).sum()), "p4_new": int((~(g4.period3_ratio >= 9)).sum()),
         "p4_both": len(b4), "p4_both_agree_5pc": int((abs(b4.period4_d / b4.period3_d - 1) < .05).sum()), "p4_lost": len(l4), "p4_lost_same_period": int((abs(l4.period4_d / l4.period3_d - 1) < .05).sum()),
         "p4_126d_moved": int(b.period4_d.between(250, 700).sum()), "p4_yearly_real": int(((ya.period4_ratio >= 9) & ya.period4_d.between(250, 700)).sum()), "p4_not_constrained": int((~(h.period4_ratio >= 9)).sum()),
         "p4_covered": int((h.n_ukirt_2005_13 > 0).sum()), "p4_pl_offset": float((g4.w1 - rel(g4.period4_d))[g4.period4_d.between(250, 700)].median()), "p4_lorenz": L4[["period4_d", "lorenz_per"]].round(0).values.tolist()}
import pickle
N4 = pickle.load(open(ROOT / "periods4/nir.pkl", "rb")); fs = pd.read_csv(RES / "census_periods4.csv").set_index("cid")[["field", "src"]]
pd.DataFrame([(*fs.loc[c], round(t, 3), *np.round(m, 3), *np.round(e, 3)) for c, v in N4.items() for t, m, e, new in v if new], columns=["field", "src", "mjd", "J", "H", "K", "eJ", "eH", "eK"]).to_csv(CODE / "ukirt_2005_2013_epochs.csv", index=False)
UK = pd.read_csv(RES / "uhs_phase.csv").merge(X[["field", "src", "final"]].rename(columns=dict(final="in_final")), on=["field", "src"], how="left"); UK = UK[UK.usep.notna()]
uf = UK[(UK.kind == "halo") & UK.in_final.astype(bool)]; nums |= {"ukirt_K": int(uf.K.notna().sum()), "ukirt_JHK": int(uf[["J", "H", "K"]].notna().all(axis=1).sum())}
UK.rename(columns=dict(in_final="final_", usep="sep_arcsec", tJ="mjd_J", tH="mjd_H", tK="mjd_K")).drop(columns=["final"], errors="ignore").rename(columns=dict(final_="final"))[
    ["field", "src", "ra", "dec", "final", "sep_arcsec", "J", "H", "K", "eK", "mjd_J", "mjd_H", "mjd_K"]].round({"ra": 6, "dec": 6, "sep_arcsec": 2, "J": 3, "H": 3, "K": 3, "eK": 3, "mjd_J": 2, "mjd_H": 2, "mjd_K": 2}).to_csv(CODE / "ukirt_photometry.csv", index=False)
D = pd.read_csv(RES / "census_desi_match.csv", dtype={"targetid": str}); CV = pd.read_csv(RES / "cstar_velocities.csv", dtype={"targetid": str})
RL = pd.read_csv(RES / "cstar_reliability.csv", dtype={"targetid": str}).set_index("targetid").sim_success
tid = [c for c in D.columns if "targetid" in c.lower()][0]; D[tid] = D[tid].astype(str); CV = CV.set_index("targetid")
is_c = D[tid].isin(CV.index); D["v_kms"] = np.where(is_c, D[tid].map(CV.v_ccf), np.where(D.desi_spectype == "STAR", D.desi_v, np.nan))
D["v_err_kms"] = np.where(is_c, 4.3, np.where(D.desi_spectype == "STAR", D.desi_verr, np.nan))
D["star_type"] = np.where(is_c, "carbon", np.where(D.desi_spectype == "STAR", "M", "")); D["sim_success"] = D[tid].map(RL)
D["method"] = np.where(is_c, "cross-correlation with Gaia-velocity carbon stars", np.where(D.desi_spectype == "STAR", "DESI Redrock", "no usable velocity"))
D["note"] = np.where(D.v_kms < -150, "M31", np.where(D.v_kms.notna(), "ambiguous: M31 NE disk or Milky Way", ""))
D = D.rename(columns={tid: "desi_targetid"})[["desi_targetid", "ra", "dec", "final", "star_type", "v_kms", "v_err_kms", "sim_success", "method", "note", "desi_spectype", "desi_deltachi2", "desi_sep"]]
D.round({"ra": 6, "dec": 6, "v_kms": 1, "v_err_kms": 1, "sim_success": 2, "desi_deltachi2": 1, "desi_sep": 2}).sort_values(["final", "v_kms"], ascending=[False, True]).to_csv(CODE / "desi_velocities.csv", index=False)
q = D[D.final.astype(bool)]; nums |= {"desi_final": len(q), "desi_final_M31": int((q.v_kms < -150).sum()), "desi_final_vmin": q.v_kms.min(), "desi_final_vmax_M31": q.v_kms[q.v_kms < -150].max(), "desi_all_with_v": int(D.v_kms.notna().sum()), "desi_final_carbon": int((q.star_type == "carbon").sum())}
print(D[["desi_targetid", "final", "star_type", "v_kms", "note"]].to_string())
print(L[["period_d", "lorenz_per", "lorenz_ngc", "lorenz_id"]].to_string())
for k, v in nums.items(): print(f"{k:16s} {v:.3f}" if isinstance(v, float) else f"{k:16s} {v}")
known = {"J0059+41": (14.77971, 41.96469), "J0041+37": (10.42988, 37.34330), "J0055+35": (13.81697, 35.98411)}
for n, (ra, dec) in known.items():
    d = h[np.hypot((h.ra - ra) * np.cos(np.radians(dec)), h.dec - dec) * 3600 < 2]
    print(n, "in final sample:", len(d), d.period_d.round(0).tolist())

# copy the pipeline and the derived tables
for s in ["census_tiles.py", "tile_pilot.py", "pilot_summary.py", "pilot_validate.py", "census_scan_test.py",
          "census_profile.py", "census_completeness.py", "census_xmatch.py", "census_xmatch2.py", "build_census_skydex.py",
          "census_fetch_epochs.py", "census_periods2.py", "census_desi.py", "census_desi_spectra.py", "cstar_gaia_refs.py",
          "cstar_desi_find.py", "cstar_velocities.py", "cstar_reliability.py",
          "uhs_match.py", "uhs_epochs.py", "uhs_colors.py", "uhs_phase.py", "census_periods3.py",
          "wsa_open.py", "open_list.py", "open_fetch.py", "open_2mass.py", "open_targets.py", "open_measure.py",
          "census_periods4.py", "periods4_run.py", "periods4_report.py", "periods4_check.py", "periods4_check4.py"]:
    shutil.copy(ROOT / "scripts" / s, CODE / s)
pd.read_csv(RES / "census_fields.csv").to_csv(CODE / "census_fields.csv", index=False, float_format="%.5f")
S.to_csv(CODE / "census_tile_summary.csv", index=False, float_format="%.4g")
Comp.to_csv(CODE / "census_completeness.csv", index=False, float_format="%.4g")
pd.read_csv(RES / "census_profile.csv").to_csv(CODE / "census_profile.csv", index=False, float_format="%.4g")
pd.read_csv(RES / "census_profile_corrected.csv").to_csv(CODE / "census_profile_corrected.csv", index=False, float_format="%.4g")
(CODE / "census_checks.txt").write_text(
    "== completeness (census_completeness.py)\n" + (RES / "census_completeness.txt").read_text()
    + "\n== catalogue cross-matches (census_xmatch.py, census_xmatch2.py)\n" + (RES / "census_xmatch.txt").read_text())
for t in ("census_periods2.txt", "census_periods3.txt", "uhs_phase.txt"): shutil.copy(RES / t, CODE / t)
ck = (ROOT / "periods4/checks.txt").read_text().splitlines()
(CODE / "census_periods4.txt").write_text((ROOT / "periods4/result.txt").read_text() + "\n== checks made after the result was known; not among the pre-set marks\n" + "\n".join(("(superseded: its groups were defined using Pan-STARRS; see CLEAN) " if l.startswith("HELD-OUT PS1") else "") + l for l in ck) + "\n")
shutil.copy(ROOT / "periods4/PREREG.md", CODE / "periods4_marks.txt")
lk = pd.read_csv(RES / "census_lookups.csv"); lk.to_csv(CODE / "lookups_2026-12-21.csv", index=False)

# viewer: tangent-plane map of the final sample, lead object, the three SPHEREx-library objects
lead = h.iloc[(np.hypot(h.ra - 14.2021, h.dec - 39.1347)).argmin()]
def pts(d): return [[round(float(x), 3), round(float(y), 3)] for x, y in zip(d.xi, d.eta)]
k3 = h[[any(np.hypot((r.ra - ra) * np.cos(np.radians(dec)), r.dec - dec) * 3600 < 2 for ra, dec in known.values()) for r in h.itertuples()]]
vd = dict(plot=dict(mode="scatter", x_label="ξ, degrees east of M31 (east to the right)", y_label="η, degrees north of M31",
                    series=[dict(label=f"{len(h)} LPV candidates (unTimely W1/W2, 2010–2020)", color="#64748b", points=pts(h)),
                            dict(label="SPHEREx-library 'L dwarfs' (earlier entry)", color="#2563eb", points=pts(k3)),
                            dict(label="Lead: WISEA J005648.51+390804.8", color="#dc2626", points=pts(lead.to_frame().T))]))
(OUT / "viewer_data.yaml").write_text(yaml.safe_dump(dict(viewer_data=vd), sort_keys=False, width=200, allow_unicode=True), encoding="utf-8")

# figure: map, corrected profile, period-magnitude
P0 = pd.read_csv(RES / "census_profile.csv"); P1 = pd.read_csv(RES / "census_profile_corrected.csv")
fig, ax = plt.subplots(1, 3, figsize=(13.5, 4.4))
from census_profile import tangent  # noqa
Ft = pd.read_csv(RES / "census_fields.csv"); Ft = Ft[Ft.kind == "halo"]
for f in Ft.itertuples():   # analysed tile outlines (1.56 deg unWISE tiles)
    dd = np.array([-0.78, -0.78, 0.78, 0.78, -0.78]); rr = np.array([-0.78, 0.78, 0.78, -0.78, -0.78])
    bx, by = tangent(f.ra + rr / np.cos(np.radians(f.dec + dd)), f.dec + dd); ax[0].plot(bx, by, color="#cbd5e1", lw=0.5)
ax[0].scatter(h.xi, h.eta, s=2, c="#334155", alpha=0.5, lw=0)
for n, (ra, dec) in {"NGC 147": (8.3005, 48.5087), "NGC 185": (9.7415, 48.3374), "And I": (11.4155, 38.0402),
                     "M32": (10.6743, 40.8653), "NGC 205": (10.0919, 41.6853)}.items():
    x, y = tangent(np.array([ra]), np.array([dec])); ax[0].plot(x, y, "*", color="#2563eb", ms=8)
    ax[0].annotate(n, (x[0], y[0]), xytext=((-44, 4) if n == "NGC 185" else (4, 3)), textcoords="offset points", fontsize=7, color="#2563eb")
ax[0].scatter(k3.xi, k3.eta, s=30, facecolors="none", edgecolors="#dc2626", lw=1.2, label="SPHEREx-library objects")
ax[0].set_xlim(8.5, -8.5); ax[0].set_ylim(-8.5, 8.5); ax[0].set_aspect("equal")
ax[0].set_xlabel("ξ (deg; east left)"); ax[0].set_ylabel("η (deg)"); ax[0].legend(fontsize=7, loc="lower left")
ax[0].set_title(f"{len(h)} LPV candidates around M31 (grey: tiles analysed)", fontsize=9)
ax[1].errorbar(P0.R_mid, P0.dens_bgsub, yerr=P0.err, fmt="o", color="#94a3b8", label="observed, background-subtracted")
ax[1].errorbar(P1.R_mid * 1.03, P1.dens, yerr=P1.err, fmt="s", color="#dc2626", label="completeness-corrected (A = 1 mag)")
ax[1].set_xscale("log"); ax[1].set_yscale("log"); ax[1].set_xlabel("projected radius (kpc)")
ax[1].set_ylabel(r"candidates per deg$^2$"); ax[1].legend(fontsize=7); ax[1].grid(alpha=0.3, which="both")
ax[1].set_title("radial profile (control background 0.04/deg²)", fontsize=10)
r2 = h[~(h.period4_ratio >= 9)]
ax[2].scatter(np.log10(r2.period4_d), r2.w1, s=3, c="#cbd5e1", lw=0, label=f"best guess, alias possible ({len(r2)})")
ax[2].scatter(np.log10(g4.period4_d), g4.w1, s=5, c="#334155", alpha=0.7, lw=0, label=f"well-constrained period ({len(g4)})")
xx = np.linspace(2.0, 3.1, 20); ax[2].plot(xx, -3.51 * (xx - 2.38) - 7.15 + 24.45 - 0.5, "--", color="#dc2626",
                                         label="O-rich Mira K-band PL at M31 (W1 = K − 0.5)")
ax[2].invert_yaxis(); ax[2].set_xlabel("log period (d; WISE 2010–2024 + Pan-STARRS + UKIRT)"); ax[2].set_ylabel("median W1 (Vega)")
ax[2].legend(fontsize=7); ax[2].set_title("period–magnitude", fontsize=10); ax[2].set_xlim(2.0, 3.3)
fig.tight_layout(); fig.savefig(RES / "fig_census_skydex.png", dpi=110)
im = Image.open(RES / "fig_census_skydex.png").convert("RGB"); im.save(ASSETS / "figure.webp", "WEBP", quality=80)
print("lead:", lead[["ra", "dec", "w1", "w2", "ratio1", "ratio2", "period_d", "proj_kpc", "field"]].to_dict())
for f in sorted(list(CODE.iterdir()) + list(ASSETS.iterdir())):
    print(f"{f.name:34s} {f.stat().st_size / 1024:7.1f} KB")
