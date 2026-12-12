"""Reverse search, step 1: per-exposure L4 catalogues (one exposure per filter) of the fields that have
F062, F106, F158 and F213, reduced to the columns needed and merged per field and filter.
Output: work/qsopair/rev/<field>_<filter>.parquet
usage: 11_revcat.py"""
import os, sys, io, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qlib import *
import pandas as pd, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
warnings.simplefilter("ignore"); os.chdir(ROOT)
OUT = WORK + "/rev"; os.makedirs(OUT, exist_ok=True)
E = pd.read_csv(WORK + "/exposures.csv")
NEED = ["F062", "F106", "F158", "F213"]; ALL = ["F062", "F087", "F106", "F129", "F158", "F184", "F213"]
COLS = ["ra_psf", "dec_psf", "x_psf", "y_psf", "psf_flux", "psf_flux_err", "aper02_flux", "aper02_flux_err", "aper04_flux", "aper04_flux_err", "aper08_flux",
        "kron_flux", "is_extended", "sharpness", "fwhm", "semimajor", "semiminor", "psf_flags", "image_flags", "nn_distance", "fluxfrac_radius_50"]
fields = [f for f, g in E.groupby("field") if all(x in set(g.filt) for x in NEED)]
print(len(fields), "fields:", fields, flush=True)


def one(a):
    prog, exp, det, filt = a
    try:
        raw = http_get("roman/public/%s/L4/%s_wfi%02d_%s_cat.parquet" % (prog, exp, det, filt.lower()))
        t = pq.read_table(io.BytesIO(raw), columns=COLS).to_pandas(); t["det"] = det
        return t
    except Exception as e:
        return repr(e)[:100]


for f in fields:
    g = E[E.field == f]
    # reference pointing: the first F158 exposure; other filters: the exposure nearest to it on the sky
    ref = g[g.filt == "F158"].sort_values("start").iloc[0]
    for filt in ALL:
        out = OUT + "/%s_%s.parquet" % (f, filt)
        gg = g[g.filt == filt]
        if os.path.exists(out) or not len(gg):
            continue
        gg = gg.assign(d=sep_arcsec(gg.ra_ref.values, gg.dec_ref.values, ref.ra_ref, ref.dec_ref) + 3600 * np.abs(gg.roll_ref.values - ref.roll_ref)).sort_values(["d", "start"])
        e = gg.iloc[0]
        with ThreadPoolExecutor(6) as ex:
            res = list(ex.map(one, [(e.prog, e.exp, d, filt) for d in range(1, 19)]))
        ok = [r for r in res if not isinstance(r, str)]
        if len(ok) < 18:
            print(f, filt, "missing detectors:", [r for r in res if isinstance(r, str)][:2], flush=True)
        if ok:
            t = pd.concat(ok, ignore_index=True); t["exp"] = e.exp; t["exptime"] = e.exptime; t["start"] = e.start
            t.to_parquet(out)
            print(f, filt, e.exp, "%.0f s" % e.exptime, len(t), "offset from F158 ref %.1f arcsec" % sep_arcsec(e.ra_ref, e.dec_ref, ref.ra_ref, ref.dec_ref), flush=True)
