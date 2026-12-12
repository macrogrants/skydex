"""Field definitions, so that the search, the controls and the injections run identically on
  carina : the Roman release image STScI 2026-211a (program 1059; footprint = release raster, pixel coordinates there)
  orion  : the calibrated L2 images of Roman program 1083 around the Orion Nebula (no release raster; footprint = union
           of detector polygons of the first exposure of every visit, >= 5.5" = 50 px inside a detector edge)

Inputs : work/trapezium/gaia_all.parquet ; work/trapezium/gaia_orion.parquet + l2_index_1083.csv
Outputs: none (library).   Run: not run directly.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quartets import *


def orion_polys():
    d = pd.read_csv(os.path.join(W, "l2_index_1083.csv"))
    d = d[d.file.str.startswith("r0108303")]
    polys = [np.array([float(x) for x in s.replace("POLYGON ICRS", "").split()]).reshape(-1, 2) for s in d.s_region]
    return d, polys


def load_field(name):
    """Returns (cat, cfg).  cfg: name, tag (file suffix), dpc_inject, plx_window (for the injection reference population),
    random_xy(rng) -> one random in-footprint tangent-plane position."""
    if name == "carina":
        cat = Cat(load_gaia())
        def random_xy(rng):
            while True:
                x = rng.uniform(400, NX - 400); y = rng.uniform(400, NY - 400)
                if not is_blank(cat.mask, x, y):
                    ra, dec = cat.wcs.pix2world(x, y)
                    return [float(v) for v in local_xy(ra, dec, *cat.wcs.crval)]
        return cat, dict(name="carina", tag="", dpc_inject=D_CARINA_PC, plx_window=PLX_CARINA, random_xy=random_xy)
    if name == "orion":
        d, polys = orion_polys()
        cen = np.array([p.mean(0) for p in polys]); tangent = (float(cen[:, 0].mean()), float(cen[:, 1].mean()))
        fp = Footprint(polys, tangent, margin_arcsec=5.5, nmin=1)
        g = pd.read_parquet(os.path.join(W, "gaia_orion.parquet"))
        cat = Cat(g, tangent=tangent, fp=fp)
        fpi = Footprint(polys, tangent, margin_arcsec=45.0, nmin=1)
        X0, X1, Y0, Y1 = cat.X[cat.inb].min(), cat.X[cat.inb].max(), cat.Y[cat.inb].min(), cat.Y[cat.inb].max()
        def random_xy(rng):
            while True:
                x = rng.uniform(X0, X1); y = rng.uniform(Y0, Y1)
                if fpi.contains_xy(x, y)[0]:
                    return [x, y]
        return cat, dict(name="orion", tag="_orion", dpc_inject=None, plx_window=(2.2, 2.9), random_xy=random_xy, polys=polys, index=d, tangent=tangent)
    raise ValueError(name)
