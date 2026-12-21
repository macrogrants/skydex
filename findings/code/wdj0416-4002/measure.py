"""measure.py: measure the DASCH plate cut-outs at the position of Gaia DR4 227766037015779200.
For each plate: re-centre on the bright neighbour (G 7.46, 59 arcsec south), then aperture sums (radius 13 arcsec) at
  - the target's position for the plate date (proper motions of both stars applied),
  - control positions the same distance from the neighbour to the south, west and east (the neighbour's halo),
  - APASS reference stars (calibration) and 'ghost' positions (reference star + the neighbour-to-target offset; a double
    exposure would put an image there for every star).
Output: plates.csv. Magnitudes are rough (photographic, blue): a straight line of log(sum) against APASS B for stars in the
cut-out, with the 9th-magnitude neighbour (B about 9.0 from Gaia colours) as the bright anchor."""
import sys, os, json, base64, gzip, io, csv, glob, numpy as np
from astropy.io import fits
from astropy.wcs import WCS
T = dict(ra=64.16317948963338, dec=40.0425632373497, pmra=-62.122, pmdec=-1.186)      # Gaia DR4, epoch 2017.5
N = dict(ra=64.16248653661366, dec=40.026249227636534, pmra=-3.325, pmdec=-19.172)    # Gaia DR3 epoch 2016.0
NB_B = 9.0
def pos(s, yr, ep): return s['ra'] + s['pmra']*(yr-ep)/3.6e6/np.cos(np.radians(s['dec'])), s['dec'] + s['pmdec']*(yr-ep)/3.6e6
ref = [r for r in csv.DictReader(io.StringIO('\n'.join(json.load(open('data/dasch_refcat.json'))))) if float(r['stdmag']) < 14.9]
lc = {}
for row in csv.DictReader(io.StringIO('\n'.join(json.load(open('data/dasch_lc.json'))))):
    lc[f"{row['series']}{int(row['plate_number']):05d}"] = row
def load(pid):
    hd = fits.open(io.BytesIO(gzip.decompress(base64.b64decode(json.load(open(f'plates/{pid}.resp'))))))
    return hd[0].data.astype(float), WCS(hd[0].header)
def apsum(im, x, y, r):
    yy, xx = np.ogrid[:im.shape[0], :im.shape[1]]; m = (xx-x)**2 + (yy-y)**2 <= r*r
    return im[m].sum(), m.sum()
def centroid(im, x, y, hw):
    x0, y0 = int(round(x)), int(round(y)); c = im[y0-hw:y0+hw+1, x0-hw:x0+hw+1]
    if c.shape != (2*hw+1, 2*hw+1): return np.nan, np.nan
    c = np.clip(c - np.percentile(c, 60), 0, None); s = c.sum()
    if s <= 0: return np.nan, np.nan
    g = np.arange(-hw, hw+1); return x0 + (c.sum(0)*g).sum()/s, y0 + (c.sum(1)*g).sum()/s
out = []
for f in sorted(glob.glob('plates/*.resp')):
    pid = os.path.basename(f)[:-5]; row = lc.get(pid)
    if row is None: continue
    yr = 2000 + (float(row['date_jd'])-2451545)/365.25
    try: im, w = load(pid)
    except Exception as e: out.append(dict(plate=pid, year=round(yr, 3), note='unreadable')); continue
    bg = np.median(im); sd = 1.4826*np.median(np.abs(im-bg)); im = im - bg
    px = 1/np.hypot(*(np.array(w.all_world2pix(N['ra'], N['dec']+1/3600., 0)) - np.array(w.all_world2pix(N['ra'], N['dec'], 0))))  # arcsec per pixel
    R = 13/px
    nra, ndec = pos(N, yr, 2016.0); tra, tdec = pos(T, yr, 2017.5)
    xn0, yn0 = map(float, w.all_world2pix(nra, ndec, 0)); xn, yn = centroid(im, xn0, yn0, int(30/px))
    if not np.isfinite(xn): out.append(dict(plate=pid, year=round(yr, 3), note='neighbour not found')); continue
    for _ in range(2): xn, yn = centroid(im, xn, yn, int(18/px))
    shift = np.hypot(xn-xn0, yn-yn0)*px
    dx = -(tra-nra)*np.cos(np.radians(ndec))*3600/px; dy = (tdec-ndec)*3600/px   # east is -x, north is +y
    def at(ddx, ddy): return apsum(im, xn+ddx, yn+ddy, R)[0]
    Fn = at(0, 0); Ft = at(dx, dy); ctrl = [at(-dx, -dy), at(-dy, dx), at(dy, -dx)]   # south, and the two sides
    # blank-sky scatter of the same aperture
    rng = np.random.default_rng(1); bl = [apsum(im, rng.uniform(40, im.shape[1]-40), rng.uniform(40, im.shape[0]-40), R)[0] for _ in range(300)]
    bmed = np.median(bl); bsd = 1.4826*np.median(np.abs(np.array(bl)-bmed))
    halo = ctrl[0]; exc = Ft - halo; exc3 = Ft - np.median(ctrl)   # main halo estimate: the mirror position south of the neighbour (a trailed image is point-symmetric); exc3 uses the median of three
    # centroid of whatever is at the target position (after removing nothing; only meaningful when exc is large)
    xc, yc = centroid(im, xn+dx, yn+dy, int(12/px)); offE = -(xc-(xn+dx))*px; offN = (yc-(yn+dy))*px
    # calibration stars and ghosts
    cal = []; gh = []
    for r in ref:
        xr0, yr0 = map(float, w.all_world2pix(float(r['ra_deg']), float(r['dec_deg']), 0))
        xr, yr_ = xr0 + (xn-xn0), yr0 + (yn-yn0)
        if not (60 < xr < im.shape[1]-60 and 60 < yr_ < im.shape[0]-60): continue
        if np.hypot(xr-xn, yr_-yn)*px < 45 or np.hypot(xr-(xn+dx), yr_-(yn+dy))*px < 30: continue
        xr2, yr2 = centroid(im, xr, yr_, int(14/px))
        if not np.isfinite(xr2) or np.hypot(xr2-xr, yr2-yr_)*px > 12: xr2, yr2 = xr, yr_
        F = apsum(im, xr2, yr2, R)[0] - bmed; cal.append((float(r['stdmag']), F))
        if float(r['stdmag']) < 13.3: gh.append((apsum(im, xr2+dx, yr2+dy, R)[0] - bmed)/max(F, 1e-9))
    mag = np.nan; ncal = 0; lim = np.nan
    good = [(m, F) for m, F in cal if F > 3*bsd]
    pts = good + [(NB_B, Fn - bmed)]
    pts = [(m, F) for m, F in pts if F > 0 and np.isfinite(F)]
    if len(good) >= 2 and len(pts) >= 3 and bsd > 0:
        m_, F_ = np.array(pts).T; c = np.polyfit(np.log10(F_), m_, 1); ncal = len(good)
        if exc > 0: mag = float(np.polyval(c, np.log10(exc)))
        lim = float(np.polyval(c, np.log10(3*bsd)))
    out.append(dict(plate=pid, year=round(yr, 3), jd=row['date_jd'], series=row['series'], dasch_lim=row['limiting_mag_local'], dasch_mag=row['magcal_magdep'],
                    arcsec_px=round(px, 2), recentre_arcsec=round(shift, 1), F_nb=round(Fn-bmed, 1), F_target=round(Ft-bmed, 1), halo=round(halo-bmed, 1), excess=round(exc, 1),
                    blank_sd=round(bsd, 1), snr=round(exc/bsd, 1), snr3=round(exc3/bsd, 1), ratio_to_nb=round(exc/max(Fn-bmed, 1e-9), 3), offE=round(offE, 1), offN=round(offN, 1),
                    n_cal=ncal, mag_est=round(mag, 2) if np.isfinite(mag) else '', lim3=round(lim, 2) if np.isfinite(lim) else '',
                    ghost_ratio_med=round(float(np.median(gh)), 3) if gh else '', n_ghost=len(gh)))
keys = []
for o in out:
    for k in o:
        if k not in keys: keys.append(k)
with open('plates.csv', 'w', newline='') as fo:
    wr = csv.DictWriter(fo, fieldnames=keys); wr.writeheader(); wr.writerows(out)
print(f"{'plate':9}{'year':>9}{'lim':>6}{'dasch':>7}{'shift':>6}{'snr':>7}{'snr3':>7}{'ratio':>7}{'offE':>6}{'offN':>6}{'ncal':>5}{'mag':>7}{'lim3':>6}{'ghost':>7}")
for o in sorted(out, key=lambda o: o['year']):
    if 'snr' not in o: print(o['plate'], o.get('note')); continue
    dm = o['dasch_mag'][:5] if o['dasch_mag'] else '-'
    print(f"{o['plate']:9}{o['year']:9.3f}{float(o['dasch_lim']):6.1f}{dm:>7}{o['recentre_arcsec']:6.1f}{o['snr']:7.1f}{o['snr3']:7.1f}{o['ratio_to_nb']:7.3f}{o['offE']:6.1f}{o['offN']:6.1f}{o['n_cal']:5d}{str(o['mag_est']):>7}{str(o['lim3']):>6}{str(o['ghost_ratio_med']):>7}")
