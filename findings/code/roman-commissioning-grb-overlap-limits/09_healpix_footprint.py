"""Raster of the Roman imaging footprint on a HEALPix grid (nside 2048, nested, 1.7 arcmin pixels), with the
exposure list of every pixel, for the probability-weighted overlap with degree-scale burst localisations.

A pixel is covered by an exposure if its centre lies inside one of the 18 detector outlines.
Control: covered area (pixels x pixel area) against the Monte Carlo area of 06_overlap_lists.py (229 deg2).
Inputs : fp.py inputs    Outputs: work/grb/hpx_footprint.npz (pix, exp index pairs; exposure mjd/filter/exptime tables)
Run    : sh code/grb/gate.sh .venv/bin/python code/grb/09_healpix_footprint.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fp import *
from astropy_healpix import HEALPix
import astropy.units as u
NS = 2048; H = HEALPix(nside=NS, order="nested")
F = Footprint(imaging_only=True); e = F.e; P = F.P
pp = []; ee = []
for n in range(len(e)):
    cu = unit(P[n, :, :, 0], P[n, :, :, 1]).reshape(-1, 3).mean(0); cu /= np.linalg.norm(cu)
    ra0 = np.degrees(np.arctan2(cu[1], cu[0])) % 360; dec0 = np.degrees(np.arcsin(cu[2]))
    pix = H.cone_search_lonlat(ra0 * u.deg, dec0 * u.deg, 0.6 * u.deg)
    lon, lat = H.healpix_to_lonlat(pix); x, y = tan_forward(lon.deg, lat.deg, (ra0, dec0)); inside = np.zeros(len(pix), bool)
    for k in range(18):
        X, Y = tan_forward(P[n, k, :, 0], P[n, k, :, 1], (ra0, dec0))
        area = 0.5 * np.sum(X * np.roll(Y, -1) - np.roll(X, -1) * Y); sg = 1.0 if area > 0 else -1.0; ok = np.ones(len(pix), bool)
        for i in range(4):
            j = (i + 1) % 4; ok &= sg * ((X[j] - X[i]) * (y - Y[i]) - (Y[j] - Y[i]) * (x - X[i])) >= 0
        inside |= ok
    pp.append(pix[inside]); ee.append(np.full(inside.sum(), n, np.int32))
    if n % 2000 == 0: print(n, len(e), flush=True)
pp = np.concatenate(pp); ee = np.concatenate(ee)
np.savez_compressed(os.path.join(W, "hpx_footprint.npz"), pix=pp, exp=ee, nside=NS, mjd=e.mjd_mid.values, exptime=e.exptime.values, filt=e.filt.values.astype(str), prog=e.prog.values, expname=e.exp.values.astype(str))
a = len(np.unique(pp)) * H.pixel_area.to(u.deg ** 2).value
print("pairs %d; unique pixels %d; covered area %.2f deg2 (Monte Carlo control 229.2 deg2)" % (len(pp), len(np.unique(pp)), a))
