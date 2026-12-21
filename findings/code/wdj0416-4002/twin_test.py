"""twin_test.py: is a plate a double exposure with the offset that would put the neighbour's second image on the target?
For each plate, fetch cut-outs centred on two other 9th-magnitude stars 0.6 degrees away and measure, beside each of them, the image
at the same offset (target minus neighbour) as a fraction of the star's own image. A double exposure gives the same fraction as at
the target; a single exposure gives about zero. One request every 4 s (DASCH, anonymous)."""
import sys, os, json, base64, gzip, io, time, requests, numpy as np
from astropy.io import fits
from astropy.wcs import WCS
H = {'User-Agent': 'generic-astro-client/1.0'}; B = 'https://api.starglass.cfa.harvard.edu/public/dasch/dr7/cutout'
TEST = {'A': (64.28149056, 40.59898750), 'B': (64.92993111, 39.91555639)}      # TYC 2882-1384-1 (BT 8.92), TYC 2882-1816-1 (BT 9.07)
def get(pid, nm, ra, dec):
    f = f'twin/{pid}_{nm}.resp'
    if not os.path.exists(f):
        r = requests.post(B, json=dict(plate_id=pid, solution_number=0, center_ra_deg=ra, center_dec_deg=dec), headers=H, timeout=180); time.sleep(4)
        if r.status_code != 200: return None
        open(f, 'w').write(r.text)
    hd = fits.open(io.BytesIO(gzip.decompress(base64.b64decode(json.load(open(f)))))); h = [x for x in hd if x.data is not None][0]
    return h.data.astype(float), WCS(h.header).celestial
def ap(im, x, y, r=9):
    yy, xx = np.ogrid[:im.shape[0], :im.shape[1]]; m = (xx-x)**2+(yy-y)**2 <= r*r; return im[m].sum() if m.sum() > 200 else np.nan
for pid in sys.argv[1:]:
    yr = 1909.9 if pid < 'ac2' or pid.startswith(('ma', 'i3')) else 1939.7   # near enough for the 1935-1942 plates too (shift under 0.5 arcsec)
    dE = (1.27 + 0.0621*(2000-yr))/1.44; dN = 58.97/1.44          # offset target minus neighbour in pixels (east is -x, north is +y)
    out = []
    for nm, (ra, dec) in TEST.items():
        g = get(pid, nm, ra, dec)
        if g is None: out.append(f'{nm}: no cut-out'); continue
        im, w = g; im = im - np.nanmedian(im); x0, y0 = [float(v) for v in w.all_world2pix([[ra, dec]], 0)[0]]
        if abs(np.nanmin(im)) > abs(np.nanmax(im)): im = -im
        yy, xx = np.mgrid[:im.shape[0], :im.shape[1]]; k = (np.abs(xx-x0) < 40) & (np.abs(yy-y0) < 40); sm = np.where(k, im, -np.inf)
        from scipy.ndimage import gaussian_filter
        sm = np.where(k, gaussian_filter(im, 3), -np.inf); py, px = np.unravel_index(np.argmax(sm), sm.shape)
        rng = np.random.default_rng(1); bl = [ap(im, rng.uniform(60, 770), rng.uniform(60, 770)) for _ in range(200)]; sd = 1.4826*np.nanmedian(np.abs(np.array(bl)-np.nanmedian(bl))); bg = np.nanmedian(bl)
        F0 = ap(im, px, py)-bg; Ft = ap(im, px-dE, py+dN)-bg; Fm = ap(im, px+dE, py-dN)-bg; Fe = ap(im, px-dN, py)-bg; Fw = ap(im, px+dN, py)-bg
        out.append(f'{nm}: star snr {F0/sd:5.1f}, shift {np.hypot(px-x0, py-y0)*1.44:4.1f}"; at the offset {Ft/F0:+.2f} (snr {Ft/sd:+.1f}); mirror {Fm/F0:+.2f}, east {Fe/F0:+.2f}, west {Fw/F0:+.2f}')
    print(pid, ' | '.join(out), flush=True)
