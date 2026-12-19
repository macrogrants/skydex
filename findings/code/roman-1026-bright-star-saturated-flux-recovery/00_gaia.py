import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import io, json, re, sys, time, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, requests
sys.path.insert(0, "code")
from s3util import ls, get
from scipy.spatial import cKDTree

ROOT = os.getcwd()
OUT = os.path.join(ROOT, "work/muse_1026brightflux")
RES = os.path.join(OUT, "results"); TMP = os.path.join(OUT, "tmpcat")
os.makedirs(RES, exist_ok=True); os.makedirs(TMP, exist_ok=True)
t0 = time.time()
Q = chr(39)
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
HDR = {"User-Agent": "sky-1026brightflux/1.0 public-data research read-only TAP"}


def tap(adql, tries=2):
    err = None
    for a in range(tries):
        try:
            r = requests.post(TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv",
                                             MAXREC="1000000", QUERY=adql), headers=HDR, timeout=300)
            if r.status_code != 200 or r.text.lstrip().startswith("<"):
                raise RuntimeError(r.text[:200])
            return pd.read_csv(io.StringIO(r.text), dtype={"source_id": str})
        except Exception as e:
            err = e; time.sleep(3 * (a + 1))
    raise err


# --- canary: Sirius cone must return rows (sibling precedent) ---
can_msg = ""
try:
    can = tap(f"SELECT TOP 5 source_id,ra,dec,phot_g_mean_mag FROM gaiadr4.gaia_source "
              f"WHERE 1=CONTAINS(POINT({Q}ICRS{Q},ra,dec),CIRCLE({Q}ICRS{Q},101.287,-16.717,0.1))")
    can_msg = f"canary_sirius_rows={len(can)}"
    print(can_msg, flush=True)
    assert len(can) > 0
except Exception as e:
    can_msg = f"FAILED {repr(e)[:200]}"
    print("GAIA_CANARY_FAIL", can_msg, flush=True)
    json.dump(dict(canary=can_msg, gaia_status="NOT_CHECKED"), open(os.path.join(RES, "gaia_status.json"), "w"), indent=1)
    raise SystemExit(2)

# --- science cone: 0.80 deg on the 1026 target, G<20 ---
cols_core = "source_id,ra,dec,pmra,pmdec,ref_epoch,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag"
cols_extra = ",ruwe,phot_variable_flag"
gaia = None
_cache = os.path.join(RES, "gaia_dr4_cone080.csv")
if os.path.exists(_cache):
    gaia = pd.read_csv(_cache, dtype={"source_id": str})
    print(f"gaia cone rows={len(gaia)} (cached)", flush=True)
for extra in (() if gaia is not None else (cols_extra, "")):
    try:
        adql = (f"SELECT {cols_core}{extra} FROM gaiadr4.gaia_source "
                f"WHERE 1=CONTAINS(POINT({Q}ICRS{Q},ra,dec),CIRCLE({Q}ICRS{Q},282.25,38.333335,0.80)) "
                f"AND phot_g_mean_mag < 20.0")
        gaia = tap(adql)
        print(f"gaia cone rows={len(gaia)} extra_cols={'yes' if extra else 'no'}", flush=True)
        break
    except Exception as e:
        print("gaia cone try failed", repr(e)[:200], flush=True)
if gaia is None or len(gaia) == 0:
    json.dump(dict(canary=can_msg, gaia_status="NOT_CHECKED"), open(os.path.join(RES, "gaia_status.json"), "w"), indent=1)
    raise SystemExit(2)
for c in ("ruwe", "phot_variable_flag"):
    if c not in gaia.columns:
        gaia[c] = np.nan
gaia.to_csv(os.path.join(RES, "gaia_dr4_cone080.csv"), index=False)

# --- proper-motion propagation to the 2026-10-23 Roman epoch (2026.81) ---
EPOCH_YR = 2026.81
g = gaia.copy()
for c in ("ra", "dec", "pmra", "pmdec", "ref_epoch", "phot_g_mean_mag", "phot_bp_mean_mag", "phot_rp_mean_mag", "ruwe"):
    g[c] = pd.to_numeric(g[c], errors="coerce")
dt = np.where(np.isfinite(g.ref_epoch.values) & np.isfinite(g.pmra.values), EPOCH_YR - g.ref_epoch.values, 0.0)
g["ra_p"] = g.ra.values + np.where(np.isfinite(g.pmra.values), g.pmra.values, 0.0) * dt / 3.6e6 / np.maximum(np.cos(np.radians(g.dec.values)), 0.2)
g["dec_p"] = g.dec.values + np.where(np.isfinite(g.pmdec.values), g.pmdec.values, 0.0) * dt / 3.6e6
g["bp_rp"] = g.phot_bp_mean_mag.values - g.phot_rp_mean_mag.values

# --- rebuild L4 catalogue rows for this one exposure (delete raw cats after) ---
_, keys = ls("roman/public/1026/L4/")
cat = sorted(k for k, _, _ in keys if re.search(r"/r0102601001001001001_0001_wfi\d+_f146_cat\.parquet$", k))
print("per-exposure cats", len(cat), flush=True)
import pyarrow.parquet as pq
cols = [c for c in ("ra_psf", "dec_psf", "x_psf", "y_psf", "psf_flux", "psf_flux_err",
                    "aper08_flux", "aper16_flux", "sharpness", "image_flags", "warning_flags", "is_extended") ]
_catcache = os.path.join(RES, "catalogue_1026.parquet")
if os.path.exists(_catcache):
    C = pd.read_parquet(_catcache)
    print("catalogue rows (cached)", len(C), flush=True)
    cat = []
rows = []
for k in cat:
    det = int(re.search(r"wfi(\d+)", k).group(1))
    dest = os.path.join(TMP, os.path.basename(k)); get(k, dest)
    avail = pq.ParquetFile(dest).schema_arrow.names
    use = [c for c in cols if c in avail]
    T = pd.read_parquet(dest, columns=use); os.remove(dest)
    for c in cols:
        if c not in T.columns: T[c] = np.nan
    T["det"] = det
    rows.append(T)
    print("det", det, "rows", len(T), "t", round(time.time() - t0, 1), flush=True)
if rows:
    C = pd.concat(rows, ignore_index=True)
    C.to_parquet(os.path.join(RES, "catalogue_1026.parquet"), index=False)
print("catalogue rows", len(C), flush=True)


def unit(ra, dec):
    ra = np.radians(ra); dec = np.radians(dec)
    return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]


# --- Gaia <-> catalogue nearest match (PM-propagated positions) ---
gtree = cKDTree(unit(g.ra_p.values, g.dec_p.values))
_fin = np.isfinite(C.ra_psf.values.astype(float)) & np.isfinite(C.dec_psf.values.astype(float))
_cpos = np.where(_fin)[0]
ctree = cKDTree(unit(C.ra_psf.values.astype(float)[_fin], C.dec_psf.values.astype(float)[_fin]))
# nearest catalogue row for each Gaia source
dang, _sub = ctree.query(unit(g.ra_p.values, g.dec_p.values), k=1)
cidx = _cpos[_sub]
g["cat_sep_arcsec"] = np.degrees(2 * np.arcsin(np.minimum(dang / 2, 1))) * 3600
g["cat_idx"] = cidx
g["cat_det"] = C.det.values[cidx]
g["cat_x"] = C.x_psf.values[cidx]; g["cat_y"] = C.y_psf.values[cidx]
g["cat_psf_flux"] = C.psf_flux.values[cidx]; g["cat_aper08"] = C.aper08_flux.values[cidx]
g["cat_aper16"] = C.aper16_flux.values[cidx]; g["cat_sharp"] = C.sharpness.values[cidx]
g["cat_image_flags"] = C.image_flags.values[cidx]; g["cat_warning"] = C.warning_flags.values[cidx]
g["cat_extended"] = C.is_extended.values[cidx]
# nearest catalogue row for displaced Gaia positions (+60 arcsec Dec): negative control count
dang_d, _ = ctree.query(unit(g.ra_p.values, g.dec_p.values + 60 / 3600), k=1)
gsep_d = np.degrees(2 * np.arcsin(np.minimum(dang_d / 2, 1))) * 3600
disp_bright = int(((g.phot_g_mean_mag.values < 13) & (gsep_d <= 2.0)).sum())
disp_all = int((gsep_d <= 2.0).sum())
# --- Gaia-Gaia nearest-neighbour separations (isolation) ---
dd, ii = gtree.query(unit(g.ra_p.values, g.dec_p.values), k=3)
sep1 = np.degrees(2 * np.arcsin(np.minimum(dd[:, 1] / 2, 1))) * 3600
g["nn1_sep"] = sep1; g["nn1_G"] = g.phot_g_mean_mag.values[ii[:, 1]]
# nearest other source with G < G+3 within 8 arcsec (isolation item 2)
pairs = gtree.query_pairs(2 * np.sin(np.radians(8 / 3600) / 2))
viol = np.zeros(len(g), bool)
for a, b in pairs:
    if g.phot_g_mean_mag.values[b] < g.phot_g_mean_mag.values[a] + 3.0: viol[a] = True
    if g.phot_g_mean_mag.values[a] < g.phot_g_mean_mag.values[b] + 3.0: viol[b] = True
g["iso_viol_8as"] = viol
g["isolated"] = (g.nn1_sep.values >= 2.5) & (~viol)

# --- per-detector quadratic sky->pixel fallback (only used when no catalogue row within 2") ---
# Fit x,y as quadratic in tangent offsets from each detector's catalogue rows; validate in-sample.
poly = {}
for det, sub in C.groupby("det"):
    ra0 = float(np.nanmedian(sub.ra_psf.values.astype(float))); dec0 = float(np.nanmedian(sub.dec_psf.values.astype(float)))
    u = (sub.ra_psf.values.astype(float) - ra0) * np.cos(np.radians(dec0)); v = sub.dec_psf.values.astype(float) - dec0
    A = np.c_[np.ones(len(sub)), u, v, u * u, u * v, v * v]
    sel = (np.isfinite(sub.x_psf.values.astype(float)) & np.isfinite(sub.y_psf.values.astype(float))
           & np.isfinite(sub.ra_psf.values.astype(float)) & np.isfinite(sub.dec_psf.values.astype(float)))
    cx_, *_ = np.linalg.lstsq(A[sel], sub.x_psf.values.astype(float)[sel], rcond=None)
    cy_, *_ = np.linalg.lstsq(A[sel], sub.y_psf.values.astype(float)[sel], rcond=None)
    resx = sub.x_psf.values.astype(float)[sel] - A[sel] @ cx_
    poly[int(det)] = dict(ra0=ra0, dec0=dec0, cx=cx_, cy=cy_, med_abs_resid_px=float(np.median(np.abs(resx))))
    print(f"det {int(det)} poly med|resid| {poly[int(det)]['med_abs_resid_px']:.3f} px", flush=True)


def sky_to_pixel(ra, dec):
    """Return (det, x, y) for the detector whose polynomial puts the point inside [60,4028]^2
    with the smallest distance outside the detector centre region; else (0,nan,nan)."""
    best = None
    for det, p in poly.items():
        u = (ra - p["ra0"]) * np.cos(np.radians(p["dec0"])); v = dec - p["dec0"]
        A = np.array([1, u, v, u * u, u * v, v * v])
        x = float(A @ p["cx"]); y = float(A @ p["cy"])
        if 0 <= x < 4088 and 0 <= y < 4088:
            edge = min(x, y, 4087 - x, 4087 - y)
            if best is None or edge > best[0]:
                best = (edge, det, x, y)
    if best is None: return 0, np.nan, np.nan
    return best[1], best[2], best[3]


g["wcs_det"] = 0; g["wcs_x"] = np.nan; g["wcs_y"] = np.nan
need_wcs = g.cat_sep_arcsec.values > 2.0
for j in np.where(need_wcs & (g.phot_g_mean_mag.values < 16.5))[0]:
    det, x, y = sky_to_pixel(float(g.ra_p.values[j]), float(g.dec_p.values[j]))
    g.at[g.index[j], "wcs_det"] = det; g.at[g.index[j], "wcs_x"] = x; g.at[g.index[j], "wcs_y"] = y

# --- sample definitions (frozen RULES sec.1) ---
G = g.phot_g_mean_mag.values
matched2 = g.cat_sep_arcsec.values <= 2.0
in_fp = matched2 | ((g.wcs_x.values >= 60) & (g.wcs_x.values <= 4028) & (g.wcs_y.values >= 60) & (g.wcs_y.values <= 4028))
g["in_footprint"] = in_fp
g["sample"] = ""
bright = (G < 13.0)
g.loc[bright, "sample"] = "B"
mid = (G >= 13.0) & (G < 16.5)
g.loc[mid, "sample"] = "M"
# provisional controls (DQ gate applied after L2 measurement in 03)
_if = pd.to_numeric(g.cat_image_flags, errors="coerce").values.astype(float)
satbit = np.where(np.isfinite(_if), (_if.astype(np.int64) & 2) > 0, True)
ctrl = ((G >= 16.5) & (G < 19.0) & (g.bp_rp.values >= 0.0) & (g.bp_rp.values <= 2.5)
        & (g.cat_sep_arcsec.values <= 1.5) & (~satbit)
        & (pd.to_numeric(g.cat_warning, errors="coerce").values == 0)
        & (g.cat_x.values > 60) & (g.cat_x.values < 4028) & (g.cat_y.values > 60) & (g.cat_y.values < 4028)
        & g.isolated.values)
if "ruwe" in g.columns:
    r = pd.to_numeric(g.ruwe, errors="coerce").values
    ctrl &= ~(np.isfinite(r) & (r >= 1.4))
if "phot_variable_flag" in g.columns:
    ctrl &= ~(g.phot_variable_flag.astype(str).values == "VARIABLE")
g.loc[ctrl & (g["sample"] == ""), "sample"] = "C"
# deterministic control subsample: <=8 per detector, seed 1026 by source_id order
rng = np.random.default_rng(1026)
sub_idx = []
for det, sub in g[g["sample"] == "C"].groupby("cat_det"):
    ids = sub.index.values.copy(); rng.shuffle(ids)
    sub_idx.extend(ids[:8].tolist())
g["control_subsample"] = False; g.loc[sub_idx, "control_subsample"] = True

g.to_csv(os.path.join(RES, "gaia_matched.csv"), index=False)
info = dict(canary=can_msg, gaia_status="OK", epoch_yr=EPOCH_YR,
            n_gaia_cone=int(len(g)), n_cat_rows=int(len(C)),
            n_B_Glt13_cone=int(bright.sum()), n_B_in_footprint=int((bright & in_fp).sum()),
            n_B_matched2as=int((bright & matched2).sum()),
            n_M_cone=int(mid.sum()), n_M_in_fp=int((mid & in_fp).sum()),
            n_C_provisional=int((g["sample"] == "C").sum()),
            n_C_subsample=int(g.control_subsample.sum()),
            displaced60_bright_matches=int(disp_bright), displaced60_all_matches=int(disp_all),
            bright_no_colour=int((bright & ~np.isfinite(g.bp_rp.values)).sum()),
            bright_not_isolated=int((bright & in_fp & ~g.isolated.values).sum()),
            poly_med_resid_px={str(k): v["med_abs_resid_px"] for k, v in poly.items()},
            elapsed_s=float(time.time() - t0))
json.dump(info, open(os.path.join(RES, "gaia_counts.json"), "w"), indent=1)
print(json.dumps(info, indent=1)[:2500], flush=True)
print("00 DONE", round(time.time() - t0, 1), flush=True)
