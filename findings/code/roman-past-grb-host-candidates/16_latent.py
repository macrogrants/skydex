"""Latent-image (persistence) test for a position measured in Roman images (AGENTS_COMMON.md, 2026-12-12 04:30 UTC;
reference implementation code/transients2/21_latent_check.py, read-only).
For every imaging exposure whose detector outline holds the position: the detector pixel of the position from that
exposure's own L2 _wcs.asdf; the one or two exposures taken just before it by the spacecraft (any program, any filter,
within 120 min); the L4 catalogue of the SAME detector of those exposures; the brightest source within 6 px and within
40 px of that pixel.  A source brighter than about AB 18 within 6 px means the measurement can be a latent image.
Previous exposures without an L4 catalogue (spectroscopic, or none published) are reported "not checked".
usage: 16_latent.py <label> <ra> <dec> [<label> <ra> <dec> ...]  -> work/grb/latent/<label>.csv, printed summary
"""
import os, sys, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fp import *
import requests, asdf, pyarrow.parquet as pq
B = "https://stpubdata.s3.amazonaws.com/"; UA = {"User-Agent": "python-requests"}; RAD = 6.0
OD = os.path.join(W, "latent"); os.makedirs(OD, exist_ok=True); CA = os.path.join(W, "latent", "cache"); os.makedirs(CA, exist_ok=True)
FP = Footprint(imaging_only=True); E = FP.e
A = load_exposures(imaging_only=False).sort_values("mjd_start").reset_index(drop=True)
KEYS = None


def get(key):
    f = os.path.join(CA, os.path.basename(key))
    if not os.path.exists(f):
        r = requests.get(B + key, headers=UA, timeout=300); r.raise_for_status(); open(f + ".part", "wb").write(r.content); os.replace(f + ".part", f)
    return f


def pixel(prog, exp, det, filt, ra, dec):
    f = get("roman/public/%s/L2/%s_wfi%02d_%s_wcs.asdf" % (prog, exp, det, filt))
    with asdf.open(f) as af:
        r = af.tree["roman"]; w = r["wcs_l2"] if "wcs_l2" in r else (r["wcs"] if "wcs" in r else r["meta"]["wcs"]); x, y = w.invert(ra, dec)
    return float(x), float(y)


def catalog(prog, exp, det, filt):
    f = get("roman/public/%s/L4/%s_wfi%02d_%s_cat.parquet" % (prog, exp, det, filt)); return pq.read_table(f).to_pandas()


def check(label, ra, dec):
    rows = []
    for n, det, depth in FP.cover(ra, dec, margin=0.0):
        e = E.iloc[n]
        try: x, y = pixel(int(e.prog), e.exp, det, e.filt, ra, dec)
        except Exception as ex: rows.append(dict(label=label, exp=e.exp, det=det, filt=e.filt, status="FAILED wcs " + repr(ex)[:80])); continue
        k = int(np.searchsorted(A.mjd_start.values, e.mjd_start))
        while k < len(A) and A.exp.values[k] != e.exp: k += 1
        for back in (1, 2):
            if k - back < 0 or k >= len(A): continue
            p = A.iloc[k - back]; dt = (e.mjd_start - p.mjd_mid - 0.5 * p.exptime / 86400) * 1440
            rec = dict(label=label, exp=e.exp, prog=int(e.prog), filt=e.filt, det=det, x=round(x, 1), y=round(y, 1), edge_depth_as=round(depth, 1), back=back, prev=p.exp, prev_prog=int(p.prog), prev_filt=p.filt,
                       prev_type=p.exposure_type, min_before=round(dt, 1))
            if dt > 120: rec["status"] = "previous exposure > 120 min earlier"; rows.append(rec); continue
            if p.exposure_type != "WFI_IMAGE" or p.filt in SPEC: rec["status"] = "not checked (previous exposure is %s %s)" % (p.exposure_type, p.filt); rows.append(rec); continue
            try:
                c = catalog(int(p.prog), p.exp, det, p.filt); xc = "x_psf" if "x_psf" in c else "x_centroid"; yc = "y_psf" if "y_psf" in c else "y_centroid"; fc = "psf_flux" if "psf_flux" in c else "kron_flux"
                d = np.hypot(c[xc] - x, c[yc] - y); fl = c[fc].values
                for rr, tag in ((RAD, "6"), (40.0, "40")):
                    m = (d < rr) & np.isfinite(fl) & (fl > 0); rec["n_within" + tag] = int(m.sum()); rec["brightest_ab_within" + tag] = round(31.4 - 2.5 * np.log10(fl[m].max()), 2) if m.any() else np.nan
                rec["status"] = "ok"
            except Exception as ex: rec["status"] = "not checked (catalogue: %s)" % repr(ex)[:60]
            rows.append(rec)
    R = pd.DataFrame(rows); R.to_csv(os.path.join(OD, "%s.csv" % label), index=False); ok = R[R.status == "ok"] if len(R) else R
    bad = ok[ok.brightest_ab_within6 < 18.0] if len(ok) else ok
    print("== %s  %.6f %+.6f: %d covering exposures, %d previous-exposure checks ok, %d not checked; bright (AB<18) source within 6 px of the same pixel before: %d -> %s"
          % (label, ra, dec, R.exp.nunique() if len(R) else 0, len(ok), int((R.status != "ok").sum()) if len(R) else 0, len(bad), "LATENT POSSIBLE" if len(bad) else ("pass" if len(ok) else "NOT CHECKED")))
    if len(R): print(R.drop(columns=["label"]).to_string(index=False))


if __name__ == "__main__":
    a = sys.argv[1:]
    for i in range(0, len(a), 3): check(a[i], float(a[i + 1]), float(a[i + 2]))
