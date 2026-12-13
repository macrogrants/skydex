import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings
warnings.simplefilter("ignore")
import numpy as np
import pandas as pd

FIELDS = ["1049", "1062", "1084"]
PRIMARY = {"1049": ("062", "158"), "1062": ("062", "158"), "1084": ("106", "184")}
SECONDARY = {
    "1049": [],
    "1062": [("106", "184"), ("087", "158"), ("106", "158")],
    "1084": [("087", "184"), ("106", "158"), ("129", "184")],
}
BANDS = ["062", "087", "106", "129", "158", "184"]
SRC = "work/muse_faintcounts/cat/sources_dedup_{prog}.parquet"
CACHE = "work/muse_quench/cat/galaxy_{prog}.parquet"


def ab_mag(flux):
    flux = np.asarray(flux, dtype=float)
    return 31.4 - 2.5 * np.log10(np.where(flux > 0, flux, np.nan))


def load_galaxies(prog, use_cache=True):
    """Galaxy sample (frozen faintcounts A1 cut) with per-band kron mags/SN
    and all field colours. Builds and caches a slim parquet on first use."""
    cache = CACHE.format(prog=prog)
    if use_cache and os.path.exists(cache):
        return pd.read_parquet(cache)
    cols = ["ra", "dec", "m158", "sn158", "fl158", "fl158_e", "pf158",
            "r50158", "fwhm158", "kron_psf_ratio"]
    for b in BANDS:
        cols += [f"kron{b}", f"kron{b}_e"]
    d = pd.read_parquet(SRC.format(prog=prog), columns=cols)
    ok = (
        (d.sn158.values >= 5)
        & (d.m158.values >= 17.0) & (d.m158.values <= 27.5)
        & (d.pf158.values == 0)
        & (d.r50158.values >= 0.15)
        & (d.fwhm158.values >= 0.22)
        & (d.kron_psf_ratio.values >= 1.25)
    )
    d = d.loc[ok].copy()
    out = pd.DataFrame({"ra": d.ra.values, "dec": d.dec.values,
                        "m158": d.m158.values, "sn158": d.sn158.values,
                        "fl158": d.fl158.values, "fl158_e": d.fl158_e.values})
    for b in BANDS:
        f = d[f"kron{b}"].values.astype(float)
        e = d[f"kron{b}_e"].values.astype(float)
        out[f"m{b}"] = ab_mag(f)
        out[f"sn{b}"] = np.where(e > 0, f / np.where(e > 0, e, np.nan), np.nan)
        out[f"f{b}"] = f
        out[f"fe{b}"] = e
    pairs = [PRIMARY[prog]] + SECONDARY[prog]
    for a, b in pairs:
        key = f"c{a}_{b}"
        fa = out[f"f{a}"].values
        fb = out[f"f{b}"].values
        out[key] = np.where((fa > 0) & (fb > 0), -2.5 * np.log10(np.where((fa > 0) & (fb > 0), fa / np.where(fb > 0, fb, np.nan), np.nan)), np.nan)
        ea = out[f"fe{a}"].values / np.where(fa > 0, fa, np.nan)
        eb = out[f"fe{b}"].values / np.where(fb > 0, fb, np.nan)
        out[f"{key}_err"] = 1.085736 * np.sqrt(ea ** 2 + eb ** 2)
        out[f"snmin{a}_{b}"] = np.minimum(out[f"sn{a}"].values, out[f"sn{b}"].values)
    for c in out.columns:
        if out[c].dtype == np.float64 and c not in ("ra", "dec"):
            out[c] = out[c].astype(np.float32)
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    out.to_parquet(cache, index=False)
    print(prog, "galaxy sample", len(out), "cached", cache, flush=True)
    return out


def colour_key(pair):
    return f"c{pair[0]}_{pair[1]}"


def colour_name(pair):
    return f"F{pair[0]}-F{pair[1]}"
