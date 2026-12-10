"""P9c0002 in CFHT MegaCam exposure 2237119p (ccd05, r band, 140 s, 2017-12-26).

  python3 cfht_measure.py [2237119p_ext6.fits.fz]

Downloads the CCD from the Canadian Astronomy Data Centre if the file is absent, solves the astrometry against
Gaia DR3 (moved to the image epoch), measures the source nearest the position predicted by the orbit in p9c0002.py,
calibrates its magnitude with Gaia stars, and counts star-like sources on the chip that have no Pan-STARRS1 stack
counterpart (the chance-alignment rate). Needs numpy, scipy, astropy, rebound. Network: CADC, ESA Gaia TAP, MAST."""
import os, sys, urllib.request, urllib.parse
import numpy as np, scipy.ndimage as ni, scipy.optimize as so
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p9c0002 as P
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
import warnings; warnings.simplefilter("ignore")
fn = sys.argv[1] if len(sys.argv) > 1 else "2237119p_ext6.fits.fz"
if not os.path.exists(fn): open(fn, "wb").write(urllib.request.urlopen("https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/data/pub/CFHT/2237119p.fits.fz?cutout=%5B6%5D", timeout=600).read())
hd = [x for x in fits.open(fn) if x.data is not None][0]; H = hd.header; im = hd.data.astype(float); w = WCS(H); SC = 0.186
jd = float(H["MJD-OBS"])+float(H["EXPTIME"])/2/86400+2400000.5
ra0, dec0, dl, _ = P.eph([jd], obs=P.observer([jd], ["568"])); ra0, dec0 = ra0[0], dec0[0]; x0, y0 = w.all_world2pix(ra0, dec0, 0)
print(f"mid-exposure {Time(jd, format='jd').isot} UTC (JD {jd:.6f}); orbit prediction RA {ra0:.6f} Dec {dec0:+.6f}, geocentric distance {dl[0]:.3f} au")
def gfit(x, y, hw=7):
    i, j = int(round(float(x))), int(round(float(y)))
    if i < hw+1 or j < hw+1 or i > im.shape[1]-hw-2 or j > im.shape[0]-hw-2: return None
    st = im[j-hw:j+hw+1, i-hw:i+hw+1]; yy, xx = np.mgrid[-hw:hw+1, -hw:hw+1]; s = st-np.nanmedian(st[np.hypot(xx, yy) > hw-1.5])
    if not np.all(np.isfinite(s)) or st.max() > 40000: return None
    jm, im_ = np.unravel_index(np.argmax(ni.gaussian_filter(s, 1.2)), s.shape)
    try: p = so.least_squares(lambda p: (p[0]*np.exp(-((xx-p[1])**2+(yy-p[2])**2)/(2*p[3]**2))-s).ravel(), [max(s[jm, im_], 1), im_-hw, jm-hw, 1.8], bounds=([0, -hw, -hw, 0.4], [np.inf, hw, hw, 6])).x
    except Exception: return None
    # second moments, to tell cosmic-ray streaks from stars
    m = np.clip(s, 0, None)*(np.hypot(xx-p[1], yy-p[2]) < 5); f = m.sum(); cx, cy = (m*xx).sum()/f, (m*yy).sum()/f
    l = np.linalg.eigvalsh([[(m*(xx-cx)**2).sum()/f, (m*(xx-cx)*(yy-cy)).sum()/f], [(m*(xx-cx)*(yy-cy)).sum()/f, (m*(yy-cy)**2).sum()/f]])
    return i+p[1], j+p[2], p[0]*2*np.pi*p[3]**2, p[3]*2.355*SC, p[0], np.sqrt(max(l[0], 1e-9))*2.355*SC
# Gaia DR3 on the chip
q = f"SELECT ra,dec,pmra,pmdec,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra0:.5f},{dec0:.5f},0.25)) AND phot_g_mean_mag<20.5"
txt = urllib.request.urlopen("https://gea.esac.esa.int/tap-server/tap/sync?"+urllib.parse.urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q)), timeout=180).read().decode()
G = np.array([[float(v) if v not in ("", "null") else np.nan for v in l.split(",")] for l in txt.strip().splitlines()[1:]]); dty = (jd-2457389.0)/365.25
gra = G[:, 0]+np.nan_to_num(G[:, 2])*dty/3.6e6/np.cos(np.radians(G[:, 1])); gdec = G[:, 1]+np.nan_to_num(G[:, 3])*dty/3.6e6; gx, gy = w.all_world2pix(gra, gdec, 0); C = []
for a, d, x, y, g, bp, rp in zip(gra, gdec, gx, gy, G[:, 4], G[:, 5], G[:, 6]):
    if not (45 < x < im.shape[1]-45 and 15 < y < im.shape[0]-15): continue
    c = gfit(x, y)
    if c and np.hypot(c[0]-x, c[1]-y) < 5 and c[4] > 30: C.append((a, d, c[0], c[1], c[2], c[3], g, bp-rp))
C = np.array(C); wa, wd = w.all_pix2world(C[:, 2], C[:, 3], 0); dx = (C[:, 0]-wa)*np.cos(np.radians(C[:, 1]))*3600; dy = (C[:, 1]-wd)*3600
X = (C[:, 2]-1056)/1000; Y = (C[:, 3]-2322)/1000; A = np.c_[np.ones(len(C)), X, Y, X*X, X*Y, Y*Y]; m = np.ones(len(C), bool)
for it in range(4):
    cx = np.linalg.lstsq(A[m], dx[m], rcond=None)[0]; cy = np.linalg.lstsq(A[m], dy[m], rcond=None)[0]; r = np.hypot(dx-A@cx, dy-A@cy); m = r < 3*1.4826*np.median(r[m])/0.67
print(f"Gaia DR3 stars measured: {len(C)}, used {m.sum()}; quadratic correction to the archive WCS, rms {np.sqrt(np.mean((dx[m]-A[m]@cx)**2)):.3f}\" in RA and {np.sqrt(np.mean((dy[m]-A[m]@cy)**2)):.3f}\" in Dec; star FWHM {np.median(C[:, 5]):.2f}\"")
def sky(x, y):
    xq, yq = (x-1056)/1000, (y-2322)/1000; v = np.array([1, xq, yq, xq*xq, xq*yq, yq*yq]); a, d = [float(t) for t in w.all_pix2world(x, y, 0)]; return a+v@cx/3600/np.cos(np.radians(d)), d+v@cy/3600
ok = np.isfinite(C[:, 7]) & (C[:, 7] > 0.5) & (C[:, 7] < 1.8) & (C[:, 6] > 16.5); col = C[ok, 7]
rg = C[ok, 6]+0.12879-0.24662*col+0.027464*col**2+0.049465*col**3              # r from Gaia G and BP-RP (Evans et al. 2018)
zps = rg+2.5*np.log10(C[ok, 4]); zp = np.median(zps); print(f"zero point from {ok.sum()} Gaia stars: {zp:.2f}, scatter {1.4826*np.median(np.abs(zps-zp)):.2f} mag")
# the source nearest the prediction
hw = 40; i0, j0 = int(round(float(x0))), int(round(float(y0))); st = im[j0-hw:j0+hw+1, i0-hw:i0+hw+1]; med = np.nanmedian(st); sig = 1.4826*np.nanmedian(np.abs(st-med)); sm = ni.gaussian_filter(st-med, 1.5)
best = None
for j, i in zip(*np.where((sm == ni.maximum_filter(sm, 9)) & (sm > 5*sig/np.sqrt(4*np.pi*1.5**2)))):
    c = gfit(i0-hw+i, j0-hw+j)
    if not c: continue
    a, d = sky(c[0], c[1]); sep = np.hypot((a-ra0)*np.cos(np.radians(dec0)), d-dec0)*3600
    if best is None or sep < best[0]: best = (sep, a, d, c)
sep, a, d, c = best
print(f"nearest source: pixel {c[0]:.2f}, {c[1]:.2f}; RA {a:.6f} Dec {d:+.6f}; {sep:.2f}\" from the prediction (dRA {(a-ra0)*np.cos(np.radians(dec0))*3600:+.2f}\", dDec {(d-dec0)*3600:+.2f}\")")
print(f"   r = {zp-2.5*np.log10(c[2]):.2f}, FWHM {c[3]:.2f}\", minor-axis width {c[5]:.2f}\", S/N about {c[2]/np.sqrt(4*np.pi*(c[3]/2.355/SC)**2)/sig:.0f}")
# star-like sources on the chip without a Pan-STARRS1 stack counterpart
d_ = im[:, 32:2080]; bg = ni.zoom(ni.median_filter(d_[::8, ::8], 25), 8, order=1); bg = np.pad(bg, ((0, max(0, d_.shape[0]-bg.shape[0])), (0, max(0, d_.shape[1]-bg.shape[1]))), mode="edge")[:d_.shape[0], :d_.shape[1]]
sg = 1.4826*np.nanmedian(np.abs(d_-np.nanmedian(d_))); sm = ni.gaussian_filter(d_-bg, 1.7); ys, xs = np.where((sm == ni.maximum_filter(sm, 11)) & (sm > 12*sg/np.sqrt(4*np.pi*1.7**2))); S = []
for y, x in zip(ys, xs):
    c2 = gfit(x+32, y)
    if c2: S.append(c2)
S = np.array(S); sra, sdec = w.all_pix2world(S[:, 0], S[:, 1], 0); rc, dc = [float(t) for t in w.all_pix2world(1056, 2322, 0)]
u = "https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/stack.csv?"+urllib.parse.urlencode({"ra": rc, "dec": dc, "radius": 0.16, "columns": "[raMean,decMean]", "pagesize": 100000})
PS = np.array([[float(v) for v in l.split(",")[:2]] for l in urllib.request.urlopen(u, timeout=300).read().decode().strip().splitlines()[1:]])
near = np.array([np.min(np.hypot((PS[:, 0]-a_)*np.cos(np.radians(dc)), PS[:, 1]-b_))*3600 for a_, b_ in zip(sra, sdec)]); mag = zp-2.5*np.log10(S[:, 2])
sel = (mag > 21.3) & (mag < 22.4) & (S[:, 3] > 0.55) & (S[:, 3] < 1.0); un = sel & (near > 2); area = 2048*4612*SC**2
print(f"detections above 12 sigma: {len(S)}; Pan-STARRS1 stack sources in the cone: {len(PS)}")
print(f"star-like sources with 21.3 < r < 22.4: {sel.sum()}; without a Pan-STARRS1 source within 2\": {un.sum()}")
for k in np.where(un)[0]: print(f"   pixel {S[k, 0]:7.1f} {S[k, 1]:7.1f}  r {mag[k]:.2f}  FWHM {S[k, 3]:.2f}\"  minor-axis width {S[k, 5]:.2f}\"  nearest Pan-STARRS1 source {near[k]:.1f}\"" + ("   <- narrower than the seeing: cosmic ray" if S[k, 5] < 0.5 else ""))
real = un & (S[:, 5] >= 0.5); print(f"excluding cosmic rays: {real.sum()} on {area/3600:.0f} arcmin^2, this object included; chance of an unrelated one within 0.3\" of a given point: {(real.sum()-1)*np.pi*0.09/area:.1e}")
