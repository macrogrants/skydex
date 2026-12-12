"""Bright-star mask and star labels for the sample, from the Gaia DR3 table already downloaded for the field by the transient search
(work/transients2/<field>/gaia.csv; read-only; its query date is in gaia_query.txt next to it).
usage: 01b_gaia.py <field>
masked = within R(G) of a Gaia star:  G < 10: 120"; 10-12: 45"; 12-14: 20"; 14-16: 10"; 16-19: 8"; 19-21.5: 3"
   (radii chosen on 2026-12-12 from the COSMOS field: fraction of extended objects with an epoch-to-epoch change of |z| > 8 against the
   distance to the nearest Gaia star of each magnitude class; the cause is diffraction spikes that turn with the roll angle between dates.
   The table that led to these radii is printed by this script as a check: rate inside and outside the mask.)
gaia_star = a Gaia source within 0.3" with parallax or proper motion measured at > 5 sigma;  gaia_any = any Gaia source within 0.3".
Output: work/tde/<field>/sample_gaia.parquet (oid, masked, dstar_class, gaia_any, gaia_star, gmag)"""
import sys, tdelib as L
from tdelib import np, pd, T, json, os
from scipy.spatial import cKDTree
field = sys.argv[1]; OUT = L.field_dir(field); S = pd.read_parquet(OUT + "/sample.parquet"); m = json.load(open(OUT + "/sample_meta.json"))
gf = {"pfac1084": "pfac1084", "std1009": "std1009"}.get(field, field)
G = pd.read_csv("work/transients2/%s/gaia.csv" % gf); G["xi"], G["eta"] = T.tan_project(G.ra, G.dec, m["ra0"], m["dec0"])
RAD = [(0, 10, 120.0), (10, 12, 45.0), (12, 14, 20.0), (14, 16, 10.0), (16, 19, 8.0), (19, 21.5, 3.0)]
pos = np.c_[S.xi, S.eta]; masked = np.zeros(len(S), bool); cls = np.full(len(S), -1)
for i, (lo, hi, r) in enumerate(RAD):
    g = G[(G.gmag >= lo) & (G.gmag < hi)]
    if not len(g): continue
    d, _ = cKDTree(np.c_[g.xi, g.eta]).query(pos); hit = (d < r) & (d > 0.5); cls[hit & ~masked] = i; masked |= hit
d, j = cKDTree(np.c_[G.xi, G.eta]).query(pos); anyg = d < 0.3
with np.errstate(all="ignore"):
    sig = np.fmax(np.nan_to_num((G.pm / G.pm_error).values), np.nan_to_num((G.parallax / G.parallax_error).values))
star = anyg & (sig[j] > 5)
o = pd.DataFrame(dict(oid=S.oid, masked=masked, dstar_class=cls, gaia_any=anyg, gaia_star=star, gmag=np.where(anyg, G.gmag.values[j], np.nan)))
o.to_parquet(OUT + "/sample_gaia.parquet", index=False)
print(field, "sample %d ; masked by a bright star %d (%.1f%%) ; Gaia source within 0.3 arcsec %d, of which with significant motion/parallax %d" % (len(S), masked.sum(), 100 * masked.mean(), anyg.sum(), star.sum()))
print("extended objects: masked %.1f%%" % (100 * masked[S.ext.values > 0.5].mean()))
if os.path.exists(OUT + "/pairs.parquet"):
    R = pd.read_parquet(OUT + "/pairs.parquet", columns=["oid", "kind", "z", "ext"]); R = R[(R.kind == "real") & (R.ext > 0.5)]
    bad = set(R.oid[R.z.abs() > 8]); has = S.oid.isin(set(R.oid)).values; b = S.oid.isin(bad).values
    print("extended objects with a real-pair |z| > 8: inside the mask %d of %d (%.1f%%); outside %d of %d (%.2f%%)" % (b[has & masked].sum(), (has & masked).sum(), 100 * b[has & masked].mean(), b[has & ~masked].sum(), (has & ~masked).sum(), 100 * b[has & ~masked].mean()))
