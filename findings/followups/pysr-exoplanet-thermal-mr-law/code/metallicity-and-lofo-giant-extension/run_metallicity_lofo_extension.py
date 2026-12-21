"""Exploratory Follow-up to `pysr-exoplanet-thermal-mr-law`:
Hand-Added Host-Metallicity Extension to C=13 and Unified 5-Survey LOFO Benchmark for Giant Planets.

Methodological disclosures:
  - All metallicity terms tested on C=13 were added by hand (not discovered by PySR).
  - Model selection uses strictly non-TESS 5-fold host-grouped CV.
  - Because TESS had already been opened and inspected, all TESS scores are reported
    strictly as a post-opening check (not a blind test).
  - Env-M9b-Z1 envelope weighting is explicitly post-hoc (introduced after observing
    TESS stripped-core outliers TOI-332 b, TOI-1853 b, TOI-849 b).
  - Weiss et al. (2013) uses the published piecewise mass split at 150 M_earth.

Usage:
  python3 run_metallicity_lofo_extension.py --data-dir ./exo_parent_data --out-dir . [--assets-dir ./assets]
"""
from __future__ import annotations

import argparse
import json
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from sklearn.model_selection import GroupKFold

NASA_PS_QUERY = """select pl_name,hostname,discoverymethod,disc_year,disc_facility,
rv_flag,ttv_flag,tran_flag,
pl_rade,pl_radeerr1,pl_radeerr2,pl_bmasse,pl_bmasseerr1,pl_bmasseerr2,pl_bmassprov,
pl_orbper,pl_orbsmax,pl_orbeccen,pl_insol,pl_eqt,
st_teff,st_rad,st_mass,st_met,st_logg,sy_dist
from ps
where default_flag=1 and tran_flag=1 and (rv_flag=1 or ttv_flag=1)
and pl_rade is not null and pl_bmasse is not null and pl_bmassprov='Mass'"""

MJ_TO_ME = 317.828
RJ_TO_RE = 10.9733
SURVEY_ORDER = ["TESS", "WASP", "HATNet/HATSouth", "Kepler/K2", "CoRoT/NGTS/KELT/Other"]


def rmse(r: np.ndarray) -> float:
    return float(np.sqrt(np.mean(r ** 2)))


def smad(r: np.ndarray) -> float:
    return float(1.4826 * np.median(np.abs(r - np.median(r))))


def map_survey(facility: str) -> str:
    f = str(facility)
    if "TESS" in f:
        return "TESS"
    if "WASP" in f:
        return "WASP"
    if "HAT" in f:
        return "HATNet/HATSouth"
    if f in ("Kepler", "K2"):
        return "Kepler/K2"
    return "CoRoT/NGTS/KELT/Other"


def ensure_ps_data(data_dir: Path) -> Path:
    data_dir.mkdir(parents=True, exist_ok=True)
    csv_path = data_dir / "nasa_ps_dynamical.csv"
    if not csv_path.exists():
        url = (
            "https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query="
            + urllib.parse.quote(NASA_PS_QUERY)
            + "&format=csv"
        )
        req = urllib.request.Request(url, headers={"User-Agent": "skydex-reproduce/1.0"})
        with urllib.request.urlopen(req, timeout=45) as resp:
            csv_path.write_bytes(resp.read())
    return csv_path


def load_ps_clean(csv_path: Path) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    df["m_frac"] = 0.5 * (df["pl_bmasseerr1"].abs() + df["pl_bmasseerr2"].abs()) / df["pl_bmasse"]
    df["r_frac"] = 0.5 * (df["pl_radeerr1"].abs() + df["pl_radeerr2"].abs()) / df["pl_rade"]
    a_kep = (df["st_mass"] * (df["pl_orbper"] / 365.2524) ** 2) ** (1.0 / 3.0)
    a_use = df["pl_orbsmax"].fillna(a_kep)
    df["insol"] = df["pl_insol"].fillna((df["st_rad"] ** 2) * ((df["st_teff"] / 5778.0) ** 4) / (a_use ** 2))
    clean = df[
        (df["m_frac"] > 0.0) & (df["m_frac"] < 0.25)
        & (df["r_frac"] > 0.0) & (df["r_frac"] < 0.15)
        & (df["pl_bmasse"] > 0.05) & (df["pl_bmasse"] < 4100.0)
        & (df["pl_rade"] > 0.3) & (df["pl_rade"] < 30.0)
        & np.isfinite(df["insol"]) & (df["insol"] > 0.0)
        & np.isfinite(df["st_mass"]) & (df["st_mass"] > 0.05)
        & np.isfinite(df["st_teff"]) & (df["st_teff"] > 2000.0)
        & np.isfinite(df["pl_orbper"]) & (df["pl_orbper"] > 0.1)
    ].copy().drop_duplicates("pl_name").reset_index(drop=True)

    clean["logR"] = np.log10(clean["pl_rade"])
    clean["m"] = np.log10(clean["pl_bmasse"])
    clean["p"] = np.log10(clean["pl_orbper"])
    clean["s"] = np.log10(clean["insol"])
    clean["tau"] = 0.2785 * (clean["insol"] ** 0.25)  # T_eq / 1000 K (zero-albedo)
    clean["teq_k"] = 1000.0 * clean["tau"]
    clean["feh"] = clean["st_met"].fillna(0.0)
    clean["has_feh"] = clean["st_met"].notna()
    clean["Z"] = 10.0 ** clean["feh"]
    clean["M_j"] = clean["pl_bmasse"] / MJ_TO_ME
    clean["survey_group"] = clean["disc_facility"].map(map_survey)
    clean["is_tess"] = clean["survey_group"] == "TESS"
    clean["is_giant"] = clean["pl_bmasse"] >= 0.10 * MJ_TO_ME  # M >= 31.78 M_E (0.10 M_J)
    return clean


def fit_ls(fn, p0, d: pd.DataFrame, bounds=(-np.inf, np.inf)) -> np.ndarray:
    y = d["logR"].to_numpy()
    return least_squares(lambda th: fn(d, th) - y, p0, bounds=bounds, max_nfev=8000).x


def paired_boot(r_a: np.ndarray, r_b: np.ndarray, n_boot: int = 10000, seed: int = 42) -> dict:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(r_a), size=(n_boot, len(r_a)))
    se_a, se_b = r_a ** 2, r_b ** 2
    dr = float(np.sqrt(np.mean(se_a)) - np.sqrt(np.mean(se_b)))
    b_dr = np.sqrt(np.mean(se_a[idx], axis=1)) - np.sqrt(np.mean(se_b[idx], axis=1))
    lo, hi = np.percentile(b_dr, [2.5, 97.5])
    dm = smad(r_a) - smad(r_b)
    ra_b, rb_b = r_a[idx], r_b[idx]
    b_dm = 1.4826 * (
        np.median(np.abs(ra_b - np.median(ra_b, axis=1, keepdims=True)), axis=1)
        - np.median(np.abs(rb_b - np.median(rb_b, axis=1, keepdims=True)), axis=1)
    )
    lo_m, hi_m = np.percentile(b_dm, [2.5, 97.5])
    return {
        "d_rmse_dex": round(dr, 4),
        "ci95_rmse": [round(float(lo), 4), round(float(hi), 4)],
        "p_rmse": round(float(np.mean(b_dr >= 0.0)), 4),
        "d_smad_dex": round(dm, 4),
        "ci95_smad": [round(float(lo_m), 4), round(float(hi_m), 4)],
        "p_smad": round(float(np.mean(b_dm >= 0.0)), 4),
    }


# ---------------- Model Definitions (predicting log10(R_p / R_earth) in dex) ----------------
def f_weiss150(d, th):
    mv, sv = d["m"].to_numpy(), d["s"].to_numpy()
    return np.where(mv < np.log10(150.0), th[0] + th[1] * mv + th[2] * sv, th[3] + th[4] * mv + th[5] * sv)


def f_c13_tau(d, th):
    return np.tanh(th[0] * (d["m"].to_numpy() ** 3 + d["p"].to_numpy())) + th[1] * d["tau"].to_numpy()


def f_c13_logS(d, th):
    return np.tanh(th[0] * (d["m"].to_numpy() ** 3 + d["p"].to_numpy())) + th[1] * d["s"].to_numpy()


def f_ext1_global_add(base_fn):
    return lambda d, th: base_fn(d, th[:2]) + th[2] * d["feh"].to_numpy()


def f_ext2_giant_add(base_fn):
    return lambda d, th: base_fn(d, th[:2]) + th[2] * d["feh"].to_numpy() * d["is_giant"].to_numpy().astype(float)


def f_ext3_giant_invM(base_fn):
    return lambda d, th: base_fn(d, th[:2]) + th[2] * (d["feh"].to_numpy() / (d["M_j"].to_numpy() + 0.3)) * d["is_giant"].to_numpy().astype(float)


def f_ext4_giant_coredil(base_fn):
    def _fn(d, th):
        g = d["is_giant"].to_numpy().astype(float)
        mj = np.maximum(d["M_j"].to_numpy(), 0.05)
        c = np.maximum(th[2], 0.0)
        return base_fn(d, th[:2]) - np.log10((mj + c * d["Z"].to_numpy()) / (mj + c)) * g
    return _fn


def f_m9b_z1(d, th):
    """Boltzmann-Core pre-reg model (2p): R_p/R_J = f_env * exp((T_eq/T0) / (M_j + exp(T0/T_eq)))."""
    mj = d["M_j"].to_numpy()
    tk = np.maximum(d["tau"].to_numpy(), 0.05)
    z = d["Z"].to_numpy()
    mc, t0 = th[0], th[1]  # mc in M_J, t0 in 1000 K
    f_env = mj / (mj + mc * z)
    exponent = (tk / t0) / (mj + np.exp(np.clip(t0 / tk, -20.0, 40.0)))
    rj = f_env * np.exp(np.clip(exponent, -5.0, 5.0))
    return np.log10(np.maximum(rj, 1e-4) * RJ_TO_RE)


def f_env_m9b_z1(d, th):
    """Post-hoc Envelope-Weighted Boltzmann-Core model (2p): R_p/R_J = f_env * exp(f_env * (T_eq/T0) / (M_j + exp(T0/T_eq)))."""
    mj = d["M_j"].to_numpy()
    tk = np.maximum(d["tau"].to_numpy(), 0.05)
    z = d["Z"].to_numpy()
    mc, t0 = th[0], th[1]
    f_env = mj / (mj + mc * z)
    exponent = f_env * (tk / t0) / (mj + np.exp(np.clip(t0 / tk, -20.0, 40.0)))
    rj = f_env * np.exp(np.clip(exponent, -5.0, 5.0))
    return np.log10(np.maximum(rj, 1e-4) * RJ_TO_RE)


def f_hyp2(d, th):
    """Giant hyperbolic law (2p): R_p/R_J = tanh(sqrt(M_j/(Mc*Z))) / tanh(T0*sqrt(1+M_j)/tau)."""
    mj = d["M_j"].to_numpy()
    tk = np.maximum(d["tau"].to_numpy(), 0.05)
    z = d["Z"].to_numpy()
    rj = np.tanh(np.sqrt(mj / (th[0] * z))) / np.tanh(th[1] * np.sqrt(1.0 + mj) / tk)
    return np.log10(np.maximum(rj, 1e-4) * RJ_TO_RE)


def make_figure(assets_dir: Path, lofo_df: pd.DataFrame, ps: pd.DataFrame, th_c13_tau: np.ndarray, th_ext2: np.ndarray):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image

    assets_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "font.size": 8.5, "axes.titlesize": 9.4, "axes.labelsize": 8.4,
        "xtick.labelsize": 7.7, "ytick.labelsize": 7.7, "legend.fontsize": 7.2,
        "axes.spines.top": False, "axes.spines.right": False,
    })
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.3), dpi=160, facecolor="white")
    plt.subplots_adjust(left=0.07, right=0.98, top=0.88, bottom=0.17, wspace=0.27)

    # Panel A: 5-Survey LOFO RMSE (dex)
    plot_models = [
        ("Weiss13_split150", "Weiss+13 (150 $M_\\oplus$ split, 6p)", "#64748b"),
        ("C13_tau_2p", "Parent C13$_\\tau$ (all-mass, 2p)", "#0284c7"),
        ("C13_tau_Ext2", "C13$_\\tau$ + hand giant [Fe/H] (3p)", "#1d4ed8"),
        ("Env_M9b_Z1_posthoc", "Env-M9b-Z1 (post-hoc giant, 2p)", "#d97706"),
    ]
    surveys = SURVEY_ORDER
    x = np.arange(len(surveys))
    w = 0.19
    for idx_m, (col_key, lbl, col) in enumerate(plot_models):
        vals = [float(lofo_df.loc[lofo_df["survey"] == s, f"{col_key}_rmse"].iloc[0]) for s in surveys]
        ax1.bar(x + (idx_m - 1.5) * w, vals, width=w * 0.92, label=lbl, color=col, alpha=0.88, edgecolor="#0f172a", lw=0.45)

    xlabels = [
        f"TESS*\n(N={int(lofo_df.loc[lofo_df['survey']=='TESS','N'].iloc[0])})",
        f"WASP\n(N={int(lofo_df.loc[lofo_df['survey']=='WASP','N'].iloc[0])})",
        f"HAT\n(N={int(lofo_df.loc[lofo_df['survey']=='HATNet/HATSouth','N'].iloc[0])})",
        f"Kepler/K2\n(N={int(lofo_df.loc[lofo_df['survey']=='Kepler/K2','N'].iloc[0])})",
        f"Other\n(N={int(lofo_df.loc[lofo_df['survey']=='CoRoT/NGTS/KELT/Other','N'].iloc[0])})",
    ]
    ax1.set_xticks(x)
    ax1.set_xticklabels(xlabels)
    ax1.set_ylabel("Held-Out Giant RMSE [dex]")
    ax1.set_ylim(0.0, 0.132)
    ax1.set_title("(A) 5-Survey Leave-One-Facility-Out (LOFO) Check", fontweight="bold", loc="left")
    ax1.grid(axis="y", alpha=0.22, lw=0.6)
    ax1.legend(loc="upper right", frameon=True, framealpha=0.92, fontsize=6.9)
    ax1.text(0.01, -0.22, "*TESS fold is a post-opening check (not blind); Env-M9b-Z1 is post-hoc.", transform=ax1.transAxes, fontsize=6.9, color="#475569")

    # Panel B: C13_tau residuals on giants vs Host [Fe/H] (showing negative slope + 3 stripped TESS cores)
    giants = ps[ps["is_giant"] & ps["has_feh"]].copy()
    nt_g = giants[~giants["is_tess"]]
    te_g = giants[giants["is_tess"]]
    res_nt = nt_g["logR"].to_numpy() - f_c13_tau(nt_g, th_c13_tau)
    res_te = te_g["logR"].to_numpy() - f_c13_tau(te_g, th_c13_tau)

    ax2.axhline(0.0, color="#94a3b8", ls=":", lw=0.9)
    ax2.scatter(nt_g["feh"], res_nt, s=14, alpha=0.38, color="#64748b", edgecolors="none", label=f"Non-TESS giants (N={len(nt_g)})")
    ax2.scatter(te_g["feh"], res_te, s=18, alpha=0.65, color="#1d4ed8", edgecolors="none", label=f"TESS giants check (N={len(te_g)})")

    # Overlay fitted Ext2 metallicity slope c * [Fe/H] (centered on mean giant offset)
    xg = np.linspace(-0.55, 0.55, 100)
    offset = float(np.median(res_nt))
    ax2.plot(xg, offset + th_ext2[2] * xg, color="#dc2626", lw=2.0, label=f"Hand-added slope $c = {th_ext2[2]:+.4f}$ dex/dex")

    # Spotlight the famous stripped hot-Neptune desert cores in TESS (placed cleanly above markers)
    for pname, dx, dy in [("TOI-332 b", 0.04, 0.09), ("TOI-1853 b", -0.20, 0.09), ("TOI-849 b", 0.04, 0.07)]:
        row = te_g[te_g["pl_name"] == pname]
        if len(row) == 1:
            fx = float(row["feh"].iloc[0])
            ry = float(row["logR"].iloc[0] - f_c13_tau(row, th_c13_tau)[0])
            ax2.scatter([fx], [ry], s=44, facecolors="none", edgecolors="#dc2626", lw=1.3, zorder=6)
            ax2.annotate(pname, xy=(fx, ry), xytext=(fx + dx, ry + dy), fontsize=7.0, fontweight="bold", color="#b91c1c",
                         arrowprops=dict(arrowstyle="->", color="#b91c1c", lw=0.8))

    ax2.set_xlim(-0.58, 0.58)
    ax2.set_ylim(-0.62, 0.28)
    ax2.set_xlabel("Host Metallicity $[\\mathrm{Fe/H}]_*$ [dex]")
    ax2.set_ylabel("Base C13$_\\tau$ Residual $\\Delta\\log_{10} R_p$ [dex]")
    ax2.set_title("(B) Giant Residuals vs. Host $[\\mathrm{Fe/H}]_*$ & Stripped Cores", fontweight="bold", loc="left")
    ax2.grid(alpha=0.22, lw=0.6)
    ax2.legend(loc="lower left", frameon=True, framealpha=0.92, fontsize=6.8)

    fig.suptitle(
        "Exploratory Host-Metallicity Extension to C=13 & 5-Survey Giant-Planet LOFO Benchmark",
        fontsize=10.2, fontweight="bold", y=0.97,
    )
    tmp = assets_dir / "_tmp_lofo.png"
    fig.savefig(tmp, dpi=160, facecolor="white")
    plt.close(fig)
    im = Image.open(tmp).convert("RGB")
    im.thumbnail((1400, 620), Image.LANCZOS)
    im.save(assets_dir / "lofo_metallicity_figure.webp", "WEBP", quality=80, method=6)
    tmp.unlink()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, default=Path("./exo_parent_data"))
    ap.add_argument("--out-dir", type=Path, default=Path("."))
    ap.add_argument("--assets-dir", type=Path, default=None)
    args = ap.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = ensure_ps_data(args.data_dir)
    ps = load_ps_clean(csv_path)

    nt = ps[~ps["is_tess"]].reset_index(drop=True)
    te = ps[ps["is_tess"]].reset_index(drop=True)
    te_g = te[te["is_giant"]].reset_index(drop=True)
    g_mask_nt = nt["is_giant"].to_numpy()
    gkf = GroupKFold(n_splits=5)
    splits_nt = list(gkf.split(nt, groups=nt["hostname"]))
    y_nt = nt["logR"].to_numpy()
    y_te_g = te_g["logR"].to_numpy()

    # =========================================================================
    # PART 1: Non-TESS 5-Fold CV Selection of 4 Hand-Added Metallicity Forms
    # =========================================================================
    rng = np.random.default_rng(2026)
    cv_rows = []
    cv_summary = {}
    fitted_nt_all = {}

    for fam_name, base_fn, p0_b in [("C13_tau", f_c13_tau, [0.194, 0.096]), ("C13_logS", f_c13_logS, [0.187, 0.052])]:
        specs = [
            ("Base_2p", 2, base_fn, p0_b, (-np.inf, np.inf)),
            ("Ext1_global_add", 3, f_ext1_global_add(base_fn), p0_b + [-0.02], (-np.inf, np.inf)),
            ("Ext2_giant_add", 3, f_ext2_giant_add(base_fn), p0_b + [-0.05], (-np.inf, np.inf)),
            ("Ext3_giant_invM", 3, f_ext3_giant_invM(base_fn), p0_b + [-0.03], (-np.inf, np.inf)),
            ("Ext4_giant_coredil", 3, f_ext4_giant_coredil(base_fn), p0_b + [0.05], ([0.01, -1.0, 0.0], [2.0, 2.0, 2.0])),
        ]
        r_nt_g_map, r_te_g_map = {}, {}
        fam_dict = {}
        for nm, k, fn, p0, bnds in specs:
            oof = np.zeros(len(nt))
            for tr_i, va_i in splits_nt:
                th_f = fit_ls(fn, p0, nt.iloc[tr_i], bnds)
                oof[va_i] = fn(nt.iloc[va_i], th_f)
            r_all = y_nt - oof
            r_ng = r_all[g_mask_nt]
            th_full = fit_ls(fn, p0, nt, bnds)
            r_tg = y_te_g - fn(te_g, th_full)
            r_nt_g_map[nm] = r_ng
            r_te_g_map[nm] = r_tg
            fitted_nt_all[f"{fam_name}_{nm}"] = th_full

            perm_p = None
            if nm.startswith("Ext"):
                obs = rmse(r_tg)
                perms = []
                for _ in range(1000):
                    ds = te_g.copy()
                    ds["feh"] = rng.permutation(ds["feh"].to_numpy())
                    ds["Z"] = 10.0 ** ds["feh"]
                    perms.append(rmse(y_te_g - fn(ds, th_full)))
                perm_p = round(float(np.mean(np.array(perms) <= obs)), 4)

            row = {
                "family": fam_name, "model": nm, "k": k,
                "nt_all_cv_rmse": round(rmse(r_all), 4),
                "nt_giant_cv_rmse": round(rmse(r_ng), 4),
                "nt_giant_cv_smad": round(smad(r_ng), 4),
                "tess_giant_check_rmse": round(rmse(r_tg), 4),
                "tess_giant_check_smad": round(smad(r_tg), 4),
                "tess_feh_perm_p": perm_p,
                "params": [round(float(x), 4) for x in th_full],
            }
            fam_dict[nm] = row
            cv_rows.append({k2: v2 for k2, v2 in row.items() if k2 != "params"})

        for nm in ["Ext1_global_add", "Ext2_giant_add", "Ext3_giant_invM", "Ext4_giant_coredil"]:
            fam_dict[nm]["boot_vs_base_nt_cv"] = paired_boot(r_nt_g_map[nm], r_nt_g_map["Base_2p"])
            fam_dict[nm]["boot_vs_base_tess_check"] = paired_boot(r_te_g_map[nm], r_te_g_map["Base_2p"])
        cv_summary[fam_name] = fam_dict

    pd.DataFrame(cv_rows).to_csv(args.out_dir / "c13_metallicity_cv.csv", index=False)

    # =========================================================================
    # PART 2: Unified 5-Survey Leave-One-Facility-Out (LOFO) Benchmark on Giants
    # =========================================================================
    # Models with train_scope='all' fit on all-mass ps excluding held-out survey & held-out hosts;
    # models with train_scope='giants' fit on giants only excluding held-out survey & held-out hosts.
    lofo_models = [
        ("Weiss13_split150", 6, "all", f_weiss150, [0.0, 0.5, 0.0, 1.0, 0.0, 0.1], (-np.inf, np.inf)),
        ("C13_logS_2p", 2, "all", f_c13_logS, [0.187, 0.052], (-np.inf, np.inf)),
        ("C13_logS_Ext2", 3, "all", f_ext2_giant_add(f_c13_logS), [0.187, 0.052, -0.05], (-np.inf, np.inf)),
        ("C13_tau_2p", 2, "all", f_c13_tau, [0.194, 0.096], (-np.inf, np.inf)),
        ("C13_tau_Ext2", 3, "all", f_ext2_giant_add(f_c13_tau), [0.194, 0.096, -0.05], (-np.inf, np.inf)),
        ("M9b_Z1_prereg", 2, "giants", f_m9b_z1, [0.06, 1.3], ([0.002, 0.2], [2.0, 5.0])),
        ("Env_M9b_Z1_posthoc", 2, "giants", f_env_m9b_z1, [0.06, 1.3], ([0.002, 0.2], [2.0, 5.0])),
        ("Hyp2_giant_2p", 2, "giants", f_hyp2, [0.21, 1.03], ([0.01, 0.2], [2.0, 4.0])),
    ]

    giants_all = ps[ps["is_giant"]].reset_index(drop=True)
    lofo_table_rows = []
    pooled_all = {m[0]: [] for m in lofo_models}
    pooled_nontess = {m[0]: [] for m in lofo_models}

    for surv in SURVEY_ORDER:
        va_g = giants_all[giants_all["survey_group"] == surv].reset_index(drop=True)
        va_hosts = set(va_g["hostname"])
        tr_all = ps[(ps["survey_group"] != surv) & (~ps["hostname"].isin(va_hosts))].reset_index(drop=True)
        tr_g = tr_all[tr_all["is_giant"]].reset_index(drop=True)
        y_va = va_g["logR"].to_numpy()

        row = {"survey": surv, "N": int(len(va_g)), "status": "post-opening check" if surv == "TESS" else "non-TESS fold"}
        for mname, k, scope, fn, p0, bnds in lofo_models:
            tr_df = tr_all if scope == "all" else tr_g
            th = fit_ls(fn, p0, tr_df, bnds)
            r = y_va - fn(va_g, th)
            row[f"{mname}_rmse"] = round(rmse(r), 4)
            row[f"{mname}_smad"] = round(smad(r), 4)
            pooled_all[mname].append(r)
            if surv != "TESS":
                pooled_nontess[mname].append(r)
        lofo_table_rows.append(row)

    # Pooled summary rows (4-survey non-TESS LOFO and 5-survey all LOFO)
    for label, pmap, n_tot, status in [
        ("POOLED_4_NONTESS", pooled_nontess, int((giants_all["survey_group"] != "TESS").sum()), "4 non-TESS folds pooled"),
        ("POOLED_5_ALL", pooled_all, int(len(giants_all)), "all 5 folds pooled (incl. post-opening TESS)"),
    ]:
        prow = {"survey": label, "N": n_tot, "status": status}
        for mname, *_ in lofo_models:
            r_cat = np.concatenate(pmap[mname])
            prow[f"{mname}_rmse"] = round(rmse(r_cat), 4)
            prow[f"{mname}_smad"] = round(smad(r_cat), 4)
        lofo_table_rows.append(prow)

    lofo_df = pd.DataFrame(lofo_table_rows)
    lofo_df.to_csv(args.out_dir / "lofo_unified_giants.csv", index=False)

    # Paired bootstrap on pooled 4-survey non-TESS LOFO and 5-survey LOFO: Ext2 vs base C13
    lofo_boot = {}
    for base_k, ext_k in [("C13_tau_2p", "C13_tau_Ext2"), ("C13_logS_2p", "C13_logS_Ext2")]:
        lofo_boot[f"{ext_k}_vs_{base_k}_4nontess"] = paired_boot(
            np.concatenate(pooled_nontess[ext_k]), np.concatenate(pooled_nontess[base_k])
        )
        lofo_boot[f"{ext_k}_vs_{base_k}_5all"] = paired_boot(
            np.concatenate(pooled_all[ext_k]), np.concatenate(pooled_all[base_k])
        )
    lofo_boot["C13_tau_Ext2_vs_Weiss13_4nontess"] = paired_boot(
        np.concatenate(pooled_nontess["C13_tau_Ext2"]), np.concatenate(pooled_nontess["Weiss13_split150"])
    )
    lofo_boot["C13_tau_Ext2_vs_Weiss13_5all"] = paired_boot(
        np.concatenate(pooled_all["C13_tau_Ext2"]), np.concatenate(pooled_all["Weiss13_split150"])
    )

    # =========================================================================
    # PART 3: Frozen Full-Snapshot (2026-12-20) Parameters for Future Blind Tests
    # =========================================================================
    frozen_2026 = {}
    for mname, k, scope, fn, p0, bnds in lofo_models:
        fit_df = ps if scope == "all" else giants_all
        th = fit_ls(fn, p0, fit_df, bnds)
        frozen_2026[mname] = {
            "k": k, "train_scope": scope, "N_fit": int(len(fit_df)),
            "params": [round(float(x), 5) for x in th],
        }

    summary = {
        "snapshot_date": "2026-12-20",
        "counts": {
            "ps_all": int(len(ps)),
            "ps_giants": int(len(giants_all)),
            "ps_giants_with_feh": int(giants_all["has_feh"].sum()),
            "nontess_all": int(len(nt)),
            "nontess_giants": int(g_mask_nt.sum()),
            "tess_giants": int(len(te_g)),
        },
        "disclosures": [
            "All metallicity terms on C=13 were added by hand (exploratory extension).",
            "Metallicity form selection used strictly non-TESS 5-fold host-grouped CV.",
            "TESS was already opened; all TESS metrics are a post-opening check, not a blind test.",
            "Env-M9b-Z1 envelope weighting is post-hoc (motivated by TOI-332 b, TOI-1853 b, TOI-849 b).",
            "Frozen 2026-12-20 parameters are recorded for genuinely blind post-2026-12-20 confirmations.",
        ],
        "cv_selection": cv_summary,
        "lofo_bootstraps": lofo_boot,
        "frozen_params_2026_12_20": frozen_2026,
    }
    (args.out_dir / "summary_followup.json").write_text(json.dumps(summary, indent=2))

    if args.assets_dir is not None:
        make_figure(
            args.assets_dir, lofo_df, ps,
            fitted_nt_all["C13_tau_Base_2p"], fitted_nt_all["C13_tau_Ext2_giant_add"],
        )

    # Print clean summary table to stdout
    cols_show = ["survey", "N"] + [f"{m[0]}_rmse" for m in lofo_models]
    print("=== UNIFIED 5-SURVEY LOFO GIANT RMSE [dex] ===")
    print(lofo_df[cols_show].to_string(index=False))
    print("\n=== LOFO PAIRED BOOTSTRAP CIs ===")
    for k, v in lofo_boot.items():
        print(f"  {k:38s}: dRMSE={v['d_rmse_dex']:+.4f} {v['ci95_rmse']} (p={v['p_rmse']:.4f}) | dSMAD={v['d_smad_dex']:+.4f} {v['ci95_smad']} (p={v['p_smad']:.4f})")
    print("\n=== FROZEN 2026-12-20 PARAMETERS FOR FUTURE BLIND POST-2026-12-20 TESTS ===")
    for k, v in frozen_2026.items():
        print(f"  {k:22s} (N={v['N_fit']:4d}): {v['params']}")


if __name__ == "__main__":
    main()
