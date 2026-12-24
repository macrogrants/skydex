#!/usr/bin/env python3
"""
Reproduce the TESS Sector 87 space-based stellar occultation candidate
by (888) Parysatis on Gaia DR3 3351221766842135168 (TIC 202054103) at 2024-12-22 18:41 UTC.

Usage:
  # Fetch public 25x25 MAST TESScut directly and run full audit:
  python3 reproduce_parysatis_occ.py --download

  # Or run offline on an already-downloaded TESScut FITS cube:
  python3 reproduce_parysatis_occ.py --fits parysatis_S087_25x25.fits
"""
import argparse
import io
import json
import urllib.parse
import urllib.request
import zipfile
import numpy as np
from astropy.io import fits
from scipy.interpolate import RectBivariateSpline
from scipy.optimize import least_squares
from scipy.special import roots_hermitenorm

RA_DEG = 101.4095703
DEC_DEG = 11.7812091
SECTOR = 87
JD_TDB_CA = 2460667.279472049
SC_BTJD_CA = JD_TDB_CA - 2457000.0
PHASE_IN_EXP_NO_PLX_S = 106.063  # Predicted CA offset from exposure start (TSTART - BARYCORR)
PHASE_IN_EXP_PLX_S = 106.326     # With Gaia DR3 stellar parallax propagation


def download_tesscut(out_path="parysatis_S087_25x25.fits"):
    url = (
        "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?"
        + urllib.parse.urlencode({"ra": RA_DEG, "dec": DEC_DEG, "y": 25, "x": 25, "sector": SECTOR})
    )
    print(f"Fetching MAST TESScut 25x25 cube for Sector {SECTOR} ...")
    with urllib.request.urlopen(url, timeout=120) as resp:
        raw = resp.read()
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        fits_names = [n for n in zf.namelist() if n.endswith(".fits")]
        if not fits_names:
            raise RuntimeError("No FITS file found in TESScut archive.")
        with open(out_path, "wb") as f:
            f.write(zf.read(fits_names[0]))
    print(f"Saved {out_path}")
    return out_path


def crm_1p98s_timing_sensitivity(dip_obs_pct, sig_pct, f_psf=0.9909, v_perp_kms=9.492):
    """Exact 1.98 s effective sub-exposure integration (FRAMETIM=2.00 s, INT_TIME=1.98 s,
    DEADC=0.792 -> 158.4 s kept) CRM sensitivity under fixed/Gaussian predicted center times."""
    duration = np.linspace(0.5, 10.0, 1901)
    u = np.arange(0.0, 200.0, 2.0)

    def predicted_drop(center_s):
        ov = np.clip(
            np.minimum(u + 1.98, center_s + 0.5 * duration[:, None])
            - np.maximum(u, center_s - 0.5 * duration[:, None]),
            0.0, 1.98,
        ).reshape(len(duration), 10, 10)
        return (ov.sum(2) - ov.min(2) - ov.max(2)).sum(1) * 100.0 * f_psf / 158.4

    nodes, weights = roots_hermitenorm(33)
    cases = [
        ("fixed_106.063s", PHASE_IN_EXP_NO_PLX_S, 0.0),
        ("gauss_106.326s_sig0.291s", PHASE_IN_EXP_PLX_S, 0.2907),
        ("gauss_106.326s_sig1.0s", PHASE_IN_EXP_PLX_S, 1.0),
        ("gauss_106.326s_sig2.0s", PHASE_IN_EXP_PLX_S, 2.0),
    ]
    out = {}
    for label, s0, sig_t in cases:
        if sig_t <= 0.0:
            y = np.exp(-0.5 * ((predicted_drop(s0) - abs(dip_obs_pct)) / sig_pct) ** 2)
        else:
            y = np.zeros_like(duration)
            for nd, wt in zip(nodes, weights):
                z = predicted_drop(s0 + nd * sig_t)
                y += wt * np.exp(-0.5 * ((z - abs(dip_obs_pct)) / sig_pct) ** 2)
        cdf = np.r_[0.0, np.cumsum(y[:-1] + y[1:])]
        cdf /= cdf[-1]
        q05, q16, q50, q84, q95 = np.interp([0.05, 0.16, 0.50, 0.84, 0.95], cdf, duration)
        out[label] = {
            "center_s": s0, "sigma_t_s": round(sig_t, 3),
            "median_km": round(float(q50 * v_perp_kms), 2),
            "p16_p84_km": [round(float(q16 * v_perp_kms), 2), round(float(q84 * v_perp_kms), 2)],
            "p05_km": round(float(q05 * v_perp_kms), 2),
            "median_s": round(float(q50), 2),
        }
    out["fixed_phase_4p65s_predicted_drop_pct"] = round(float(np.interp(4.65, duration, predicted_drop(PHASE_IN_EXP_PLX_S))), 3)
    return out


def crm_uniform_phase_sensitivity(dip_obs_pct, sig_pct, f_psf=0.9909, v_perp_kms=9.492, seed=20261224):
    """Unconstrained 0-200 s uniform-start sensitivity benchmark (allows block-boundary straddling)."""
    rng = np.random.default_rng(seed)
    elo = np.arange(100, dtype=float)[None, :] * 2.0
    ehi = elo + 1.98
    t_grid = np.linspace(0.5, 10.0, 191)
    lik = np.zeros(len(t_grid))
    for i, t_occ in enumerate(t_grid):
        starts = rng.uniform(0.0, 200.0 - t_occ, size=4000)
        ends = starts + t_occ
        ov = np.clip(np.minimum(ends[:, None], ehi) - np.maximum(starts[:, None], elo), 0.0, 1.98)
        blk = ov.reshape(4000, 10, 10)
        kept_loss = (blk.sum(2) - blk.min(2) - blk.max(2)).sum(1) * 100.0 * f_psf / 158.4
        lik[i] = float(np.mean(np.exp(-0.5 * ((kept_loss - abs(dip_obs_pct)) / sig_pct) ** 2)))
    cdf = np.r_[0.0, np.cumsum(lik[:-1] + lik[1:])]
    cdf /= cdf[-1]
    q05, q16, q50, q84, q95 = np.interp([0.05, 0.16, 0.50, 0.84, 0.95], cdf, t_grid)
    return {
        "median_km": round(float(q50 * v_perp_kms), 2),
        "p16_p84_km": [round(float(q16 * v_perp_kms), 2), round(float(q84 * v_perp_kms), 2)],
        "p05_km": round(float(q05 * v_perp_kms), 2),
    }


def run_audit(fits_path):
    with fits.open(fits_path) as hdul:
        hdr = hdul[1].header
        tab = hdul[1].data
        t_sc = np.asarray(tab["TIME"], dtype=float) - np.asarray(tab["TIMECORR"], dtype=float)
        q = np.asarray(tab["QUALITY"], dtype=int)
        flux = np.asarray(tab["FLUX"], dtype=float)
        ffi_files = tab["FFI_FILE"] if "FFI_FILE" in tab.names else None
        crmiten = bool(hdr.get("CRMITEN", False))
        crblksz = int(hdr.get("CRBLKSZ", 10))
        deadc = float(hdr.get("DEADC", 0.0))

    h, w_dim = flux.shape[1], flux.shape[2]
    cy0, cx0 = h // 2, w_dim // 2
    idx_sc = int(np.argmin(np.abs(np.where(np.isfinite(t_sc), t_sc, 1e9) - SC_BTJD_CA)))
    dt_sc_s = float((t_sc[idx_sc] - SC_BTJD_CA) * 86400.0)
    ffi_name = str(ffi_files[idx_sc]).strip() if ffi_files is not None else None

    raw7 = flux[:, cy0 - 3 : cy0 + 4, cx0 - 3 : cx0 + 4]
    s7 = raw7 - np.nanpercentile(raw7, 20, axis=(1, 2))[:, None, None]
    s5 = s7[:, 1:6, 1:6]
    far = np.isfinite(t_sc) & (q == 0) & (np.abs(t_sc - SC_BTJD_CA) > 0.08) & (np.abs(t_sc - SC_BTJD_CA) < 0.35)
    w = np.nanmedian(s5[far], axis=0)
    w2 = float(np.sum(w * w))

    # Raw unsubtracted 3x3 neighbor contrast (matching independent audit)
    raw3 = raw7[:, 2:5, 2:5].sum(axis=(1, 2))
    raw3_m1_pct = float((raw3[idx_sc - 1] / raw3[idx_sc] - 1.0) * 100.0)
    raw3_p1_pct = float((raw3[idx_sc + 1] / raw3[idx_sc] - 1.0) * 100.0)

    resid = (s5[:-4] - 4 * s5[1:-3] + 6 * s5[2:-2] - 4 * s5[3:-1] + s5[4:]) / 6.0
    amps = np.einsum("ijk,jk->i", resid, w) / w2 * 100.0
    neg = -resid.reshape(-1, 25)
    neg_c = neg - neg.mean(axis=1)[:, None]
    ws = w.ravel() - w.mean()
    denom = np.linalg.norm(neg_c, axis=1) * np.linalg.norm(ws)
    corr = np.divide(neg_c @ ws, denom, out=np.full(len(denom), np.nan), where=denom > 0)

    dt_step = np.diff(t_sc)
    cad_s = float(np.nanmedian(dt_step[dt_step > 0]) * 86400.0)
    good_q = np.all(np.lib.stride_tricks.sliding_window_view(q, 5) == 0, axis=1)
    intv = np.lib.stride_tricks.sliding_window_view(dt_step * 86400.0, 4)
    valid = (
        good_q
        & np.all(np.abs(intv - cad_s) < 2.0, axis=1)
        & np.isfinite(amps)
        & np.isfinite(corr)
        & (np.abs(t_sc[2:-2] - SC_BTJD_CA) > 0.08)
    )
    x, rv = amps[valid], corr[valid]
    rows_valid = np.flatnonzero(valid) + 2
    med_x = float(np.median(x))
    mad_pct = float(1.4826 * np.median(np.abs(x - med_x)))
    j = idx_sc - 2
    dip_pct = float(amps[j])
    a_mad = float((med_x - dip_pct) / mad_pct)
    r_psf = float(corr[j])
    fixed_mask = ((med_x - x) / mad_pct >= 4.0) & (rv >= 0.70)
    fixed_hits = [
        {"row": int(r_id), "dip_pct": round(float(a_v), 3), "r_psf": round(float(c_v), 4)}
        for r_id, a_v, c_v in zip(rows_valid[fixed_mask], x[fixed_mask], rv[fixed_mask])
    ]

    tmpl7 = np.nanmedian(s7[far], axis=0)
    prf_spl = RectBivariateSpline(np.arange(7), np.arange(7), tmpl7, kx=3, ky=3)
    cont7 = (-s7[idx_sc - 2] + 4 * s7[idx_sc - 1] + 4 * s7[idx_sc + 1] - s7[idx_sc + 2]) / 6.0
    cont_spl = RectBivariateSpline(np.arange(7), np.arange(7), cont7, kx=3, ky=3)
    q_res = resid[valid][::4]
    sig5 = 1.4826 * np.median(np.abs(q_res - np.median(q_res, axis=0)), axis=0)
    yy, xx = np.mgrid[0:5, 0:5]
    yc, xc = yy + 1.0, xx + 1.0
    obs5 = s5[idx_sc]

    def eval_s(spl, dy, dx):
        return spl.ev((yc - dy).ravel(), (xc - dx).ravel()).reshape(5, 5)

    r0 = least_squares(
        lambda p: ((obs5 - (eval_s(cont_spl, p[0], p[1]) + p[2] + p[3] * (xx - 2) + p[4] * (yy - 2))) / sig5).ravel(),
        [0, 0, 0, 0, 0], bounds=([-0.5, -0.5, -500, -100, -100], [0.5, 0.5, 500, 100, 100]),
    )
    r1 = least_squares(
        lambda p: ((obs5 - (eval_s(cont_spl, p[1], p[2]) - p[0] * eval_s(prf_spl, p[1], p[2]) + p[3] + p[4] * (xx - 2) + p[5] * (yy - 2))) / sig5).ravel(),
        [0.015, *r0.x], bounds=([-0.5, -0.5, -0.5, -500, -100, -100], [0.5, 0.5, 0.5, 500, 100, 100]),
    )
    chi2_0, chi2_1 = float(np.sum(r0.fun ** 2)), float(np.sum(r1.fun ** 2))
    crm_timed = crm_1p98s_timing_sensitivity(dip_pct, mad_pct)
    crm_unif = crm_uniform_phase_sensitivity(dip_pct, mad_pct)

    print(json.dumps({
        "ffi_file": ffi_name,
        "headers": {"CRMITEN": crmiten, "CRBLKSZ": crblksz, "DEADC": round(deadc, 3)},
        "idx_sc": idx_sc, "dt_sc_s": round(dt_sc_s, 2), "quality_5frame": q[idx_sc - 2 : idx_sc + 3].tolist(),
        "raw3_neighbors_brighter_pct": [round(raw3_m1_pct, 2), round(raw3_p1_pct, 2)],
        "dip_pct": round(dip_pct, 3), "mad_pct": round(mad_pct, 3),
        "a_over_mad": round(a_mad, 2), "r_psf": round(r_psf, 4),
        "n_null": int(len(x)), "n_exc": int(np.sum(x <= dip_pct)),
        "joint_event_exc": int(np.sum((x <= dip_pct) & (rv >= r_psf))),
        "joint_fixed_4_0p70_hits": fixed_hits,
        "prf_chi2_H0": round(chi2_0, 2), "prf_chi2_H1": round(chi2_1, 2),
        "prf_delta_chi2": round(chi2_0 - chi2_1, 2), "prf_f_occ_pct": round(float(r1.x[0] * 100.0), 3),
        "crm_1p98s_timing_constrained": crm_timed,
        "crm_1p98s_uniform_phase_sensitivity": crm_unif,
    }, indent=2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fits", help="Path to local 25x25 TESScut FITS file")
    ap.add_argument("--download", action="store_true", help="Download TESScut FITS from MAST")
    args = ap.parse_args()
    fp = args.fits
    if args.download or not fp:
        fp = download_tesscut()
    run_audit(fp)


if __name__ == "__main__":
    main()
