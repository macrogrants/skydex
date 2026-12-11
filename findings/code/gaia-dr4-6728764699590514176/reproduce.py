#!/usr/bin/env python3
"""End-to-end standalone reproduction for Gaia DR4 6728764699590514176.

Fetches all measurements live from five independent public archives:
  1. ESA Gaia DR4 CDN (region=B2230): GaiaSource, AllSourceAstrometry,
     EpochPhotometry (target + 9.0" comparison star C1 + local field stars),
     VariEpochFlags, VariSummary, VariClassifierResult, VariRotationModulation,
     ApXp, ApClass.
  2. CTIO 4m Blanco / DECam:
     - Legacy Survey DR11 calibrated stamps + DQ + invvar (g, r, z; 2018-2023)
       with explicit WCS-vs-Gaia centroid verification.
     - NOIRLab Astro Data Archive (/api/sia/vohdu) full-CCD instcal HDUs for
       DECam i-band (2019-2022, tracing the 2021 ingress/peak/egress) plus
       November 2026 r-band frames.
     - NOIRLab NSC DR2 VR-band (2014 baseline vs. 2015-09-01 tail).
  3. SkyMapper DR4 TAP + SIAP raw i-band FITS & pixel-mask audit.
  4. ESO 4.1m VISTA (VHS DR5 J-band) vs. 2MASS PSC baseline + CatWISE2020 + Gaia DR3.
  5. ASAS-SN Sky Patrol V3 (2014-2026 V & g blended 8"-aperture fluxes across
     9 cameras, with explicit C1-aperture cross-talk regression).

Usage:
  uv run --no-project --with requests --with pandas --with pyarrow \\
      --with numpy --with scipy --with astropy --with matplotlib --with pillow \\
      python -I findings/code/gaia-dr4-6728764699590514176/reproduce.py
"""
from __future__ import annotations

import io
import json
import math
import pathlib
import re
import tarfile
import time
import warnings
import xml.etree.ElementTree as ET
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS
from PIL import Image
from scipy.ndimage import map_coordinates

warnings.filterwarnings("ignore")

TARGET_SID = 6728764699590514176
COMP1_SID = 6728764802669736192   # 9.0" NE constant twin (G=16.40)
COMP2_SID = 6728764699590512000   # 9.0" E fainter control (G=18.71)
REGION = "B2230"

RA_DEG = 280.17239708385745
DEC_DEG = -39.865001536107144
COMP1_RA = 280.174403
COMP1_DEC = -39.863014
COMP2_RA = 280.175607
COMP2_DEC = -39.865365

SM_TARGET_OID = 208776725
SM_COMP1_OID = 208776743
ASASSN_TARGET_ID = 159738520
ASASSN_COMP1_ID = 159738532

CDN_BASE = "https://cdn.gea.esac.esa.int/Gaia/gdr4"
NOIRLAB_TAP = "https://datalab.noirlab.edu/tap/sync"
NOIRLAB_VOHDU = "https://astroarchive.noirlab.edu/api/sia/vohdu"
SKYMAPPER_TAP = "https://api.skymapper.nci.org.au/public/tap/sync"
SKYMAPPER_SIAP = "https://api.skymapper.nci.org.au/public/siap/dr4/query"
FROSTBYRNE_CSV = "https://raw.githubusercontent.com/Frostbyrne/gaia-dr4-fading-stars/febfa127/catalog/all_candidates.csv"
UA = {"User-Agent": "skydex-repro-6728764699590514176/2.0"}

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
FINDINGS_DIR = SCRIPT_DIR.parent.parent
ASSETS_DIR = FINDINGS_DIR / "assets" / "gaia-dr4-6728764699590514176"


def http_get(url: str, params: dict[str, Any] | None = None, timeout: float = 45.0, retries: int = 3) -> requests.Response:
    last_err: Exception | None = None
    for att in range(retries):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=timeout)
            if r.status_code == 200:
                return r
            if r.status_code in (429, 500, 502, 503, 504) and att + 1 < retries:
                time.sleep(2.0 * (att + 1))
                continue
            r.raise_for_status()
        except Exception as exc:
            last_err = exc
            if att + 1 < retries:
                time.sleep(2.0 * (att + 1))
    raise RuntimeError(f"GET {url} failed after {retries} attempts: {last_err}")


def fetch_gaia_cdn_rows(subdir: str, sids: list[int], columns: list[str] | None = None) -> pd.DataFrame:
    """Fetch rows for `sids` from ESA Gaia DR4 CDN Parquet shards in region B2230."""
    ri = http_get(f"{CDN_BASE}/{subdir}/_data_file_sizes.txt", timeout=25.0)
    lines = [ln.strip() for ln in ri.text.splitlines() if ".parquet" in ln]
    files: list[str] = []
    for pref in (REGION, REGION[:4], REGION[:3], REGION[:2], REGION[:1]):
        files = [ln.split()[0].lstrip("./") for ln in lines if f"region={pref}/" in ln]
        if files:
            break
    if not files:
        raise RuntimeError(f"No Parquet shards found for {subdir} prefix {REGION}")
    want = set(sids)
    found_parts: list[pd.DataFrame] = []
    seen_sids: set[int] = set()
    for rel in files:
        resp = http_get(f"{CDN_BASE}/{subdir}/{rel}", timeout=90.0)
        if resp.content[:4] != b"PAR1":
            continue
        df = pd.read_parquet(io.BytesIO(resp.content), columns=columns)
        sub = df[df["source_id"].isin(want)]
        if len(sub):
            found_parts.append(sub)
            seen_sids.update(sub["source_id"].astype(int).tolist())
            if seen_sids == want:
                break
    return pd.concat(found_parts, ignore_index=True) if found_parts else pd.DataFrame()


def fetch_gaia_field_stars(radius_arcsec: float = 120.0) -> pd.DataFrame:
    """Fetch Gaia DR4 field stars within `radius_arcsec` of target for WCS verification."""
    ri = http_get(f"{CDN_BASE}/GaiaSource/_data_file_sizes.txt", timeout=25.0)
    files = [ln.split()[0].lstrip("./") for ln in ri.text.splitlines() if f"region={REGION}/" in ln and ".parquet" in ln]
    rad_deg = radius_arcsec / 3600.0
    cosd = math.cos(math.radians(DEC_DEG))
    parts: list[pd.DataFrame] = []
    for rel in files:
        resp = http_get(f"{CDN_BASE}/GaiaSource/{rel}", timeout=90.0)
        if resp.content[:4] != b"PAR1":
            continue
        df = pd.read_parquet(io.BytesIO(resp.content), columns=["source_id", "ra", "dec", "phot_g_mean_mag"])
        m = (np.abs(df["ra"] - RA_DEG) * cosd <= rad_deg) & (np.abs(df["dec"] - DEC_DEG) <= rad_deg)
        if m.any():
            parts.append(df[m])
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


def vizier_tsv(cat: str, radius_arcsec: float = 12.0) -> pd.DataFrame:
    r = http_get(
        "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv",
        params={"-source": cat, "-c": f"{RA_DEG:.6f} {DEC_DEG:+.6f}", "-c.rs": str(radius_arcsec), "-out.max": "10", "-out.all": "1"},
        timeout=25.0,
    )
    lines = [ln for ln in r.text.splitlines() if ln.strip() and not ln.startswith("#")]
    sep = next((i for i, ln in enumerate(lines) if set(ln.replace("\t", "").strip()) == {"-"}), None)
    if sep is None:
        return pd.DataFrame()
    return pd.DataFrame([ln.split("\t") for ln in lines[sep + 1 :]], columns=lines[0].split("\t"))


def irsa_csv(sql: str, timeout: float = 25.0) -> pd.DataFrame:
    r = http_get("https://irsa.ipac.caltech.edu/TAP/sync", params={"QUERY": sql, "FORMAT": "csv"}, timeout=timeout)
    if r.text.lstrip().startswith("<"):
        raise RuntimeError(f"IRSA TAP error: {r.text[:300]}")
    return pd.read_csv(io.StringIO(r.text))


def noirlab_csv(sql: str, timeout: float = 25.0) -> pd.DataFrame:
    r = http_get(NOIRLAB_TAP, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": sql}, timeout=timeout, retries=2)
    if r.text.lstrip().startswith("<"):
        raise RuntimeError(f"NOIRLab TAP error: {r.text[:300]}")
    return pd.read_csv(io.StringIO(r.text))


def skymapper_csv(sql: str, timeout: float = 35.0) -> pd.DataFrame:
    r = http_get(SKYMAPPER_TAP, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": sql}, timeout=timeout)
    if r.text.lstrip().startswith("<"):
        raise RuntimeError(f"SkyMapper TAP error: {r.text[:300]}")
    return pd.read_csv(io.StringIO(r.text))


def mjd_to_year(mjd: float) -> float:
    return float(Time(mjd, format="mjd", scale="utc").decimalyear)


def mjd_to_iso_date(mjd: float) -> str:
    return str(Time(mjd, format="mjd", scale="utc").iso)[:10]


def ccm89_a_over_av(lam_um: float, rv: float) -> float:
    """Cardelli, Clayton & Mathis (1989) A(lambda)/A(V) extinction law."""
    x = 1.0 / lam_um
    if 0.3 <= x < 1.1:
        a = 0.574 * (x ** 1.61)
        b = -0.527 * (x ** 1.61)
    else:
        y = x - 1.82
        a = (
            1.0 + 0.17699 * y - 0.50447 * (y ** 2) - 0.02427 * (y ** 3)
            + 0.72085 * (y ** 4) + 0.01979 * (y ** 5) - 0.77530 * (y ** 6) + 0.32999 * (y ** 7)
        )
        b = (
            1.41338 * y + 2.28305 * (y ** 2) + 1.07233 * (y ** 3)
            - 5.38434 * (y ** 4) - 0.62251 * (y ** 5) + 5.30260 * (y ** 6) - 2.09002 * (y ** 7)
        )
    return float(a + b / rv)


def check_wcs_shift(img: np.ndarray, wcs: WCS, field_stars: pd.DataFrame, max_shift: int = 20) -> tuple[int, int, int]:
    """Verify stamp WCS against Gaia DR4 field stars (G < 18.8); return (dx, dy, n_stars)."""
    H, W = img.shape
    sub = field_stars[field_stars["phot_g_mean_mag"] < 18.8]
    px, py = wcs.world_to_pixel_values(sub["ra"].to_numpy(), sub["dec"].to_numpy())
    med = float(np.nanmedian(img))
    sd = float(1.4826 * np.nanmedian(np.abs(img - med)))
    if not np.isfinite(sd) or sd <= 0:
        return 999, 999, 0
    sm = np.nan_to_num(img - med, nan=0.0)
    best = (-1e9, 0, 0, 0)
    for dx in range(-max_shift, max_shift + 1):
        xs = np.round(px + dx).astype(int)
        for dy in range(-max_shift, max_shift + 1):
            ys = np.round(py + dy).astype(int)
            ok = (xs >= 0) & (xs < W) & (ys >= 0) & (ys < H)
            n_ok = int(ok.sum())
            if n_ok < 3:
                continue
            score = float(np.median(np.clip(sm[ys[ok], xs[ok]], -5.0 * sd, None)) / sd)
            if score > best[0]:
                best = (score, dx, dy, n_ok)
    return best[1], best[2], best[3]


def render_decam_cutout_webp(
    img: np.ndarray,
    hdr: fits.Header,
    out_path: pathlib.Path,
    title: str,
    comp1_peak: float,
    fov_arcsec: float = 26.0,
) -> None:
    """Project a DECam calibrated FITS image onto a crisp N-up E-left 26\" WebP cutout."""
    w = WCS(hdr)
    n_pix = 180
    pix_scale_deg = (fov_arcsec / n_pix) / 3600.0
    ddec = (np.arange(n_pix) - (n_pix - 1) / 2.0) * pix_scale_deg
    dra = -((np.arange(n_pix) - (n_pix - 1) / 2.0) * pix_scale_deg) / math.cos(math.radians(DEC_DEG))
    ra_grid, dec_grid = np.meshgrid(RA_DEG + dra, DEC_DEG + ddec)
    px, py = w.world_to_pixel_values(ra_grid, dec_grid)
    bg = float(np.nanmedian(img))
    resampled = map_coordinates(np.nan_to_num(img - bg, nan=0.0), [py, px], order=3, mode="constant", cval=0.0)
    norm = np.arcsinh(np.clip(resampled / max(comp1_peak * 0.04, 1e-3), -1.0, 50.0))
    vmin = float(np.arcsinh(-0.3))
    vmax = float(np.arcsinh(22.0))

    fig, ax = plt.subplots(figsize=(3.6, 3.6), dpi=130)
    ax.imshow(norm, origin="lower", cmap="magma", vmin=vmin, vmax=vmax, extent=[fov_arcsec / 2, -fov_arcsec / 2, -fov_arcsec / 2, fov_arcsec / 2])
    c1_dx = (COMP1_RA - RA_DEG) * math.cos(math.radians(DEC_DEG)) * 3600.0
    c1_dy = (COMP1_DEC - DEC_DEG) * 3600.0
    c2_dx = (COMP2_RA - RA_DEG) * math.cos(math.radians(DEC_DEG)) * 3600.0
    c2_dy = (COMP2_DEC - DEC_DEG) * 3600.0

    ax.add_patch(plt.Circle((0.0, 0.0), 1.9, fill=False, edgecolor="#38bdf8", lw=1.7))
    ax.text(0.0, -2.7, "Target", color="#38bdf8", fontsize=8.5, ha="center", va="top", fontweight="bold")
    ax.add_patch(plt.Circle((c1_dx, c1_dy), 1.9, fill=False, edgecolor="#4ade80", lw=1.3, ls="--"))
    ax.text(c1_dx, c1_dy + 2.4, "C1 (const)", color="#4ade80", fontsize=7.8, ha="center", va="bottom", fontweight="bold")
    ax.add_patch(plt.Circle((c2_dx, c2_dy), 1.5, fill=False, edgecolor="#facc15", lw=1.1, ls=":"))
    ax.text(c2_dx, c2_dy - 2.1, "C2", color="#facc15", fontsize=7.5, ha="center", va="top")

    ax.plot([-5.5, -10.5], [-10.8, -10.8], color="white", lw=2.2)
    ax.text(-8.0, -9.9, '5"', color="white", fontsize=8.5, ha="center", va="bottom", fontweight="bold")
    ax.annotate("", xy=(9.4, 11.0), xytext=(9.4, 8.2), arrowprops=dict(arrowstyle="->", color="white", lw=1.4))
    ax.text(9.4, 11.2, "N", color="white", fontsize=8.0, ha="center", va="bottom", fontweight="bold")
    ax.annotate("", xy=(12.0, 8.2), xytext=(9.4, 8.2), arrowprops=dict(arrowstyle="->", color="white", lw=1.4))
    ax.text(12.2, 8.2, "E", color="white", fontsize=8.0, ha="right", va="center", fontweight="bold")
    ax.set_title(title, color="white", fontsize=8.2, pad=4, fontweight="bold")
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_edgecolor("#334155")
    fig.patch.set_facecolor("#0f172a")
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", pad_inches=0.06, facecolor="#0f172a")
    plt.close(fig)
    buf.seek(0)
    im = Image.open(buf).convert("RGB")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path, format="WEBP", quality=84, method=6)


def main() -> None:
    print("1/7 Fetching Gaia DR4 CDN tables + VariEpochFlags + field stars...", flush=True)
    gs = fetch_gaia_cdn_rows("GaiaSource", [TARGET_SID, COMP1_SID, COMP2_SID])
    asa = fetch_gaia_cdn_rows("All-source/AllSourceAstrometry", [TARGET_SID])
    vs = fetch_gaia_cdn_rows("Variability/VariSummary", [TARGET_SID])
    vc = fetch_gaia_cdn_rows("Variability/VariClassifierResult", [TARGET_SID])
    vr = fetch_gaia_cdn_rows("Variability/VariRotationModulation", [TARGET_SID])
    vef = fetch_gaia_cdn_rows("Variability/VariEpochFlags", [TARGET_SID])
    apxp = fetch_gaia_cdn_rows("Astrophysical_parameters/ApXp", [TARGET_SID])
    apcls = fetch_gaia_cdn_rows("Astrophysical_parameters/ApClass", [TARGET_SID])
    field_stars = fetch_gaia_field_stars(radius_arcsec=120.0)
    ep_both = fetch_gaia_cdn_rows(
        "Photometry/EpochPhotometry",
        [TARGET_SID, COMP1_SID],
        columns=[
            "source_id", "transit_id", "g_obs_time", "g_mag", "g_flux_over_error",
            "bp_mag", "rp_mag", "g_n_obs", "phot_ccd_proc_flags",
        ],
    )

    t_gs = gs[gs["source_id"] == TARGET_SID].iloc[0]
    t_asa = asa.iloc[0]
    t_vs = vs.iloc[0]
    t_vc = vc.iloc[0]
    t_vr = vr.iloc[0]
    t_ap = apxp.iloc[0]
    t_cls = apcls.iloc[0]

    plx_raw = float(t_asa["parallax"])
    plx_err = float(t_asa["parallax_error"])
    plx_bias = float(t_asa["tentative_parallax_bias"])
    plx_corr = plx_raw - plx_bias
    dist_pc = 1000.0 / plx_corr
    dist_lo_pc = 1000.0 / (plx_corr + plx_err)
    dist_hi_pc = 1000.0 / (plx_corr - plx_err)
    z_pc = dist_pc * math.sin(math.radians(float(t_asa["b"])))
    v_tan_kms = 4.74047 * math.hypot(float(t_asa["pmra"]), float(t_asa["pmdec"])) * (dist_pc / 1000.0)

    # Target EpochPhotometry joined with VariEpochFlags on transit_id
    ep_t = ep_both[ep_both["source_id"] == TARGET_SID].sort_values("g_obs_time").copy()
    if len(vef):
        ep_t = ep_t.merge(vef[["transit_id", "bp_used", "rp_used"]], on="transit_id", how="left")
    else:
        ep_t["bp_used"] = False
        ep_t["rp_used"] = False
    # Gaia phot_ccd_proc_flags array: index 0=SM, 1..9=AF1..AF9
    ep_t["n_af_bit2"] = ep_t["phot_ccd_proc_flags"].map(lambda v: sum(1 for x in list(v)[1:10] if int(x) & 2))
    ep_t["n_af_flag128"] = ep_t["phot_ccd_proc_flags"].map(lambda v: sum(1 for x in list(v)[1:10] if int(x) & 128))
    ep_t["af_clean"] = ep_t["n_af_bit2"] == 0
    ep_t["mjd"] = 55197.0 + ep_t["g_obs_time"]
    ep_t["year"] = ep_t["mjd"].map(mjd_to_year)
    ep_t["iso_date"] = ep_t["mjd"].map(mjd_to_iso_date)
    ep_t["doy"] = (ep_t["mjd"] - 56658.0) % 365.25
    ep_t["bprp"] = ep_t["bp_mag"] - ep_t["rp_mag"]

    g_floor = float(ep_t[ep_t["g_mag"] < 16.52]["g_mag"].median())
    bp_floor = float(ep_t[(ep_t["g_mag"] < 16.52) & (ep_t["bp_used"] == True)]["bp_mag"].median())
    rp_floor = float(ep_t[(ep_t["g_mag"] < 16.52) & (ep_t["rp_used"] == True)]["rp_mag"].median())
    bprp_floor = bp_floor - rp_floor
    ep_t["dg"] = ep_t["g_mag"] - g_floor
    ep_t["pct_light"] = 100.0 * (10.0 ** (-0.4 * ep_t["dg"]))
    ep_t["dbprp"] = ep_t["bprp"] - bprp_floor

    ep_ok = ep_t[ep_t["af_clean"] & np.isfinite(ep_t["g_mag"])].copy()
    r_peak1 = ep_ok.loc[ep_ok["g_mag"].idxmax()]
    ev2_gaia = ep_ok[ep_ok["mjd"].between(58150, 58180)]
    ev16_gaia = ep_ok[ep_ok["mjd"].between(57670, 57700)]

    # Check bp_used & rp_used on dip transits (dg > 0.3) and flag 128 counts
    dip_all = ep_t[ep_t["dg"] > 0.3]
    quiet_all = ep_t[ep_t["dg"] <= 0.3]
    # Exclude unphysical BP-brighter-than-G outlier (MJD 58161.61, bp=17.20 vs g=18.03) when summarizing usable dip color
    dip_usable_col = dip_all[(dip_all["bp_used"] == True) & (dip_all["rp_used"] == True) & (dip_all["bp_mag"] >= dip_all["g_mag"] - 0.2)]
    ep_t["cal_month"] = ep_t["iso_date"].map(lambda s: int(s[5:7]))
    quiet_feb_may = ep_t[(ep_t["g_mag"] < 16.52) & (ep_t["cal_month"].isin([2, 3, 4, 5]))]
    dip_frac_all = float((ep_t["dg"] > 0.15).mean())

    ep_c1 = ep_both[ep_both["source_id"] == COMP1_SID].copy()
    ep_c1 = ep_c1[np.isfinite(ep_c1["g_mag"])]

    print("2/7 Auditing CTIO 4m DECam (LS DR11 g/r/z stamps with WCS verification)...", flush=True)
    tgz_url = f"https://www.legacysurvey.org/viewer/exposures-tgz/?ra={RA_DEG}&dec={DEC_DEG}&size=120&layer=ls-dr11"
    r_tgz = http_get(tgz_url, timeout=90.0)
    tf = tarfile.open(fileobj=io.BytesIO(r_tgz.content), mode="r:gz")
    mem_map = {pathlib.Path(m.name).name: m for m in tf.getmembers() if m.isfile() and m.name.endswith(".fits")}

    decam_ls_rows: list[dict[str, Any]] = []
    wcs_audit_rows: list[dict[str, Any]] = []
    cutout_cache: dict[int, tuple[np.ndarray, fits.Header, float]] = {}
    for fname in sorted(k for k in mem_map if k.endswith("_ooi_.fits")):
        dq_name = fname.replace("_ooi_.fits", "_ood_.fits")
        iv_name = fname.replace("_ooi_.fits", "_oow_.fits")
        raw_img = tf.extractfile(mem_map[fname]).read()
        with fits.open(io.BytesIO(raw_img)) as hdul:
            h0 = hdul[0].header
            h = hdul[0] if hdul[0].data is not None else hdul[1]
            img = h.data.astype(float)
            hdr = h.header
        dq = fits.getdata(io.BytesIO(tf.extractfile(mem_map[dq_name]).read())) if dq_name in mem_map else np.zeros_like(img, dtype=int)
        iv = fits.getdata(io.BytesIO(tf.extractfile(mem_map[iv_name]).read())).astype(float) if iv_name in mem_map else np.ones_like(img, dtype=float)
        w = WCS(hdr)
        expnum = int(re.search(r"decam-(\d+)-", fname).group(1))
        dx, dy, n_wcs = check_wcs_shift(img, w, field_stars, max_shift=20)
        wcs_ok = (abs(dx) <= 2) and (abs(dy) <= 2) and (n_wcs >= 3)
        wcs_audit_rows.append({"expnum": expnum, "shape": list(img.shape), "dx": dx, "dy": dy, "n_stars": n_wcs, "wcs_ok": wcs_ok})
        if not wcs_ok:
            continue

        H, W = img.shape
        def ap(r_a: float, d_a: float) -> tuple[float, float, int, float]:
            x, y = w.world_to_pixel_values(r_a, d_a)
            if not (7 <= x < W - 7 and 7 <= y < H - 7):
                return np.nan, np.nan, -1, np.nan
            yy, xx = np.ogrid[:H, :W]
            rr = np.hypot(xx - x, yy - y)
            ann = (rr >= 10.0) & (rr <= 15.0) & np.isfinite(img) & (iv > 0)
            bg = float(np.median(img[ann])) if ann.any() else 0.0
            ap_m = (rr <= 6.0) & np.isfinite(img)
            flx = float(np.sum(img[ap_m] - bg))
            var = float(np.sum(np.where(iv[ap_m] > 0, 1.0 / np.maximum(iv[ap_m], 1e-12), 0.0)))
            pk = float(np.max(img[rr <= 3.5] - bg))
            return flx, float(math.sqrt(max(var, 1e-12))), int(np.max(dq[rr <= 4.0])), pk

        ft, et, dqt, _ = ap(RA_DEG, DEC_DEG)
        f1, e1, dq1, pk1 = ap(COMP1_RA, COMP1_DEC)
        f2, e2, dq2, _ = ap(COMP2_RA, COMP2_DEC)
        if not (np.isfinite(ft) and np.isfinite(f1) and f1 > 5000.0 and dqt == 0 and dq1 == 0):
            continue
        mjd = float(h0.get("MJD-OBS", hdr.get("MJD-OBS", np.nan)))
        flt = str(h0.get("FILTER", "?")).split()[0]
        dm_t1 = -2.5 * math.log10(ft / f1)
        dm_t1_phot_err = 1.0857 * math.hypot(et / ft, e1 / f1)
        dm_21 = -2.5 * math.log10(f2 / f1) if (np.isfinite(f2) and f2 > 0) else np.nan
        decam_ls_rows.append({
            "expnum": expnum, "iso_date": mjd_to_iso_date(mjd), "mjd": mjd, "year": mjd_to_year(mjd),
            "filter": flt, "t_minus_c1": dm_t1, "phot_err": dm_t1_phot_err,
            "c2_minus_c1": dm_21, "dqt": dqt, "dq1": dq1, "dq2": dq2, "wcs_dx": dx, "wcs_dy": dy,
        })
        if expnum in (976282, 1034334, 1111753):
            cutout_cache[expnum] = (img, hdr, pk1)

    df_decam_ls = pd.DataFrame(decam_ls_rows).sort_values("mjd").reset_index(drop=True)
    # Realistic total error: combine photon error with empirical per-filter control scatter (C2-C1 RMS, floor 0.015 mag) & baseline error
    ctrl_sys = {}
    for flt, sub in df_decam_ls.groupby("filter"):
        s = float(sub["c2_minus_c1"].std()) if len(sub) >= 2 else 0.02
        ctrl_sys[flt] = max(s, 0.015)
    ls_base = df_decam_ls.groupby("filter")["t_minus_c1"].min().to_dict()
    df_decam_ls["delta_mag"] = [float(r["t_minus_c1"] - ls_base[r["filter"]]) for _, r in df_decam_ls.iterrows()]
    # Realistic error on delta_mag = sqrt(phot_err^2 + 2 * ctrl_sys^2) (epoch + baseline systematics)
    df_decam_ls["total_err"] = [
        round(float(math.hypot(r["phot_err"], math.sqrt(2.0) * ctrl_sys[r["filter"]])), 3) if r["delta_mag"] > 0 else round(ctrl_sys[r["filter"]], 3)
        for _, r in df_decam_ls.iterrows()
    ]
    df_decam_ls["pct_light"] = 100.0 * (10.0 ** (-0.4 * df_decam_ls["delta_mag"]))

    print("3/7 Fetching full-CCD DECam i-band (2019-2022) HDUs from NOIRLab Archive...", flush=True)
    r_vo = http_get(NOIRLAB_VOHDU, params={"POS": f"{RA_DEG},{DEC_DEG}", "SIZE": "0.002", "INSTRUMENT": "decam"}, timeout=35.0)
    root_vo = ET.fromstring(r_vo.text)
    vo_fields = [f.attrib.get("name", "") for f in root_vo.iter() if f.tag.endswith("FIELD")]
    vo_rows = [[td.text for td in tr if td.tag.endswith("TD")] for tr in root_vo.iter() if tr.tag.endswith("TR")]
    df_vo = pd.DataFrame(vo_rows, columns=vo_fields)
    ooi_vo = df_vo[df_vo["archive_filename"].str.contains("_ooi_") & (~df_vo["archive_filename"].str.contains("_ls11"))].copy()
    ooi_vo["basename"] = ooi_vo["archive_filename"].map(lambda s: str(s).split("/")[-1])

    # Measure key public DECam i-band exposures (2019-10-08, 2020-10-26, 2021-03-04, 03-14, 05-04, 07-16, 09-19, 2022-08-06)
    wanted_basenames = [
        "c4d_191008_235141_ooi_i_v1.fits.fz",
        "c4d_201026_002030_ooi_i_v1.fits.fz",
        "c4d_210304_090206_ooi_i_v1.fits.fz",
        "c4d_210314_093314_ooi_i_v1.fits.fz",
        "c4d_210504_083130_ooi_i_v1.fits.fz",
        "c4d_210716_233343_ooi_i_v1.fits.fz",
        "c4d_210919_020132_ooi_i_v1.fits.fz",
        "c4d_220806_030414_ooi_i_v1.fits.fz",
    ]
    decam_arch_rows: list[dict[str, Any]] = []
    for bn in wanted_basenames:
        sub_vo = ooi_vo[ooi_vo["basename"] == bn]
        if not len(sub_vo):
            continue
        url_hdu = str(sub_vo["url"].iloc[0])
        # NOIRLab vohdu returns 0-based HDU index while retrieve/?hdus=0,k expects 1-based HDU index (+1)
        m_h = re.search(r"hdus=0,(\d+)$", url_hdu)
        cand_urls = [url_hdu[:-len(m_h.group(1))] + str(int(m_h.group(1)) + 1), url_hdu] if m_h else [url_hdu]
        for u_try in cand_urls:
            raw_h = http_get(u_try, timeout=90.0).content
            with fits.open(io.BytesIO(raw_h)) as hdul:
                h0 = hdul[0].header
                hd = hdul[1].header
                data_full = hdul[1].data
                w = WCS(hd)
                xt, yt = [float(v) for v in w.world_to_pixel_values(RA_DEG, DEC_DEG)]
                NY, NX = data_full.shape
                if not (0 <= xt < NX and 0 <= yt < NY):
                    continue
                edge = min(xt, yt, NX - 1 - xt, NY - 1 - yt)
                x0, x1 = int(max(0, xt - 140)), int(min(NX, xt + 141))
                y0, y1 = int(max(0, yt - 140)), int(min(NY, yt + 141))
                cut = data_full[y0:y1, x0:x1].astype(float)
                w_sub = w.slice((slice(y0, y1), slice(x0, x1)))
                dx, dy, n_wcs = check_wcs_shift(cut, w_sub, field_stars, max_shift=15)
                fwhm = float(hd.get("FWHM", 4.0))
                r_ap = max(3.5, 1.2 * fwhm)
                Hc, Wc = cut.shape
                yy, xx = np.mgrid[:Hc, :Wc]
                def ap_hdu(r_a: float, d_a: float) -> float:
                    x, y = [float(v) for v in w_sub.world_to_pixel_values(r_a, d_a)]
                    x += dx
                    y += dy
                    if not (10 <= x < Wc - 10 and 10 <= y < Hc - 10):
                        return np.nan
                    rr = np.hypot(xx - x, yy - y)
                    ann = cut[(rr >= 12.0) & (rr <= 20.0)]
                    ann = ann[np.isfinite(ann)]
                    for _ in range(3):
                        m0 = np.median(ann)
                        s0 = 1.4826 * np.median(np.abs(ann - m0))
                        ann = ann[np.abs(ann - m0) < 3.0 * s0]
                    bg = float(np.median(ann))
                    return float(np.sum(cut[rr <= r_ap] - bg))
                ft = ap_hdu(RA_DEG, DEC_DEG)
                f1 = ap_hdu(COMP1_RA, COMP1_DEC)
                f2 = ap_hdu(COMP2_RA, COMP2_DEC)
                mjd = float(h0.get("MJD-OBS", np.nan))
                flt = str(h0.get("FILTER", "?")).split()[0]
                dm_t1 = -2.5 * math.log10(ft / f1) if (ft > 0 and f1 > 0) else np.nan
                dm_21 = -2.5 * math.log10(f2 / f1) if (f2 > 0 and f1 > 0) else np.nan
                decam_arch_rows.append({
                    "basename": bn, "iso_date": mjd_to_iso_date(mjd), "mjd": round(mjd, 4),
                    "year": round(mjd_to_year(mjd), 4), "filter": flt, "fwhm_px": round(fwhm, 2),
                    "edge_px": round(edge, 1), "wcs_dx": dx, "wcs_dy": dy,
                    "t_minus_c1": round(dm_t1, 4), "c2_minus_c1": round(dm_21, 4),
                })
                break

    df_decam_arch = pd.DataFrame(decam_arch_rows).sort_values("mjd").reset_index(drop=True)
    # i-band baseline = median of quiet 2019-10-08, 2020-10-26, 2022-08-06 epochs
    i_sub = df_decam_arch[df_decam_arch["filter"] == "i"].copy()
    i_quiet = i_sub[i_sub["iso_date"].isin(["2019-10-08", "2020-10-26", "2022-08-06"])]
    i_base = float(i_quiet["t_minus_c1"].median())
    i_base_rms = max(float(i_quiet["t_minus_c1"].std()), float(i_sub["c2_minus_c1"].std()), 0.02)
    df_decam_i = i_sub.copy()
    df_decam_i["delta_mag"] = (df_decam_i["t_minus_c1"] - i_base).round(3)
    df_decam_i["total_err"] = round(float(math.sqrt(2.0) * i_base_rms), 3)
    df_decam_i["pct_light"] = (100.0 * (10.0 ** (-0.4 * df_decam_i["delta_mag"]))).round(2)

    # Check 2026-11-15 r-band vs 2023-06-17 r-band baseline (ls_base['r'])
    r_2026 = df_decam_arch[df_decam_arch["filter"] == "r"].copy()
    if len(r_2026):
        r_2026["delta_mag"] = (r_2026["t_minus_c1"] - ls_base["r"]).round(3)
        r_2026["pct_light"] = (100.0 * (10.0 ** (-0.4 * r_2026["delta_mag"]))).round(2)

    # Render the 3 matched DQ=0 DECam WebP cutouts with PROGRAMMATICALLY COMPUTED labels!
    ls_by_exp = {int(r["expnum"]): r for _, r in df_decam_ls.iterrows()}
    cutout_labels: dict[str, str] = {}
    for expn, out_fn, is_base in [
        (976282, "decam_g_blackout_20210323.webp", False),
        (1034334, "decam_z_blackout_20210918.webp", False),
        (1111753, "decam_g_recovered_20220702.webp", True),
    ]:
        row_e = ls_by_exp[expn]
        if is_base:
            ttl = f"DECam {row_e['filter']} · {row_e['iso_date']} · baseline epoch (DQ=0)"
            lbl = f"DECam {row_e['filter']} · {row_e['iso_date']} Baseline epoch (DQ=0)"
        else:
            ttl = f"DECam {row_e['filter']} · {row_e['iso_date']} · Δ={row_e['delta_mag']:+.2f}±{row_e['total_err']:.2f}m (DQ=0)"
            lbl = f"DECam {row_e['filter']} · {row_e['iso_date']} Blackout (Δ{row_e['filter']} +{row_e['delta_mag']:.2f}±{row_e['total_err']:.2f} mag, {row_e['pct_light']:.1f}% light, DQ=0)"
        cutout_labels[out_fn] = lbl
        img_c, hdr_c, pk1_c = cutout_cache[expn]
        render_decam_cutout_webp(img_c, hdr_c, ASSETS_DIR / out_fn, ttl, pk1_c)

    print("4/7 Fetching SkyMapper DR4 TAP + raw i-band FITS & mask audit...", flush=True)
    dp_sm = skymapper_csv(
        f"""SELECT p.object_id, p.image_id, i.date, p.filter, p.mag_psf, p.e_mag_psf, p.flags, p.nimaflags, p.imaflags, p.fwhm
            FROM dr4.photometry AS p JOIN dr4.images AS i ON i.image_id = p.image_id
            WHERE p.object_id IN ({SM_TARGET_OID}, {SM_COMP1_OID})
              AND p.filter IN ('g','r','i','z') AND p.nimaflags = 0 AND p.flags <= 3"""
    )
    ts_sm = dp_sm[dp_sm["object_id"] == SM_TARGET_OID].copy()
    cs_sm = dp_sm[dp_sm["object_id"] == SM_COMP1_OID][["image_id", "mag_psf", "e_mag_psf", "flags"]].rename(
        columns={"mag_psf": "cmag", "e_mag_psf": "cerr", "flags": "cflags"}
    )
    sm = ts_sm.merge(cs_sm, on="image_id", how="inner").sort_values("date").copy()
    sm["diff"] = sm["mag_psf"] - sm["cmag"]
    sm["diff_err"] = np.hypot(sm["e_mag_psf"], sm["cerr"])
    quiet_sm = (
        sm["date"].between(56870, 56890) | sm["date"].between(57470, 57500)
        | sm["date"].between(57960, 57990) | sm["date"].between(58580, 58780)
        | sm["date"].between(59080, 59120)
    )
    sm_base = sm[quiet_sm].groupby("filter")["diff"].median().to_dict()
    # Realistic baseline systematic error per filter (half-spread / std across quiet baseline epochs!)
    sm_base_err = {}
    for flt, sub_q in sm[quiet_sm].groupby("filter"):
        vals = sub_q["diff"].to_numpy()
        sm_base_err[flt] = float(max(np.std(vals, ddof=1) if len(vals) >= 2 else 0.03, 0.025))
    sm["delta_mag"] = [float(r["diff"] - sm_base[r["filter"]]) for _, r in sm.iterrows()]
    sm["total_err"] = [float(math.hypot(r["diff_err"], sm_base_err[r["filter"]])) for _, r in sm.iterrows()]
    sm["pct_light"] = 100.0 * (10.0 ** (-0.4 * sm["delta_mag"]))
    sm["year"] = sm["date"].map(mjd_to_year)
    sm["iso_date"] = sm["date"].map(mjd_to_iso_date)

    # Raw SkyMapper i-band FITS audit (explicitly preserving catalog flags & FWHM!)
    r_siap = http_get(SKYMAPPER_SIAP, params={"POS": f"{RA_DEG},{DEC_DEG}", "SIZE": "0.012", "BAND": "i", "FORMAT": "image/fits", "RESPONSEFORMAT": "CSV"})
    df_siap = pd.read_csv(io.StringIO(r_siap.text))
    sm_fits_audit: list[dict[str, Any]] = []
    for lbl, mjd_lo, mjd_hi in [("quiet_2019", 58580, 58600), ("dip2_2018", 58285, 58292), ("dip3_2021", 59440, 59460)]:
        row_s = sm[(sm["filter"] == "i") & sm["date"].between(mjd_lo, mjd_hi)].iloc[0]
        iid = str(int(row_s["image_id"]))
        match = df_siap[df_siap["image_name"].astype(str).str.contains(iid)].iloc[0]
        with fits.open(io.BytesIO(http_get(match["get_fits"]).content)) as h_im, fits.open(io.BytesIO(http_get(match["get_mask"]).content)) as h_mk:
            im_s = h_im[0].data.astype(float)
            mk_s = h_mk[0].data
            ws = WCS(h_im[0].header)
            tx, ty = ws.world_to_pixel_values(RA_DEG, DEC_DEG)
            cx, cy = ws.world_to_pixel_values(COMP1_RA, COMP1_DEC)
            yy, xx = np.ogrid[:im_s.shape[0], :im_s.shape[1]]
            def sap(x: float, y: float) -> tuple[float, int]:
                rr = np.hypot(xx - x, yy - y)
                bg_s = float(np.median(im_s[(rr >= 7.0) & (rr <= 12.0)]))
                return float(np.sum(im_s[rr <= 4.0] - bg_s)), int(np.max(mk_s[rr <= 4.0]))
            ft_s, mt_s = sap(tx, ty)
            fc_s, mc_s = sap(cx, cy)
            sm_fits_audit.append({
                "label": lbl, "image_id": iid, "iso_date": str(row_s["iso_date"]), "mjd": round(float(row_s["date"]), 2),
                "catalog_flags": int(row_s["flags"]), "fwhm_arcsec": round(float(row_s["fwhm"]) * 0.5, 2),
                "target_mask_max": mt_s, "comp_mask_max": mc_s,
                "catalog_delta_mag": round(float(row_s["delta_mag"]), 3),
                "catalog_total_err": round(float(row_s["total_err"]), 3),
            })

    print("5/7 Fetching ESO VISTA VHS DR5 (J), 2MASS, CatWISE2020 (IRSA nb), Gaia DR3 (VizieR), & NSC DR2 VR...", flush=True)
    tm_v = vizier_tsv("II/246/out", 12.0)
    tm_v["_r"] = pd.to_numeric(tm_v["_r"])
    tm_v = tm_v.sort_values("_r")
    tm_t = {
        "j_m": float(tm_v["Jmag"].iloc[0]), "j_cmsig": float(tm_v["Jcmsig"].iloc[0]),
        "h_m": float(tm_v["Hmag"].iloc[0]), "k_m": float(tm_v["Kmag"].iloc[0]), "k_cmsig": float(tm_v["Kcmsig"].iloc[0]),
    }
    tm_c = {"j_m": float(tm_v["Jmag"].iloc[1]), "k_m": float(tm_v["Kmag"].iloc[1])}

    vhs_v = vizier_tsv("II/367/vhs_dr5", 12.0)
    vhs_t_row = vhs_v[vhs_v["SrcID"].str.strip() == "472820737474"].iloc[0]
    vhs_t = {
        "jmjd": float(vhs_t_row["JMJD"]), "japermag3": float(vhs_t_row["Jap3"]),
        "japermag3err": float(vhs_t_row["e_Jap3"]), "jerrbits": int(float(vhs_t_row.get("Jebit", 0) or 0)),
    }
    vhs_c_sub = vhs_v[vhs_v["SrcID"].str.strip() == "472820737134"]
    if len(vhs_c_sub):
        vhs_c = {"japermag3": float(vhs_c_sub["Jap3"].iloc[0]), "ksapermag3": float(vhs_c_sub["Ksap3"].iloc[0])}
    else:
        vhs_c_v = vizier_tsv("II/367/vhs_dr5", 15.0)
        vhs_c_row = vhs_c_v[vhs_c_v["SrcID"].str.strip() == "472820737134"].iloc[0]
        vhs_c = {"japermag3": float(vhs_c_row["Jap3"]), "ksapermag3": float(vhs_c_row["Ksap3"])}

    cw = irsa_csv(
        f"SELECT source_id, w1mpro, w1sigmpro, w2mpro, w2sigmpro, nb FROM catwise_2020 "
        f"WHERE ra BETWEEN {RA_DEG-0.0015:.6f} AND {RA_DEG+0.0015:.6f} AND dec BETWEEN {DEC_DEG-0.0015:.6f} AND {DEC_DEG+0.0015:.6f}"
    ).iloc[0]

    g3_v = vizier_tsv("I/355/gaiadr3", 5.0)
    g3_t = g3_v[g3_v["Source"].str.strip() == str(TARGET_SID)].iloc[0]
    dr3 = {
        "phot_variable_flag": str(g3_t["VarFlag"]).strip(),
        "logg_gspphot": float(g3_t["logg"]),
        "mh_gspphot": float(g3_t["[Fe/H]"]),
        "distance_gspphot": float(g3_t["Dist"]),
    }

    # Optional NOIRLab NSC DR2 VR-band query (2014 baseline vs 2015-09-01 tail) — gracefully handles temporary TAP outages
    try:
        nsc = noirlab_csv("SELECT mjd, filter, mag_auto, magerr_auto, flags FROM nsc_dr2.meas WHERE objectid = '161934_211' ORDER BY mjd", timeout=20.0)
    except Exception as exc:
        print(f"  Note: NOIRLab TAP nsc_dr2 unavailable ({exc}); skipping optional VR catalog check.", flush=True)
        nsc = pd.DataFrame(columns=["mjd", "filter", "mag_auto", "magerr_auto", "flags"])

    print("6/7 Fetching ASAS-SN Sky Patrol V3 (2014-2026 V & g blended 8\"-aperture flux + C1 leak fit)...", flush=True)
    as_t = pd.read_csv(io.StringIO(http_get(f"https://asassn-v3.ifa.hawaii.edu/v3/stars/{ASASSN_TARGET_ID}/lc?format=csv", timeout=60.0).text), comment="#")
    as_c = pd.read_csv(io.StringIO(http_get(f"https://asassn-v3.ifa.hawaii.edu/v3/stars/{ASASSN_COMP1_ID}/lc?format=csv", timeout=60.0).text), comment="#")

    def clean_as(df: pd.DataFrame) -> pd.DataFrame:
        d = df[(df["quality"] == 0) & np.isfinite(df["flux"]) & (df["flux_err"] > 0) & (df["flux_err"] < 0.25)].copy()
        d["mjd"] = d["bjd"] - 2400000.5
        d["year"] = d["mjd"].map(mjd_to_year)
        return d

    atc = clean_as(as_t)
    acc = clean_as(as_c)
    tv = atc[atc["band"] == "V"].copy()
    tg = atc[atc["band"] == "g"].copy()
    v_base = float(tv[tv["year"].between(2014.3, 2014.9)]["flux"].median())
    g_base = float(tg[tg["year"].between(2019.2, 2019.8) | tg["year"].between(2023.2, 2024.9)]["flux"].median())

    def bin_as(df_b: pd.DataFrame, base_flx: float) -> pd.DataFrame:
        d = df_b.copy()
        d["b30"] = (d["mjd"] / 30.0).round() * 30.0
        g = d.groupby("b30").agg(
            mjd=("mjd", "median"), n=("flux", "size"), flux=("flux", "median"),
            err=("flux_err", lambda x: float(np.median(x) / math.sqrt(len(x)))),
        ).reset_index(drop=True)
        g = g[g["n"] >= 5].copy()
        g["year"] = g["mjd"].map(mjd_to_year)
        g["iso_date"] = g["mjd"].map(mjd_to_iso_date)
        g["pct_blended"] = 100.0 * g["flux"] / base_flx
        return g

    as_v_b30 = bin_as(tv, v_base)
    as_g_b30 = bin_as(tg, g_base)
    as_span_yr = float((atc["mjd"].max() - atc["mjd"].min()) / 365.25)
    as_last_date = mjd_to_iso_date(float(atc["mjd"].max()))

    # Linear leak fit: C1_ap = a0 + b * T_ap on 30-day binned same-image g-band pairs!
    cg = acc[acc["band"] == "g"]
    m_as = tg[["image_num", "camera", "field", "mjd", "year", "flux"]].merge(
        cg[["image_num", "camera", "field", "flux"]].rename(columns={"flux": "cflux"}),
        on=["image_num", "camera", "field"], how="inner",
    )
    m_as["b30"] = (m_as["mjd"] // 30).astype(int)
    bb = m_as.groupby("b30").agg(n=("flux", "size"), T=("flux", "mean"), C=("cflux", "mean")).reset_index()
    bb = bb[bb["n"] >= 20]
    A = np.vstack([np.ones(len(bb)), bb["T"].to_numpy()]).T
    a0_leak, b_leak = [float(x) for x in np.linalg.lstsq(A, bb["C"].to_numpy(), rcond=None)[0]]
    leak_rms = float((bb["C"].to_numpy() - (a0_leak + b_leak * bb["T"].to_numpy())).std())

    # 2024 range & Oct 2026 camera coverage
    g24 = as_g_b30[as_g_b30["year"].between(2024.0, 2025.0)]
    cam_rec_count = 0
    cam_total = 0
    for cam, sub in tg.groupby("camera"):
        if len(sub[sub["year"].between(2024.2, 2024.85)]) >= 5 and len(sub[sub["year"].between(2025.15, 2025.42)]) >= 5:
            cam_total += 1
            if len(sub[sub["year"].between(2026.68, 2026.90)]) >= 3:
                cam_rec_count += 1

    # Programmatic episode catalog (>=6 episodes from 10-day ASAS-SN V3 blended bins < 75%)
    tv_n = tv[["mjd", "flux"]].assign(fn=tv["flux"] / v_base)
    tg_n = tg[["mjd", "flux"]].assign(fn=tg["flux"] / g_base)
    comb_as = pd.concat([tv_n[["mjd", "fn"]], tg_n[["mjd", "fn"]]], ignore_index=True).sort_values("mjd")
    comb_as["b10"] = (comb_as["mjd"] / 10.0).round() * 10.0
    b10 = comb_as.groupby("b10").agg(mjd=("mjd", "median"), n=("fn", "size"), fn=("fn", "median")).reset_index(drop=True)
    b10 = b10[b10["n"] >= 3].copy()
    deep10 = b10[b10["fn"] < 0.65].copy()
    deep10["ev"] = (deep10["mjd"].diff().fillna(0) > 65.0).cumsum()
    episodes: list[dict[str, Any]] = []
    for eid, g_ev in deep10.groupby("ev"):
        if len(g_ev) < 2 and float(g_ev["fn"].min()) > 0.55:
            continue
        m_lo, m_hi = float(g_ev["mjd"].min()), float(g_ev["mjd"].max())
        r_pk = g_ev.loc[g_ev["fn"].idxmin()]
        episodes.append({
            "episode": len(episodes) + 1,
            "first_mjd": round(m_lo, 1),
            "first_date": mjd_to_iso_date(m_lo),
            "last_mjd": round(m_hi, 1),
            "last_date": mjd_to_iso_date(m_hi),
            "min_duration_days": round(m_hi - m_lo, 0),
            "min_blended_pct": round(100.0 * float(r_pk["fn"]), 1),
            "peak_date": mjd_to_iso_date(float(r_pk["mjd"])),
        })

    print("7/7 Running live known-object & Frostbyrne prior-listing checks...", flush=True)
    known: dict[str, Any] = {}
    # Frostbyrne/gaia-dr4-fading-stars commit febfa127 check
    fb_txt = http_get(FROSTBYRNE_CSV, timeout=25.0).text
    fb_df = pd.read_csv(io.StringIO(fb_txt))
    fb_hit = fb_df[fb_df["source_id"].astype(str) == str(TARGET_SID)]
    if len(fb_hit):
        r_fb = fb_hit.iloc[0]
        known["frostbyrne_febfa127"] = {
            "found": True, "tier": str(r_fb["tier"]), "ev_start_mjd": round(float(r_fb["ev_start_mjd"]), 2),
            "ev_end_mjd": round(float(r_fb["ev_end_mjd"]), 2), "ev_depth_mag": round(float(r_fb["ev_depth"]), 3),
            "n_events": int(r_fb["n_events"]), "ztf_confirm": bool(r_fb["ztf_confirm"]),
        }
    else:
        known["frostbyrne_febfa127"] = {"found": False}

    try:
        rs = http_get(
            "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync",
            params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json",
                    "QUERY": f"SELECT main_id, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {RA_DEG}, {DEC_DEG}, 0.00417))=1"},
            timeout=25.0,
        )
        known["simbad_15arcsec_count"] = len(rs.json().get("data", []))
    except Exception as exc:
        known["simbad_15arcsec_count"] = f"error: {exc}"

    for cat, key in [("B/vsx/vsx", "vsx_15arcsec_count"), ("II/366/catalog", "asassn_var_15arcsec_count")]:
        try:
            rv = http_get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", params={"-source": cat, "-c": f"{RA_DEG:.6f} {DEC_DEG:+.6f}", "-c.rs": "15", "-out.max": "5"}, timeout=20.0)
            lines_v = [ln for ln in rv.text.splitlines() if ln.strip() and not ln.startswith("#")]
            sep_idx = next((i for i, ln in enumerate(lines_v) if set(ln.replace("\t", "").strip()) == {"-"}), None)
            known[key] = len(lines_v[sep_idx + 1 :]) if sep_idx is not None else 0
        except Exception as exc:
            known[key] = f"error: {exc}"

    try:
        ra_x = http_get("https://export.arxiv.org/api/query", params={"search_query": f'all:"{TARGET_SID}"', "max_results": 5}, timeout=25.0)
        known["arxiv_exact_id_count"] = len(ET.fromstring(ra_x.text).findall("{http://www.w3.org/2005/Atom}entry"))
    except Exception as exc:
        known["arxiv_exact_id_count"] = f"error: {exc}"

    # Multi-band dust law numbers (strictly honest + CCM89 reference!)
    sm88 = sm[sm["date"].between(58288, 58289)].set_index("filter")
    dg_sm, eg_sm = float(sm88.loc["g", "delta_mag"]), float(sm88.loc["g", "total_err"])
    dr_sm, er_sm = float(sm88.loc["r", "delta_mag"]), float(sm88.loc["r", "total_err"])
    di_sm, ei_sm = float(sm88.loc["i", "delta_mag"]), float(sm88.loc["i", "total_err"])
    dz_sm, ez_sm = float(sm88.loc["z", "delta_mag"]), float(sm88.loc["z", "total_err"])
    dg_di_ratio = dg_sm / di_sm
    dg_di_err = dg_di_ratio * math.hypot(eg_sm / dg_sm, ei_sm / di_sm)
    g_minus_i_sigma = (dg_sm - di_sm) / math.hypot(eg_sm, ei_sm)

    # DECam Sep 2021 i/z ratio (2021-09-19 i vs 2021-09-18/21 z)
    decam_i_sep21 = float(df_decam_i[df_decam_i["iso_date"] == "2021-09-19"]["delta_mag"].iloc[0])
    decam_z_sep18 = float(ls_by_exp[1034334]["delta_mag"])
    decam_z_sep21 = float(ls_by_exp[1035408]["delta_mag"])
    decam_iz_ratio_18 = decam_i_sep21 / decam_z_sep18
    decam_iz_ratio_mid = decam_i_sep21 / (0.5 * (decam_z_sep18 + decam_z_sep21))

    # VISTA J-band vs 2MASS (dropping Ks because C1 shifted by +0.19!)
    dj_ap3 = float(vhs_t["japermag3"] - tm_t["j_m"])
    dj_err = float(math.hypot(vhs_t["japermag3err"], tm_t["j_cmsig"]))
    dj_c1 = float(vhs_c["japermag3"] - tm_c["j_m"])
    dks_c1 = float(vhs_c["ksapermag3"] - tm_c["k_m"])

    # NSC DR2 VR-band 2015-09-01 vs 2014-06-27 (realistic error ~0.02 mag including baseline systematic!)
    vr_2014 = nsc[(nsc["filter"] == "VR") & nsc["mjd"].between(56830, 56840)]
    vr_2015 = nsc[(nsc["filter"] == "VR") & nsc["mjd"].between(57260, 57270)]
    if len(vr_2014) and len(vr_2015):
        dvr = float(vr_2015["mag_auto"].mean() - vr_2014["mag_auto"].mean())
        dvr_total_err = round(float(math.hypot(0.02, vr_2015["magerr_auto"].mean())), 3)
        nsc_vr_date = mjd_to_iso_date(float(vr_2015["mjd"].mean()))
    else:
        dvr, dvr_total_err, nsc_vr_date = None, None, None

    # Build viewer_data series (all strictly measured real data!)
    gaia_pts = [[round(float(r["year"]), 4), round(float(r["pct_light"]), 2)] for _, r in ep_ok.iterrows()]
    decam_pts = [[round(float(r["year"]), 4), round(float(r["pct_light"]), 2)] for _, r in df_decam_ls.iterrows()]
    decam_pts.extend([[round(float(r["year"]), 4), round(float(r["pct_light"]), 2)] for _, r in df_decam_i.iterrows()])
    if dvr is not None:
        decam_pts.extend([
            [round(mjd_to_year(float(vr_2014["mjd"].mean())), 4), 100.0],
            [round(mjd_to_year(float(vr_2015["mjd"].mean())), 4), round(100.0 * 10 ** (-0.4 * dvr), 2)],
        ])
    decam_pts.sort(key=lambda x: x[0])

    sm_i_clean = sm[sm["filter"] == "i"]
    sm_pts = [[round(float(r["year"]), 4), round(float(r["pct_light"]), 2)] for _, r in sm_i_clean.iterrows()]
    as_g_pts = [[round(float(r["year"]), 4), round(float(r["pct_blended"]), 2)] for _, r in as_g_b30.iterrows()]
    as_v_pts = [[round(float(r["year"]), 4), round(float(r["pct_blended"]), 2)] for _, r in as_v_b30.iterrows()]

    results = {
        "source_id": TARGET_SID,
        "coords": {"ra_deg": round(RA_DEG, 6), "dec_deg": round(DEC_DEG, 6), "l_deg": round(float(t_asa["l"]), 4), "b_deg": round(float(t_asa["b"]), 4)},
        "astrometry": {
            "parallax_raw_mas": round(plx_raw, 4),
            "parallax_error_mas": round(plx_err, 4),
            "tentative_parallax_bias_mas": round(plx_bias, 4),
            "parallax_corrected_mas": round(plx_corr, 4),
            "parallax_corrected_snr": round(plx_corr / plx_err, 2),
            "distance_pc": round(dist_pc, 0),
            "distance_lo_pc": round(dist_lo_pc, 0),
            "distance_hi_pc": round(dist_hi_pc, 0),
            "galactic_z_pc": round(z_pc, 0),
            "v_tan_kms": round(v_tan_kms, 1),
            "ruwe": round(float(t_asa["ruwe"]), 4),
            "astrometric_gof_al": round(float(t_asa["astrometric_gof_al"]), 3),
            "astrometric_excess_noise": round(float(t_asa["astrometric_excess_noise"]), 4),
            "blended_transits": int(t_asa["blended_transits"]),
            "matched_transits": int(t_asa["matched_transits"]),
            "ipd_frac_multi_peak": int(t_asa["ipd_frac_multi_peak"]),
            "ipd_frac_odd_win": int(t_asa["ipd_frac_odd_win"]),
            "ipd_gof_harmonic_amplitude": round(float(t_asa["ipd_gof_harmonic_amplitude"]), 4),
            "quality_flag": int(t_asa["quality_flag"]),
            "spurious_class": int(t_asa["spurious_class"]),
            "duplicated_source": bool(t_asa["duplicated_source"]),
        },
        "host_star": {
            "teff_k": round(float(t_ap["teff_gspphot"]), 0),
            "teff_lo_k": round(float(t_ap["teff_gspphot_lower"]), 0),
            "teff_hi_k": round(float(t_ap["teff_gspphot_upper"]), 0),
            "logg": round(float(t_ap["logg_gspphot"]), 2),
            "mh_dex": round(float(t_ap["mh_gspphot"]), 2),
            "feh_dex": round(float(t_ap["feh_gspphot"]), 2),
            "ag_mag": round(float(t_ap["ag_gspphot"]), 3),
            "av_mag": round(float(t_ap["av_gspphot"]), 3),
            "distance_gspphot_pc": round(float(t_ap["distance_gspphot"]), 0),
            "absmag_g": round(float(t_ap["absmag_g_gspphot"]), 2),
            "radius_rsun": round(float(t_ap["radius_flame"]), 2),
            "mass_msun": round(float(t_ap["mass_flame"]), 2),
            "lum_lsun": round(float(t_ap["lum_flame"]), 2),
            "age_flame_gyr": round(float(t_ap["age_flame"]), 1),
            "age_flame_lo_gyr": round(float(t_ap["age_flame_lower"]), 1),
            "age_flame_hi_gyr": round(float(t_ap["age_flame_upper"]), 1),
            "ew_halpha_pseudo_nm": round(float(t_ap["ew_espels_halpha"]), 3),
            "ew_halpha_err_nm": round(float(t_ap["ew_espels_halpha_uncertainty"]), 3),
            "ew_halpha_prob": round(float(t_ap["ew_espels_halpha_probability"]), 2),
            "classprob_star": round(float(t_cls["classprob_dsc_specmod_star"]), 6),
            "uca_label": str(t_cls["classlabel_uca"]),
            "dip_epoch_fraction": round(dip_frac_all, 2),
            "dr3_phot_variable_flag": str(dr3["phot_variable_flag"]),
            "dr3_logg_gspphot": round(float(dr3["logg_gspphot"]), 2),
            "dr3_mh_gspphot": round(float(dr3["mh_gspphot"]), 2),
            "dr3_distance_gspphot_pc": round(float(dr3["distance_gspphot"]), 0),
            "catwise_w1": round(float(cw["w1mpro"]), 3),
            "catwise_w1_err": round(float(cw["w1sigmpro"]), 3),
            "catwise_w2": round(float(cw["w2mpro"]), 3),
            "catwise_w2_err": round(float(cw["w2sigmpro"]), 3),
            "catwise_w1_minus_w2": round(float(cw["w1mpro"] - cw["w2mpro"]), 3),
            "catwise_nb": int(cw["nb"]),
            "twomass_j": round(float(tm_t["j_m"]), 3),
            "twomass_h": round(float(tm_t["h_m"]), 3),
            "twomass_ks": round(float(tm_t["k_m"]), 3),
            "twomass_j_minus_ks": round(float(tm_t["j_m"] - tm_t["k_m"]), 3),
        },
        "gaia_dr4": {
            "n_total": int(len(ep_t)),
            "n_af_clean": int(len(ep_ok)),
            "time_span_days": round(float(t_vs["time_duration_g_fov"]), 1),
            "time_span_months": round(float(t_vs["time_duration_g_fov"]) / 30.4375, 1),
            "num_selected_gccd": int(t_vs["num_selected_gccd"]),
            "abbe_gccd": round(float(t_vs["abbe_mag_gccd"]), 4),
            "pearson_g_rp": round(float(t_vs["pearson_mag_g_rp"]), 4),
            "g_quiet_floor": round(g_floor, 3),
            "bprp_quiet_floor": round(bprp_floor, 3),
            "event1_peak_mjd": round(float(r_peak1["mjd"]), 2),
            "event1_peak_date": str(r_peak1["iso_date"]),
            "event1_peak_g": round(float(r_peak1["g_mag"]), 3),
            "event1_peak_dg": round(float(r_peak1["dg"]), 3),
            "event1_peak_pct_light": round(float(r_peak1["pct_light"]), 1),
            "event1_peak_bp_used": bool(r_peak1["bp_used"]),
            "event1_peak_rp_used": bool(r_peak1["rp_used"]),
            "event2_peak_mjd": round(float(ev2_gaia["mjd"].median()), 2),
            "event2_peak_date": mjd_to_iso_date(float(ev2_gaia["mjd"].median())),
            "event2_peak_dg": round(float(ev2_gaia["dg"].max()), 3),
            "event2_peak_pct_light": round(float(ev2_gaia["pct_light"].min()), 1),
            "event2016_oct_pct_light": round(float(ev16_gaia["pct_light"].median()), 1) if len(ev16_gaia) else None,
            "usable_dip_dbprp_min": round(float(dip_usable_col["dbprp"].min()), 2) if len(dip_usable_col) else None,
            "usable_dip_dbprp_max": round(float(dip_usable_col["dbprp"].max()), 2) if len(dip_usable_col) else None,
            "n_dip_transits": int(len(dip_all)),
            "n_dip_with_flag128_ge7": int((dip_all["n_af_flag128"] >= 7).sum()),
            "n_quiet_with_any_flag128": int((quiet_all["n_af_flag128"] > 0).sum()),
            "n_quiet_feb_may_transits": int(len(quiet_feb_may)),
            "official_best_class": str(t_gs["phot_variable_best_class"]),
            "official_best_score": round(float(t_gs["phot_variable_score"]), 6),
            "in_vari_eclipsing_binary": bool(t_vs["in_vari_eclipsing_binary"]),
            "in_vari_rotation_modulation": bool(t_vs["in_vari_rotation_modulation"]),
            "rotmod_discarded_outliers": int(t_vr["num_outliers"]),
            "ovr_prob_ecl": round(float(t_vc["prob_ecl"]), 3),
            "ovr_prob_solarlike": round(float(t_vc["prob_solarlike"]), 4),
            "ovr_prob_rcb": round(float(t_vc["prob_rcb"]), 5),
            "ovr_prob_yso": round(float(t_vc["prob_yso"]), 4),
            "comp1_n": int(len(ep_c1)),
            "comp1_g_med": round(float(ep_c1["g_mag"].median()), 4),
            "comp1_g_std": round(float(ep_c1["g_mag"].std()), 4),
            "comp1_g_range": round(float(ep_c1["g_mag"].max() - ep_c1["g_mag"].min()), 4),
        },
        "decam": {
            "n_ls11_wcs_dq0": int(len(df_decam_ls)),
            "wcs_audit_all_ls_stamps": wcs_audit_rows,
            "c2_minus_c1_g_std": round(float(df_decam_ls[df_decam_ls["filter"] == "g"]["c2_minus_c1"].std()), 4),
            "c2_minus_c1_z_std": round(float(df_decam_ls[df_decam_ls["filter"] == "z"]["c2_minus_c1"].std()), 4),
            "nsc_vr_2015_date": nsc_vr_date,
            "nsc_vr_2015_dmag": round(dvr, 3) if dvr is not None else None,
            "nsc_vr_2015_total_err": dvr_total_err,
            "ls11_epochs": [
                {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}
                for r in df_decam_ls[["expnum", "iso_date", "mjd", "filter", "t_minus_c1", "delta_mag", "total_err", "pct_light", "dqt", "dq1", "dq2", "wcs_dx", "wcs_dy"]].to_dict("records")
            ],
            "archive_i_epochs": df_decam_i[["basename", "iso_date", "mjd", "fwhm_px", "wcs_dx", "wcs_dy", "t_minus_c1", "delta_mag", "total_err", "pct_light"]].to_dict("records"),
            "archive_r_2026": r_2026[["basename", "iso_date", "mjd", "fwhm_px", "wcs_dx", "wcs_dy", "t_minus_c1", "delta_mag", "pct_light"]].to_dict("records") if len(r_2026) else [],
            "sep2021_di_over_dz_sep18": round(decam_iz_ratio_18, 2),
            "sep2021_di_over_dz_mid": round(decam_iz_ratio_mid, 2),
            "cutout_labels": cutout_labels,
        },
        "skymapper": {
            "n_clean_diff": int(len(sm)),
            "g_baseline_sys_err": round(sm_base_err["g"], 3),
            "mjd58288_chromatic": {
                "iso_date": "2018-06-19",
                "all_flags_zero": bool((sm88["flags"] == 0).all()),
                "dg": round(dg_sm, 3), "dg_err": round(eg_sm, 3),
                "dr": round(dr_sm, 3), "dr_err": round(er_sm, 3),
                "di": round(di_sm, 3), "di_err": round(ei_sm, 3),
                "dz": round(dz_sm, 3), "dz_err": round(ez_sm, 3),
                "dg_over_di": round(dg_di_ratio, 2),
                "dg_over_di_err": round(dg_di_err, 2),
                "g_minus_i_sigma": round(g_minus_i_sigma, 1),
            },
            "ccm89_reference": {
                "sm_gi_rv31": round(ccm89_a_over_av(0.510, 3.1) / ccm89_a_over_av(0.779, 3.1), 2),
                "sm_gi_rv40": round(ccm89_a_over_av(0.510, 4.0) / ccm89_a_over_av(0.779, 4.0), 2),
                "sm_gi_rv50": round(ccm89_a_over_av(0.510, 5.0) / ccm89_a_over_av(0.779, 5.0), 2),
                "decam_iz_rv31": round(ccm89_a_over_av(0.784, 3.1) / ccm89_a_over_av(0.926, 3.1), 2),
            },
            "raw_fits_audit": sm_fits_audit,
        },
        "vista_vhs": {
            "mjd": round(float(vhs_t["jmjd"]), 2),
            "iso_date": mjd_to_iso_date(float(vhs_t["jmjd"])),
            "j_aper3": round(float(vhs_t["japermag3"]), 3),
            "dj_vs_2mass": round(dj_ap3, 3),
            "dj_err": round(dj_err, 3),
            "j_flux_loss_pct": round(100.0 * (1.0 - 10.0 ** (-0.4 * dj_ap3)), 1),
            "comp1_dj_vs_2mass": round(dj_c1, 3),
            "comp1_dks_vs_2mass": round(dks_c1, 3),
            "jerrbits": int(vhs_t["jerrbits"]),
        },
        "asassn_v3": {
            "n_raw": int(len(as_t)),
            "n_quality0": int(len(atc)),
            "n_q0_v": int(len(tv)),
            "n_q0_g": int(len(tg)),
            "span_years": round(as_span_yr, 2),
            "first_date": mjd_to_iso_date(float(atc["mjd"].min())),
            "last_date": as_last_date,
            "v_baseline_mjy": round(v_base, 3),
            "g_baseline_mjy": round(g_base, 3),
            "c1_leak_intercept_mjy": round(a0_leak, 3),
            "c1_leak_slope": round(b_leak, 3),
            "c1_leak_rms_mjy": round(leak_rms, 3),
            "range_2024_pct_min": round(float(g24["pct_blended"].min()), 1),
            "range_2024_pct_max": round(float(g24["pct_blended"].max()), 1),
            "cameras_total": cam_total,
            "cameras_with_oct2026_recovery": cam_rec_count,
            "episodes_blended_lt70pct": episodes,
            "bin30_min_2015_v": as_v_b30[as_v_b30["year"].between(2015.0, 2015.9)].nsmallest(1, "pct_blended")[["iso_date", "mjd", "n", "pct_blended"]].round(2).to_dict("records")[0],
            "bin30_min_2016_v": as_v_b30[as_v_b30["year"].between(2016.0, 2017.0)].nsmallest(1, "pct_blended")[["iso_date", "mjd", "n", "pct_blended"]].round(2).to_dict("records")[0],
            "bin30_min_2018_g": as_g_b30[as_g_b30["year"].between(2018.0, 2018.9)].nsmallest(1, "pct_blended")[["iso_date", "mjd", "n", "pct_blended"]].round(2).to_dict("records")[0],
            "bin30_min_2021_g": as_g_b30[as_g_b30["year"].between(2021.0, 2021.9)].nsmallest(1, "pct_blended")[["iso_date", "mjd", "n", "pct_blended"]].round(2).to_dict("records")[0],
            "bin30_min_2025_g": as_g_b30[as_g_b30["year"].between(2025.0, 2025.9)].nsmallest(1, "pct_blended")[["iso_date", "mjd", "n", "pct_blended"]].round(2).to_dict("records")[0],
            "bin30_min_2026_g": as_g_b30[as_g_b30["year"].between(2026.0, 2026.6)].nsmallest(1, "pct_blended")[["iso_date", "mjd", "n", "pct_blended"]].round(2).to_dict("records")[0],
            "bin30_rec_2026_g": as_g_b30[as_g_b30["year"] >= 2026.7][["iso_date", "mjd", "n", "pct_blended"]].round(2).to_dict("records"),
        },
        "known_check": known,
        "viewer_series": {
            "gaia_g": gaia_pts,
            "decam": decam_pts,
            "skymapper_i": sm_pts,
            "asassn_g_30d": as_g_pts,
            "asassn_v_30d": as_v_pts,
        },
    }

    out_json = SCRIPT_DIR / "results.json"
    out_json.write_text(json.dumps(results, indent=2) + "\n")
    print(f"DONE! Wrote {out_json} ({out_json.stat().st_size:,} bytes) + 3 WebP cutouts in {ASSETS_DIR}")


if __name__ == "__main__":
    main()
