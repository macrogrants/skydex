"""D11 step 1: every TESS light-curve product at MAST for a TIC (all provenances), QLP / TESS-SPOC / SPOC raw SAP flux kept as
small .npz, and TESSCut 15x15 FFI cutouts of every sector reduced at once to 3x3-aperture light curves (the cutout FITS and
cube are deleted). Usage: 01_lcget.py <tic> <ra> <dec> [skip-cutout sectors, comma]"""
import sys, io, os, json, time, shutil, numpy as np, requests, warnings
warnings.filterwarnings("ignore")
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
from astroquery.mast import Observations, Tesscut
import lcm, d9lib
tic, ra, dec = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); skip = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 and sys.argv[4] else []
s = requests.Session(); c = SkyCoord(ra, dec, unit="deg"); out = {}
o = Observations.query_criteria(target_name=str(tic), dataproduct_type="timeseries", obs_collection=["TESS", "HLSP"])
out["mast_products"] = sorted({(str(r["obs_collection"]), str(r["provenance_name"]), int(r["sequence_number"]) if r["sequence_number"] is not np.ma.masked else -1, str(r["dataURL"])) for r in o})
print(tic, "MAST timeseries products:", [(a, b, d) for a, b, d, e in out["mast_products"]], flush=True); time.sleep(1)
for coll, prov, sec, uri in out["mast_products"]:
    if prov not in ("QLP", "TESS-SPOC", "SPOC") or not uri.endswith("lc.fits"): continue
    u = "https://archive.stsci.edu/hlsps/" + uri.split("mast:HLSP/")[1] if "HLSP" in uri else "https://mast.stsci.edu/api/v0.1/Download/file/?uri=" + uri
    raw = lcm.fetch(s, u); time.sleep(1)
    if raw is None: print(prov, sec, "download failed"); continue
    with fits.open(io.BytesIO(raw)) as h:
        d = h[1].data; cols = d.columns.names; t = np.array(d["TIME"], float); q = np.array(d["QUALITY"])
        col = next(k for k in ("SAP_FLUX", "PDCSAP_FLUX", "KSPSAP_FLUX") if k in cols); f = np.array(d[col], float)
    ok = np.isfinite(t) & np.isfinite(f) & (q == 0)
    np.savez_compressed(f"lc/{tic}_{prov}_{sec}.npz", t=t[ok], f=(f[ok] / np.nanmedian(f[ok])).astype("f4")); print(prov, sec, col, ok.sum(), flush=True)
secs = [int(x) for x in Tesscut.get_sectors(coordinates=c)["sector"]]; out["tesscut_sectors"] = secs; print("TESSCut sectors:", secs, flush=True)
for sec in secs:
    if sec in skip or os.path.exists(f"lc/{tic}_CUT_{sec}.npz"): continue
    if shutil.disk_usage(".").free / 2 ** 30 < 2.5: print("low disk, stop"); break
    d = f"cube/tmp_{tic}_{sec}"; os.makedirs(d, exist_ok=True)
    try:
        man = Tesscut.download_cutouts(coordinates=c, size=15, sector=sec, path=d); p = str(man["Local Path"][0])
        with fits.open(p) as h:
            D = h[1].data; w = WCS(h[2].header); t = np.array(D["TIME"], float); F = np.array(D["FLUX"], float); q = np.array(D["QUALITY"])
            x0, y0 = [float(v) for v in w.all_world2pix(ra, dec, 0)]
        ok = (q == 0) & np.isfinite(t) & np.isfinite(F).all(axis=(1, 2)); t, F = t[ok], F[ok][:, 1:14, 1:14]; xy = (x0 - 1, y0 - 1)
        if not np.median(F) > 0: print(sec, "empty cutout"); continue
        _, f3, bg = d9lib.aper_lc(t, F, xy, 1)
        np.savez_compressed(f"lc/{tic}_CUT_{sec}.npz", t=t, f=f3.astype("f4"), bg=bg.astype("f4"), xy=np.array(xy))
        print(sec, "cutout ok n=%d cadence=%.1f min pix (%.2f, %.2f)" % (len(t), np.median(np.diff(t)) * 1440, x0, y0), flush=True)
    except Exception as e: print(sec, "cutout error", repr(e)[:200], flush=True)
    finally: shutil.rmtree(d, ignore_errors=True)
    time.sleep(1)
json.dump(out, open(f"lc/{tic}_products.json", "w"), indent=0)
