"""Is the candidate a point source or a single hot pixel?  (run after 06_forced.py)
 (1) curve of growth: aperture-corrected flux in 0.4" vs 0.2" radius.  A real point source gives ratio 1 (both corrected to
     total with stars of the same image); a single hot pixel gives apc04/apc02 < 1 because its raw sums are equal.
 (2) count rate: a hot pixel has a filter-independent excess in DN/s; print the raw 0.2" aperture sum in DN/s per exposure.
 (3) 5x5 pixel stamps (detector frame, background-subtracted, nJy/pixel) with DO_NOT_USE pixels marked.
usage: 14_shape_checks.py <field> <tag> <id> <epoch>   -> work/transients/<field>/shape_<id>.csv"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, "code")
from s3util import get
import pyarrow.parquet as pq
field, tag, cid, ep = sys.argv[1:5]; out = "work/transients/%s" % field
f = pd.read_csv("%s/forced_%s/forced.csv" % (out, tag), dtype={"id": str}); f = f[(f.id == cid) & np.isfinite(f.F_ap02)].drop_duplicates(["exp", "det"])
ex = pd.read_csv(out + "/exposures_labeled.csv", dtype={"prog": str}).set_index("exp")
# nJy per (DN/s) per pixel for each filter, from the metadata of one L4 catalogue per filter (small download, deleted afterwards)
scale = {}
for filt, g in f.groupby("filt"):
    r = g.iloc[0]; k = "roman/public/%s/L4/%s_wfi%02d_%s_cat.parquet" % (ex.loc[r.exp, "prog"], r.exp, r.det, filt)
    p = get(k, "work/transients/tmp/meta_" + os.path.basename(k)); md = pq.read_schema(p).metadata; os.remove(p)
    scale[filt] = float(md[b"roman.meta.photometry.conversion_megajanskys"]) * float(md[b"roman.meta.photometry.pixel_area"]) * 1e15
f["scale"] = f.filt.map(scale); f["rate_ap02_DNs"] = f.f_ap02 / f.scale; f["rate_err"] = f.e_ap02 / f.scale
rows = []
for (filt, half), g in f[f.epoch == ep].groupby(["filt", "half"]):
    w2 = 1 / g.E_ap02 ** 2; w4 = 1 / g.E_ap04 ** 2
    F2 = (g.F_ap02 * w2).sum() / w2.sum(); e2 = w2.sum() ** -0.5; F4 = (g.F_ap04 * w4).sum() / w4.sum(); e4 = w4.sum() ** -0.5
    rows.append(dict(filt=filt, half=half, det=int(g.det.iloc[0]), n=len(g), F_ap02=F2, e02=e2, F_ap04=F4, e04=e4, ratio=F4 / F2, ratio_err=F4 / F2 * np.hypot(e2 / F2, e4 / F4),
                     hotpix_ratio=g.apc04.mean() / g.apc02.mean(), nJy_per_DNs=scale[filt], rate_DNs=(g.rate_ap02_DNs).mean(), rate_err=g.rate_err.mean() / np.sqrt(len(g))))
r = pd.DataFrame(rows); r.to_csv("%s/shape_%s.csv" % (out, cid), index=False)
pd.set_option("display.width", 250); print(r.round(3).to_string())
for nm, col in (("point source (ratio=1)", 1.0), ("single hot pixel", None)):
    exp = np.full(len(r), 1.0) if col else r.hotpix_ratio.values
    chi2 = (((r.ratio - exp) / r.ratio_err) ** 2).sum(); print("chi2 of F_ap04/F_ap02 against %s: %.1f for %d measurements" % (nm, chi2, len(r)))
print("count-rate constancy across filters (hot-pixel hypothesis): weighted mean %.4f DN/s, chi2 = %.1f for %d dof" % (
    (r.rate_DNs / r.rate_err ** 2).sum() / (1 / r.rate_err ** 2).sum(), (((r.rate_DNs - (r.rate_DNs / r.rate_err ** 2).sum() / (1 / r.rate_err ** 2).sum()) / r.rate_err) ** 2).sum(), len(r) - 1))
z = np.load("%s/forced_%s/cut_%s.npz" % (out, tag, cid), allow_pickle=True)
for n in sorted({k.split("|")[0] for k in z.files}):
    e = n.split("_wfi")[0]
    if e not in ex.index or ex.loc[e, "epoch"] != ep or not n.endswith(("f129", "f158", "f184")): continue
    d = z[n + "|data"].astype(float); dq = z[n + "|dq"]; x, y = z[n + "|xy"]; H = d.shape[0] // 2
    st = d[H - 2:H + 3, H - 2:H + 3] - np.nanmedian(d)
    print(n, "half", ex.loc[e, "half"], "sub-pixel position (x,y) = (%.2f, %.2f) relative to central pixel" % (x - round(x), y - round(y)))
    for j in range(4, -1, -1): print("   " + " ".join("%7s" % ("DNU" if dq[H - 2 + j, H - 2 + i] & 1 else "%.0f" % st[j, i]) for i in range(5)) + "    dq: " + " ".join("%6d" % dq[H - 2 + j, H - 2 + i] for i in range(5)))
