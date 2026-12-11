"""Normalise the ACS COSMOS catalogue for pmcore: epoch per pointing (MAST), tile codes, edge flag.
Output work/pm/cosmos/first_acs.parquet"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
from scipy.spatial import cKDTree
A = pd.read_parquet(W + "/ext/acs_cosmos.parquet")
O = pd.read_csv(W + "/ext/mast_acs_cosmos_obs_tab.csv")
A = A.drop_duplicates("cntr").reset_index(drop=True)
# pointing centre = mean position of sources at the tile centre region
A["tile"] = A.field.astype("category").cat.codes
g = A.groupby("tile").agg(ra=("ra", "median"), dec=("dec", "median"), n=("ra", "size"), x0=("x_image", "min"), x1=("x_image", "max"), y0=("y_image", "min"), y1=("y_image", "max"), field=("field", "first"))
ox, oy = tan_project(O.s_ra, O.s_dec, 150.1, 2.2); tx, ty = tan_project(g.ra, g.dec, 150.1, 2.2)
d, i = cKDTree(np.c_[ox, oy]).query(np.c_[tx, ty])
g["mast_sep"] = d; g["mjd"] = 0.5 * (O.t_min.values[i] + O.t_max.values[i]); g["target"] = O.target_name.values[i]; g["obs_id"] = O.obs_id.values[i]
# all MAST observations within 60" of the tile centre: spread of dates (a pointing observed twice would blur the epoch)
nb = cKDTree(np.c_[ox, oy]).query_ball_point(np.c_[tx, ty], 60.0)
g["mjd_spread"] = [np.ptp(O.t_min.values[l]) if l else np.nan for l in nb]; g["n_obs"] = [len(l) for l in nb]
g.to_csv(W + "/cosmos/acs_tiles.csv")
print("tiles", len(g), "MAST match sep arcsec: median %.1f max %.1f; tiles with sep>60: %d; date spread>30 d: %d" % (g.mast_sep.median(), g.mast_sep.max(), (g.mast_sep > 60).sum(), (g.mjd_spread > 30).sum()))
print("epoch range", decyear(g.mjd.min()), decyear(g.mjd.max()))
A = A.merge(g[["mjd", "mast_sep", "mjd_spread"]], left_on="tile", right_index=True)
# distance (ACS pixels, 0.03") of each source from the convex hull of its pointing's sources = distance from the data edge
from scipy.spatial import ConvexHull
edge = np.full(len(A), 0.0)
for t, idx in A.groupby("tile").indices.items():
    P = np.c_[A.x_image.values[idx], A.y_image.values[idx]]
    if len(idx) < 10: continue
    h = ConvexHull(P)
    edge[idx] = -(P @ h.equations[:, :2].T + h.equations[:, 2]).max(1)
A["edge_px"] = edge
F = pd.DataFrame(dict(fid=A.cntr, ra=A.ra, dec=A.dec, mag=A.mag_auto, star=(A.mu_class == 2), gal=(A.mu_class == 1), flux_radius=A.flux_radius,
                      flagbad=(A["flags"] != 0), sat=((A["flags"].astype(int) & 4) != 0), tile=A.tile, mjd=A.mjd,
                      edgebad=(A.edge_px < 100), edge_px=A.edge_px,
                      mu_max=A.mu_max, class_star=A.class_star, fwhm_image=A.fwhm_image, magerr=A.magerr_auto, mu_class=A.mu_class,
                      flags=A["flags"], x_image=A.x_image, y_image=A.y_image, epoch_bad=(A.mast_sep > 60) | (A.mjd_spread > 30)))
F.to_parquet(W + "/cosmos/first_acs.parquet")
print(len(F), "sources; star", F.star.sum(), "gal", F.gal.sum(), "fake", (A.mu_class == 3).sum(), "flag!=0 %.2f" % F.flagbad.mean(), "edge %.3f" % F.edgebad.mean(), "epoch_bad %.3f" % F.epoch_bad.mean())
for lo in np.arange(18, 27, 1.0):
    m = (F.mag >= lo) & (F.mag < lo + 1)
    print("F814W %.0f: n %6d star %5d gal %6d  flux_radius(star) %.2f (gal) %.2f" % (lo, m.sum(), (m & F.star).sum(), (m & F.gal).sum(), F.flux_radius[m & F.star].median(), F.flux_radius[m & F.gal].median()))
