"""Shared helpers for the Trapezium search (release-image access, WCS, geometry).

Inputs : work/trapezium/images/release/carina_fullres.tif (+ .xmp written by 01_release_wcs.py),
         deliverables/roman_release_wcs.json once 03_refine_wcs.py has run.
Outputs: none (library).
Run    : not run directly.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import json, re, zlib
import numpy as np

ROOT = "the project root"
W = os.path.join(ROOT, "work/trapezium")
DELIV = os.path.join(W, "deliverables")
TIF = os.path.join(W, "images/release/carina_fullres.tif")
NX, NY = 45680, 28406                      # release image size (columns, rows)
D_CARINA_PC = 2350.0                       # distance adopted by the task
EPOCH_IMG = 2026.81                        # 2026-10-23 (exposure date of program 1059)
EPOCH_GAIA = 2016.0
K = 4.74047


# ----------------------------------------------------------------------------- release TIFF
class ReleaseImage:
    """Random access to the 45680 x 28406 RGB release TIFF (deflate strips of 128 rows, predictor 2)
    without decoding the whole file."""

    def __init__(self, path=TIF):
        import tifffile
        self.path = path
        with tifffile.TiffFile(path) as t:
            p = t.pages[0]
            self.shape = p.shape
            self.rps = p.rowsperstrip
            self.offsets = list(p.dataoffsets)
            self.counts = list(p.databytecounts)
            assert p.compression == 8 and p.predictor == 2 and not p.is_tiled
        self._cache = {}

    def strip(self, k):
        if k in self._cache:
            return self._cache[k]
        with open(self.path, "rb") as f:
            f.seek(self.offsets[k]); buf = f.read(self.counts[k])
        raw = zlib.decompress(buf)
        nrow = min(self.rps, self.shape[0] - k * self.rps)
        a = np.frombuffer(raw, dtype=np.uint8).reshape(nrow, self.shape[1], 3)
        a = np.cumsum(a, axis=1, dtype=np.uint8)          # undo horizontal differencing
        if len(self._cache) > 6:
            self._cache.pop(next(iter(self._cache)))
        self._cache[k] = a
        return a

    def rows(self, r0, r1):
        """Rows r0..r1-1 (all columns)."""
        r0 = max(0, r0); r1 = min(self.shape[0], r1)
        ks = range(r0 // self.rps, (r1 - 1) // self.rps + 1)
        a = np.concatenate([self.strip(k) for k in ks], axis=0)
        o = ks[0] * self.rps
        return a[r0 - o:r1 - o]

    def cutout(self, x, y, half):
        """(2*half+1)^2 RGB cutout centred on 0-based array pixel (x=col, y=row); zero padded."""
        xc, yc = int(round(x)), int(round(y))
        out = np.zeros((2 * half + 1, 2 * half + 1, 3), np.uint8)
        r0, r1 = yc - half, yc + half + 1
        c0, c1 = xc - half, xc + half + 1
        rr0, rr1 = max(r0, 0), min(r1, self.shape[0])
        cc0, cc1 = max(c0, 0), min(c1, self.shape[1])
        if rr1 > rr0 and cc1 > cc0:
            out[rr0 - r0:rr1 - r0, cc0 - c0:cc1 - c0] = self.rows(rr0, rr1)[:, cc0:cc1]
        return out, c0, r0


# ----------------------------------------------------------------------------- WCS
def avm_from_xmp(xmp_text):
    def seq(name):
        m = re.search(r"<avm:%s>(.*?)</avm:%s>" % (re.escape(name), re.escape(name)), xmp_text, re.S)
        return [float(v) for v in re.findall(r"<rdf:li>([^<]+)</rdf:li>", m.group(1))]
    def one(name):
        m = re.search(r"<avm:%s>([^<]+)</avm:%s>" % (re.escape(name), re.escape(name)), xmp_text)
        return m.group(1) if m else None
    return dict(crval=seq("Spatial.ReferenceValue"), crpix=seq("Spatial.ReferencePixel"), cd=seq("Spatial.CDMatrix"),
                refdim=seq("Spatial.ReferenceDimension"), scale=seq("Spatial.Scale"), rotation=float(one("Spatial.Rotation")),
                frame=one("Spatial.CoordinateFrame"), proj=one("Spatial.CoordsystemProjection"), quality=one("Spatial.Quality"))


def tan_forward(ra, dec, crval):
    """Gnomonic projection: (ra, dec) deg -> standard coordinates (xi, eta) in deg."""
    ra = np.radians(np.asarray(ra, float)); dec = np.radians(np.asarray(dec, float))
    a0, d0 = np.radians(crval[0]), np.radians(crval[1])
    cosc = np.sin(d0) * np.sin(dec) + np.cos(d0) * np.cos(dec) * np.cos(ra - a0)
    xi = np.cos(dec) * np.sin(ra - a0) / cosc
    eta = (np.cos(d0) * np.sin(dec) - np.sin(d0) * np.cos(dec) * np.cos(ra - a0)) / cosc
    return np.degrees(xi), np.degrees(eta)


def tan_inverse(xi, eta, crval):
    xi = np.radians(np.asarray(xi, float)); eta = np.radians(np.asarray(eta, float))
    a0, d0 = np.radians(crval[0]), np.radians(crval[1])
    rho = np.hypot(xi, eta); c = np.arctan(rho)
    with np.errstate(invalid="ignore", divide="ignore"):
        dec = np.arcsin(np.cos(c) * np.sin(d0) + np.where(rho > 0, eta * np.sin(c) * np.cos(d0) / rho, 0.0))
        ra = a0 + np.arctan2(xi * np.sin(c), rho * np.cos(d0) * np.cos(c) - eta * np.sin(d0) * np.sin(c))
    ra = np.where(rho > 0, ra, a0)
    return np.degrees(ra) % 360.0, np.degrees(dec)


class ImageWCS:
    """TAN WCS for the release image in ARRAY coordinates: x = 0-based column, y = 0-based row counted
    from the TOP of the image (as stored in the TIFF/PNG).  Model:
        (u, v) = (x - crpix_x, y - crpix_y)
        (xi, eta) = CD @ (u + f(u,v), v + g(u,v))          f, g = optional polynomial distortion (pixels)
    """

    def __init__(self, crval, crpix, cd, poly=None):
        self.crval = [float(crval[0]), float(crval[1])]
        self.crpix = [float(crpix[0]), float(crpix[1])]
        self.cd = np.asarray(cd, float).reshape(2, 2)
        self.cdi = np.linalg.inv(self.cd)
        self.poly = poly          # dict(order, scale, ax[list], ay[list]) on normalised (u/scale, v/scale); inverse dir.

    # sky -> pixel
    def world2pix(self, ra, dec):
        xi, eta = tan_forward(ra, dec, self.crval)
        u = self.cdi[0, 0] * xi + self.cdi[0, 1] * eta
        v = self.cdi[1, 0] * xi + self.cdi[1, 1] * eta
        if self.poly:
            du, dv = self._poly(u, v)
            u = u + du; v = v + dv
        return u + self.crpix[0], v + self.crpix[1]

    def _poly(self, u, v):
        s = self.poly["scale"]; un = u / s; vn = v / s
        terms = poly_terms(un, vn, self.poly["order"])
        return terms @ np.asarray(self.poly["ax"]), terms @ np.asarray(self.poly["ay"])

    # pixel -> sky (iterative when distortion present)
    def pix2world(self, x, y):
        x = np.asarray(x, float); y = np.asarray(y, float)
        u = x - self.crpix[0]; v = y - self.crpix[1]
        if self.poly:
            u0, v0 = u.copy(), v.copy()
            for _ in range(8):
                du, dv = self._poly(u0, v0)
                u0 = u - du; v0 = v - dv
            u, v = u0, v0
        xi = self.cd[0, 0] * u + self.cd[0, 1] * v
        eta = self.cd[1, 0] * u + self.cd[1, 1] * v
        return tan_inverse(xi, eta, self.crval)

    def to_json(self):
        return dict(crval=self.crval, crpix=self.crpix, cd=self.cd.tolist(), poly=self.poly)

    @classmethod
    def from_json(cls, d):
        return cls(d["crval"], d["crpix"], d["cd"], d.get("poly"))


def poly_terms(un, vn, order):
    """Design matrix of monomials u^i v^j with 2 <= i+j <= order (order<2 -> no terms)."""
    un = np.atleast_1d(un); vn = np.atleast_1d(vn)
    cols = []
    for n in range(2, order + 1):
        for i in range(n, -1, -1):
            cols.append(un ** i * vn ** (n - i))
    if not cols:
        return np.zeros((un.size, 0))
    return np.stack(cols, axis=-1)


def wcs_from_avm(avm, nx=NX, ny=NY):
    """AVM gives CRPIX in FITS convention (1-based, y up from the bottom row).  Convert to array
    coordinates (0-based, y down): x = X_fits - 1, y = ny - Y_fits ; dv -> -dV."""
    cd = np.array(avm["cd"], float).reshape(2, 2)
    cd_arr = cd.copy(); cd_arr[:, 1] *= -1.0            # y axis flipped
    crpix = [avm["crpix"][0] - 1.0, ny - avm["crpix"][1]]
    return ImageWCS(avm["crval"], crpix, cd_arr)


def load_wcs(which="refined"):
    p = os.path.join(DELIV, "roman_release_wcs.json")
    d = json.load(open(p))
    return ImageWCS.from_json(d[which])


# ----------------------------------------------------------------------------- astrometry helpers
def propagate(ra, dec, pmra, pmdec, dt_yr):
    """Linear proper-motion propagation (pmra = mu_alpha*, mas/yr).  NaN proper motions -> no shift."""
    pmra = np.nan_to_num(np.asarray(pmra, float)); pmdec = np.nan_to_num(np.asarray(pmdec, float))
    dec2 = np.asarray(dec, float) + pmdec * dt_yr / 3.6e6
    ra2 = np.asarray(ra, float) + pmra * dt_yr / 3.6e6 / np.cos(np.radians(dec))
    return ra2, dec2


def local_xy(ra, dec, ra0, dec0):
    """Tangent-plane offsets in arcsec (x east, y north) about (ra0, dec0)."""
    xi, eta = tan_forward(ra, dec, (ra0, dec0))
    return xi * 3600.0, eta * 3600.0


def angsep(ra1, dec1, ra2, dec2):
    """Great-circle separation in arcsec (Vincenty)."""
    r = np.radians
    a1, d1, a2, d2 = r(ra1), r(dec1), r(ra2), r(dec2)
    da = a2 - a1
    num = np.hypot(np.cos(d2) * np.sin(da), np.cos(d1) * np.sin(d2) - np.sin(d1) * np.cos(d2) * np.cos(da))
    den = np.sin(d1) * np.sin(d2) + np.cos(d1) * np.cos(d2) * np.cos(da)
    return np.degrees(np.arctan2(num, den)) * 3600.0


def page_credit():
    """Credit line exactly as printed on the saved release page (work/trapezium/queries/release_page.html)."""
    import re, html
    t = open(os.path.join(W, "queries/release_page.html"), errors="replace").read()
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
    m = re.search(r"Credit\s+(Image: .*?)\s+Downloads", t)
    return m.group(1).strip() if m else None
