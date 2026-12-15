#!/usr/bin/env python3
"""
Pure-stdlib offline verification script for Wave 7B:
Five Unclaimed Rubin LSST x Euclid DR1 (0.10"/px) Dead-Center Nuclear Transients
and Rapid Turn-Off Changing-Look AGN in the Euclid Deep Field South (W7B-V2B-01..05).

Run with:
    python3 -I findings/code/rubin-euclid-edfs-five-nuclear-transients/verify.py

Zero third-party dependencies. Fails hard if any bundled file is missing or any
recomputed metric deviates from the published catalog/finding.
"""

from __future__ import annotations

import csv
import json
import math
import pathlib
import statistics
import sys
from typing import Any

HERE = pathlib.Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent.parent
SLUG = "rubin-euclid-edfs-five-nuclear-transients"

LC_CSV = HERE / "rubin_lcs_v2b.csv"
EUCLID_JSON = HERE / "euclid_astrometry.json"
CATALOG_CSV = HERE / "catalog.csv"
FINDING_MD = REPO_ROOT / "findings" / f"{SLUG}.md"
ASSETS_DIR = REPO_ROOT / "findings" / "assets" / SLUG

EPOCH_BOUNDS = [
    ("E0", -1e9, 61070.0),
    ("E1", 61070.0, 61150.0),
    ("E2", 61150.0, 61290.0),
    ("E3", 61290.0, 1e9),
]

BANDS = ("g", "r", "i", "z")


def require_file(path: pathlib.Path) -> pathlib.Path:
    if not path.is_file():
        raise FileNotFoundError(f"REQUIRED BUNDLED FILE MISSING: {path}")
    return path


def parse_float(val: str | None) -> float | None:
    if val is None:
        return None
    s = val.strip()
    if not s:
        return None
    v = float(s)
    return v if math.isfinite(v) else None


def parse_bool(val: str | None) -> bool | None:
    if val is None:
        return None
    s = val.strip().lower()
    if s == "true":
        return True
    if s == "false":
        return False
    return None


def classify_epoch(mjd: float) -> str:
    for name, lo, hi in EPOCH_BOUNDS:
        if lo <= mjd < hi:
            return name
    return "E3"


def median(vals: list[float]) -> float:
    if not vals:
        raise ValueError("Cannot compute median of empty list")
    return float(statistics.median(vals))


def mad_sigma(vals: list[float]) -> float:
    m = median(vals)
    return 1.4826 * median([abs(v - m) for v in vals])


def flux_njy_to_ab_mag(flux_njy: float) -> float | None:
    if flux_njy <= 0.0:
        return None
    return -2.5 * math.log10(flux_njy * 1e-9 / 3631.0)


def ols_slope_and_r(xs: list[float], ys: list[float]) -> tuple[float | None, float | None]:
    n = len(xs)
    if n < 3:
        return None, None
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    if sxx <= 0.0 or syy <= 0.0:
        return None, None
    return sxy / sxx, sxy / math.sqrt(sxx * syy)


def lum_dist_mpc(z: float, h0: float = 70.0, om: float = 0.3) -> float:
    """Flat LCDM luminosity distance in Mpc via composite Simpson integration."""
    n = 2000
    dz = z / n
    total = 0.0
    for i in range(n + 1):
        zi = i * dz
        inv_ez = 1.0 / math.sqrt(om * (1.0 + zi) ** 3 + (1.0 - om))
        w = 1.0 if (i == 0 or i == n) else (4.0 if i % 2 == 1 else 2.0)
        total += w * inv_ez
    dc = (299792.458 / h0) * (dz / 3.0) * total
    return dc * (1.0 + z)


def wls_linear_2param(basis: list[float], y: list[float], sigma: list[float]) -> tuple[float, float, float]:
    """Weighted linear least squares for y = b + A * basis, enforcing A >= 0."""
    s00 = s01 = s11 = sy0 = sy1 = 0.0
    for g, yi, si in zip(basis, y, sigma):
        w = 1.0 / (si * si)
        s00 += w
        s01 += w * g
        s11 += w * g * g
        sy0 += w * yi
        sy1 += w * g * yi
    det = s00 * s11 - s01 * s01
    if det <= 1e-30:
        b = sy0 / max(s00, 1e-30)
        a = 0.0
    else:
        b = (s11 * sy0 - s01 * sy1) / det
        a = (s00 * sy1 - s01 * sy0) / det
        if a < 0.0:
            a = 0.0
            b = sy0 / s00
    chi2 = sum(((yi - (b + a * g)) / si) ** 2 for g, yi, si in zip(basis, y, sigma))
    return b, a, chi2


def fit_decay_models(nights: list[tuple[float, float, float]]) -> dict[str, Any]:
    """
    Exact variable-projection weighted least squares on nightly-binned (t, psfFlux, psfFluxErr):
      - Exponential: F(t) = b + A * exp(-(t - t_min)/tau), tau in [5, 500] d
      - Free power-law: F(t) = b + A * ((t - t0)/30)^(-alpha), t0 in [t_min-250, t_min-2], alpha in [0.3, 5.0]
      - Fixed TDE power-law: alpha = 5/3, t0 in [t_min-250, t_min-2]
    """
    n = len(nights)
    t_list = [p[0] for p in nights]
    f_list = [p[1] for p in nights]
    fe_list = [max(p[2], 0.03 * abs(p[1])) for p in nights]
    t_min = min(t_list)

    # 1. Exponential (1D grid + golden-section refinement)
    def eval_exp(tau: float) -> tuple[float, float, float]:
        basis = [math.exp(-(t - t_min) / tau) for t in t_list]
        return wls_linear_2param(basis, f_list, fe_list)

    best_tau = 50.0
    best_exp = eval_exp(best_tau)
    for k in range(50, 5001, 5):
        tau = k / 10.0
        res = eval_exp(tau)
        if res[2] < best_exp[2]:
            best_exp = res
            best_tau = tau
    # Golden section refine around best_tau
    lo, hi = max(5.0, best_tau - 1.0), min(500.0, best_tau + 1.0)
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    for _ in range(40):
        c = hi - gr * (hi - lo)
        d = lo + gr * (hi - lo)
        if eval_exp(c)[2] < eval_exp(d)[2]:
            hi = d
        else:
            lo = c
    best_tau = 0.5 * (lo + hi)
    exp_b, exp_a, exp_chi2 = eval_exp(best_tau)

    # 2. Fixed alpha = 5/3 power-law
    def eval_pl(t0: float, alpha: float) -> tuple[float, float, float]:
        basis = [((t - t0) / 30.0) ** (-alpha) for t in t_list]
        return wls_linear_2param(basis, f_list, fe_list)

    best_t0_53 = t_min - 30.0
    best_53 = eval_pl(best_t0_53, 5.0 / 3.0)
    for dt_k in range(2, 251):
        t0 = t_min - float(dt_k)
        res = eval_pl(t0, 5.0 / 3.0)
        if res[2] < best_53[2]:
            best_53 = res
            best_t0_53 = t0
    lo, hi = max(t_min - 250.0, best_t0_53 - 2.0), min(t_min - 2.0, best_t0_53 + 2.0)
    for _ in range(40):
        c = hi - gr * (hi - lo)
        d = lo + gr * (hi - lo)
        if eval_pl(c, 5.0 / 3.0)[2] < eval_pl(d, 5.0 / 3.0)[2]:
            hi = d
        else:
            lo = c
    best_t0_53 = 0.5 * (lo + hi)
    _, _, pl53_chi2 = eval_pl(best_t0_53, 5.0 / 3.0)

    # 3. Free (t0, alpha) power-law (2D coarse grid + coordinate refinement)
    best_t0, best_alpha = best_t0_53, 5.0 / 3.0
    best_pl = eval_pl(best_t0, best_alpha)
    for dt_k in range(4, 251, 4):
        t0 = t_min - float(dt_k)
        for ak in range(3, 51, 2):
            alpha = ak / 10.0
            res = eval_pl(t0, alpha)
            if res[2] < best_pl[2]:
                best_pl = res
                best_t0, best_alpha = t0, alpha
    # Multi-scale coordinate refinement
    step_t0, step_a = 2.0, 0.1
    for _ in range(18):
        improved = False
        for dt0 in (-step_t0, 0.0, step_t0):
            for da in (-step_a, 0.0, step_a):
                if dt0 == 0.0 and da == 0.0:
                    continue
                nt0 = min(t_min - 2.0, max(t_min - 250.0, best_t0 + dt0))
                na = min(5.0, max(0.3, best_alpha + da))
                res = eval_pl(nt0, na)
                if res[2] < best_pl[2]:
                    best_pl = res
                    best_t0, best_alpha = nt0, na
                    improved = True
        if not improved:
            step_t0 *= 0.5
            step_a *= 0.5

    pl_b, pl_a, pl_chi2 = best_pl
    return {
        "n_nights": n,
        "exp_tau_d": round(best_tau, 2),
        "exp_base_njy": round(exp_b, 1),
        "exp_rchi2": round(exp_chi2 / max(n - 3, 1), 3),
        "pl_alpha": round(best_alpha, 2),
        "pl_t0_mjd": round(best_t0, 1),
        "pl_base_njy": round(pl_b, 1),
        "pl_rchi2": round(pl_chi2 / max(n - 4, 1), 3),
        "pl53_t0_mjd": round(best_t0_53, 1),
        "pl53_rchi2": round(pl53_chi2 / max(n - 3, 1), 3),
    }


def compute_euclid_nuclear_offset(euc: dict[str, Any]) -> dict[str, Any]:
    """Recompute exact 5x5 flux-weighted VIS centroid and Rubin offset from raw 21x21 Euclid pixels."""
    stamp = euc["vis_stamp_21x21"]
    ny = len(stamp)
    nx = len(stamp[0])
    bg = float(euc["full_cutout_bg_median"])
    bg_sig = float(euc["full_cutout_bg_mad_sigma"])
    cx = float(euc["rubin_cx_in_stamp"])
    cy = float(euc["rubin_cy_in_stamp"])
    pix_scale = float(euc["pixel_scale_arcsec"])

    # Peak within 8 px of center (allowing 2-pixel border for 5x5 centroid)
    best_val = -1e30
    px = py = nx // 2
    for y in range(2, ny - 2):
        for x in range(2, nx - 2):
            if math.hypot(x - cx, y - cy) <= 8.0 and stamp[y][x] > best_val:
                best_val = stamp[y][x]
                px, py = x, y

    ws = wx = wy = 0.0
    for y in range(py - 2, py + 3):
        for x in range(px - 2, px + 3):
            w = max(stamp[y][x] - bg, 0.0)
            ws += w
            wx += w * x
            wy += w * y
    nuc_x = wx / ws
    nuc_y = wy / ws
    offset_as = pix_scale * math.hypot(nuc_x - cx, nuc_y - cy)

    out: dict[str, Any] = {
        "vis_peak_xy": [px, py],
        "vis_nuc_xy": [round(nuc_x, 3), round(nuc_y, 3)],
        "nuclear_offset_arcsec": round(offset_as, 4),
        "core_5x5_flux_sum": round(ws, 5),
        "core_peak_snr": round((best_val - bg) / max(bg_sig, 1e-9), 1),
    }

    # Check for any distinct secondary knot (true 8-neighbor local maximum) at 4.5..10 px (0.45"..1.0") from nucleus
    sec_val = -1e30
    spx = spy = -1
    for y in range(2, ny - 2):
        for x in range(2, nx - 2):
            d = math.hypot(x - nuc_x, y - nuc_y)
            if 4.5 <= d <= 10.0:
                val = stamp[y][x]
                is_local_max = all(
                    val >= stamp[y + dy][x + dx]
                    for dy in (-1, 0, 1)
                    for dx in (-1, 0, 1)
                    if not (dx == 0 and dy == 0)
                )
                if is_local_max and val > sec_val:
                    sec_val = val
                    spx, spy = x, y
    sec_snr = (sec_val - bg) / max(bg_sig, 1e-9) if spx >= 2 else 0.0
    if sec_snr >= 10.0 and spx >= 2:
        sws = swx = swy = 0.0
        for y in range(spy - 2, spy + 3):
            for x in range(spx - 2, spx + 3):
                w = max(stamp[y][x] - bg, 0.0)
                sws += w
                swx += w * x
                swy += w * y
        snx, sny = swx / sws, swy / sws
        out["secondary_knot"] = {
            "peak_xy": [spx, spy],
            "centroid_xy": [round(snx, 3), round(sny, 3)],
            "sep_from_nucleus_arcsec": round(pix_scale * math.hypot(snx - nuc_x, sny - nuc_y), 4),
            "peak_sep_from_rubin_arcsec": round(pix_scale * math.hypot(spx - cx, spy - cy), 4),
            "flux_ratio_5x5": round(sws / ws, 3),
            "peak_snr": round(sec_snr, 1),
        }
    return out


def analyze_all() -> list[dict[str, Any]]:
    require_file(LC_CSV)
    require_file(EUCLID_JSON)
    euc_data = json.loads(EUCLID_JSON.read_text(encoding="utf-8"))

    # Group LC rows by diaObjectId
    lc_by_oid: dict[str, list[dict[str, Any]]] = {}
    with LC_CSV.open("r", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            oid = row["diaObjectId"].strip()
            rec = {
                "wave7b_id": row["wave7b_id"].strip(),
                "source_type": row["source_type"].strip(),
                "mjd": parse_float(row["midpointMjdTai"]),
                "band": row["band"].strip(),
                "pf": parse_float(row["psfFlux"]),
                "pfe": parse_float(row["psfFluxErr"]),
                "sf": parse_float(row["scienceFlux"]),
                "sfe": parse_float(row["scienceFluxErr"]),
                "sm": parse_float(row["scienceMag"]),
                "sme": parse_float(row["scienceMagErr"]),
                "rel": parse_float(row["reliability"]),
                "isDipole": parse_bool(row["isDipole"]),
                "bad": parse_bool(row["pixelFlags_bad"]),
                "cr": parse_bool(row["pixelFlags_cr"]),
                "sat": parse_bool(row["pixelFlags_saturated"]),
                "tmpl_inst": row["templateInstrument"].strip(),
                "mixed_inst": parse_bool(row["mixedInstruments"]),
            }
            lc_by_oid.setdefault(oid, []).append(rec)

    results = []
    for t in euc_data["targets"]:
        wid = t["wave7b_id"]
        oid = t["diaObjectId"]
        rows = lc_by_oid.get(oid, [])
        assert rows, f"No light-curve rows found for {wid} ({oid})"

        ds_all = [r for r in rows if r["source_type"] == "DS"]
        fs_all = [r for r in rows if r["source_type"] == "FS"]

        # 1. Instrument & flag purity
        n_lsstcam = sum(1 for r in ds_all if r["tmpl_inst"] == "LSSTCam")
        n_mixed = sum(1 for r in ds_all if r["mixed_inst"] is True)
        n_dipoles = sum(1 for r in ds_all if r["isDipole"] is True)
        assert n_lsstcam == len(ds_all), f"{wid}: non-LSSTCam templateInstrument detected!"
        assert n_mixed == 0, f"{wid}: mixedInstruments=True detected!"

        ds_clean = [
            r for r in ds_all
            if (r["isDipole"] is not True)
            and (r["sat"] is not True)
            and (r["cr"] is not True)
            and (r["bad"] is not True)
            and (r["sf"] is not None)
            and (r["pf"] is not None)
            and (r["mjd"] is not None)
        ]
        fs_clean = [
            r for r in fs_all
            if (r["sf"] is not None) and (r["pf"] is not None) and (r["mjd"] is not None)
        ]
        comb_clean = ds_clean + fs_clean
        ds_mjds = [r["mjd"] for r in ds_all if r["mjd"] is not None]
        all_mjds = [r["mjd"] for r in comb_clean]
        baseline_ds_d = max(ds_mjds) - min(ds_mjds)
        baseline_all_d = max(all_mjds) - min(all_mjds)
        med_rel = median([r["rel"] for r in ds_all if r["rel"] is not None])

        # 2. Per-band OLS slope m, Pearson r, F_tmpl stability, magnitudes, epoch medians
        band_stats: dict[str, Any] = {}
        for b in BANDS:
            sb = [r for r in comb_clean if r["band"] == b]
            sb_ds = [r for r in ds_clean if r["band"] == b]
            sb_fs = [r for r in fs_clean if r["band"] == b]
            m_all, r_all = ols_slope_and_r([r["sf"] for r in sb], [r["pf"] for r in sb])
            m_ds, r_ds = ols_slope_and_r([r["sf"] for r in sb_ds], [r["pf"] for r in sb_ds])
            m_fs, r_fs = ols_slope_and_r([r["sf"] for r in sb_fs], [r["pf"] for r in sb_fs])
            ft_vals = [r["sf"] - r["pf"] for r in sb]
            ft_med = median(ft_vals) if ft_vals else None
            ft_mad = mad_sigma(ft_vals) if ft_vals else None
            ft_frac = (100.0 * ft_mad / abs(ft_med)) if (ft_med and ft_mad is not None) else None

            # Epoch medians
            ep_ft: dict[str, float] = {}
            ep_mag_ok: dict[str, float] = {}
            ep_mag_all: dict[str, float] = {}
            ep_pf: dict[str, float] = {}
            for ep_name, _, _ in EPOCH_BOUNDS:
                sub_ep = [r for r in sb if classify_epoch(r["mjd"]) == ep_name]
                if not sub_ep:
                    continue
                ep_ft[ep_name] = median([r["sf"] - r["pf"] for r in sub_ep])
                ep_pf[ep_name] = median([r["pf"] for r in sub_ep])
                mags_ok = [r["sm"] for r in sub_ep if r["sm"] is not None and r["sme"] is not None and r["sme"] < 0.25]
                mags_all = [flux_njy_to_ab_mag(r["sf"]) for r in sub_ep if r["sf"] > 0.0]
                mags_all = [m for m in mags_all if m is not None]
                if mags_ok:
                    ep_mag_ok[ep_name] = median(mags_ok)
                if mags_all:
                    ep_mag_all[ep_name] = median(mags_all)

            # Robust top-3/bottom-3 mags (sme<0.25) AND epoch-span decay (all positive flux)
            ok_mags = sorted(r["sm"] for r in sb if r["sm"] is not None and r["sme"] is not None and r["sme"] < 0.25)
            bright_ok = median(ok_mags[:3]) if len(ok_mags) >= 3 else None
            faint_ok = median(ok_mags[-3:]) if len(ok_mags) >= 3 else None
            delta_ok = (faint_ok - bright_ok) if (bright_ok is not None and faint_ok is not None) else None

            # True E0->E3 or earliest->latest epoch median delta (using all positive scienceFlux so faint late z is never dropped!)
            eps_present = [ep for ep, _, _ in EPOCH_BOUNDS if ep in ep_mag_all]
            ep_delta_all = (
                (ep_mag_all[eps_present[-1]] - ep_mag_all[eps_present[0]])
                if len(eps_present) >= 2 else None
            )

            band_stats[b] = {
                "n_all": len(sb), "n_ds": len(sb_ds), "n_fs": len(sb_fs),
                "ols_m_all": m_all,
                "pearson_r_all": r_all,
                "ols_m_ds": m_ds,
                "pearson_r_ds": r_ds,
                "ols_m_fs": m_fs,
                "pearson_r_fs": r_fs,
                "ftmpl_med_njy": ft_med,
                "ftmpl_mad_njy": ft_mad,
                "ftmpl_mad_pct": ft_frac,
                "ftmpl_by_epoch": ep_ft,
                "psf_flux_by_epoch": ep_pf,
                "mag_ok_bright": bright_ok,
                "mag_ok_faint": faint_ok,
                "delta_mag_ok": delta_ok,
                "mag_by_epoch_ok": ep_mag_ok,
                "mag_by_epoch_all": ep_mag_all,
                "delta_mag_epoch_all": ep_delta_all,
            }

        # 3. Target-specific special checks
        extra: dict[str, Any] = {}
        z_phz = t["euclid_phz"]["z_phz"] if t.get("euclid_phz") else None
        if z_phz is not None:
            dl = lum_dist_mpc(z_phz)
            dm = 5.0 * math.log10(dl * 1e6 / 10.0)
            si = [r for r in comb_clean if r["band"] == "i"]
            si_ok = [r for r in si if r["sme"] is not None and r["sme"] < 0.25]
            f_peak_sci = median(sorted(r["sf"] for r in si_ok)[-3:])
            m_peak_i = flux_njy_to_ab_mag(f_peak_sci)
            M_peak_i = m_peak_i - dm
            extra["luminosity"] = {
                "z_phz": z_phz,
                "dL_mpc": round(dl, 2),
                "DM": round(dm, 3),
                "M_peak_i_no_kcorr": round(M_peak_i, 2),
            }
            if wid in ("W7B-V2B-01", "W7B-V2B-02"):
                # Host-subtracted transient peak (F_peak_sci - F_host_E3 AND delta psfFlux)
                f_host_e3 = median([r["sf"] for r in si if r["mjd"] >= 61290.0])
                f_trans_sci = f_peak_sci - f_host_e3
                m_trans_sci = flux_njy_to_ab_mag(f_trans_sci)
                pf_peak = median(sorted(r["pf"] for r in si_ok)[-3:])
                pf_e3 = median([r["pf"] for r in si if r["mjd"] >= 61290.0])
                f_trans_pf = pf_peak - pf_e3
                m_trans_pf = flux_njy_to_ab_mag(f_trans_pf)
                extra["luminosity"]["M_trans_i_sci_sub"] = round(m_trans_sci - dm, 2)
                extra["luminosity"]["M_trans_i_psf_delta"] = round(m_trans_pf - dm, 2)
                extra["luminosity"]["F_peak_sci_njy"] = round(f_peak_sci, 1)
                extra["luminosity"]["F_host_E3_njy"] = round(f_host_e3, 1)
                extra["luminosity"]["F_trans_psf_delta_njy"] = round(f_trans_pf, 1)

                # Decay fits on nightly-binned i-band psfFlux:
                # (a) All deduplicated clean visits (preferring DS on identical timestamps)
                seen: dict[int, list[dict[str, Any]]] = {}
                by_visit: dict[int, dict[str, Any]] = {}
                for r in ds_clean:
                    if r["band"] == "i" and r["pfe"] is not None and r["pfe"] > 0:
                        key = int(round(r["mjd"] * 10000))
                        by_visit[key] = r
                for r in fs_clean:
                    if r["band"] == "i" and r["pfe"] is not None and r["pfe"] > 0:
                        key = int(round(r["mjd"] * 10000))
                        if key not in by_visit:
                            by_visit[key] = r
                for r in by_visit.values():
                    seen.setdefault(int(math.floor(r["mjd"])), []).append(r)
                nights_all = sorted(
                    (
                        sum(x["mjd"] for x in grp) / len(grp),
                        median([x["pf"] for x in grp]),
                        median([x["pfe"] for x in grp]),
                    )
                    for grp in seen.values()
                )
                extra["decay_fit_all_dedup_i"] = fit_decay_models(nights_all)

                # (b) sme < 0.25 subset (DS+FS nightly median, matching high-SNR core)
                seen_ok: dict[int, list[dict[str, Any]]] = {}
                for r in si_ok:
                    if r["pfe"] is not None and r["pfe"] > 0:
                        seen_ok.setdefault(int(round(r["mjd"])), []).append(r)
                nights_ok = sorted(
                    (
                        sum(x["mjd"] for x in grp) / len(grp),
                        median([x["pf"] for x in grp]),
                        median([x["pfe"] for x in grp]),
                    )
                    for grp in seen_ok.values()
                )
                extra["decay_fit_sme025_i"] = fit_decay_models(nights_ok)

                # (c) DS-only nightly median (zero low-SNR FS outlier contamination)
                seen_ds: dict[int, list[dict[str, Any]]] = {}
                for r in ds_clean:
                    if r["band"] == "i" and r["pfe"] is not None and r["pfe"] > 0:
                        seen_ds.setdefault(int(math.floor(r["mjd"])), []).append(r)
                nights_ds = sorted(
                    (
                        sum(x["mjd"] for x in grp) / len(grp),
                        median([x["pf"] for x in grp]),
                        median([x["pfe"] for x in grp]),
                    )
                    for grp in seen_ds.values()
                )
                extra["decay_fit_ds_only_i"] = fit_decay_models(nights_ds)

        if wid == "W7B-V2B-02":
            # Explicit true z-band decay check (without dropping late sme>=0.25 points!)
            sz_e0 = [r for r in comb_clean if r["band"] == "z" and classify_epoch(r["mjd"]) == "E0"]
            sz_e3 = [r for r in comb_clean if r["band"] == "z" and classify_epoch(r["mjd"]) == "E3"]
            m_z_e0 = flux_njy_to_ab_mag(median([r["sf"] for r in sz_e0]))
            m_z_e3 = flux_njy_to_ab_mag(median([r["sf"] for r in sz_e3]))
            pf_z_e0 = median([r["pf"] for r in sz_e0])
            pf_z_e3 = median([r["pf"] for r in sz_e3])
            extra["true_z_decay"] = {
                "z_E0_mag": round(m_z_e0, 3),
                "z_E3_mag": round(m_z_e3, 3),
                "delta_z_E0_to_E3_mag": round(m_z_e3 - m_z_e0, 3),
                "delta_z_psfFlux_njy": round(pf_z_e3 - pf_z_e0, 1),
            }

        if wid == "W7B-V2B-03":
            # Explicit E0 low-reliability disclosure + high-reliability E1/E2 -> E3 drop + X-ray fade
            e0_g = [r for r in ds_clean if r["band"] == "g" and classify_epoch(r["mjd"]) == "E0"]
            hirel_g_e1 = [r["sm"] for r in comb_clean if r["band"] == "g" and classify_epoch(r["mjd"]) == "E1" and (r["source_type"] == "FS" or (r["rel"] is not None and r["rel"] >= 0.5)) and r["sm"] is not None]
            hirel_g_e2 = [r["sm"] for r in comb_clean if r["band"] == "g" and classify_epoch(r["mjd"]) == "E2" and (r["source_type"] == "FS" or (r["rel"] is not None and r["rel"] >= 0.5)) and r["sm"] is not None]
            hirel_g_e3 = [r["sm"] for r in comb_clean if r["band"] == "g" and classify_epoch(r["mjd"]) == "E3" and (r["source_type"] == "FS" or (r["rel"] is not None and r["rel"] >= 0.5)) and r["sm"] is not None]
            fx1 = t["erosita_1erass"]["ml_flux_1_cgs"]
            fx3 = t["erosita_3erass"]["ml_flux_1_cgs"]
            extra["v2b03_audit"] = {
                "e0_g_count": len(e0_g),
                "e0_g_reliabilities": [round(r["rel"], 4) for r in e0_g],
                "e0_g_mags": [round(r["sm"], 3) for r in e0_g],
                "hirel_g_E1_med": round(median(hirel_g_e1), 3),
                "hirel_g_E2_med": round(median(hirel_g_e2), 3),
                "hirel_g_E3_med": round(median(hirel_g_e3), 3),
                "hirel_g_E1_to_E3_drop": round(median(hirel_g_e3) - median(hirel_g_e1), 3),
                "xray_fade_pct_1erass_to_3erass": round(100.0 * (fx1 - fx3) / fx1, 1),
            }

        # Color evolution sign check for CL-AGN (W7B-V2B-03, 04, 05)
        if wid in ("W7B-V2B-03", "W7B-V2B-04", "W7B-V2B-05"):
            dg = band_stats["g"]["delta_mag_ok"]
            dr = band_stats["r"]["delta_mag_ok"]
            di = band_stats["i"]["delta_mag_ok"]
            dz = band_stats["z"]["delta_mag_ok"]
            assert dg > dr > di * 0.9, f"{wid}: expected stronger blue fading"
            # Compute g-r at earliest common high-rel epoch vs E3
            if wid == "W7B-V2B-03":
                ep_early = "E1"
            else:
                ep_early = "E0"
            gr_early = band_stats["g"]["mag_by_epoch_ok"][ep_early] - band_stats["r"]["mag_by_epoch_ok"][ep_early]
            gr_late = band_stats["g"]["mag_by_epoch_ok"]["E3"] - band_stats["r"]["mag_by_epoch_ok"]["E3"]
            d_gr = gr_late - gr_early
            assert d_gr > 0.0, f"{wid}: expected redder-when-fainter (delta(g-r) > 0), got {d_gr}"
            extra["color_evolution"] = {
                "early_epoch": ep_early,
                "g_minus_r_early": round(gr_early, 3),
                "g_minus_r_E3": round(gr_late, 3),
                "delta_g_minus_r": round(d_gr, 3),
                "sign": "redder-when-fainter (bluer-when-brighter)",
            }

        # 4. Euclid DR1 0.10"/px VIS nuclear offset recomputed from raw 21x21 stamp
        euc_ast = compute_euclid_nuclear_offset(t["euclid_dr1"])
        assert euc_ast["nuclear_offset_arcsec"] < 0.07, f"{wid}: offset {euc_ast['nuclear_offset_arcsec']} >= 0.07\""

        results.append({
            "wave7b_id": wid,
            "diaObjectId": oid,
            "jname": t["jname"],
            "ra_deg": t["ra_deg"],
            "dec_deg": t["dec_deg"],
            "prior_status": t["prior_status"],
            "physical_class": t["physical_class"],
            "n_ds": len(ds_all),
            "n_fs": len(fs_all),
            "n_ds_clean": len(ds_clean),
            "n_fs_clean": len(fs_clean),
            "lsstcam_pct": 100.0 * n_lsstcam / len(ds_all),
            "n_mixed_instruments": n_mixed,
            "n_dipoles": n_dipoles,
            "med_reliability": round(med_rel, 3),
            "baseline_ds_d": round(baseline_ds_d, 1),
            "baseline_all_d": round(baseline_all_d, 1),
            "euclid_astrometry": euc_ast,
            "euclid_ptprob": t["euclid_dr1"]["point_like_prob"],
            "euclid_tile": t["euclid_dr1"]["tile_id"],
            "euclid_object_id": t["euclid_dr1"]["object_id"],
            "z_phz": z_phz,
            "wise_w1_w2": t["wise"]["w1_m_w2"] if t.get("wise") else None,
            "gaia_dr4_source_id": t["gaia_dr4"]["source_id"] if t.get("gaia_dr4") else "",
            "erosita_1erass_iauname": t["erosita_1erass"]["iauname"] if t.get("erosita_1erass") else "",
            "erosita_3erass_iauname": t["erosita_3erass"]["iauname"] if t.get("erosita_3erass") else "",
            "bands": band_stats,
            "extra": extra,
        })
    return results


def build_catalog_rows(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    for r in results:
        bs = r["bands"]
        ex = r["extra"]
        lum = ex.get("luminosity", {})
        # For V2B-02 z-band, use true E0->E3 delta (not sme<0.25 truncated!)
        dz_val = (
            ex["true_z_decay"]["delta_z_E0_to_E3_mag"]
            if r["wave7b_id"] == "W7B-V2B-02"
            else bs["z"]["delta_mag_ok"]
        )
        # For V2B-03 g-band, report high-rel E1->E3 alongside full clean span
        dg_val = bs["g"]["delta_mag_ok"]
        dg_hirel = ex["v2b03_audit"]["hirel_g_E1_to_E3_drop"] if r["wave7b_id"] == "W7B-V2B-03" else ""
        # For V2B-04 z-band, note FS slope (since DS only has 3 E3 points)
        mz = bs["z"]["ols_m_fs"] if r["wave7b_id"] == "W7B-V2B-04" else bs["z"]["ols_m_all"]
        rz = bs["z"]["pearson_r_fs"] if r["wave7b_id"] == "W7B-V2B-04" else bs["z"]["pearson_r_all"]
        out.append({
            "wave7b_id": r["wave7b_id"],
            "diaObjectId": r["diaObjectId"],
            "jname": r["jname"],
            "ra_deg": f"{r['ra_deg']:.6f}",
            "dec_deg": f"{r['dec_deg']:.6f}",
            "euclid_tile": str(r["euclid_tile"]),
            "euclid_object_id": r["euclid_object_id"],
            "nuclear_offset_arcsec": f"{r['euclid_astrometry']['nuclear_offset_arcsec']:.3f}",
            "euclid_ptprob": f"{r['euclid_ptprob']:.4f}",
            "n_ds": str(r["n_ds"]),
            "n_fs": str(r["n_fs"]),
            "lsstcam_pct": f"{r['lsstcam_pct']:.1f}",
            "n_mixed_instruments": str(r["n_mixed_instruments"]),
            "baseline_ds_d": f"{r['baseline_ds_d']:.1f}",
            "med_reliability": f"{r['med_reliability']:.3f}",
            "delta_g_mag": f"{dg_val:.2f}",
            "delta_g_hirel_E1_E3_mag": f"{dg_hirel:.3f}" if dg_hirel != "" else "",
            "delta_r_mag": f"{bs['r']['delta_mag_ok']:.2f}",
            "delta_i_mag": f"{bs['i']['delta_mag_ok']:.2f}",
            "delta_z_mag": f"{dz_val:.2f}",
            "ols_m_g": f"{bs['g']['ols_m_all']:.3f}",
            "pearson_r_g": f"{bs['g']['pearson_r_all']:.3f}",
            "ols_m_r": f"{bs['r']['ols_m_all']:.3f}",
            "pearson_r_r": f"{bs['r']['pearson_r_all']:.3f}",
            "ols_m_i": f"{bs['i']['ols_m_all']:.3f}",
            "pearson_r_i": f"{bs['i']['pearson_r_all']:.3f}",
            "ols_m_z": f"{mz:.3f}",
            "pearson_r_z": f"{rz:.3f}",
            "ftmpl_mad_pct_g": f"{bs['g']['ftmpl_mad_pct']:.2f}",
            "ftmpl_mad_pct_r": f"{bs['r']['ftmpl_mad_pct']:.2f}",
            "ftmpl_mad_pct_i": f"{bs['i']['ftmpl_mad_pct']:.2f}",
            "ftmpl_mad_pct_z": f"{bs['z']['ftmpl_mad_pct']:.2f}",
            "z_phz": f"{r['z_phz']:.2f}" if r["z_phz"] is not None else "",
            "M_peak_i_no_kcorr": f"{lum['M_peak_i_no_kcorr']:.2f}" if "M_peak_i_no_kcorr" in lum else "",
            "M_trans_i_no_kcorr": f"{lum['M_trans_i_sci_sub']:.2f}" if "M_trans_i_sci_sub" in lum else "",
            "wise_w1_w2": f"{r['wise_w1_w2']:.3f}" if r["wise_w1_w2"] is not None else "",
            "gaia_dr4_source_id": r["gaia_dr4_source_id"],
            "erosita_1erass_iauname": r["erosita_1erass_iauname"],
            "erosita_3erass_iauname": r["erosita_3erass_iauname"],
            "prior_status": r["prior_status"],
        })
    return out


def main() -> int:
    write_cat = "--write-catalog" in sys.argv
    results = analyze_all()
    expected_rows = build_catalog_rows(results)

    if write_cat:
        with CATALOG_CSV.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(expected_rows[0].keys()))
            w.writeheader()
            w.writerows(expected_rows)
        print(f"WROTE {CATALOG_CSV} ({len(expected_rows)} rows)")
        print(json.dumps(results, indent=2))
        return 0

    # Strict verification mode: ALL bundled files + finding markdown + assets MUST exist!
    require_file(CATALOG_CSV)
    require_file(FINDING_MD)
    fig_webp = require_file(ASSETS_DIR / f"{SLUG}.webp")
    assert fig_webp.stat().st_size <= 150 * 1024, f"Main figure exceeds 150 KB: {fig_webp.stat().st_size}"
    for i in range(1, 6):
        cut_webp = require_file(ASSETS_DIR / f"w7b-v2b-0{i}-vis.webp")
        assert cut_webp.stat().st_size <= 150 * 1024, f"Cutout exceeds 150 KB: {cut_webp.stat().st_size}"

    # Verify exact parity with bundled catalog.csv
    with CATALOG_CSV.open("r", newline="", encoding="utf-8") as f:
        actual_rows = list(csv.DictReader(f))
    assert len(actual_rows) == 5, f"Expected 5 targets in catalog.csv, got {len(actual_rows)}"
    for exp, act in zip(expected_rows, actual_rows):
        for k, v in exp.items():
            assert act.get(k) == v, f"Catalog mismatch on {exp['wave7b_id']}.{k}: expected {v!r}, got {act.get(k)!r}"

    # Verify required citations and astrophysical color sign in finding markdown
    md_text = FINDING_MD.read_text(encoding="utf-8")
    for req_token in (
        "4830354760656042624",
        "1eRASS J040754.3-492824",
        "3eRASS J040754.3-492827",
        "1eRASS J040338.5-495854",
        "3eRASS J040338.3-495855",
        "redder-when-fainter",
    ):
        assert req_token in md_text, f"ERROR: Required citation/term missing from markdown: {req_token}"

    # Print crisp audit summary
    print("=== WAVE 7B EDF-S 5 NUCLEAR TRANSIENTS / CL-AGN: OFFLINE STDLIB VERIFICATION ===")
    total_ds = sum(r["n_ds"] for r in results)
    total_fs = sum(r["n_fs"] for r in results)
    print(f"Instrument purity: 100.0% LSSTCam ({total_ds}/{total_ds} diaSource rows, 0 mixedInstruments, {total_fs} forcedSource rows)")
    for r in results:
        bs = r["bands"]
        ex = r["extra"]
        euc = r["euclid_astrometry"]
        print(
            f"  {r['wave7b_id']} ({r['diaObjectId']}) | Euclid off={euc['nuclear_offset_arcsec']:.3f}\" | "
            f"m(g,r,i,z)=({bs['g']['ols_m_all']:.2f},{bs['r']['ols_m_all']:.2f},{bs['i']['ols_m_all']:.2f},{bs['z']['ols_m_all']:.2f}) | "
            f"r(g,r,i,z)=({bs['g']['pearson_r_all']:.2f},{bs['r']['pearson_r_all']:.2f},{bs['i']['pearson_r_all']:.2f},{bs['z']['pearson_r_all']:.2f}) | "
            f"F_tmpl MAD%=({bs['g']['ftmpl_mad_pct']:.1f},{bs['r']['ftmpl_mad_pct']:.1f},{bs['i']['ftmpl_mad_pct']:.1f},{bs['z']['ftmpl_mad_pct']:.1f})%"
        )
        if "luminosity" in ex:
            lum = ex["luminosity"]
            print(f"    Luminosity (z_phz={lum['z_phz']}, no K-corr): M_peak_i={lum['M_peak_i_no_kcorr']}, M_trans_i(sci)={lum.get('M_trans_i_sci_sub')}, M_trans_i(psf)={lum.get('M_trans_i_psf_delta')}")
        if "decay_fit_all_dedup_i" in ex:
            da = ex["decay_fit_all_dedup_i"]
            dk = ex["decay_fit_sme025_i"]
            dd = ex["decay_fit_ds_only_i"]
            print(f"    Decay i-band psfFlux [all dedup n={da['n_nights']}]: Exp tau={da['exp_tau_d']}d (rchi2={da['exp_rchi2']}) vs PL alpha={da['pl_alpha']} (rchi2={da['pl_rchi2']}), PL5/3 (rchi2={da['pl53_rchi2']})")
            print(f"    Decay i-band psfFlux [sme<0.25  n={dk['n_nights']}]: Exp tau={dk['exp_tau_d']}d (rchi2={dk['exp_rchi2']}) vs PL alpha={dk['pl_alpha']} (rchi2={dk['pl_rchi2']}), PL5/3 (rchi2={dk['pl53_rchi2']})")
            print(f"    Decay i-band psfFlux [DS-only   n={dd['n_nights']}]: Exp tau={dd['exp_tau_d']}d (rchi2={dd['exp_rchi2']}) vs PL alpha={dd['pl_alpha']} (rchi2={dd['pl_rchi2']}), PL5/3 (rchi2={dd['pl53_rchi2']})")
        if "true_z_decay" in ex:
            tz = ex["true_z_decay"]
            sk = euc.get("secondary_knot", {})
            print(f"    True z-band decay: E0={tz['z_E0_mag']} -> E3={tz['z_E3_mag']} (dz={tz['delta_z_E0_to_E3_mag']} mag, d_psfFlux={tz['delta_z_psfFlux_njy']} nJy) | 2nd VIS knot sep={sk.get('sep_from_nucleus_arcsec')}\" (peak from Rubin {sk.get('peak_sep_from_rubin_arcsec')}\", fr={sk.get('flux_ratio_5x5')})")
        if "v2b03_audit" in ex:
            v3 = ex["v2b03_audit"]
            print(f"    V2B-03 audit: E0 low-rel g ({v3['e0_g_reliabilities']}), high-rel E1->E3 g={v3['hirel_g_E1_med']}->{v3['hirel_g_E3_med']} (dg={v3['hirel_g_E1_to_E3_drop']} mag), eROSITA 1eRASS->3eRASS X-ray fade={v3['xray_fade_pct_1erass_to_3erass']}%")
        if "color_evolution" in ex:
            ce = ex["color_evolution"]
            print(f"    Color evolution ({ce['early_epoch']}->E3): g-r = {ce['g_minus_r_early']:+.3f} -> {ce['g_minus_r_E3']:+.3f} (d(g-r)={ce['delta_g_minus_r']:+.3f}, {ce['sign']})")
    print("ALL CHECKS PASSED (PASS).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
