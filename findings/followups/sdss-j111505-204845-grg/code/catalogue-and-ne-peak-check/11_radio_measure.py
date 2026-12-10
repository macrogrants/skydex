"""Compact-core check at the two galaxies on the NE radio peak, in every image under data/radio/ (and data/vlass/ if present).
Per image and target: pixel value at the position, brightest pixel within r = beam/2 + 1", local 3-sigma-clipped median/rms in an
annulus, S/N of both.
Controls:
  positive  - the host core (the parent reports FIRST and VLASS detections) must be recovered;
  can-fail  - the same statistic at 3000 random blank positions in the same image: gives the false-positive rate of the
              'max within r' statistic and the S/N a target must exceed;
  injection - a beam-shaped point source of 5 x local rms added to the image at each galaxy position, then re-measured
              through the same code;
  split     - epochs/surveys are measured separately before any combination."""
import glob, json, os, sys, csv, warnings, numpy as np
warnings.simplefilter('ignore')
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
from astropy.stats import sigma_clipped_stats
import astropy.units as u
from common import *
rng = np.random.default_rng(20261210)
pk = json.load(open("tables/lotss_peaks.json"))["high"]
T = {"host (positive control)": (HOST_RA, HOST_DEC),
     "galaxy A (LS DR10 10995586140471599; NED SDSS J111510.50+205007.1)": (168.7938003732498, 20.83534368834301),
     "galaxy B (LS DR10 10995586140471553; NED WISEA J111510.06+205005.4)": (168.7921111137939, 20.83472503623826),
     "NE LoTSS 6-arcsec peak pixel": (pk["NE"]["ra"], pk["NE"]["dec"]),
     "SDSS J111507.50+205021.2 (z=0.566)": (168.78125999999997, 20.839228),
     "SW LoTSS 6-arcsec peak pixel": (pk["SW"]["ra"], pk["SW"]["dec"])}
BEAM = {"first": 5.4, "nvss": 45.0, "vlass": 2.5, "lotss_dr3_high": 6.0, "lotss_dr3_low": 20.0}   # FWHM arcsec (VLASS QL nominal)
files = sorted(glob.glob("data/radio/*.fits")) + sorted(glob.glob("data/vlass/*.fits")) + ["data/lotss_dr3_high.fits"]
rows = []; ctl = []
def measure(d, w, scale, ra, dec, beam):
    x, y = w.world_to_pixel(SkyCoord(ra*u.deg, dec*u.deg)); x = float(x); y = float(y)
    ny, nx = d.shape; yy, xx = np.mgrid[:ny, :nx]; r = np.hypot(xx - x, yy - y)*scale
    rs = beam/2 + 1.0; r1, r2 = max(4*beam, 12.0), max(12*beam, 40.0)
    ix, iy = int(round(x)), int(round(y))
    if not (0 <= ix < nx and 0 <= iy < ny): return None
    ann = (r > r1) & (r < r2) & np.isfinite(d)
    if ann.sum() < 50: return None
    _, med, rms = sigma_clipped_stats(d[ann], sigma=3)
    inner = (r <= rs) & np.isfinite(d)
    if not inner.any() or not np.isfinite(d[iy, ix]): return None
    return dict(at=float(d[iy, ix] - med), mx=float(d[inner].max() - med), rms=float(rms), x=x, y=y)
for f in files:
    key = [k for k in BEAM if k in os.path.basename(f).lower()]
    if not key: print("skip", f); continue
    beam = BEAM[key[0]]
    h = fits.open(f)[0]; d = np.squeeze(h.data).astype(float); w = WCS(h.header).celestial
    from astropy.wcs.utils import proj_plane_pixel_scales
    scale = float(np.mean(proj_plane_pixel_scales(w))*3600)
    name = os.path.basename(f)
    for tn, (ra, dec) in T.items():
        m = measure(d, w, scale, ra, dec, beam)
        if m is None: rows.append(dict(image=name, target=tn, note="outside image or no valid pixels")); continue
        row = dict(image=name, beam_arcsec=beam, target=tn, value_at_position_mJy=round(m["at"]*1e3, 3), max_within_r_mJy=round(m["mx"]*1e3, 3), local_rms_mJy=round(m["rms"]*1e3, 3),
                   snr_at_position=round(m["at"]/m["rms"], 2), snr_max_within_r=round(m["mx"]/m["rms"], 2), limit_3sigma_mJy=round(3*m["rms"]*1e3, 3), limit_5sigma_mJy=round(5*m["rms"]*1e3, 3))
        if tn.startswith("galaxy"):
            ny, nx = d.shape; yy, xx = np.mgrid[:ny, :nx]; sig = beam/scale/2.3548
            d2 = d + 5*m["rms"]*np.exp(-((xx - m["x"])**2 + (yy - m["y"])**2)/(2*sig**2))
            m2 = measure(d2, w, scale, ra, dec, beam)
            row["injected_5sigma_recovered_snr_at_position"] = round(m2["at"]/m2["rms"], 2); row["injected_5sigma_recovered_snr_max"] = round(m2["mx"]/m2["rms"], 2)
        rows.append(row)
    # can-fail control: random blank positions (>= 30" from every target, >= 12 beams/40" from the image edge)
    ny, nx = d.shape; tc = SkyCoord([v[0] for v in T.values()]*u.deg, [v[1] for v in T.values()]*u.deg)
    sn_at, sn_mx = [], []; tries = 0
    edge = max(12*beam, 40.0)/scale + 2
    if nx > 2*edge + 10:
        while len(sn_at) < 3000 and tries < 60000:
            tries += 1
            x = rng.uniform(edge, nx - edge); y = rng.uniform(edge, ny - edge); c = w.pixel_to_world(x, y)
            if c.separation(tc).arcsec.min() < 30: continue
            m = measure(d, w, scale, c.ra.deg, c.dec.deg, beam)
            if m is None or m["rms"] <= 0: continue
            sn_at.append(m["at"]/m["rms"]); sn_mx.append(m["mx"]/m["rms"])
        sn_at = np.array(sn_at); sn_mx = np.array(sn_mx)
        for r in rows:      # per-target exceedance: fraction of blank positions with a statistic at least as large
            if r.get("image") == name and "snr_at_position" in r:
                r["control_frac_ge_snr_at_position"] = round(float((sn_at >= r["snr_at_position"]).mean()), 4)
                r["control_frac_ge_snr_max_within_r"] = round(float((sn_mx >= r["snr_max_within_r"]).mean()), 4)
        ctl.append(dict(image=name, n_random=len(sn_at), frac_at_gt3=round(float((sn_at > 3).mean()), 4), frac_max_gt3=round(float((sn_mx > 3).mean()), 4), frac_max_gt5=round(float((sn_mx > 5).mean()), 4),
                        p50_max=round(float(np.percentile(sn_mx, 50)), 2), p95_max=round(float(np.percentile(sn_mx, 95)), 2), p99_max=round(float(np.percentile(sn_mx, 99)), 2), max_max=round(float(sn_mx.max()), 2),
                        p99_at=round(float(np.percentile(sn_at, 99)), 2)))
    else:
        ctl.append(dict(image=name, n_random=0))
def dump(fn, rr):
    keys = []; [keys.append(k) for r in rr for k in r if k not in keys]
    with open(fn, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); [w.writerow(r) for r in rr]
dump("tables/radio_core_check.csv", rows); dump("tables/radio_core_control.csv", ctl)
for r in rows: print({k: v for k, v in r.items()})
for r in ctl: print(r)
