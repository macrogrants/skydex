"""CCD footprints of the DECam field for one night (from the WCS headers of the middle complete exposure), separation of each CCD from
Neptune, and the CCD and pixel of each known Neptunian moon at the reference time (JPL Horizons, observer 807).
usage: python -I code/satellite/B4a_ccd_map.py <caldat>  -> work/satellite/B4/ccdmap_<caldat>.csv, moons_<caldat>.csv"""
import sys, os, json, re, warnings, numpy as np, pandas as pd, requests
warnings.simplefilter("ignore")
from astropy.io import fits
from astropy.wcs import WCS
night = sys.argv[1]; W = "work/satellite"; D = "%s/decam/%s" % (W, night); M = pd.read_csv(D + "/manifest.csv"); M = M[[os.path.exists("%s/%s" % (D, f)) for f in M.fn]].reset_index(drop=True)
CFG = json.load(open("%s/B4/config_%s.json" % (W, night))); EPH = np.array(CFG["eph"]); fn = M.fn.iloc[len(M) // 2]; rows = []; wcs = {}
with fits.open("%s/%s" % (D, fn)) as hd:
    mjd = float(hd[0].header["MJD-OBS"]) + 60 / 86400.0; nra = np.interp(mjd, EPH[:, 0], EPH[:, 1]); ndec = np.interp(mjd, EPH[:, 0], EPH[:, 2])
    for h in hd[1:]:
        w = WCS(h.header); wcs[h.name] = w; ny, nx = h.header["NAXIS2"], h.header["NAXIS1"]; c = w.all_pix2world([[nx / 2, ny / 2]], 0)[0]
        sep = np.degrees(np.arccos(np.clip(np.sin(np.radians(c[1])) * np.sin(np.radians(ndec)) + np.cos(np.radians(c[1])) * np.cos(np.radians(ndec)) * np.cos(np.radians(c[0] - nra)), -1, 1)))
        rows.append(dict(ccd=h.name, ccdnum=h.header.get("CCDNUM"), ra=c[0], dec=c[1], sep_neptune_deg=sep, nx=nx, ny=ny, fwhm_px=h.header.get("FWHM")))
C = pd.DataFrame(rows); C.to_csv("%s/B4/ccdmap_%s.csv" % (W, night), index=False); print(fn, "mjd %.5f Neptune %.5f %.5f; %d CCDs; separation from Neptune %.2f to %.2f deg" % (mjd, nra, ndec, len(C), C.sep_neptune_deg.min(), C.sep_neptune_deg.max()))
UA = {"User-Agent": "python-requests"}; out = []
for cmd in ["802", "809", "810", "811", "812", "813", "85051", "85052"]:
    try:
        r = requests.get("https://ssd.jpl.nasa.gov/api/horizons.api", params=dict(format="text", COMMAND="'%s'" % cmd, OBJ_DATA="NO", MAKE_EPHEM="YES", EPHEM_TYPE="OBSERVER", CENTER="'807'", TLIST="'%.6f'" % (mjd + 2400000.5),
                         QUANTITIES="'1,3,9'", ANG_FORMAT="DEG", CSV_FORMAT="YES", EXTRA_PREC="YES"), headers=UA, timeout=120); s = r.text
        if "$$SOE" not in s: print(cmd, "not resolved by Horizons:", " ".join(s.split())[:160]); continue
        nm = re.search(r"Target body name: (.*?)\s{2,}", s).group(1); p = s[s.index("$$SOE") + 5:s.index("$$EOE")].strip().split(","); ra, dec = float(p[3]), float(p[4]); hit = None
        for k, w in wcs.items():
            x, y = w.all_world2pix([[ra, dec]], 0)[0]
            if 0 <= x < 2046 and 0 <= y < 4094: hit = (k, x, y)
        out.append(dict(name=nm, ra=ra, dec=dec, ra_rate=float(p[5]), dec_rate=float(p[6]), V=p[7].strip(), ccd=hit[0] if hit else "", x=hit[1] if hit else np.nan, y=hit[2] if hit else np.nan,
                        dE_arcsec=(ra - nra) * np.cos(np.radians(dec)) * 3600, dN_arcsec=(dec - ndec) * 3600, mjd=mjd)); print(out[-1])
    except Exception as e: print(cmd, "FAILED", repr(e)[:100])
pd.DataFrame(out).to_csv("%s/B4/moons_%s.csv" % (W, night), index=False)
