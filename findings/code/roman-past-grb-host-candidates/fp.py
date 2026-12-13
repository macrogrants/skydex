"""Roman footprint library for the gamma-ray-burst tracks.

Per exposure: 18 detector outlines on the sky, start and mid time, filter, exposure time.
The exposure table and the focal-plane template are the trapezium agent's (read-only):
  work/trapezium/allfields/exposures.csv           17,035 exposures = every L2 exposure in the bucket listing
  work/trapezium/allfields/focal_plane_template.json  detector corners in the tangent plane at (ra_ref, dec_ref), rotated by roll_ref
Their own check against real outlines: corner offsets 0.44 arcsec median, 0.70 max (program 1059).
My check against wcs.asdf s_region outlines of another program is in 02_footprints.py.

Inputs : the two files above.   Outputs: none (library).   Run: imported.
"""
import os, sys, json
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from astropy.time import Time

ROOT = "the project root"
W = os.path.join(ROOT, "work/grb")
AF = os.path.join(ROOT, "work/trapezium/allfields")
SPEC = ("grism", "prism")


def tan_inverse(xi, eta, crval):
    xi = np.radians(np.asarray(xi, float)); eta = np.radians(np.asarray(eta, float))
    a0, d0 = np.radians(crval[0]), np.radians(crval[1])
    rho = np.hypot(xi, eta); c = np.arctan(rho)
    with np.errstate(invalid="ignore", divide="ignore"):
        dec = np.arcsin(np.cos(c) * np.sin(d0) + np.where(rho > 0, eta * np.sin(c) * np.cos(d0) / rho, 0.0))
        ra = a0 + np.arctan2(xi * np.sin(c), rho * np.cos(d0) * np.cos(c) - eta * np.sin(d0) * np.sin(c))
    ra = np.where(rho > 0, ra, a0)
    return np.degrees(ra) % 360.0, np.degrees(dec)


def tan_forward(ra, dec, crval):
    """Gnomonic projection: degrees east (xi) and north (eta) of crval; NaN on the far hemisphere."""
    a = np.radians(np.asarray(ra, float)); d = np.radians(np.asarray(dec, float)); a0, d0 = np.radians(crval[0]), np.radians(crval[1])
    cosc = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a - a0)
    with np.errstate(invalid="ignore", divide="ignore"):
        xi = np.cos(d) * np.sin(a - a0) / cosc; eta = (np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(a - a0)) / cosc
    xi = np.where(cosc > 0, xi, np.nan); eta = np.where(cosc > 0, eta, np.nan)
    return np.degrees(xi), np.degrees(eta)


def unit(ra, dec):
    ra = np.radians(np.asarray(ra, float)); dec = np.radians(np.asarray(dec, float))
    return np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], axis=-1)


def sep_deg(ra1, dec1, ra2, dec2):
    a = unit(ra1, dec1); b = unit(ra2, dec2)
    return np.degrees(2 * np.arcsin(np.clip(np.linalg.norm(a - b, axis=-1) / 2, 0, 1)))


def load_exposures(imaging_only=True):
    e = pd.read_csv(os.path.join(AF, "exposures.csv"))
    e = e[np.isfinite(e.ra_ref) & e.start.notna()].reset_index(drop=True)
    if imaging_only:
        e = e[(e.exposure_type == "WFI_IMAGE") & ~e.filt.isin(SPEC)].reset_index(drop=True)
    e["mjd_start"] = Time(list(e.start.values), format="isot", scale="utc").mjd
    e["mjd_mid"] = e.mjd_start + 0.5 * e.exptime / 86400.0
    return e


def detector_polys(e):
    """(N, 18, 4, 2) [ra, dec] corners; detector order wfi01..wfi18."""
    T = json.load(open(os.path.join(AF, "focal_plane_template.json")))["template"]
    out = np.zeros((len(e), 18, 4, 2))
    for n, r in enumerate(e.itertuples()):
        t = np.radians(r.roll_ref); c, s = np.cos(t), np.sin(t)
        for k in range(18):
            P = np.array(T[r.refdet]["wfi%02d" % (k + 1)]); X = P[:, 0] * c + P[:, 1] * s; Y = -P[:, 0] * s + P[:, 1] * c
            ra, dec = tan_inverse(X / 3600.0, Y / 3600.0, (r.ra_ref, r.dec_ref))
            out[n, k, :, 0] = ra; out[n, k, :, 1] = dec
    return out


class Footprint:
    def __init__(self, imaging_only=True, cache=True):
        tag = "img" if imaging_only else "all"
        self.e = load_exposures(imaging_only)
        f = os.path.join(W, "footprints_%s.npz" % tag)
        if cache and os.path.exists(f):
            self.P = np.load(f)["polys"]
        else:
            self.P = detector_polys(self.e)
            if cache: np.savez_compressed(f, polys=self.P)
        assert len(self.P) == len(self.e)
        self.cen = unit(self.P[..., 0].mean(2), self.P[..., 1].mean(2)).reshape(-1, 3)   # crude centre (fine away from the poles: outlines are 7.5 arcmin)
        # robust centre: mean of unit vectors of the corners
        cu = unit(self.P[..., 0], self.P[..., 1]).mean(2); cu /= np.linalg.norm(cu, axis=-1)[..., None]
        self.cen = cu.reshape(-1, 3)
        self.tree = cKDTree(self.cen)
        self.rmax = 2 * np.sin(np.radians(0.11) / 2)      # detector half-diagonal is 5.4 arcmin = 0.09 deg

    def cover(self, ra, dec, margin=0.0):
        """Rows (exposure index, detector 1..18, depth inside the outline in arcsec) for one position.
        margin > 0 requires the point to be at least that many arcsec inside; margin < 0 allows it that far outside."""
        u = unit(ra, dec); out = []
        for q in self.tree.query_ball_point(u, self.rmax + 2 * np.sin(np.radians(max(0.0, -margin) / 3600.0) / 2)):
            n, k = divmod(q, 18); poly = self.P[n, k]
            c = self.cen[q]; ra0 = np.degrees(np.arctan2(c[1], c[0])) % 360; dec0 = np.degrees(np.arcsin(c[2]))
            X, Y = tan_forward(poly[:, 0], poly[:, 1], (ra0, dec0)); x, y = tan_forward(ra, dec, (ra0, dec0))
            d = edge_depth(X * 3600, Y * 3600, float(x) * 3600, float(y) * 3600)
            if d >= margin: out.append((n, k + 1, d))
        return out

    def cover_many(self, ra, dec, margin=0.0):
        return [self.cover(a, d, margin) for a, d in zip(np.atleast_1d(ra), np.atleast_1d(dec))]


def edge_depth(X, Y, x, y):
    """Signed distance of (x, y) from the boundary of a convex quadrilateral: positive inside."""
    n = len(X); d = []
    area = 0.5 * np.sum(X * np.roll(Y, -1) - np.roll(X, -1) * Y); sgn = 1.0 if area > 0 else -1.0
    for i in range(n):
        j = (i + 1) % n; ex, ey = X[j] - X[i], Y[j] - Y[i]; L = np.hypot(ex, ey)
        d.append(sgn * (ex * (y - Y[i]) - ey * (x - X[i])) / L)
    return float(min(d))
