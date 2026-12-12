"""Fetch the Euclid Q1 MER catalogue (IRSA euclid_q1_mer_catalogue) in a box, plus the observation dates of each MER tile.
usage: 20_fetch_euclid_q1.py <name> ra0 ra1 dec0 dec1    Output: work/pm/ext/euclid_q1_<name>.parquet, euclid_q1_<name>_tiles.csv"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
name = sys.argv[1]; RA0, RA1, D0, D1 = map(float, sys.argv[2:6])
COLS = ("object_id,ra,dec,right_ascension_psf_fitting,declination_psf_fitting,vis_det,flux_vis_psf,fluxerr_vis_psf,flux_detection_total,flux_y_templfit,flux_j_templfit,flux_h_templfit,"
        "flag_vis,deblended_flag,point_like_flag,point_like_prob,extended_prob,spurious_flag,det_quality_flag,mumax_minus_mag,fwhm,semimajor_axis,segmentation_area,gaia_id,tileid")
step = 0.1; out = []
for a in np.arange(RA0, RA1 - 1e-9, step):
    fn = W + "/ext/eq1_%s_%.2f.parquet" % (name, a)
    if os.path.exists(fn): out.append(pd.read_parquet(fn)); continue
    # a polygon lets the server use its spatial index (plain ra/dec ranges scan the whole table); strips overlap by 0.01 deg
    # and duplicates are dropped by object_id afterwards
    b = min(a + step, RA1) + 0.01
    d = tap_sync(IRSA, "SELECT %s FROM euclid_q1_mer_catalogue WHERE CONTAINS(POINT('ICRS', ra, dec), POLYGON('ICRS', %.4f, %.4f, %.4f, %.4f, %.4f, %.4f, %.4f, %.4f)) = 1" % (COLS, a, D0, b, D0, b, D1, a, D1), ctx="eq1_%s_%.2f" % (name, a), timeout=1200)
    d.to_parquet(fn); out.append(d); print(a, len(d), flush=True)
d = pd.concat([o for o in out if len(o)], ignore_index=True).drop_duplicates("object_id").reset_index(drop=True)
d.to_parquet(W + "/ext/euclid_q1_%s.parquet" % name); print("total", len(d), "tiles", d.tileid.nunique())
tiles = ",".join(str(int(t)) for t in d.tileid.dropna().unique())
q = ("SELECT a.tileid, a.observationid, p.time_bounds_lower, p.time_bounds_upper, p.energy_bandpassname FROM euclid.tileid_association_q1 a JOIN euclid.plane_euclid_q1 p ON p.obsid = a.obsid "
     "WHERE a.tileid IN (%s) AND a.collection = 'euclid_DpdVisCalibratedQuadFrame'" % tiles)
t = tap_sync(IRSA, q, ctx="eq1_tiles_" + name, timeout=1200).drop_duplicates()
t.to_csv(W + "/ext/euclid_q1_%s_obs.csv" % name, index=False)
g = t.groupby("tileid").agg(mjd=("time_bounds_lower", "mean"), mjd_min=("time_bounds_lower", "min"), mjd_max=("time_bounds_upper", "max"), nobs=("observationid", "nunique"))
g.to_csv(W + "/ext/euclid_q1_%s_tiles.csv" % name); print(g.to_string())
