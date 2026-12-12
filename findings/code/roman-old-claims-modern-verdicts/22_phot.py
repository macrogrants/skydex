"""Roman aperture photometry, centroid and concentration for a list of sky positions, in every filter that covers them.

Usage : 22_phot.py <positions.csv> <out.csv> [max exposures per filter, default 2]
        positions.csv columns: id,label,ra,dec[,pmra,pmdec]  (ICRS degrees at epoch 2016.0 if pmra/pmdec [mas/yr] are given; they are
        propagated to each exposure's date; otherwise the position is used as it is)
Output: one row per (id, exposure): filter, date, AB magnitude in a 3-pixel-radius aperture (aperture correction NOT applied: about
        -0.15 to -0.25 mag depending on filter; colours between neighbouring filters are affected by a few 0.01 mag), error,
        centroid offset from the predicted position (arcsec east, north), concentration c = flux(r<1.5 px) / flux(r<4 px)
        (point sources: about 0.45 to 0.6 depending on filter; extended objects lower), saturation flag, bad-pixel count.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oplib as o, romancut as rc, sheetlib as sl
import numpy as np, pandas as pd

P = pd.read_csv(sys.argv[1]); out = sys.argv[2]; NMAX = int(sys.argv[3]) if len(sys.argv) > 3 else 2
rows = []
for t in P.itertuples():
    cov = rc.covering(t.ra, t.dec, margin_px=30)
    if len(cov) == 0:
        rows.append(dict(id=t.id, label=t.label, note="no coverage")); continue
    for f in [f for f in sl.FILT_ORDER if f in set(cov.filt)]:
        cc = cov[cov.filt == f].sort_values(["exptime", "start"], ascending=[False, True]).head(NMAX)
        for c in cc.itertuples():
            try:
                ep = sl.year_of(c.start); ra, dec = t.ra, t.dec
                if "pmra" in P.columns and np.isfinite(getattr(t, "pmra", np.nan)):
                    dec = t.dec + t.pmdec * (ep - 2016.0) / 3.6e6; ra = t.ra + t.pmra * (ep - 2016.0) / 3.6e6 / np.cos(np.radians(t.dec))
                k = rc.cutout(c.prog, c.exp, c.det, f, ra, dec, half=22)
                x, y, pk, bkg, sat = rc.centroid(k, k["xc"], k["yc"], box=5)
                fl, er, ab = rc.aper(k, x, y, r=3.0)
                f15, _, _ = rc.aper(k, x, y, r=1.5); f40, _, _ = rc.aper(k, x, y, r=4.0)
                r1, d1 = rc.cut_radec(k, x, y); dx, dy = o.tan_forward(float(r1), float(d1), ra, dec)
                yy, xx = np.mgrid[:k["data"].shape[0], :k["data"].shape[1]]; m = np.hypot(xx - x, yy - y) < 4
                nbad = int(((k["dq"][m] & 1) > 0).sum()); nsat = int(((k["dq"][m] & 2) > 0).sum())
                rows.append(dict(id=t.id, label=t.label, filt=f, prog=c.prog, exp=c.exp, det=c.det, start=c.start, exptime=c.exptime, epoch=ep, flux_njy=fl, err_njy=er, ab=ab,
                                 ab_err=(1.0857 * er / fl if fl > 0 else np.nan), dx_arcsec=float(dx), dy_arcsec=float(dy), conc=(f15 / f40 if f40 > 0 else np.nan), peak=pk, sat=bool(sat) or nsat > 0, nbad=nbad,
                                 xdet=k["x0"] + x, ydet=k["y0"] + y))
            except Exception as e:
                rows.append(dict(id=t.id, label=t.label, filt=f, exp=c.exp, det=c.det, note="failed %r" % (e,)))
    print(t.id, t.label, "done", flush=True)
R = pd.DataFrame(rows); R.to_csv(out, index=False)
if "ab" in R.columns:
    g = R.dropna(subset=["ab"]).groupby(["id", "label", "filt"]).agg(ab=("ab", "median"), err=("ab_err", "median"), conc=("conc", "median"), sat=("sat", "max"), dx=("dx_arcsec", "median"), dy=("dy_arcsec", "median"), n=("ab", "size")).reset_index()
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
    print(g.round(3).to_string(index=False))
