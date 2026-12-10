"""LoTSS-DR3 cutouts (6" and 20") and PyBDSF catalogue rows around the host.
Outputs: data/lotss_dr3_high.fits, data/lotss_dr3_low.fits, tables/lotss_dr3_sources.csv, tables/lotss_dr3_gaussians.csv,
tables/lotss_peaks.json"""
import os, json, io, sys, requests, numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
from astropy.stats import sigma_clipped_stats
import astropy.units as u
from common import *
os.makedirs("data", exist_ok=True); os.makedirs("tables", exist_ok=True)
host = SkyCoord(HOST_RA*u.deg, HOST_DEC*u.deg)
pos = host.to_string("hmsdms", sep=":", precision=3)
for tag, url in [("high", "https://lofar-surveys.org/dr3-cutout.fits"), ("low", "https://lofar-surveys.org/dr3-low-cutout.fits")]:
    fn = f"data/lotss_dr3_{tag}.fits"
    if not os.path.exists(fn):
        r = requests.get(url, params={"pos": pos, "size": 10}, headers=UA, timeout=300)
        r.raise_for_status()
        assert r.content[:6] == b"SIMPLE", r.content[:200]
        open(fn, "wb").write(r.content)
res = {}
for tag in ["high", "low"]:
    h = fits.open(f"data/lotss_dr3_{tag}.fits")[0]
    d = np.squeeze(h.data); w = WCS(h.header).celestial
    ny, nx = d.shape
    yy, xx = np.mgrid[:ny, :nx]
    c = w.pixel_to_world(xx, yy)
    sep = c.separation(host).arcsec
    pa = host.position_angle(c).deg
    ann = (sep > 162) & (sep < 290) & np.isfinite(d)   # 2.7'-4.8' annulus (cutout half-width 5')
    mean, med, rms = sigma_clipped_stats(d[ann], sigma=3)
    out = {"bmaj_arcsec": h.header.get("BMAJ", np.nan)*3600, "bkg_median_mJy": med*1e3, "rms_mJy": rms*1e3, "pixscale": abs(h.header["CDELT1"])*3600}
    # brightest pixel in NE half (PA 0-90, sep 60-150") and SW half (PA 180-270, sep 20-90"), and at host
    for name, m in [("NE", (pa > 0) & (pa < 90) & (sep > 60) & (sep < 150)), ("SW", (pa > 180) & (pa < 270) & (sep > 20) & (sep < 90)), ("core", sep < 6)]:
        dd = np.where(m & np.isfinite(d), d, -np.inf); j = np.unravel_index(np.argmax(dd), d.shape)
        out[name] = {"ra": float(c[j].ra.deg), "dec": float(c[j].dec.deg), "peak_mJy_beam": float(d[j]*1e3), "snr": float((d[j]-med)/rms),
                     "sep_host_arcsec": float(sep[j]), "pa_deg": float(pa[j])}
    res[tag] = out
json.dump(res, open("tables/lotss_peaks.json", "w"), indent=1, default=float)
print(json.dumps(res, indent=1, default=float))
# catalogue rows from the ASTRON VO TAP service
import pyvo
tap = pyvo.dal.TAPService("https://vo.astron.nl/__system__/tap/run/tap")
for t in ["main_sources", "main_gausses"]:
    cols = tap.search(f"SELECT TOP 1 * FROM lotss_dr3.{t}").to_table().colnames
    print(t, cols)
    q = f"SELECT * FROM lotss_dr3.{t} WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {HOST_RA}, {HOST_DEC}, {5/60}))"
    tb = tap.search(q).to_table()
    cc = SkyCoord(tb["ra"], tb["dec"], unit="deg")
    tb["sep_host_arcsec"] = cc.separation(host).arcsec; tb["pa_host_deg"] = host.position_angle(cc).deg
    tb.sort("sep_host_arcsec")
    tb.write(f"tables/lotss_dr3_{'sources' if t=='main_sources' else 'gaussians'}.csv", overwrite=True)
    print(len(tb), "rows within 5'")
