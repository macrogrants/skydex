"""D9 step 3: list every TESS light-curve product at MAST for a TIC and keep the QLP (and SPOC/TESS-SPOC) light curves
as small .npz files (time, raw normalised flux, quality-filtered). Raw FITS are never written to disk.
Usage: 03_fetch.py <tic> [<tic> ...]"""
import sys, io, json, time, numpy as np, requests, warnings
warnings.filterwarnings("ignore")
from astropy.io import fits
from astroquery.mast import Observations
import lcm
s = requests.Session()
for tic in sys.argv[1:]:
    o = Observations.query_criteria(target_name=str(tic), provenance_name=["QLP", "TESS-SPOC", "SPOC"], dataproduct_type="timeseries")
    rows = sorted({(str(r["provenance_name"]), int(r["sequence_number"]), str(r["dataURL"])) for r in o if str(r["dataURL"]).endswith("lc.fits")})
    got = []
    for prov, sec, uri in rows:
        u = "https://archive.stsci.edu/hlsps/" + uri.split("mast:HLSP/")[1] if "HLSP" in uri else "https://mast.stsci.edu/api/v0.1/Download/file/?uri=" + uri
        raw = lcm.fetch(s, u); time.sleep(1.0)
        if raw is None: got.append([prov, sec, "download_failed"]); continue
        with fits.open(io.BytesIO(raw)) as h:
            d = h[1].data; cols = d.columns.names; hd = h[0].header
            t = np.array(d["TIME"], float); q = np.array(d["QUALITY"])
            col = next(c for c in ("SAP_FLUX", "PDCSAP_FLUX", "KSPSAP_FLUX", "DET_FLUX") if c in cols)
            f = np.array(d[col], float)
            bg = np.array(d["SAP_BKG"], float) if "SAP_BKG" in cols else np.full(len(t), np.nan)
            meta = {k: (hd.get(k) if not isinstance(hd.get(k), (bytes,)) else None) for k in ("CAMERA", "CCD", "TESSMAG", "RADIUS", "TEFF", "RA_OBJ", "DEC_OBJ")}
        ok = np.isfinite(t) & np.isfinite(f) & (q == 0); t, f, bg = t[ok], f[ok], bg[ok]
        if len(t) < 100: got.append([prov, sec, "short"]); continue
        f = f / np.nanmedian(f)
        np.savez_compressed(f"lc/{tic}_{prov}_{sec}.npz", t=t, f=f.astype("f4"), bg=bg.astype("f4"))
        got.append([prov, sec, col, len(t), round(float(np.median(np.diff(t)) * 1440), 1), str(meta)])
    json.dump(got, open(f"lc/{tic}_products.json", "w"), indent=0)
    print(tic, [(g[0], g[1], g[2]) + tuple(g[3:5]) for g in got], flush=True)
