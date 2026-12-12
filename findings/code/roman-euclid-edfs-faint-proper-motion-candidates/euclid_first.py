"""First-epoch catalogue for field B, built exactly as in 21_euclid_pm.py (amendments A8, A8a)."""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmcore import *


def first_catalogue(name):
    O = W + "/" + name
    E = pd.read_parquet(W + "/ext/euclid_q1_%s.parquet" % name); TL = pd.read_csv(W + "/ext/euclid_q1_%s_tiles.csv" % name)
    E = E.merge(TL[["tileid", "mjd", "mjd_min", "mjd_max"]], on="tileid", how="left")
    with np.errstate(invalid="ignore", divide="ignore"):
        E["m1"] = 23.9 - 2.5 * np.log10(E.flux_detection_total); E["mH"] = 23.9 - 2.5 * np.log10(E.flux_h_templfit); E["mVISpsf"] = 23.9 - 2.5 * np.log10(E.flux_vis_psf)
    DROP = set(open(O + "/dropped_flags.txt").read().split()) if os.path.exists(O + "/dropped_flags.txt") else set()
    fb = np.zeros(len(E), bool)
    for f in ["spurious_flag", "det_quality_flag", "deblended_flag"]:
        if f not in DROP: fb |= (E[f].fillna(0) != 0).values
    F = pd.DataFrame(dict(fid=E.object_id, ra=E.ra, dec=E.dec, mag=E.m1, star=(E.point_like_prob >= 0.7), gal=(E.point_like_prob <= 0.1), flux_radius=E.mumax_minus_mag, flagbad=fb, sat=False,
                          tile=E.tileid.fillna(-1).astype(np.int64), mjd=E.mjd, edgebad=False, vis_det=E.vis_det, mH=E.mH, mVISpsf=E.mVISpsf, gaia_id=E.gaia_id, plp=E.point_like_prob,
                          mjd_spread=E.mjd_max - E.mjd_min, ra_psf=E.right_ascension_psf_fitting, dec_psf=E.declination_psf_fitting,
                          mY=23.9 - 2.5 * np.log10(E.flux_y_templfit.clip(lower=1e-3)), mJ=23.9 - 2.5 * np.log10(E.flux_j_templfit.clip(lower=1e-3))))
    return F[np.isfinite(F.mag) & np.isfinite(F.mjd)].reset_index(drop=True)
