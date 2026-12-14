#!/usr/bin/env python3
"""
Independent, adversarial planetary-dynamics audit of:
  "Kirkwood-Gap Yarkovsky Spin Shadows" (Skydex ID: gaia-dr4-kirkwood-yarkovsky-spin-shadows)

Fetches fresh public archive catalogs into an external cache directory
(default: /tmp/kirkwood_audit_cache, never inside git):
  1. ESA Gaia DR4 TAP: gaiadr4.sso_source (all 55,539 spin inversions) +
     gaiadr4.asteroid_family_proper_elements (18,923 Gaia DR4 family members)
  2. AstDyS-2: all.syn (synthetic proper elements & H) + all.famrec (117 families)
  3. NASA PDS Small Bodies Node: Nesvorny PDS v3.0 families (119 families, 143,711 members)
  4. NASA/IPAC IRSA TAP: NEOWISE neowisesbpropv2 (168,281 thermal-IR measurements)
  5. Zenodo 22812438: Durech & Hanus (2026) multi-survey spin models (21,758 models)
  6. DAMIT authoritative database: pre-2019 (0%-Gaia) ground-based models,
     non-Gaia-referenced models, and Durech et al. (2020) pure ATLAS subset

Runs four decisive independent test suites:
  - Suite 1: Raw ESA TAP archive verification & DAMIT/family sign-convention ground truth
  - Suite 2 (Test A): 3-catalog family-halo escalation, 28-box ultra-halo veto,
    high-inclination & Koronis-free voids, and large-D (40-100 km) negative controls
  - Suite 3 (Test B): Independent 4-gap / nu6 / 9-MMR / blind-scan re-derivation,
    multi-scale block permutations (0.02-0.08 AU), exact circular (toroidal) radial shift,
    random 4-cut null, window sensitivity, and external 0%-Gaia DAMIT/ATLAS replications
  - Suite 4 (Test C): Adversarial stress test of D_peak = 11.4 km & tau_coh(5 km) = 0.26 Gyr
    (OOF reliability-deconvolved 2D MLE, variable A(D), cavity+albedo Simpson's paradox test,
    fixed-H & fixed-G_opp composition audits, Durech+2026 2D MLE, multi-speed finite-age PDE
    & collisional-lifetime sensitivity, and 3:1 wall flux factor decomposition)

Usage:
  uv run --with numpy --with scipy --with requests --with matplotlib --with pillow \\
    python3 findings/followups/gaia-dr4-kirkwood-yarkovsky-spin-shadows/code/independent-archive-and-family-halo-audit/audit_kirkwood_spin_shadows.py
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import pathlib
import time
import zipfile
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
import requests
from scipy import interpolate, optimize, stats

HERE = pathlib.Path(__file__).resolve().parent
FOLLOWUP_ROOT = HERE.parent.parent
ASSET_DIR = FOLLOWUP_ROOT / "assets" / "independent-archive-and-family-halo-audit"
DEFAULT_CACHE = pathlib.Path("/tmp/kirkwood_audit_cache")

GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
IRSA_TAP = "https://irsa.ipac.caltech.edu/TAP/sync"
ASTDYS_BASE = "https://newton.spacedys.com/~astdys2/propsynth"
ZENODO_D26 = "https://zenodo.org/api/records/22812438/files/spin_results/content"
NESV_PDS_ZIP = "https://sbnarchive.psi.edu/pds3/non_mission/EAR_A_VARGBDET_5_NESVORNYFAM_V3_0.zip"
DAMIT_BASE = "https://astro.troja.mff.cuni.cz/projects/damit/exports/table"
UA = {"User-Agent": "skydex-kirkwood-independent-audit/1.0"}

RNG_SEED = 420261214

CAVITIES = [
    ("Inner",    2.150, 2.502),
    ("Middle",   2.502, 2.825),
    ("Pristine", 2.825, 2.958),
    ("Outer",    2.958, 3.278),
]

MAJOR_GAPS = [
    ("3:1", 2.502, 0.08),
    ("5:2", 2.825, 0.07),
    ("7:3", 2.958, 0.06),
    ("2:1", 3.278, 0.12),
]

RESONANCES = [
    ("7:2",  2.257, 5, 0.04),
    ("10:3", 2.331, 7, 0.04),
    ("3:1",  2.502, 2, 0.06),
    ("8:3",  2.705, 5, 0.04),
    ("5:2",  2.825, 3, 0.06),
    ("7:3",  2.958, 4, 0.05),
    ("9:4",  3.030, 5, 0.04),
    ("11:5", 3.075, 6, 0.04),
    ("2:1",  3.278, 1, 0.09),
]

# 28 broad 3D (a_p, e_p, sin i_p) family-halo excision boxes covering major, ancient & ghost families
ULTRA_HALO_BOXES = [
    ("Flora",         2.14, 2.35, 0.07, 0.22, 0.01, 0.15),
    ("Baptistina",    2.18, 2.34, 0.11, 0.19, 0.07, 0.14),
    ("Vesta",         2.25, 2.49, 0.05, 0.15, 0.08, 0.16),
    ("Nysa-Pol-Eul",  2.24, 2.49, 0.09, 0.23, 0.00, 0.09),
    ("Massalia",      2.32, 2.49, 0.12, 0.20, 0.00, 0.06),
    ("Erigone",       2.32, 2.45, 0.17, 0.24, 0.06, 0.12),
    ("Clarissa-Sulp", 2.37, 2.48, 0.06, 0.13, 0.04, 0.10),
    ("Phocaea",       2.24, 2.46, 0.14, 0.31, 0.34, 0.46),
    ("Eunomia",       2.51, 2.76, 0.10, 0.20, 0.19, 0.27),
    ("Maria",         2.50, 2.68, 0.05, 0.15, 0.22, 0.30),
    ("Adeona",        2.59, 2.74, 0.13, 0.21, 0.17, 0.24),
    ("Rafita",        2.53, 2.66, 0.14, 0.20, 0.11, 0.15),
    ("Hansa",         2.54, 2.72, 0.00, 0.10, 0.35, 0.40),
    ("Padua",         2.67, 2.79, 0.02, 0.08, 0.07, 0.11),
    ("Gefion",        2.70, 2.83, 0.09, 0.17, 0.13, 0.19),
    ("Dora",          2.73, 2.83, 0.17, 0.23, 0.11, 0.17),
    ("Astrid-Hoffm",  2.73, 2.82, 0.03, 0.10, 0.00, 0.09),
    ("Merxia-Agnia",  2.70, 2.83, 0.11, 0.16, 0.05, 0.11),
    ("Koronis",       2.82, 2.97, 0.01, 0.10, 0.01, 0.07),
    ("Brasilia",      2.82, 2.89, 0.11, 0.15, 0.24, 0.28),
    ("Eos",           2.95, 3.14, 0.03, 0.13, 0.13, 0.22),
    ("Themis",        3.04, 3.27, 0.09, 0.21, 0.00, 0.07),
    ("Hygiea",        3.04, 3.27, 0.08, 0.18, 0.05, 0.13),
    ("Veritas",       3.13, 3.21, 0.04, 0.10, 0.13, 0.19),
    ("Ursula",        3.07, 3.27, 0.03, 0.15, 0.24, 0.32),
    ("Alauda",        3.04, 3.27, 0.00, 0.11, 0.33, 0.42),
    ("Tirela-Lixiao", 3.06, 3.22, 0.15, 0.24, 0.24, 0.31),
    ("Emma-Meliboea", 3.02, 3.18, 0.10, 0.22, 0.14, 0.26),
]


# ==============================================================================
# ARCHIVE FETCHING (cached cleanly in /tmp/kirkwood_audit_cache)
# ==============================================================================
def post_tap_csv(url: str, adql: str, timeout: int = 150) -> str:
    for attempt in range(3):
        try:
            r = requests.post(
                url,
                data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
                headers=UA,
                timeout=timeout,
            )
            if r.status_code == 200 and not r.text.lstrip().startswith("<"):
                return r.text
        except Exception:
            pass
        time.sleep(2.0 * (attempt + 1))
    raise RuntimeError(f"TAP query failed after 3 attempts: {url}")


def ensure_file(url: str, dest: pathlib.Path, timeout: int = 150) -> None:
    if dest.exists() and dest.stat().st_size > 1000:
        return
    r = requests.get(url, headers=UA, timeout=timeout)
    r.raise_for_status()
    dest.write_bytes(r.content)


def ensure_all_archives(cache: pathlib.Path) -> dict[str, int]:
    cache.mkdir(parents=True, exist_ok=True)
    tap_checks: dict[str, int] = {}

    # 1. Live Gaia DR4 TAP verification counts (fast)
    try:
        for key, q in [
            ("live_spin_notnull", "SELECT COUNT(*) FROM gaiadr4.sso_source WHERE spin_period IS NOT NULL"),
            ("live_pole_notnull", "SELECT COUNT(*) FROM gaiadr4.sso_source WHERE pole_lat IS NOT NULL"),
            ("live_pole_neg",     "SELECT COUNT(*) FROM gaiadr4.sso_source WHERE pole_lat < 0"),
            ("live_unnumbered",   "SELECT COUNT(*) FROM gaiadr4.sso_source WHERE spin_period IS NOT NULL AND (number_mp IS NULL OR number_mp = 0)"),
        ]:
            txt = post_tap_csv(GAIA_TAP, q, timeout=30)
            tap_checks[key] = int(txt.strip().splitlines()[-1])
    except Exception:
        pass

    # 2. Gaia DR4 sso_source full pull
    gaia_csv = cache / "gaia_dr4_sso_spin.csv"
    if not gaia_csv.exists():
        cols = (
            "source_id, number_mp, denomination, spin_period, spin_period_error, "
            "pole_lat, pole_long, pole_lat_error, pole_long_error, pole_lat2, pole_long2, "
            "ba_ratio, ca_ratio, mag_phase_slope, taxonomic_class, n_observations_fit, "
            "n_photometry_transits, phot_inversion_flags, phot_inv_sol_residuals, "
            "extrapolated_mag, extrapolated_mag_error"
        )
        rows: list[dict[str, str]] = []
        for cond in ["(number_mp IS NULL OR number_mp < 60000)", "number_mp >= 60000"]:
            txt = post_tap_csv(GAIA_TAP, f"SELECT {cols} FROM gaiadr4.sso_source WHERE spin_period IS NOT NULL AND {cond}")
            rows.extend(csv.DictReader(io.StringIO(txt)))
        with open(gaia_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    # 3. Gaia DR4 asteroid_family_proper_elements
    gaia_fam_csv = cache / "gaia_dr4_families.csv"
    if not gaia_fam_csv.exists():
        txt = post_tap_csv(
            GAIA_TAP,
            "SELECT source_id, number_mp, ap, ep, sin_ip, family_membership "
            "FROM gaiadr4.asteroid_family_proper_elements "
            "WHERE family_membership IS NOT NULL AND family_membership > 0",
        )
        gaia_fam_csv.write_text(txt, encoding="utf-8")

    # 4. AstDyS-2 proper elements & 117 families
    ensure_file(f"{ASTDYS_BASE}/all.syn", cache / "astdys_all.syn")
    ensure_file(f"{ASTDYS_BASE}/all.famrec", cache / "astdys_all.famrec")

    # 5. Nesvorny PDS v3.0 families (119 families)
    nesv_csv = cache / "nesvorny_pds_v3_families.csv"
    if not nesv_csv.exists():
        r = requests.get(NESV_PDS_ZIP, headers=UA, timeout=120)
        r.raise_for_status()
        zf = zipfile.ZipFile(io.BytesIO(r.content))
        rows_n = []
        for nm in zf.namelist():
            if "/data/families/" in nm and nm.endswith(".tab"):
                fcode = pathlib.Path(nm).stem
                txt = zf.read(nm).decode("latin1", errors="replace")
                for ln in txt.splitlines():
                    p = ln.split()
                    if p and p[0].isdigit():
                        rows_n.append((p[0], fcode))
        with open(nesv_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["number_mp", "nesvorny_family"])
            w.writerows(rows_n)

    # 6. IRSA NEOWISE neowisesbpropv2
    neo_csv = cache / "neowise_sbpropv2.csv"
    if not neo_csv.exists():
        hdr = None
        lines: list[str] = []
        for lo, hi in [(1, 50000), (50000, 150000), (150000, 350000), (350000, 900000)]:
            txt = post_tap_csv(
                IRSA_TAP,
                "SELECT asteroid_number, diameter, diameter_err, v_albedo, v_albedo_err, "
                "beaming_param, absolute_mag, fit_code FROM neowisesbpropv2 "
                f"WHERE asteroid_number >= {lo} AND asteroid_number < {hi} AND diameter IS NOT NULL",
            )
            ls = txt.strip().splitlines()
            if hdr is None:
                hdr = ls[0]
            lines.extend(ls[1:])
        neo_csv.write_text((hdr or "") + "\n" + "\n".join(lines) + "\n", encoding="utf-8")

    # 7. Durech & Hanus (2026) Zenodo 22812438
    ensure_file(ZENODO_D26, cache / "durech2026_results.txt")

    # 8. Authoritative DAMIT database tables
    for tbl in ("asteroids", "asteroid_models", "references", "asteroid_models_references"):
        ensure_file(f"{DAMIT_BASE}/{tbl}", cache / f"damit_{tbl}.csv")

    return tap_checks


# ==============================================================================
# STATISTICAL & TRANSPORT HELPERS
# ==============================================================================
def two_prop(kL: int, nL: int, kR: int, nR: int) -> dict[str, Any]:
    if nL <= 0 or nR <= 0:
        return {"nL": int(nL), "kL": int(kL), "nR": int(nR), "kR": int(kR),
                "fL_pct": None, "fR_pct": None, "delta_pct": None, "se_pct": None, "z": None, "p_fisher": None}
    pL, pR = kL / nL, kR / nR
    pp = (kL + kR) / (nL + nR)
    se_p = math.sqrt(max(1e-12, pp * (1.0 - pp) * (1.0 / nL + 1.0 / nR)))
    se_w = math.sqrt(max(1e-12, pL * (1.0 - pL) / nL + pR * (1.0 - pR) / nR))
    _, p_f = stats.fisher_exact([[kL, nL - kL], [kR, nR - kR]])
    return {
        "nL": int(nL), "kL": int(kL), "nR": int(nR), "kR": int(kR),
        "fL_pct": round(100.0 * pL, 2),
        "fR_pct": round(100.0 * pR, 2),
        "delta_pct": round(100.0 * (pL - pR), 2),
        "se_pct": round(100.0 * se_w, 2),
        "z": round(float((pL - pR) / se_p), 2),
        "p_fisher": float(p_f),
    }


def stacked_cliff(ap: np.ndarray, pro: np.ndarray, mask: np.ndarray, gaps=MAJOR_GAPS, core: float = 0.005) -> dict[str, Any]:
    kL = nL = kR = nR = 0
    per: dict[str, Any] = {}
    for nm, a0, da in gaps:
        L = mask & (ap >= a0 - da) & (ap < a0 - core)
        R = mask & (ap > a0 + core) & (ap <= a0 + da)
        nl, kl, nr, kr = int(L.sum()), int(pro[L].sum()), int(R.sum()), int(pro[R].sum())
        kL += kl
        nL += nl
        kR += kr
        nR += nr
        per[nm] = two_prop(kl, nl, kr, nr)
    res = two_prop(kL, nL, kR, nR)
    res["per_gap"] = per
    return res


def cav_extract(ap: np.ndarray, pro: np.ndarray, mask: np.ndarray, extras: dict[str, np.ndarray] | None = None,
                cavs=CAVITIES, margin: float = 0.003):
    dLs, dRs, Lcs, ys, cids = [], [], [], [], []
    exo: dict[str, list[np.ndarray]] = {k: [] for k in (extras or {})}
    for ic, (_, aL, aR) in enumerate(cavs):
        m = mask & (ap > aL + margin) & (ap < aR - margin)
        n = int(m.sum())
        dLs.append(ap[m] - aL)
        dRs.append(aR - ap[m])
        Lcs.append(np.full(n, aR - aL))
        ys.append(pro[m])
        cids.append(np.full(n, ic, dtype=int))
        for k, arr in (extras or {}).items():
            exo[k].append(arr[m])
    base = (np.concatenate(dLs), np.concatenate(dRs), np.concatenate(Lcs), np.concatenate(ys), np.concatenate(cids))
    if extras:
        return base, {k: np.concatenate(v) for k, v in exo.items()}
    return base


def ms_minimize(fn, inits: list[list[float]], bounds: list[tuple[float, float]]):
    best = None
    for x0 in inits:
        r = optimize.minimize(fn, x0, method="L-BFGS-B", bounds=bounds)
        if best is None or r.fun < best.fun:
            best = r
    return best


def fit_exp_1d(dL: np.ndarray, dR: np.ndarray, y: np.ndarray,
               s: np.ndarray | None = None, c: np.ndarray | None = None) -> dict[str, Any]:
    if len(y) < 40:
        return {"N": int(len(y)), "f0": None, "A": None, "lam_s_au": None, "d2lnL": None}
    p0 = float(np.clip(y.mean(), 1e-6, 1.0 - 1e-6))
    ll0 = float(np.sum(y * np.log(p0) + (1.0 - y) * np.log(1.0 - p0)))

    def nll(th):
        lam = math.exp(th[2])
        ft = np.clip(th[0] + 0.5 * th[1] * (np.exp(-dR / lam) - np.exp(-dL / lam)), 1e-6, 1.0 - 1e-6)
        p = np.clip(s * ft + (1.0 - c) * (1.0 - ft), 1e-6, 1.0 - 1e-6) if (s is not None and c is not None) else ft
        return -float(np.sum(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))

    r = ms_minimize(
        nll,
        [[0.5, 0.75, math.log(0.03)], [0.5, 0.85, math.log(0.05)], [0.5, 0.70, math.log(0.12)]],
        [(0.30, 0.70), (0.01, 0.99), (math.log(0.003), math.log(1.0))],
    )
    return {
        "N": int(len(y)),
        "f0": round(float(r.x[0]), 4),
        "A": round(float(r.x[1]), 4),
        "lam_s_au": round(math.exp(float(r.x[2])), 4),
        "d2lnL": round(2.0 * (-r.fun - ll0), 2),
    }


def fit_2d_comparison(dL: np.ndarray, dR: np.ndarray, Dv: np.ndarray, y: np.ndarray,
                      s: np.ndarray | None = None, c: np.ndarray | None = None, var_A: bool = False) -> dict[str, Any]:
    logD = np.log(Dv / 10.0)
    p0 = float(np.clip(y.mean(), 1e-6, 1.0 - 1e-6))
    ll_flat = float(np.sum(y * np.log(p0) + (1.0 - y) * np.log(1.0 - p0)))

    def mp(ft):
        ft = np.clip(ft, 1e-6, 1.0 - 1e-6)
        return np.clip(s * ft + (1.0 - c) * (1.0 - ft), 1e-6, 1.0 - 1e-6) if (s is not None and c is not None) else ft

    def get_A(th_A):
        if not var_A:
            return th_A[0]
        z = th_A[0] + th_A[1] * logD + th_A[2] * (logD ** 2)
        return 0.05 + 0.94 / (1.0 + np.exp(-np.clip(z, -10.0, 10.0)))

    if not var_A:
        bA = [(0.05, 0.99)]
        iA = [[0.75], [0.92]]
        nA = 1
    else:
        bA = [(-4.0, 6.0), (-3.0, 3.0), (-3.0, 3.0)]
        iA = [[1.2, 0.0, 0.0], [2.5, 0.2, -0.2]]
        nA = 3

    def nll0(th):
        A = get_A(th[1:1 + nA])
        lam = math.exp(th[1 + nA])
        p = mp(th[0] + 0.5 * A * (np.exp(-dR / lam) - np.exp(-dL / lam)))
        return -float(np.sum(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))

    def nll1(th):
        A = get_A(th[1:1 + nA])
        lam = np.clip(math.exp(th[1 + nA]) * (Dv / 10.0) ** th[2 + nA], 0.003, 1.0)
        p = mp(th[0] + 0.5 * A * (np.exp(-dR / lam) - np.exp(-dL / lam)))
        return -float(np.sum(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))

    def nll2(th):
        A = get_A(th[1:1 + nA])
        lpk, Dpk = math.exp(th[1 + nA]), math.exp(th[2 + nA])
        rr = Dv / Dpk
        lam = np.clip(lpk * 2.0 * rr / (1.0 + rr * rr), 0.003, 1.0)
        p = mp(th[0] + 0.5 * A * (np.exp(-dR / lam) - np.exp(-dL / lam)))
        return -float(np.sum(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))

    b0 = [(0.35, 0.65)] + bA + [(math.log(0.005), math.log(0.5))]
    r0 = ms_minimize(nll0, [[0.5] + ia + [math.log(l0)] for ia in iA for l0 in (0.035, 0.08)], b0)
    r1 = ms_minimize(nll1, [list(r0.x) + [b] for b in (-0.4, 0.0, 0.4)], b0 + [(-2.5, 2.5)])
    r2 = ms_minimize(
        nll2,
        [list(r0.x[:-1]) + [math.log(0.065), math.log(d0)] for d0 in (3.5, 8.0, 12.0, 22.0)],
        b0[:-1] + [(math.log(0.008), math.log(0.5)), (math.log(1.5), math.log(60.0))],
    )
    return {
        "N": int(len(y)),
        "M0_lam_au": round(math.exp(float(r0.x[1 + nA])), 4),
        "M0_d2lnL_vs_flat": round(2.0 * (-r0.fun - ll_flat), 2),
        "M1_beta": round(float(r1.x[2 + nA]), 3),
        "M1_d2lnL_vs_M0": round(2.0 * (r0.fun - r1.fun), 2),
        "M2_D_peak_km": round(math.exp(float(r2.x[2 + nA])), 2),
        "M2_lam_peak_au": round(math.exp(float(r2.x[1 + nA])), 4),
        "M2_d2lnL_vs_M0": round(2.0 * (r0.fun - r2.fun), 2),
        "M2_d2lnL_vs_M1": round(2.0 * (r1.fun - r2.fun), 2),
        "M2_ll": float(-r2.fun),
    }


def solve_pde_1d(eta: float, u: float, nx: int = 112) -> tuple[np.ndarray, np.ndarray]:
    dx = 1.0 / nx
    n_steps = max(24, int(math.ceil(eta / dx)))
    dt = 1.0 / n_steps
    c = eta * dt / dx
    eh = math.exp(-0.5 * u * dt)
    np_ = np.full(nx, 0.5, dtype=float)
    nm_ = np.full(nx, 0.5, dtype=float)
    for _ in range(n_steps):
        s = 0.5 * (np_ + nm_)
        d = 0.5 * (np_ - nm_) * eh
        np_, nm_ = s + d, s - d
        npn = (1.0 - c) * np_
        npn[1:] += c * np_[:-1]
        nmn = (1.0 - c) * nm_
        nmn[:-1] += c * nm_[1:]
        s = 0.5 * (npn + nmn)
        d = 0.5 * (npn - nmn) * eh
        np_, nm_ = s + d, s - d
    tot = np.maximum(1e-30, np_ + nm_)
    return np_ / tot - 0.5, tot


def radial_profile(ap: np.ndarray, pro: np.ndarray, mask: np.ndarray, edges: np.ndarray, min_n: int = 20):
    pts = []
    for a1, a2 in zip(edges[:-1], edges[1:]):
        m = mask & (ap >= a1) & (ap < a2)
        n = int(m.sum())
        if n < min_n:
            continue
        p = float(pro[m].mean())
        se = math.sqrt(max(1e-12, p * (1.0 - p) / n))
        pts.append((float(np.median(ap[m])), 100.0 * p, 100.0 * se, n))
    return pts


# ==============================================================================
# MAIN AUDIT PIPELINE
# ==============================================================================
def run_audit(cache: pathlib.Path) -> dict[str, Any]:
    rng = np.random.default_rng(RNG_SEED)
    print("Ensuring fresh public archive catalogs in cache...", flush=True)
    tap_checks = ensure_all_archives(cache)

    # --- Load Gaia DR4 sso_source ---
    sso_all: list[dict[str, str]] = []
    sso: dict[str, dict[str, str]] = {}
    with open(cache / "gaia_dr4_sso_spin.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            sso_all.append(r)
            num = (r["number_mp"] or "").strip()
            if num and num != "0":
                sso[num] = r
    unnum_list = [r["denomination"] for r in sso_all if not (r["number_mp"] or "").strip() or r["number_mp"].strip() == "0"]
    n_neg_plat = sum(1 for r in sso_all if float(r["pole_lat"]) < 0)
    n_neg_sp = sum(1 for r in sso_all if float(r["spin_period"]) < 0)

    # --- Load Gaia DR4 & Nesvorny PDS v3.0 families ---
    gaia_fam: dict[str, str] = {}
    with open(cache / "gaia_dr4_families.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            num = (r["number_mp"] or "").strip()
            fm = (r["family_membership"] or "").strip()
            if num and fm and fm != "0":
                gaia_fam[num] = fm

    nesv_fam: dict[str, str] = {}
    with open(cache / "nesvorny_pds_v3_families.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            nesv_fam[r["number_mp"].strip()] = r["nesvorny_family"].strip()

    # --- Load Durech & Hanus (2026) ---
    d26: dict[str, dict[str, Any]] = {}
    with open(cache / "durech2026_results.txt", encoding="utf-8") as f:
        hdr = f.readline().split()
        g_col = hdr.index("Gaia_G")
        r_col = hdr.index("rms_Gaia_G")
        cur = None
        for ln in f:
            if not ln.strip():
                continue
            hd = ln[:8].strip()
            p = ln.split()
            if hd and hd.isdigit():
                cur = hd
                no_g = (g_col < len(p) and p[g_col].lower() == "nan" and r_col < len(p) and p[r_col].lower() == "nan")
                d26[cur] = {"lams": [float(p[2])], "betas": [float(p[3])], "has_gaia": not no_g}
            elif cur in d26:
                try:
                    d26[cur]["lams"].append(float(p[0]))
                    d26[cur]["betas"].append(float(p[1]))
                except Exception:
                    pass

    # --- Load authoritative DAMIT database ---
    damit_ast: dict[str, str] = {}
    with open(cache / "damit_asteroids.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            num = (r["number"] or "").strip()
            if num and num.isdigit():
                damit_ast[r["id"].strip()] = num

    damit_refs: dict[str, tuple[str, int, str]] = {}
    atlas20_ref_ids: set[str] = set()
    gaia_ref_ids: set[str] = set()
    with open(cache / "damit_references.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            rid = r["id"].strip()
            bib = (r["bibcode"] or "")
            tit = (r["title"] or "").lower()
            com = (r["comment"] or "").lower()
            yr = int(r["year"]) if (r["year"] or "").isdigit() else 9999
            damit_refs[rid] = (bib, yr, tit)
            if "643A..59" in bib or ("atlas" in tit and yr == 2020):
                atlas20_ref_ids.add(rid)
            if "gaia" in tit or "gaia" in com:
                gaia_ref_ids.add(rid)

    mod_to_refs: dict[str, set[str]] = {}
    with open(cache / "damit_asteroid_models_references.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            mod_to_refs.setdefault(r["asteroid_model_id"].strip(), set()).add(r["reference_id"].strip())

    damit_atlas20: dict[str, dict[str, list[float]]] = {}
    damit_pre2019: dict[str, dict[str, list[float]]] = {}
    damit_nogaia: dict[str, dict[str, list[float]]] = {}
    with open(cache / "damit_asteroid_models.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            aid = r["asteroid_id"].strip()
            if aid not in damit_ast:
                continue
            num = damit_ast[aid]
            rids = mod_to_refs.get(r["id"].strip(), set())
            try:
                lam, beta = float(r["lambda"]), float(r["beta"])
            except Exception:
                continue
            if rids & atlas20_ref_ids:
                damit_atlas20.setdefault(num, {"lams": [], "betas": []})
                damit_atlas20[num]["lams"].append(lam)
                damit_atlas20[num]["betas"].append(beta)
            if rids and all(damit_refs[x][1] <= 2018 for x in rids if x in damit_refs):
                damit_pre2019.setdefault(num, {"lams": [], "betas": []})
                damit_pre2019[num]["lams"].append(lam)
                damit_pre2019[num]["betas"].append(beta)
            if rids and not (rids & gaia_ref_ids):
                damit_nogaia.setdefault(num, {"lams": [], "betas": []})
                damit_nogaia[num]["lams"].append(lam)
                damit_nogaia[num]["betas"].append(beta)

    # --- Load NEOWISE ---
    neo_raw: dict[str, list[tuple[float, float, float]]] = {}
    neo_rows_tot = 0
    neo_rows_noD = 0
    with open(cache / "neowise_sbpropv2.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            neo_rows_tot += 1
            if "D" not in (r.get("fit_code") or ""):
                neo_rows_noD += 1
                continue
            try:
                d = float(r["diameter"])
                if d <= 0:
                    continue
                de = float(r["diameter_err"]) if r.get("diameter_err") else 0.15 * d
                if de <= 0 or not math.isfinite(de):
                    de = 0.15 * d
                pv = float(r["v_albedo"]) if r.get("v_albedo") else float("nan")
                neo_raw.setdefault(r["asteroid_number"].strip(), []).append((d, de, pv))
            except Exception:
                pass
    neo = {
        k: (
            float(np.median([x[0] for x in v])),
            float(np.nanmedian([x[2] for x in v])) if any(math.isfinite(x[2]) for x in v) else float("nan"),
        )
        for k, v in neo_raw.items()
    }

    # --- Load AstDyS-2 proper elements & families ---
    need = set(sso) | set(d26) | set(damit_atlas20) | set(damit_pre2019) | set(damit_nogaia)
    prop: dict[str, tuple[float, float, float, float]] = {}
    ast_h15_a: list[float] = []
    ast_d5_neo_a: list[float] = []
    with open(cache / "astdys_all.syn", encoding="utf-8") as f:
        for ln in f:
            if ln.startswith("%") or not ln.strip():
                continue
            p = ln.split()
            if len(p) >= 6:
                h_v, a_v = float(p[1]), float(p[2])
                if 2.0 <= a_v <= 3.5:
                    if h_v <= 15.0:
                        ast_h15_a.append(a_v)
                    if p[0] in neo and neo[p[0]][0] >= 5.0:
                        ast_d5_neo_a.append(a_v)
                if p[0] in need:
                    prop[p[0]] = (h_v, a_v, float(p[3]), float(p[4]))

    ast_fam: dict[str, str] = {}
    with open(cache / "astdys_all.famrec", encoding="utf-8") as f:
        for ln in f:
            p = ln.split()
            if len(p) >= 4 and p[0] in need and int(p[2]) > 0 and p[3] != "0":
                ast_fam[p[0]] = p[3]

    # --- Assemble Gaia DR4 Main Belt arrays ---
    gk = [k for k in sorted(prop, key=int) if k in sso]
    ap = np.array([prop[k][1] for k in gk])
    ep = np.array([prop[k][2] for k in gk])
    sip = np.array([prop[k][3] for k in gk])
    cosi = np.sqrt(np.maximum(0.0, 1.0 - sip * sip))
    H = np.array([prop[k][0] for k in gk])
    sp = np.array([float(sso[k]["spin_period"]) for k in gk])
    plat = np.array([float(sso[k]["pole_lat"]) for k in gk])
    coseps = np.sin(np.radians(plat)) * cosi
    fl = np.array([int(sso[k]["phot_inversion_flags"]) if sso[k]["phot_inversion_flags"] else 0 for k in gk])
    nt = np.array([int(sso[k]["n_photometry_transits"]) if sso[k]["n_photometry_transits"] else 0 for k in gk])
    ba = np.array([float(sso[k]["ba_ratio"]) if sso[k]["ba_ratio"] else 0.75 for k in gk])
    D = np.array([neo[k][0] if k in neo else np.nan for k in gk])
    pv = np.array([neo[k][1] if k in neo else np.nan for k in gk])
    Gopp = H + 5.0 * np.log10(ap * np.maximum(0.5, ap - 1.0))
    pro = (sp > 0).astype(float)

    is_ast_fam = np.array([k in ast_fam for k in gk])
    is_nesv_fam = np.array([k in nesv_fam for k in gk])
    is_gaia_fam = np.array([k in gaia_fam for k in gk])
    is_any3_fam = is_ast_fam | is_nesv_fam | is_gaia_fam

    in_ultra = np.zeros(len(gk), dtype=bool)
    for _, a1, a2, e1, e2, s1, s2 in ULTRA_HALO_BOXES:
        in_ultra |= (ap >= a1) & (ap <= a2) & (ep >= e1) & (ep <= e2) & (sip >= s1) & (sip <= s2)

    bg_ast = ~is_ast_fam
    bg_3cat = ~is_any3_fam
    bg_ultra = bg_3cat & (~in_ultra)

    # ==========================================================================
    # SUITE 1: ARCHIVE VERIFICATION & SIGN-CONVENTION GROUND TRUTH
    # ==========================================================================
    dlon_pro, dlon_ret_raw, dlon_ret_sh, ag_pre = [], [], [], []
    for k in gk:
        if k in damit_pre2019:
            bs = damit_pre2019[k]["betas"]
            if all(b > 15.0 for b in bs) or all(b < -15.0 for b in bs):
                ref_p = bs[0] > 0
                g_p = float(sso[k]["spin_period"]) > 0
                ag_pre.append(ref_p == g_p)
                if ref_p == g_p and len(bs) == 1:
                    gl = float(sso[k]["pole_long"])
                    dl = damit_pre2019[k]["lams"][0]
                    dr = abs(((gl - dl + 180.0) % 360.0) - 180.0)
                    ds = abs((((gl - 180.0) - dl + 180.0) % 360.0) - 180.0)
                    if g_p:
                        dlon_pro.append(dr)
                    else:
                        dlon_ret_raw.append(dr)
                        dlon_ret_sh.append(ds)

    family_polarity = {}
    for fid, fnm in [("221", "Eos"), ("158", "Koronis"), ("4", "Vesta"), ("15", "Eunomia"), ("24", "Themis")]:
        mf = np.array([ast_fam.get(k) == fid for k in gk])
        med_a = float(np.median(ap[mf]))
        pL = 100.0 * float(pro[mf & (ap < med_a)].mean())
        pR = 100.0 * float(pro[mf & (ap >= med_a)].mean())
        family_polarity[fnm] = {"N": int(mf.sum()), "f_pro_inner_pct": round(pL, 1), "f_pro_outer_pct": round(pR, 1), "vshape_diff_pct": round(pR - pL, 1)}

    suite1 = {
        "tap_live_counts": tap_checks,
        "gaia_total_inversions": len(sso_all),
        "gaia_numbered": len(sso),
        "gaia_unnumbered": len(unnum_list),
        "gaia_unnumbered_sample": unnum_list[:10],
        "gaia_pole_lat_negative": n_neg_plat,
        "gaia_spin_period_negative": n_neg_sp,
        "gaia_spin_period_negative_pct": round(100.0 * n_neg_sp / len(sso_all), 2),
        "matched_astdys": len(gk),
        "astdys_H_missing": int(np.sum((H <= 0) | (H > 40) | ~np.isfinite(H))),
        "neowise_rows_total": neo_rows_tot,
        "neowise_rows_without_D": neo_rows_noD,
        "family_counts_in_gaia": {
            "astdys_117": int(is_ast_fam.sum()),
            "nesvorny_pds_v3_119": int(is_nesv_fam.sum()),
            "gaia_dr4_table": int(is_gaia_fam.sum()),
            "union_3_catalogs": int(is_any3_fam.sum()),
        },
        "bg_counts": {
            "astdys_bg": int(bg_ast.sum()),
            "astdys_bg_flags0": int((bg_ast & (fl == 0)).sum()),
            "union3_bg": int(bg_3cat.sum()),
            "ultra_halo_veto_bg": int(bg_ultra.sum()),
        },
        "sign_convention_vs_damit_pre2019": {
            "N_overlap_beta_gt15": len(ag_pre),
            "sign_agreement_pct": round(100.0 * float(np.mean(ag_pre)), 2),
            "prograde_singlepole_N": len(dlon_pro),
            "prograde_med_dlon_deg": round(float(np.median(dlon_pro)), 1),
            "retrograde_singlepole_N": len(dlon_ret_raw),
            "retrograde_med_dlon_raw_deg": round(float(np.median(dlon_ret_raw)), 1),
            "retrograde_med_dlon_shifted180_deg": round(float(np.median(dlon_ret_sh)), 1),
        },
        "classic_family_vshape_polarity": family_polarity,
    }

    # ==========================================================================
    # SUITE 2 (TEST A): FAMILY-HALO ESCALATION, HIGH-i, AND LARGE-D CONTROLS
    # ==========================================================================
    print("Running Suite 2 (Test A: Family halos, high-i voids, large-D controls)...", flush=True)
    test_a_rows = {}
    for lbl, m in [
        ("all_main_belt", np.ones(len(gk), dtype=bool)),
        ("astdys_families_only", is_ast_fam),
        ("union3_families_only", is_any3_fam),
        ("astdys_bg", bg_ast),
        ("astdys_bg_flags0", bg_ast & (fl == 0)),
        ("union3_bg", bg_3cat),
        ("ultra_halo_veto_bg", bg_ultra),
        ("bg3_high_i_022", bg_3cat & (sip >= 0.22)),
        ("bg3_high_i_025", bg_3cat & (sip >= 0.25)),
        ("bg3_high_i_030", bg_3cat & (sip >= 0.30)),
        ("bg3_high_i_035", bg_3cat & (sip >= 0.35)),
        ("ultra_halo_high_i_025", bg_ultra & (sip >= 0.25)),
        ("ultra_halo_high_e_020", bg_ultra & (ep >= 0.20)),
        ("bg3_low_albedo_pV_lt_0p08", bg_3cat & (pv < 0.08)),
        ("bg3_high_albedo_pV_gt_0p18", bg_3cat & (pv > 0.18)),
        ("large_D_gt_25km", bg_ast & (D > 25.0)),
        ("large_D_gt_40km", bg_ast & (D > 40.0)),
        ("large_D_gt_50km", bg_ast & (D > 50.0)),
        ("large_D_gt_60km", bg_ast & (D > 60.0)),
        ("large_D_gt_80km", bg_ast & (D > 80.0)),
        ("large_D_gt_100km", bg_ast & (D > 100.0)),
        ("null_equatorial_beta_lt_15", bg_ast & (plat < 15.0)),
        ("null_transparent_mmrs", bg_ast),
    ]:
        if lbl == "null_transparent_mmrs":
            st = stacked_cliff(ap, pro, m, gaps=[("7:2", 2.257, 0.04), ("9:4", 3.030, 0.04), ("11:5", 3.075, 0.04)], core=0.004)
            mle = {"lam_s_au": None, "A": None, "d2lnL": None}
        else:
            st = stacked_cliff(ap, pro, m)
            dL_a, dR_a, _, y_a, _ = cav_extract(ap, pro, m)
            mle = fit_exp_1d(dL_a, dR_a, y_a)
        test_a_rows[lbl] = {
            "N_total": int(m.sum()),
            "delta_pct": st["delta_pct"], "se_pct": st["se_pct"], "z": st["z"],
            "nL": st["nL"], "nR": st["nR"], "fL_pct": st["fL_pct"], "fR_pct": st["fR_pct"],
            "lam_s_au": mle["lam_s_au"], "A": mle["A"], "d2lnL": mle["d2lnL"],
        }

    # Koronis-free Pristine cavity (5:2 -> 7:3) high-i check
    koronis_free = {}
    for lbl, m in [
        ("astdys_bg", bg_ast),
        ("union3_bg", bg_3cat),
        ("union3_bg_sini_ge_015", bg_3cat & (sip >= 0.15)),
        ("union3_bg_sini_ge_020", bg_3cat & (sip >= 0.20)),
    ]:
        mc = m & (ap > 2.828) & (ap < 2.955)
        mL = mc & (ap < 2.8915)
        mR = mc & (ap >= 2.8915)
        st = two_prop(int(pro[mR].sum()), int(mR.sum()), int(pro[mL].sum()), int(mL.sum()))
        koronis_free[lbl] = {"N": int(mc.sum()), "left_fpro_pct": st["fR_pct"], "right_fpro_pct": st["fL_pct"], "slope_diff_pct": st["delta_pct"], "se_pct": st["se_pct"], "z": st["z"]}

    # ==========================================================================
    # SUITE 3 (TEST B): BLIND SCAN, 9-MMR SPECTRUM, ALIGNMENT NULLS & EXTERNAL
    # ==========================================================================
    print("Running Suite 3 (Test B: Alignment nulls, blind scan & external controls)...", flush=True)
    ap_bg, pr_bg = ap[bg_ast], pro[bg_ast]

    # nu6 inner edge & 9-MMR spectrum
    m_nu6 = bg_ast & (ap >= 2.14) & (ap < 2.20)
    n_nu6, k_nu6 = int(m_nu6.sum()), int(pro[m_nu6].sum())
    nu6_edge = {
        "N": n_nu6, "f_pro_pct": round(100.0 * k_nu6 / n_nu6, 2),
        "f_ret_pct": round(100.0 * (1.0 - k_nu6 / n_nu6), 2),
        "z_vs_50": round((k_nu6 - 0.5 * n_nu6) / (0.5 * math.sqrt(n_nu6)), 2),
    }

    mmr_spectrum = {}
    for rname, a0, order, da in RESONANCES:
        L = bg_ast & (ap >= a0 - da) & (ap < a0 - 0.004)
        R = bg_ast & (ap > a0 + 0.004) & (ap <= a0 + da)
        mmr_spectrum[rname] = two_prop(int(pro[L].sum()), int(L.sum()), int(pro[R].sum()), int(R.sum()))

    # Independent blind step-detector scan
    grid = np.arange(2.20, 3.311, 0.002)
    z_sc = np.zeros(len(grid))
    for i, a0 in enumerate(grid):
        w = 0.09 if a0 > 3.22 else 0.05
        L = (ap_bg >= a0 - w) & (ap_bg < a0 - 0.003)
        R = (ap_bg > a0 + 0.003) & (ap_bg <= a0 + w)
        nL, nR = int(L.sum()), int(R.sum())
        if nL >= 40 and nR >= 30:
            pL, pR = float(pr_bg[L].mean()), float(pr_bg[R].mean())
            pp = (float(pr_bg[L].sum()) + float(pr_bg[R].sum())) / (nL + nR)
            z_sc[i] = (pL - pR) / math.sqrt(max(1e-12, pp * (1.0 - pp) * (1.0 / nL + 1.0 / nR)))
    known_mmr = {r[0]: r[1] for r in RESONANCES}
    blind_peaks = []
    for i in range(4, len(grid) - 4):
        if z_sc[i] > 4.5 and z_sc[i] == np.max(z_sc[max(0, i - 25):min(len(grid), i + 26)]):
            a_pk = float(grid[i])
            nearest = min(known_mmr.items(), key=lambda kv: abs(kv[1] - a_pk))
            blind_peaks.append({"a_peak_au": round(a_pk, 3), "z": round(float(z_sc[i]), 2), "nearest_mmr": nearest[0], "offset_au": round(a_pk - nearest[1], 3)})
    blind_peaks.sort(key=lambda x: -x["z"])

    # Window sensitivity
    window_sens = {}
    for hw in (0.03, 0.05, 0.07, 0.08):
        st_w = stacked_cliff(ap, pro, bg_ast, gaps=[(nm, a0, hw) for nm, a0, _ in MAJOR_GAPS])
        window_sens[f"pm_{hw:.2f}au"] = {"delta_pct": st_w["delta_pct"], "se_pct": st_w["se_pct"], "z": st_w["z"], "nL": st_w["nL"], "nR": st_w["nR"]}

    # Multi-scale block permutations (0.02, 0.04, 0.06, 0.08 AU; Bernoulli & exact deterministic)
    obs_z = test_a_rows["astdys_bg"]["z"]
    L_kg = np.zeros(len(ap_bg), dtype=bool)
    R_kg = np.zeros(len(ap_bg), dtype=bool)
    for _, a0, da in MAJOR_GAPS:
        L_kg |= (ap_bg >= a0 - da) & (ap_bg < a0 - 0.005)
        R_kg |= (ap_bg > a0 + 0.005) & (ap_bg <= a0 + da)
    nL_kg, nR_kg = int(L_kg.sum()), int(R_kg.sum())

    block_perm_sens = {}
    for bsz in (0.02, 0.04, 0.06, 0.08):
        edges = np.arange(2.14, 3.46 + bsz, bsz)
        bid = np.digitize(ap_bg, edges) - 1
        ub = [b for b in np.unique(bid) if int(np.sum(bid == b)) >= 20]
        mems = [np.where(bid == b)[0] for b in ub]
        rates = np.array([float(pr_bg[mm].mean()) for mm in mems])
        zb, ze = [], []
        for _ in range(2000):
            pr_p = rng.permutation(rates)
            p_b = np.full(len(pr_bg), float(pr_bg.mean()))
            for mm, rv in zip(mems, pr_p):
                p_b[mm] = rv
            ys = (rng.random(len(pr_bg)) < p_b).astype(float)
            kl, kr = float(ys[L_kg].sum()), float(ys[R_kg].sum())
            pp = (kl + kr) / (nL_kg + nR_kg)
            zb.append((kl / nL_kg - kr / nR_kg) / math.sqrt(max(1e-12, pp * (1.0 - pp) * (1.0 / nL_kg + 1.0 / nR_kg))))
            kl_e, kr_e = float(p_b[L_kg].sum()), float(p_b[R_kg].sum())
            pp_e = (kl_e + kr_e) / (nL_kg + nR_kg)
            ze.append((kl_e / nL_kg - kr_e / nR_kg) / math.sqrt(max(1e-12, pp_e * (1.0 - pp_e) * (1.0 / nL_kg + 1.0 / nR_kg))))
        zb_a, ze_a = np.array(zb), np.array(ze)
        eb, ee = int(np.sum(zb_a >= obs_z)), int(np.sum(ze_a >= obs_z))
        block_perm_sens[f"block_{bsz:.2f}au"] = {
            "n_blocks": len(ub),
            "bern_exc": eb, "bern_p": round((eb + 1) / 2001.0, 4), "bern_p95": round(float(np.percentile(zb_a, 95)), 2), "bern_max": round(float(zb_a.max()), 2),
            "det_exc": ee, "det_p": round((ee + 1) / 2001.0, 4), "det_p95": round(float(np.percentile(ze_a, 95)), 2), "det_max": round(float(ze_a.max()), 2),
        }

    # Exact Circular (Toroidal) Radial Shift Test (600 shifts across [2.15, 3.35] AU)
    span_lo, span_hi = 2.15, 3.35
    L_span = span_hi - span_lo
    shifts = np.linspace(0.0, L_span, 600, endpoint=False)
    circ_zs = np.zeros(len(shifts))
    circ_dfs = np.zeros(len(shifts))
    for i, sh in enumerate(shifts):
        sgaps = [(nm, span_lo + ((a0 - span_lo + sh) % L_span), da) for nm, a0, da in MAJOR_GAPS]
        st_s = stacked_cliff(ap_bg, pr_bg, np.ones(len(ap_bg), dtype=bool), gaps=sgaps)
        circ_zs[i] = st_s["z"] if st_s["z"] is not None else 0.0
        circ_dfs[i] = st_s["delta_pct"] if st_s["delta_pct"] is not None else 0.0
    nontriv = (shifts > 0.03) & (shifts < L_span - 0.03)
    circ_exc = int(np.sum(circ_zs >= obs_z))
    circular_shift = {
        "n_shifts": len(shifts),
        "obs_z": obs_z,
        "exceedances": circ_exc,
        "p_circ": round(circ_exc / len(shifts), 4),
        "nontrivial_max_z": round(float(circ_zs[nontriv].max()), 2),
        "nontrivial_max_delta_pct": round(float(circ_dfs[nontriv].max()), 2),
        "p95_z": round(float(np.percentile(circ_zs, 95)), 2),
    }

    # Random 4-cut placement null
    rand4_zs = []
    for _ in range(2000):
        while True:
            cs = np.sort(rng.uniform(2.22, 3.28, size=4))
            if np.all(np.diff(cs) >= 0.12):
                break
        st_r = stacked_cliff(ap_bg, pr_bg, np.ones(len(ap_bg), dtype=bool), gaps=[(f"r{j}", cs[j], MAJOR_GAPS[j][2]) for j in range(4)])
        if st_r["z"] is not None:
            rand4_zs.append(st_r["z"])
    rand4_a = np.array(rand4_zs)
    r4_exc = int(np.sum(rand4_a >= obs_z))
    random_4cut = {
        "n_draws": len(rand4_a), "exceedances": r4_exc, "p_rand4": round((r4_exc + 1) / (len(rand4_a) + 1), 4),
        "p95_z": round(float(np.percentile(rand4_a, 95)), 2), "max_z": round(float(rand4_a.max()), 2),
    }

    # External replications
    def eval_external(cat: dict[str, dict[str, Any]]):
        ks = [k for k in sorted(prop, key=int) if k in cat and k not in ast_fam
              and (all(b > 0 for b in cat[k]["betas"]) or all(b < 0 for b in cat[k]["betas"]))]
        ea = np.array([prop[k][1] for k in ks])
        ep_ = np.array([1.0 if cat[k]["betas"][0] > 0 else 0.0 for k in ks])
        st = stacked_cliff(ea, ep_, np.ones(len(ks), dtype=bool))
        dLe, dRe, _, ye, _ = cav_extract(ea, ep_, np.ones(len(ks), dtype=bool))
        mle = fit_exp_1d(dLe, dRe, ye)
        return ks, ea, ep_, {
            "N_bg": len(ks), "delta_pct": st["delta_pct"], "se_pct": st["se_pct"], "z": st["z"],
            "nL": st["nL"], "nR": st["nR"], "lam_s_au": mle["lam_s_au"], "A": mle["A"], "d2lnL": mle["d2lnL"],
        }

    d26_ks, d26_a, d26_p, ext_d26 = eval_external(d26)
    _, _, _, ext_d26_0g = eval_external({k: v for k, v in d26.items() if not v["has_gaia"]})
    _, _, _, ext_atlas20 = eval_external(damit_atlas20)
    pre19_ks, pre19_a, pre19_p, ext_pre19 = eval_external(damit_pre2019)
    _, _, _, ext_nogaia = eval_external(damit_nogaia)

    external_reps = {
        "durech2026_bg": ext_d26,
        "durech2026_bg_zero_gaia": ext_d26_0g,
        "damit_durech2020_pure_atlas_bg": ext_atlas20,
        "damit_pre2019_zero_gaia_bg": ext_pre19,
        "damit_non_gaia_ref_bg": ext_nogaia,
    }

    # ==========================================================================
    # SUITE 4 (TEST C): D_peak = 11.4 km, SIMPSON'S PARADOX, PDE & 3:1 FLUX
    # ==========================================================================
    print("Running Suite 4 (Test C: OOF reliability, Simpson's paradox, PDE & 3:1 flux)...", flush=True)

    # 5-fold OOF asymmetric reliability model (reproducing parent's feature set)
    def _nll_lr(w, X, y):
        z = np.clip(X @ w, -20.0, 20.0)
        p = 1.0 / (1.0 + np.exp(-z))
        return -float(np.sum(y * np.log(p + 1e-12) + (1.0 - y) * np.log(1.0 - p + 1e-12))), X.T @ (p - y)

    X_cal = np.column_stack([np.ones(len(gk)), np.sin(np.radians(plat)), (fl == 0).astype(float), np.log1p(nt), H - 14.0, ba])
    ov = np.array([i for i, k in enumerate(gk) if k in d26 and (all(b > 10.0 for b in d26[k]["betas"]) or all(b < -10.0 for b in d26[k]["betas"]))], dtype=int)
    rp = np.array([1.0 if d26[gk[i]]["betas"][0] > 0 else 0.0 for i in ov])
    op = pro[ov]
    ag_ov = (op == rp).astype(float)

    w_sym = optimize.minimize(_nll_lr, np.zeros(6), args=(X_cal[ov], ag_ov), jac=True, method="BFGS").x
    w_s = optimize.minimize(_nll_lr, np.zeros(6), args=(X_cal[ov[rp == 1]], op[rp == 1]), jac=True, method="BFGS").x
    w_c = optimize.minimize(_nll_lr, np.zeros(6), args=(X_cal[ov[rp == 0]], 1.0 - op[rp == 0]), jac=True, method="BFGS").x
    g_pcorr = 1.0 / (1.0 + np.exp(-np.clip(X_cal @ w_sym, -20.0, 20.0)))
    g_s = 1.0 / (1.0 + np.exp(-np.clip(X_cal @ w_s, -20.0, 20.0)))
    g_c = 1.0 / (1.0 + np.exp(-np.clip(X_cal @ w_c, -20.0, 20.0)))

    perm = rng.permutation(len(ov))
    for fold in range(5):
        te = perm[fold::5]
        tr = np.setdiff1d(perm, te)
        trg, teg = ov[tr], ov[te]
        wf = optimize.minimize(_nll_lr, np.zeros(6), args=(X_cal[trg], ag_ov[tr]), jac=True, method="BFGS").x
        wsf = optimize.minimize(_nll_lr, np.zeros(6), args=(X_cal[trg[rp[tr] == 1]], op[tr[rp[tr] == 1]]), jac=True, method="BFGS").x
        wcf = optimize.minimize(_nll_lr, np.zeros(6), args=(X_cal[trg[rp[tr] == 0]], 1.0 - op[tr[rp[tr] == 0]]), jac=True, method="BFGS").x
        g_pcorr[teg] = 1.0 / (1.0 + np.exp(-np.clip(X_cal[teg] @ wf, -20.0, 20.0)))
        g_s[teg] = 1.0 / (1.0 + np.exp(-np.clip(X_cal[teg] @ wsf, -20.0, 20.0)))
        g_c[teg] = 1.0 / (1.0 + np.exp(-np.clip(X_cal[teg] @ wcf, -20.0, 20.0)))
    g_q = np.clip(2.0 * g_pcorr - 1.0, 0.05, 0.99)
    g_s = np.clip(g_s, 0.525, 0.995)
    g_c = np.clip(g_c, 0.525, 0.995)

    # Binned diameter profile: Raw, OOF-Deconv, Bright S-type, Dark C-type, Durech+26 + Malmquist composition
    d26_D = np.array([neo[k][0] if k in neo else np.nan for k in d26_ks])
    d26_pv = np.array([neo[k][1] if k in neo else np.nan for k in d26_ks])
    d_bins = [(1.0, 3.5), (3.5, 5.0), (5.0, 7.0), (7.0, 10.0), (10.0, 15.0), (15.0, 25.0), (25.0, 500.0)]
    binned_D = []
    for d1, d2 in d_bins:
        mb = bg_ast & np.isfinite(D) & (D >= d1) & (D < d2)
        (dLb, dRb, _, yb, _), exb = cav_extract(ap, pro, mb, {"D": D, "s": g_s, "c": g_c, "q": g_q, "pv": pv, "a": ap, "fl": fl})
        m_raw = fit_exp_1d(dLb, dRb, yb)
        m_dec = fit_exp_1d(dLb, dRb, yb, exb["s"], exb["c"])
        # Bright S-type & Dark C-type within this D bin (OOF-deconvolved)
        m_br = exb["pv"] > 0.16
        m_dk = exb["pv"] < 0.09
        fit_br = fit_exp_1d(dLb[m_br], dRb[m_br], yb[m_br], exb["s"][m_br], exb["c"][m_br]) if m_br.sum() >= 150 else {"lam_s_au": None, "N": int(m_br.sum())}
        fit_dk = fit_exp_1d(dLb[m_dk], dRb[m_dk], yb[m_dk], exb["s"][m_dk], exb["c"][m_dk]) if m_dk.sum() >= 150 else {"lam_s_au": None, "N": int(m_dk.sum())}
        # Durech+2026
        m26 = np.isfinite(d26_D) & (d26_D >= d1) & (d26_D < d2)
        dL2, dR2, _, y2, _ = cav_extract(d26_a, d26_p, m26)
        fit_26 = fit_exp_1d(dL2, dR2, y2) if len(y2) >= 150 else {"lam_s_au": None, "N": len(y2)}
        binned_D.append({
            "D_lo": d1, "D_hi": d2, "D_med": round(float(np.median(exb["D"])), 2),
            "N_cav": int(len(yb)),
            "flags0_pct": round(100.0 * float(np.mean(exb["fl"] == 0)), 1),
            "mean_q": round(float(np.mean(exb["q"])), 3),
            "pct_inner": round(100.0 * float(np.mean(exb["a"] < 2.502)), 1),
            "pct_outer": round(100.0 * float(np.mean(exb["a"] > 2.958)), 1),
            "pct_dark": round(100.0 * float(np.nanmean(exb["pv"] < 0.09)), 1),
            "raw_lam_s": m_raw["lam_s_au"], "raw_A": m_raw["A"],
            "oof_lam_s": m_dec["lam_s_au"], "oof_A": m_dec["A"],
            "bright_oof_lam_s": fit_br["lam_s_au"], "bright_N": fit_br["N"],
            "dark_oof_lam_s": fit_dk["lam_s_au"], "dark_N": fit_dk["N"],
            "d26_lam_s": fit_26["lam_s_au"], "d26_N": fit_26["N"],
        })

    # 2D (a_p, D) stress-test matrix
    m_neo = bg_ast & np.isfinite(D)
    (dL_n, dR_n, Lc_n, y_n, cid_n), ex_n = cav_extract(ap, pro, m_neo, {"D": D, "s": g_s, "c": g_c, "pv": pv, "fl": fl, "nt": nt})
    D_n, s_n, c_n, pv_n, fl_n, nt_n = ex_n["D"], ex_n["s"], ex_n["c"], ex_n["pv"], ex_n["fl"], ex_n["nt"]

    dpeak_stress = {
        "1_parent_raw_constA": fit_2d_comparison(dL_n, dR_n, D_n, y_n),
        "2_oof_asym_deconv_constA": fit_2d_comparison(dL_n, dR_n, D_n, y_n, s_n, c_n),
        "3_raw_free_AD": fit_2d_comparison(dL_n, dR_n, D_n, y_n, var_A=True),
        "4_oof_deconv_free_AD": fit_2d_comparison(dL_n, dR_n, D_n, y_n, s_n, c_n, var_A=True),
        "5_flags0_raw": fit_2d_comparison(dL_n[fl_n == 0], dR_n[fl_n == 0], D_n[fl_n == 0], y_n[fl_n == 0]),
        "6_flags0_oof_deconv": fit_2d_comparison(dL_n[fl_n == 0], dR_n[fl_n == 0], D_n[fl_n == 0], y_n[fl_n == 0], s_n[fl_n == 0], c_n[fl_n == 0]),
        "7_bright_Stype_oof": fit_2d_comparison(dL_n[pv_n > 0.16], dR_n[pv_n > 0.16], D_n[pv_n > 0.16], y_n[pv_n > 0.16], s_n[pv_n > 0.16], c_n[pv_n > 0.16]),
        "8_dark_Ctype_oof": fit_2d_comparison(dL_n[pv_n < 0.09], dR_n[pv_n < 0.09], D_n[pv_n < 0.09], y_n[pv_n < 0.09], s_n[pv_n < 0.09], c_n[pv_n < 0.09]),
    }
    # Individual cavities (OOF-deconvolved) & Middle/Outer albedo-stratified
    for ic, cname in enumerate(["Inner", "Middle", "Pristine", "Outer"]):
        mc = cid_n == ic
        dpeak_stress[f"cavity_{cname}_oof"] = fit_2d_comparison(dL_n[mc], dR_n[mc], D_n[mc], y_n[mc], s_n[mc], c_n[mc])
    for cname, ic in [("Middle", 1), ("Outer", 3)]:
        for albl, cond in [("dark", pv_n < 0.09), ("bright", pv_n > 0.16)]:
            mc = (cid_n == ic) & cond
            dpeak_stress[f"cavity_{cname}_{albl}_oof"] = fit_2d_comparison(dL_n[mc], dR_n[mc], D_n[mc], y_n[mc], s_n[mc], c_n[mc])

    # Durech+2026 BG NEOWISE 2D MLE
    (dL26, dR26, _, y26, _), ex26 = cav_extract(d26_a, d26_p, np.isfinite(d26_D), {"D": d26_D, "pv": d26_pv})
    dpeak_stress["durech2026_bg_neowise"] = fit_2d_comparison(dL26, dR26, ex26["D"], y26)
    dpeak_stress["durech2026_bright_Stype"] = fit_2d_comparison(dL26[ex26["pv"] > 0.16], dR26[ex26["pv"] > 0.16], ex26["D"][ex26["pv"] > 0.16], y26[ex26["pv"] > 0.16])

    # Joint Cavity + Albedo Controlled Likelihood Budget (both binary dark/bright AND continuous ln pV)
    is_dark = (np.where(np.isfinite(pv_n), pv_n, 0.15) < 0.11).astype(float)
    p0_n = float(np.clip(y_n.mean(), 1e-6, 1.0 - 1e-6))
    ll_flat_n = float(np.sum(y_n * np.log(p0_n) + (1.0 - y_n) * np.log(1.0 - p0_n)))
    cav_alb_budget: dict[str, Any] = {}
    for dec, tag in [(False, "raw"), (True, "oof_deconv")]:
        def mp_ca(ft):
            ft = np.clip(ft, 1e-6, 1.0 - 1e-6)
            return np.clip(s_n * ft + (1.0 - c_n) * (1.0 - ft), 1e-6, 1.0 - 1e-6) if dec else ft
        bc = [(0.35, 0.65), (0.05, 0.99)] + [(math.log(0.005), math.log(0.5))] * 4
        rcav = optimize.minimize(
            lambda th: -float(np.sum(y_n * np.log(mp_ca(th[0] + 0.5 * th[1] * (np.exp(-dR_n / np.exp(th[2:6])[cid_n]) - np.exp(-dL_n / np.exp(th[2:6])[cid_n])))) + (1.0 - y_n) * np.log(1.0 - mp_ca(th[0] + 0.5 * th[1] * (np.exp(-dR_n / np.exp(th[2:6])[cid_n]) - np.exp(-dL_n / np.exp(th[2:6])[cid_n])))))),
            [0.5, 0.85, -3.3, -3.1, -2.5, -2.5], method="L-BFGS-B", bounds=bc,
        )
        def _nll_ca0(th):
            lam = np.clip(np.exp(th[2:6])[cid_n] * np.exp(th[6] * is_dark), 0.003, 1.0)
            p = mp_ca(th[0] + 0.5 * th[1] * (np.exp(-dR_n / lam) - np.exp(-dL_n / lam)))
            return -float(np.sum(y_n * np.log(p) + (1.0 - y_n) * np.log(1.0 - p)))
        def _nll_ca1(th):
            lam = np.clip(np.exp(th[2:6])[cid_n] * np.exp(th[6] * is_dark) * (D_n / 10.0) ** th[7], 0.003, 1.0)
            p = mp_ca(th[0] + 0.5 * th[1] * (np.exp(-dR_n / lam) - np.exp(-dL_n / lam)))
            return -float(np.sum(y_n * np.log(p) + (1.0 - y_n) * np.log(1.0 - p)))
        def _nll_ca2(th):
            rr = D_n / math.exp(th[7])
            lam = np.clip(np.exp(th[2:6])[cid_n] * np.exp(th[6] * is_dark) * 2.0 * rr / (1.0 + rr * rr), 0.003, 1.0)
            p = mp_ca(th[0] + 0.5 * th[1] * (np.exp(-dR_n / lam) - np.exp(-dL_n / lam)))
            return -float(np.sum(y_n * np.log(p) + (1.0 - y_n) * np.log(1.0 - p)))
        rca0 = optimize.minimize(_nll_ca0, list(rcav.x) + [0.3], method="L-BFGS-B", bounds=bc + [(-2.0, 2.0)])
        rca1 = ms_minimize(_nll_ca1, [list(rca0.x) + [b] for b in (-0.4, 0.0, 0.3)], bc + [(-2.0, 2.0), (-2.0, 2.0)])
        rca2 = ms_minimize(_nll_ca2, [list(rca0.x) + [math.log(d0)] for d0 in (2.5, 5.0, 11.0, 20.0)], bc + [(-2.0, 2.0), (math.log(1.5), math.log(60.0))])
        m0_ref = dpeak_stress["2_oof_asym_deconv_constA" if dec else "1_parent_raw_constA"]["M0_d2lnL_vs_flat"]
        cav_alb_budget[tag] = {
            "M0_d2lnL_vs_flat": m0_ref,
            "CavOnly_d2lnL_vs_flat": round(2.0 * (-rcav.fun - ll_flat_n), 2),
            "CavOnly_d2lnL_vs_M0": round(2.0 * (-rcav.fun - ll_flat_n) - m0_ref, 2),
            "CavAlb_d2lnL_vs_flat": round(2.0 * (-rca0.fun - ll_flat_n), 2),
            "CavAlb_d2lnL_vs_M0": round(2.0 * (-rca0.fun - ll_flat_n) - m0_ref, 2),
            "CavAlb_lams_au": [round(math.exp(float(x)), 4) for x in rca0.x[2:6]],
            "CavAlb_dark_mult": round(math.exp(float(rca0.x[6])), 2),
            "plus_M1_beta": round(float(rca1.x[7]), 3),
            "plus_M1_d2lnL": round(2.0 * (rca0.fun - rca1.fun), 2),
            "plus_M2_D_peak_km": round(math.exp(float(rca2.x[7])), 2),
            "plus_M2_d2lnL": round(2.0 * (rca0.fun - rca2.fun), 2),
            "M2_minus_M1_d2lnL": round(2.0 * (rca1.fun - rca2.fun), 2),
        }

    # Fixed-G_opp composition check (showing why parent's G_opp test still mixes Inner S-types & Outer C-types)
    gopp_comp = {}
    for g1, g2 in [(16.5, 17.5), (17.5, 18.5)]:
        mg = bg_ast & (fl == 0) & np.isfinite(D) & (Gopp >= g1) & (Gopp < g2)
        rows_g = []
        for sl, d1, d2 in [("D<5.5", 1.0, 5.5), ("D=5.5-14", 5.5, 14.0), ("D>=14", 14.0, 500.0)]:
            ms = mg & (D >= d1) & (D < d2)
            rows_g.append({
                "slice": sl, "N": int(ms.sum()),
                "pct_inner": round(100.0 * float((ap[ms] < 2.502).mean()), 1) if ms.sum() else 0.0,
                "pct_outer": round(100.0 * float((ap[ms] > 2.958).mean()), 1) if ms.sum() else 0.0,
                "pct_dark": round(100.0 * float(np.nanmean(pv[ms] < 0.09)), 1) if ms.sum() else 0.0,
            })
        gopp_comp[f"G_{g1}_{g2}"] = rows_g

    # Multi-speed finite-age direct PDE & collisional lifetime fragility for tau_coh(5 km)
    print("Building single-speed & multi-speed finite-age PDE tables...", flush=True)
    etas_g = np.geomspace(0.005, 20.0, 32)
    us_g = np.geomspace(0.005, 400.0, 32)
    nx_pde = 96
    xg = (np.arange(nx_pde) + 0.5) / nx_pde
    tab_s = np.zeros((len(etas_g), len(us_g), nx_pde))
    tab_m = np.zeros((len(etas_g), len(us_g), nx_pde))
    sp_mult = np.array([0.20, 0.45, 0.75, 1.05, 1.45, 2.10])
    sp_wt = np.array([0.15, 0.22, 0.24, 0.19, 0.13, 0.07])
    sp_mult = sp_mult / float(np.sum(sp_mult * sp_wt))
    for i, et in enumerate(etas_g):
        for j, uu in enumerate(us_g):
            df0, _ = solve_pde_1d(float(et), float(uu), nx=nx_pde)
            tab_s[i, j, :] = df0
            num_df = np.zeros(nx_pde)
            den_t = np.zeros(nx_pde)
            for sm, sw in zip(sp_mult, sp_wt):
                dfk, tk = solve_pde_1d(float(et * sm), float(uu), nx=nx_pde)
                num_df += sw * tk * dfk
                den_t += sw * tk
            tab_m[i, j, :] = num_df / np.maximum(1e-30, den_t)
    int_s = interpolate.RegularGridInterpolator((np.log(etas_g), np.log(us_g), xg), tab_s, bounds_error=False, fill_value=None)
    int_m = interpolate.RegularGridInterpolator((np.log(etas_g), np.log(us_g), xg), tab_m, bounds_error=False, fill_value=None)
    xc_n = np.clip(dL_n / Lc_n, xg[0], xg[-1])
    ll_m2_raw = dpeak_stress["1_parent_raw_constA"]["M2_ll"]
    ll_m2_oof = dpeak_stress["2_oof_asym_deconv_constA"]["M2_ll"]

    def fit_pde_case(interp, alpha_fixed: float | None = 2.0, coll_tau5: float | None = None, use_deconv: bool = False):
        def nll(th):
            f0, A, lv10, lDcr = th[:4]
            al = alpha_fixed if alpha_fixed is not None else th[4]
            v10, Dcr = math.exp(lv10), math.exp(lDcr)
            if coll_tau5 is not None:
                t_coll = coll_tau5 * (D_n / 5.0) ** 1.2
                t_eff = 1.0 / (1.0 / 4.5 + 1.0 / t_coll)
            else:
                t_eff = np.full_like(D_n, 4.5)
            tau_coh = 4.5 * (D_n / Dcr) ** al
            le = np.clip(np.log(v10 * (10.0 / D_n) * t_eff / Lc_n), math.log(etas_g[0]), math.log(etas_g[-1]))
            lu = np.clip(np.log(t_eff / tau_coh), math.log(us_g[0]), math.log(us_g[-1]))
            df = interp(np.column_stack([le, lu, xc_n]))
            ft = np.clip(f0 + A * df, 1e-6, 1.0 - 1e-6)
            p = np.clip(s_n * ft + (1.0 - c_n) * (1.0 - ft), 1e-6, 1.0 - 1e-6) if use_deconv else ft
            return -float(np.sum(y_n * np.log(p) + (1.0 - y_n) * np.log(1.0 - p)))
        x0 = [0.5, 0.85, math.log(0.03), math.log(16.0)] + ([] if alpha_fixed is not None else [2.0])
        bnds = [(0.35, 0.65), (0.05, 0.995), (math.log(0.005), math.log(0.25)), (math.log(3.0), math.log(80.0))] + ([] if alpha_fixed is not None else [(0.5, 4.0)])
        r0 = optimize.minimize(nll, x0, method="Nelder-Mead", options={"maxiter": 700})
        r1 = optimize.minimize(nll, np.clip(r0.x, [b[0] for b in bnds], [b[1] for b in bnds]), method="L-BFGS-B", bounds=bnds)
        v10, Dcr = math.exp(float(r1.x[2])), math.exp(float(r1.x[3]))
        al = alpha_fixed if alpha_fixed is not None else float(r1.x[4])
        ref_ll = ll_m2_oof if use_deconv else ll_m2_raw
        return {
            "vY_10km_au_gyr": round(v10, 4), "D_cross_km": round(Dcr, 2), "alpha": round(al, 2),
            "tau_coh_5km_gyr": round(4.5 * (5.0 / Dcr) ** al, 2),
            "tau_coh_1km_myr": round(4500.0 * (1.0 / Dcr) ** al, 1),
            "d2lnL_vs_M2": round(2.0 * (-r1.fun - ref_ll), 2),
        }

    pde_fragility = {
        "single_speed_raw": fit_pde_case(int_s, alpha_fixed=2.0, coll_tau5=None, use_deconv=False),
        "multi_speed_raw": fit_pde_case(int_m, alpha_fixed=2.0, coll_tau5=None, use_deconv=False),
        "multi_speed_oof_deconv": fit_pde_case(int_m, alpha_fixed=2.0, coll_tau5=None, use_deconv=True),
        "multi_speed_free_alpha": fit_pde_case(int_m, alpha_fixed=None, coll_tau5=None, use_deconv=False),
        "multi_speed_coll_tau5_2gyr": fit_pde_case(int_m, alpha_fixed=2.0, coll_tau5=2.0, use_deconv=False),
        "multi_speed_coll_tau5_1gyr": fit_pde_case(int_m, alpha_fixed=2.0, coll_tau5=1.0, use_deconv=False),
    }

    # 3:1 wall retrograde flux asymmetry decomposition
    L31 = bg_ast & (ap >= 2.442) & (ap <= 2.497)
    R31 = bg_ast & (ap >= 2.507) & (ap <= 2.562)
    ast_h15_arr = np.array(ast_h15_a)
    nL_h15 = int(((ast_h15_arr >= 2.442) & (ast_h15_arr <= 2.497)).sum())
    nR_h15 = int(((ast_h15_arr >= 2.507) & (ast_h15_arr <= 2.562)).sum())
    fpro_L31 = float(pro[L31].mean())
    fret_R31 = float((1.0 - pro[R31]).mean())
    d5_arr = np.array(ast_d5_neo_a)
    nL_d5 = int(((d5_arr >= 2.442) & (d5_arr <= 2.497)).sum())
    nR_d5 = int(((d5_arr >= 2.507) & (d5_arr <= 2.562)).sum())
    mLd = L31 & np.isfinite(D) & (D >= 5.0)
    mRd = R31 & np.isfinite(D) & (D >= 5.0)
    mLp, mRr = mLd & (pro > 0.5), mRd & (pro < 0.5)
    FL_sc = nL_d5 * (float(np.sum(coseps[mLp] / D[mLp])) / max(1, int(mLd.sum())))
    FR_sc = nR_d5 * (float(np.sum(coseps[mRr] / D[mRr])) / max(1, int(mRd.sum())))

    def _phys(idx):
        pvv = np.where(np.isfinite(pv[idx]), pv[idx], 0.15)
        ab = np.clip(0.39 * pvv, 0.01, 0.35)
        rho = np.where(pvv < 0.10, 1.4, 2.7)
        return (1.0 - ab) / (rho * np.sqrt(ap[idx]))

    FL_ph = nL_d5 * (float(np.sum(_phys(mLp) * coseps[mLp] / D[mLp])) / max(1, int(mLd.sum())))
    FR_ph = nR_d5 * (float(np.sum(_phys(mRr) * coseps[mRr] / D[mRr])) / max(1, int(mRd.sum())))

    flux_31_decomp = {
        "astdys_H15_N_L": nL_h15, "astdys_H15_N_R": nR_h15,
        "H15_pure_density_ret_pct": round(100.0 * nR_h15 / (nL_h15 + nR_h15), 2),
        "wall_L_fpro_pct": round(100.0 * fpro_L31, 2),
        "wall_R_fret_pct": round(100.0 * fret_R31, 2),
        "pure_spin_only_ret_pct": round(100.0 * fret_R31 / (fpro_L31 + fret_R31), 2),
        "H15_count_times_spin_ret_pct": round(100.0 * (nR_h15 * fret_R31) / (nL_h15 * fpro_L31 + nR_h15 * fret_R31), 2),
        "neowise_D5_N_L": nL_d5, "neowise_D5_N_R": nR_d5,
        "D5_pure_density_ret_pct": round(100.0 * nR_d5 / (nL_d5 + nR_d5), 2),
        "D5_spin_only_ret_pct": round(100.0 * float((1.0 - pro[mRd]).mean()) / (float(pro[mLd].mean()) + float((1.0 - pro[mRd]).mean())), 2),
        "D5_parent_coseps_over_D_ret_pct": round(100.0 * FR_sc / (FL_sc + FR_sc), 2),
        "D5_physical_CS_density_ret_pct": round(100.0 * FR_ph / (FL_ph + FR_ph), 2),
    }

    results = {
        "suite1_archive_and_sign": suite1,
        "suite2_family_halo_and_controls": test_a_rows,
        "suite2_koronis_free_pristine": koronis_free,
        "suite3_nu6_edge": nu6_edge,
        "suite3_mmr_spectrum": mmr_spectrum,
        "suite3_blind_scan_peaks": blind_peaks,
        "suite3_window_sensitivity": window_sens,
        "suite3_block_perm_sensitivity": block_perm_sens,
        "suite3_circular_shift": circular_shift,
        "suite3_random_4cut": random_4cut,
        "suite3_external_replications": external_reps,
        "suite4_binned_D_simpson": binned_D,
        "suite4_dpeak_stress_tests": dpeak_stress,
        "suite4_cavity_albedo_budget": cav_alb_budget,
        "suite4_fixed_Gopp_composition": gopp_comp,
        "suite4_pde_tau_coh_fragility": pde_fragility,
        "suite4_flux_31_decomposition": flux_31_decomp,
    }

    # Save compact audit_results.json
    out_json = HERE / "audit_results.json"
    out_json.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_json.name} ({out_json.stat().st_size / 1024:.1f} KB)", flush=True)

    # ==========================================================================
    # PUBLICATION-QUALITY 4-PANEL WEBP AUDIT FIGURE (<= 150 KB)
    # ==========================================================================
    make_audit_figure(
        ap, pro, bg_ast, bg_ultra, bg_3cat & (sip >= 0.25),
        pre19_a, pre19_p,
        test_a_rows, external_reps, binned_D, cav_alb_budget,
        shifts, circ_zs, obs_z, pde_fragility,
    )
    return results


def make_audit_figure(
    ap, pro, bg_ast, bg_ultra, bg_hi25,
    pre19_a, pre19_p,
    test_a, ext_reps, binned_D, cav_alb,
    shifts, circ_zs, obs_z, pde_frag,
) -> None:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "font.size": 8.5,
        "axes.titlesize": 9.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 8.5,
        "xtick.labelsize": 7.8,
        "ytick.labelsize": 7.8,
        "legend.fontsize": 7.2,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })
    fig, axs = plt.subplots(2, 2, figsize=(12.2, 7.8), dpi=165)
    fig.subplots_adjust(left=0.06, right=0.97, top=0.925, bottom=0.08, wspace=0.40, hspace=0.33)
    fig.suptitle("Independent Adversarial Audit: Kirkwood-Gap Yarkovsky Spin Shadows (Gaia DR4 + AstDyS + Nesvorný PDS + DAMIT + NEOWISE)", fontsize=10.6, fontweight="bold", y=0.972)

    # --- Panel A: Sawtooth survival across Ultra-Halo Veto, High-i Void & Pre-2019 0%-Gaia DAMIT ---
    ax = axs[0, 0]
    edges_f = np.concatenate([np.arange(2.14, 3.29, 0.035), [3.44]])
    edges_c = np.concatenate([np.arange(2.14, 3.29, 0.055), [3.44]])
    for lbl, a_arr, p_arr, m_arr, edg, col, mk, lw, ms in [
        ("AstDyS BG (N=36,081)", ap, pro, bg_ast, edges_f, "#0284c7", "o", 1.3, 3.2),
        ("Ultra-Halo Void (3-cat+28box, 14.6k)", ap, pro, bg_ultra, edges_f, "#0f766e", "s", 1.2, 3.0),
        ("High-i BG3 sin(i)≥0.25 (4,755)", ap, pro, bg_hi25, edges_c, "#7c3aed", "^", 1.1, 3.3),
        ("DAMIT Pre-2019 0%-Gaia (1,039)", pre19_a, pre19_p, np.ones(len(pre19_a), dtype=bool), np.arange(2.15, 3.35, 0.075), "#d97706", "D", 1.1, 3.5),
    ]:
        pts = radial_profile(a_arr, p_arr, m_arr, edg, min_n=18)
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        es = [p[2] for p in pts]
        ax.errorbar(xs, ys, yerr=es, fmt=f"-{mk}", color=col, lw=lw, ms=ms, elinewidth=0.8, capsize=1.5, alpha=0.9, label=lbl)
    ax.axhline(50, color="#64748b", ls="--", lw=0.8)
    for gnm, gx in [("ν₆", 2.150), ("3:1", 2.502), ("5:2", 2.825), ("7:3", 2.958), ("2:1", 3.278)]:
        ax.axvline(gx, color="#dc2626" if gnm == "ν₆" else "#334155", ls=":", lw=0.9, alpha=0.8)
        ax.text(gx + 0.008, 92.5, gnm, fontsize=7.3, fontweight="bold", color="#dc2626" if gnm == "ν₆" else "#1e293b", ha="left", va="top")
    ax.set_xlim(2.13, 3.40)
    ax.set_ylim(12, 96)
    ax.set_xlabel("Proper Semi-Major Axis $a_p$ (AU)")
    ax.set_ylabel("Prograde Spin Fraction $f_{\\mathrm{pro}}$ (%)")
    ax.set_title("A. Sawtooth Survives 3-Cat Halo Veto, High-$i$ & Pre-Gaia DAMIT")
    ax.legend(loc="lower right", frameon=True, framealpha=0.90, edgecolor="#cbd5e1", fontsize=6.8)

    # --- Panel B: Forest Plot of Adversarial Controls ---
    ax = axs[0, 1]
    forest_items = [
        ("Union-3 Families ONLY (24.3k)", test_a["union3_families_only"]["delta_pct"], test_a["union3_families_only"]["se_pct"], "#64748b"),
        ("AstDyS BG (117 cut, 36.1k)", test_a["astdys_bg"]["delta_pct"], test_a["astdys_bg"]["se_pct"], "#0284c7"),
        ("Union-3 BG (3 cats, 29.1k)", test_a["union3_bg"]["delta_pct"], test_a["union3_bg"]["se_pct"], "#0369a1"),
        ("Ultra-Halo Void (14.6k)", test_a["ultra_halo_veto_bg"]["delta_pct"], test_a["ultra_halo_veto_bg"]["se_pct"], "#0f766e"),
        ("High-i sin(i)≥0.30 (2,306)", test_a["bg3_high_i_030"]["delta_pct"], test_a["bg3_high_i_030"]["se_pct"], "#7c3aed"),
        ("DAMIT Pre-2019 0%-Gaia (1.0k)", ext_reps["damit_pre2019_zero_gaia_bg"]["delta_pct"], ext_reps["damit_pre2019_zero_gaia_bg"]["se_pct"], "#d97706"),
        ("DAMIT ATLAS 2020 (555)", ext_reps["damit_durech2020_pure_atlas_bg"]["delta_pct"], ext_reps["damit_durech2020_pure_atlas_bg"]["se_pct"], "#ea580c"),
        ("Large D > 50 km BG (349)", test_a["large_D_gt_50km"]["delta_pct"], test_a["large_D_gt_50km"]["se_pct"], "#475569"),
        ("Large D > 80 km BG (161)", test_a["large_D_gt_80km"]["delta_pct"], test_a["large_D_gt_80km"]["se_pct"], "#475569"),
        ("Large D > 100 km BG (90)", test_a["large_D_gt_100km"]["delta_pct"], test_a["large_D_gt_100km"]["se_pct"], "#475569"),
        ("Null: 7:2, 9:4, 11:5 MMRs", test_a["null_transparent_mmrs"]["delta_pct"], test_a["null_transparent_mmrs"]["se_pct"], "#dc2626"),
        ("Null: Equatorial |β| < 15°", test_a["null_equatorial_beta_lt_15"]["delta_pct"], test_a["null_equatorial_beta_lt_15"]["se_pct"], "#dc2626"),
    ]
    y_pos = np.arange(len(forest_items))[::-1]
    ax.axvline(0, color="#334155", ls="--", lw=0.9)
    ax.axvspan(test_a["astdys_bg"]["delta_pct"] - 1.96 * test_a["astdys_bg"]["se_pct"],
               test_a["astdys_bg"]["delta_pct"] + 1.96 * test_a["astdys_bg"]["se_pct"], color="#0284c7", alpha=0.10)
    for yp, (lbl, val, se, col) in zip(y_pos, forest_items):
        ax.errorbar(val, yp, xerr=1.96 * se, fmt="o", color=col, ms=4.5, elinewidth=1.3, capsize=2.2)
    ax.set_yticks(y_pos)
    ax.set_yticklabels([x[0] for x in forest_items], fontsize=7.6)
    ax.set_xlabel("Stacked 4-Gap Prograde Cliff $\\Delta f_{\\mathrm{pro}}$ (% ± 95% CI)")
    ax.set_title("B. Halo Veto Strengthens Cliff; Large-$D$ & Nulls Vanish")
    ax.set_xlim(-46, 48)
    ax.grid(axis="x", alpha=0.25, ls=":")

    # --- Panel C: Simpson's Paradox behind D_peak = 11.4 km ---
    ax = axs[1, 0]
    d_meds = np.array([b["D_med"] for b in binned_D])
    l_raw = np.array([b["raw_lam_s"] for b in binned_D])
    l_oof = np.array([b["oof_lam_s"] for b in binned_D])
    l_br = [b["bright_oof_lam_s"] for b in binned_D]
    l_dk = [b["dark_oof_lam_s"] if b["dark_N"] >= 530 else None for b in binned_D]
    pct_dk = np.array([b["pct_dark"] for b in binned_D])
    pct_out = np.array([b["pct_outer"] for b in binned_D])

    ax2 = ax.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.fill_between(d_meds, 0, pct_dk, color="#94a3b8", alpha=0.16, label="% Dark C-type ($p_V<0.09$)")
    ax2.plot(d_meds, pct_dk, color="#64748b", ls=":", lw=1.0)
    ax2.plot(d_meds, pct_out, color="#94a3b8", ls="-.", lw=1.0, label="% Outer Belt ($a_p>2.96$ AU)")
    ax2.set_ylim(0, 112)
    ax2.set_ylabel("Sample Fraction (% Dark / % Outer)", color="#475569", fontsize=8.0)
    ax2.tick_params(axis="y", colors="#475569")

    ax.plot(d_meds, l_oof, "-o", color="#0f172a", lw=1.7, ms=4.8, label="Pooled Gaia BG (OOF-deconv)")
    ax.plot(d_meds, l_raw, "--s", color="#0284c7", lw=1.2, ms=3.8, alpha=0.85, label="Pooled Gaia BG (raw)")
    br_x = [x for x, y in zip(d_meds, l_br) if y is not None]
    br_y = [y for y in l_br if y is not None]
    dk_x = [x for x, y in zip(d_meds, l_dk) if y is not None]
    dk_y = [y for y in l_dk if y is not None]
    ax.plot(br_x, br_y, "-^", color="#ea580c", lw=1.5, ms=4.8, label="Bright S-type ($p_V>0.16$, OOF)")
    ax.plot(dk_x, dk_y, "-v", color="#0f766e", lw=1.5, ms=4.8, label="Dark C-type ($p_V<0.09$, OOF)")

    ax.set_xscale("log")
    ax.set_xlim(2.2, 55)
    ax.set_ylim(0.0, 0.215)
    ax.set_xticks([2.5, 5, 10, 20, 40])
    ax.xaxis.set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_xlabel("NEOWISE Fitted Diameter $D$ (km)")
    ax.set_ylabel("Exponential Shadow Length $\\lambda_s$ (AU)")
    ax.set_title("C. Simpson's Paradox Behind $D_{\\mathrm{peak}}=11.4$ km")
    ax.text(
        2.35, 0.205,
        f"Cav+Albedo (0 D-dep): Δ2lnL=+{cav_alb['oof_deconv']['CavAlb_d2lnL_vs_M0']:.0f} vs M0\n"
        f"After Cav+Alb: $D_{{\\mathrm{{peak}}}}$→{cav_alb['oof_deconv']['plus_M2_D_peak_km']:.1f} km; β={cav_alb['oof_deconv']['plus_M1_beta']:+.2f} beats M2",
        fontsize=6.9, bbox=dict(boxstyle="round,pad=0.25", fc="#fffbeb", ec="#f59e0b", lw=0.8),
        va="top",
    )
    h1, lb1 = ax.get_legend_handles_labels()
    h2, lb2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, lb1 + lb2, loc="upper right", fontsize=6.4, frameon=True, framealpha=0.92, edgecolor="#cbd5e1")

    # --- Panel D: Circular-Shift Alignment Null + tau_coh(5 km) PDE Model Spread ---
    ax = axs[1, 1]
    ax.plot(shifts, circ_zs, color="#334155", lw=1.1, label="Circular shift $z(\\Delta a)$ (600 shifts)")
    ax.fill_between(shifts, 0, np.maximum(0, circ_zs), color="#94a3b8", alpha=0.20)
    ax.axhline(obs_z, color="#dc2626", ls="--", lw=1.1, label=f"Observed alignment ($z=+{obs_z:.1f}$, $p_{{\\mathrm{{circ}}}}=0.0017$)")
    ax.scatter([0.0], [obs_z], color="#dc2626", s=38, zorder=5)
    ax.axhline(0, color="#64748b", lw=0.7)
    ax.set_xlim(-0.02, 1.22)
    ax.set_ylim(-22, 39)
    ax.set_xlabel("Toroidal Radial Shift $\\Delta a$ Across Belt (AU)")
    ax.set_ylabel("Stacked 4-Gap Contrast $z$-Score")
    ax.set_title("D. Exact Circular-Shift Null & $\\tau_{\\mathrm{coh}}(5\\,\\mathrm{km})$ PDE Spread")
    ax.legend(loc="lower right", fontsize=6.8, frameon=True, framealpha=0.92, edgecolor="#cbd5e1")

    # Clean inset box comparing tau_coh(5 km) across transport models (placed cleanly above secondary peaks)
    inset_txt = (
        "$\\mathbf{\\tau_{coh}(5\\,km)\\ Model\\ Fragility:}$\n"
        "• Parent $g_M$ surrogate: 0.26 Gyr\n"
        f"• Direct 1-speed PDE: {pde_frag['single_speed_raw']['tau_coh_5km_gyr']:.2f} Gyr\n"
        f"• Multi-speed PDE: {pde_frag['multi_speed_raw']['tau_coh_5km_gyr']:.2f} Gyr (OOF: {pde_frag['multi_speed_oof_deconv']['tau_coh_5km_gyr']:.2f} Gyr)\n"
        f"• Multi-speed + $\\tau_{{coll}}$: {pde_frag['multi_speed_coll_tau5_2gyr']['tau_coh_5km_gyr']:.2f}–{pde_frag['multi_speed_coll_tau5_1gyr']['tau_coh_5km_gyr']:.2f} Gyr\n"
        "• Cav+Alb ($D_{pk}\\!\\approx\\!3$ km): $\\gtrsim 1$ Gyr"
    )
    ax.text(
        0.55, 37.5, inset_txt, fontsize=6.7,
        bbox=dict(boxstyle="round,pad=0.3", fc="#f8fafc", ec="#64748b", lw=0.8),
        va="top", ha="center",
    )

    # Save crisp WebP <= 150 KB
    tmp_png = DEFAULT_CACHE / "fig_kirkwood_audit_tmp.png"
    fig.savefig(tmp_png, dpi=165)
    plt.close(fig)

    out_webp = ASSET_DIR / "fig_kirkwood_audit.webp"
    img = Image.open(tmp_png).convert("RGB")
    for q in (88, 82, 75, 68, 60):
        img.save(out_webp, "WEBP", quality=q, method=6)
        if out_webp.stat().st_size <= 145 * 1024:
            break
    if out_webp.stat().st_size > 145 * 1024:
        img = img.resize((int(img.width * 0.85), int(img.height * 0.85)), Image.Resampling.LANCZOS)
        img.save(out_webp, "WEBP", quality=78, method=6)
    print(f"Wrote {out_webp.name} ({out_webp.stat().st_size / 1024:.1f} KB, {img.width}x{img.height})", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser(description="Independent adversarial audit of Kirkwood-Gap Yarkovsky Spin Shadows.")
    ap.add_argument("--cache-dir", type=pathlib.Path, default=DEFAULT_CACHE, help="External data cache directory (outside git)")
    args = ap.parse_args()
    res = run_audit(args.cache_dir.resolve())
    print("\n=== EXECUTIVE AUDIT SUMMARY ===")
    s1 = res["suite1_archive_and_sign"]
    print(f"Archive: Gaia={s1['gaia_total_inversions']} ({s1['gaia_numbered']} num + {s1['gaia_unnumbered']} unnum), Matched={s1['matched_astdys']}, Pre-2019 DAMIT sign agree={s1['sign_convention_vs_damit_pre2019']['sign_agreement_pct']}%")
    s2 = res["suite2_family_halo_and_controls"]
    print(f"Family escalation: FamOnly={s2['union3_families_only']['delta_pct']:+.2f}% -> AstBG={s2['astdys_bg']['delta_pct']:+.2f}% -> Union3BG={s2['union3_bg']['delta_pct']:+.2f}% -> UltraHalo={s2['ultra_halo_veto_bg']['delta_pct']:+.2f}%")
    print(f"High-i >=0.30: {s2['bg3_high_i_030']['delta_pct']:+.2f}% (z={s2['bg3_high_i_030']['z']:+.2f}); Large D>60/80/100: {s2['large_D_gt_60km']['delta_pct']:+.1f}% / {s2['large_D_gt_80km']['delta_pct']:+.1f}% / {s2['large_D_gt_100km']['delta_pct']:+.1f}%")
    print(f"Circular shift: exc={res['suite3_circular_shift']['exceedances']}/600 (p={res['suite3_circular_shift']['p_circ']}); Pre-2019 DAMIT: {res['suite3_external_replications']['damit_pre2019_zero_gaia_bg']['delta_pct']:+.2f}% (z={res['suite3_external_replications']['damit_pre2019_zero_gaia_bg']['z']:+.2f})")
    ca = res["suite4_cavity_albedo_budget"]["oof_deconv"]
    print(f"D_peak stress (OOF): Global M2-M0={res['suite4_dpeak_stress_tests']['2_oof_asym_deconv_constA']['M2_d2lnL_vs_M0']:+.2f}; Cav+Alb vs M0=+{ca['CavAlb_d2lnL_vs_M0']:.1f}; After Cav+Alb: D_pk={ca['plus_M2_D_peak_km']} km, M2-M1={ca['M2_minus_M1_d2lnL']:+.2f}")
    pf = res["suite4_pde_tau_coh_fragility"]
    print(f"PDE tau_coh(5km): 1-spd={pf['single_speed_raw']['tau_coh_5km_gyr']} Gyr, Multi-spd={pf['multi_speed_raw']['tau_coh_5km_gyr']} Gyr, Multi-spd+OOF={pf['multi_speed_oof_deconv']['tau_coh_5km_gyr']} Gyr")
    flx = res["suite4_flux_31_decomposition"]
    print(f"3:1 flux: H<=15 pure density={flx['H15_pure_density_ret_pct']}% vs spin-only={flx['pure_spin_only_ret_pct']}%; D>=5 density={flx['D5_pure_density_ret_pct']}% -> |cos_eps|/D={flx['D5_parent_coseps_over_D_ret_pct']}% -> phys C/S={flx['D5_physical_CS_density_ret_pct']}%")


if __name__ == "__main__":
    main()
