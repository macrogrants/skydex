"""External calibration of Roman F062 PSF photometry against HST 2014 DOLPHOT (ACS F606W/F814W) on common isolated stars near c5.
Same ePSF/fit procedure as roman_pair.py. Outputs per-star Roman PSF flux (combined over frames, and per frame-group), aperture flux (r=3px),
and the empirical relation m_F062(Roman) - F606W vs (F606W-F814W) -> predicted F062 for c5 if unchanged."""
import os
import sys, glob, json, numpy as np, warnings, roman_datamodels as rdm
warnings.filterwarnings("ignore")
BAND = sys.argv[1] if len(sys.argv) > 1 else "f062"
sys.argv = ["x", "c5", "13.800142", "-37.734697", BAND]
exec(open("psfphot_roman.py").read().split("rows = []")[0])
from photutils.aperture import CircularAperture, CircularAnnulus, ApertureStats, aperture_photometry
import pandas as pd
C5 = (13.8001418, -37.7346935); NB = (13.800317, -37.734838); cosd = np.cos(np.radians(C5[1]))
# HST calibrators from DOLPHOT full catalogue
from astropy.io import fits; from astropy.wcs import WCS
cols = [l.strip().split(". ", 1)[1] for l in open("dolphot_c5/c5.phot.columns")]
ci = cols.index
sel = []
w0 = WCS(fits.getheader("dolphot_c5/ref_drc.chip1.fits"))
x5, y5 = 989.18, 1762.36
for line in open("dolphot_c5/c5.phot"):
    v = line.split()
    x, y = float(v[2]), float(v[3])
    if abs(x-x5) > 900 or abs(y-y5) > 900: continue
    v = np.array(v, float)
    if v[10] != 1: continue
    m6, m8 = v[ci("Instrumental VEGAMAG magnitude, ACS_F606W")]+0.087, v[ci("Instrumental VEGAMAG magnitude, ACS_F814W")]+0.424
    if not (20.5 < m6 < 24.5) or m8 > 90: continue
    if v[ci("Photometry quality flag, ACS_F606W")] > 0 or v[ci("Photometry quality flag, ACS_F814W")] > 0: continue
    if v[ci("Crowding, ACS_F606W")] > 0.08 or abs(v[ci("Sharpness, ACS_F606W")]) > 0.1: continue
    sel.append((x, y, m6, m8, v[ci("Magnitude uncertainty, ACS_F606W")]))
sel = np.array(sel); ra, de = w0.pixel_to_world_values(sel[:, 0]-0.5, sel[:, 1]-0.5)
# isolation in HST: no other DOLPHOT star brighter than m6+2.5 within 0.5" -> approximate with the selected list + skip (crowd cut handles most)
print("HST calibrator candidates:", len(sel), flush=True)
files = []
for fn in sorted(glob.glob(f"dl_roman/*_{BAND}_cal.asdf")):
    dm = rdm.open(fn); x0, y0 = [float(v) for v in dm.meta.wcs.world_to_pixel_values(*C5)]
    if 80 < x0 < 4010 and 80 < y0 < 4010: files.append(fn)
SAMEC = []
P = np.full((len(sel)+1, len(files)), np.nan); PE = P.copy(); A = P.copy()
for k, fn in enumerate(files):
    dm = rdm.open(fn); w = dm.meta.wcs; d = np.asarray(dm.data, float); dq = np.asarray(dm.dq); err = np.asarray(dm.err, float); u = float(dm.meta.photometry.pixel_area)*1e12
    e = epsf_for(fn, d, dq); bad = (dq & 0b11) != 0
    pts = [tuple(float(q) for q in w.world_to_pixel_values(a, b)) for a, b in zip(ra, de)] + [tuple(float(q) for q in w.world_to_pixel_values(*C5))]
    for i, (px, py) in enumerate(pts):
        if not (40 < px < 4050 and 40 < py < 4050): continue
        R = 15; xs, ys = int(px)-R, int(py)-R; sub = d[ys:ys+2*R+1, xs:xs+2*R+1]; msk = bad[ys:ys+2*R+1, xs:xs+2*R+1]
        _, med, std = sigma_clipped_stats(sub[~msk]); det = DAOStarFinder(fwhm=1.5, threshold=4*std)(np.where(msk, med, sub)-med)
        xy = [] if det is None else [(float(a)+xs, float(b)+ys) for a, b in zip(det["xcentroid"], det["ycentroid"])]
        extra = [tuple(float(q) for q in w.world_to_pixel_values(*NB))] if i == len(pts)-1 else []
        loc = [q for q in xy if min(np.hypot(q[0]-p[0], q[1]-p[1]) for p in [(px, py)]+extra) > 1.5] + extra + [(px, py)]
        init = Table(); init["x"] = [q[0] for q in loc]; init["y"] = [q[1] for q in loc]
        big = np.ones_like(d, bool); big[ys:ys+2*R+1, xs:xs+2*R+1] = msk
        try:
            t = PSFPhotometry(e, fit_shape=(5, 5), grouper=SourceGrouper(min_separation=8), localbkg_estimator=LocalBackground(9, 13, MMMBackground()), aperture_radius=2, xy_bounds=(0.3, 0.3))(d, error=err, mask=big, init_params=init)
            if extra: SAMEC.append(int(t["group_id"][-1]) == int(t["group_id"][-2]))
            P[i, k] = float(t["flux_fit"][-1])*u; PE[i, k] = float(t["flux_err"][-1])*u
            # isolation in Roman: nearest other detection
            nn = min([np.hypot(q[0]-px, q[1]-py) for q in xy if np.hypot(q[0]-px, q[1]-py) > 1.0] or [99])
            if nn > 4:
                ap = CircularAperture((px, py), 3); an = CircularAnnulus((px, py), 6, 10); s = ApertureStats(d, an, mask=bad).median
                if ap.to_mask(method="exact").multiply(bad.astype(float)).sum() == 0:
                    A[i, k] = float(aperture_photometry(d, ap)["aperture_sum"][0] - s*ap.area)*u
        except Exception: pass
    print(k, fn.split("/")[-1][:40], "done", flush=True)

def wm(F, E, m=None):
    m = np.ones(F.shape[1], bool) if m is None else m
    return np.nansum(F[:, m]/E[:, m]**2, 1)/np.nansum(1/E[:, m]**2, 1)
np.savez(f"calib_{BAND}.npz", sel=sel, ra=ra, de=de, P=P, PE=PE, A=A, files=np.array(files), same=np.array(SAMEC))
print("saved", flush=True)
