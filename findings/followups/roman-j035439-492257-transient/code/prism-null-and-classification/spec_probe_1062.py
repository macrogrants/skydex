"""Task 8: program-1062 prism exposures exist only as Level-1 uncal files at MAST, and the MAST CAOM position search returns the
2026-10-11 ones but NOT the 2026-09-29 ones.  This script probes MAST by file name (observation 004 of each epoch/pass/visit,
exposures 1-4, detector WFI01; a 100 kB range request reads the header only), records start time and pointing, and attaches the
per-detector footprints of an imaging exposure with the identical pointing (ra_ref/dec_ref within 0.5", roll within 0.01 deg) from
work/transients/cat/1062/footprints.csv.  Output: work/transients2/spec/extra_l1_dispersed.csv, read by spec_coverage.py
(rows already returned by CAOM are de-duplicated there)."""
import re, itertools, numpy as np, pandas as pd, requests
UA = {"User-Agent": "python-requests"}
U = "https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:ROMAN/product/%s_uncal.asdf"
ex = pd.read_csv("data/index/exposures_1062.csv"); fp = pd.read_csv("work/transients/cat/1062/footprints.csv")
rows = []
for ep, pas, vis, en in itertools.product(("01", "02"), ("001", "002"), ("001", "002"), (1, 2, 3, 4)):
    name = "r01062%s%s001004%s_%04d" % (ep, pas, vis, en)
    r = requests.get(U % (name + "_wfi01_prism"), headers=dict(UA, Range="bytes=0-99999"), timeout=120)
    if r.status_code >= 400:
        print(name, "HTTP", r.status_code); continue
    y = r.content.decode("latin1"); g = lambda p: re.search(p, y).group(1)
    t = g(r"exposure:(?:.|\n)*?start_time: !time/time-1\.\d\.\d (\S+)"); ra, de, ro = float(g(r"ra_ref: ([-\d.eE+]+)")), float(g(r"dec_ref: ([-\d.eE+]+)")), float(g(r"roll_ref: ([-\d.eE+]+)"))
    et = float(g(r"effective_exposure_time: ([-\d.eE+]+)")); el = g(r"optical_element: (\w+)")
    d = np.hypot((ex.ra_ref - ra) * np.cos(np.radians(de)), ex.dec_ref - de) * 3600; m = ex[(d < 0.5) & (np.abs(ex.roll_ref - ro) < 0.01)]
    print(name, t, "%.6f %.6f %.4f" % (ra, de, ro), el, et, "same-pointing imaging exposures:", len(m))
    if not len(m): continue
    f = fp[fp.exp == m.exp.iloc[0]]
    for q in f.itertuples():
        rows.append(dict(exposure="%s_wfi%02d_%s" % (name, q.det, el.lower()), program=1062, detector="WFI%02d" % q.det, element=el.upper(), start_utc=t[:19], exptime_s=et,
                         calib_level_mast=1, s_region=q.s_region, same_pointing_imaging_exposure=m.exp.iloc[0], mast_uri="mast:ROMAN/product/%s_wfi%02d_%s_uncal.asdf" % (name, q.det, el.lower()),
                         note="found by name probe of WFI01; other detectors assumed present; footprint = that of the imaging exposure at the identical pointing"))
pd.DataFrame(rows).to_csv("work/transients2/spec/extra_l1_dispersed.csv", index=False); print(len(rows), "detector-exposures written")
