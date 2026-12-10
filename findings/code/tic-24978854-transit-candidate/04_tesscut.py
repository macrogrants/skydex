"""D9 step 4: TESSCut 15x15 FFI cutouts for every sector that contains the position; the FITS is deleted after a
quality-filtered float32 cube (13x13), times and target pixel position are saved. Usage: 04_tesscut.py <tic> <ra> <dec> [sectors]"""
import sys, os, shutil, json, numpy as np, warnings
warnings.filterwarnings("ignore")
from astroquery.mast import Tesscut
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.wcs import WCS
tic, ra, dec = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); c = SkyCoord(ra, dec, unit="deg")
secs = Tesscut.get_sectors(coordinates=c); allsec = [int(x) for x in secs["sector"]]
want = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else allsec
print(tic, "sectors with FFI coverage:", allsec, flush=True)
json.dump(allsec, open(f"cube/{tic}_sectors.json", "w"))
for sec in want:
    out = f"cube/{tic}_s{sec}.npz"
    if os.path.exists(out): continue
    if shutil.disk_usage(".").free / 2 ** 30 < 2.5: print("low disk, stop"); break
    d = f"cube/tmp_{tic}_{sec}"; os.makedirs(d, exist_ok=True)
    try:
        man = Tesscut.download_cutouts(coordinates=c, size=15, sector=sec, path=d)
        p = str(man["Local Path"][0]); mb = os.path.getsize(p) / 2 ** 20
        with fits.open(p) as h:
            D = h[1].data; w = WCS(h[2].header); t = np.array(D["TIME"], float); F = np.array(D["FLUX"], float); q = np.array(D["QUALITY"])
            x0, y0 = [float(v) for v in w.all_world2pix(ra, dec, 0)]; cam, ccd = h[0].header.get("CAMERA"), h[0].header.get("CCD")
        ok = (q == 0) & np.isfinite(t) & np.isfinite(F).all(axis=(1, 2))
        np.savez_compressed(out, t=t[ok], F=F[ok][:, 1:14, 1:14].astype("f4"), xy=np.array([x0 - 1, y0 - 1]), camccd=np.array([cam, ccd]))
        print(sec, "ok n=%d cadence=%.1f min, %.0f MB raw, target pix (%.2f, %.2f) cam %s ccd %s" % (ok.sum(), np.median(np.diff(t)) * 1440, mb, x0, y0, cam, ccd), flush=True)
    except Exception as e:
        print(sec, "error", repr(e)[:200], flush=True)
    finally:
        shutil.rmtree(d, ignore_errors=True)
