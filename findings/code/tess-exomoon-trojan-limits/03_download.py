"""Download SPOC 2-min light curves for the selected hosts from the public STScI bucket (anonymous HTTPS),
keep a compact per-star table and delete the FITS files.
usage: python -I code/exomoon/03_download.py <part> <nparts>   (from project root; run 2 parts in parallel at most)
Output: work/exomoon/lc/<tic>.npz with arrays t (BTJD), f, fe (PDCSAP e-/s), sap, q (quality), cx, cy (flux-weighted
centroids), bg, sec (sector), crowd/flfr per sector. Rows with non-finite time are dropped; nothing else is filtered here."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"   # shared machine: one thread per process
import io, json, os, sys, time, urllib.request
import numpy as np
from astropy.io import fits
W = "work/exomoon"; BASE = "https://stpubdata.s3.amazonaws.com/tess/public/tid/"
UA = {"User-Agent": "astro-archive-client/1.0"}
part, nparts = int(sys.argv[1]), int(sys.argv[2])
idx = json.load(open(W + "/cat/tic_sectors.json"))
hosts = [h.strip() for h in open(W + "/cat/hosts.txt") if h.strip()]
def get(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r: return r.read()
        except Exception as e:
            err = e; time.sleep(5 * (k + 1))
    raise err
for i, tic in enumerate(hosts):
    if i % nparts != part: continue
    out = "%s/lc/%s.npz" % (W, tic)
    if os.path.exists(out): continue
    cols = {k: [] for k in ("t", "f", "fe", "sap", "q", "cx", "cy", "bg", "sec")}; meta = {}; fail = []
    for sec, fn in sorted(idx[tic]):
        t16 = "%016d" % int(tic)
        url = "%ss%04d/%s/%s/%s/%s/%s" % (BASE, sec, t16[0:4], t16[4:8], t16[8:12], t16[12:16], fn)
        try: raw = get(url)
        except Exception as e:
            fail.append([sec, fn, str(e)[:80]]); continue
        with fits.open(io.BytesIO(raw), memmap=False) as h:
            d = h[1].data; hd = h[1].header
            ok = np.isfinite(d["TIME"])
            cols["t"].append(d["TIME"][ok].astype("f8")); cols["f"].append(d["PDCSAP_FLUX"][ok].astype("f4"))
            cols["fe"].append(d["PDCSAP_FLUX_ERR"][ok].astype("f4")); cols["sap"].append(d["SAP_FLUX"][ok].astype("f4"))
            cols["q"].append(d["QUALITY"][ok].astype("i4")); cols["cx"].append(d["MOM_CENTR1"][ok].astype("f4"))
            cols["cy"].append(d["MOM_CENTR2"][ok].astype("f4")); cols["bg"].append(d["SAP_BKG"][ok].astype("f4"))
            cols["sec"].append(np.full(ok.sum(), sec, "i2"))
            meta[str(sec)] = dict(file=fn, crowdsap=float(hd.get("CROWDSAP", np.nan) or np.nan), flfrcsap=float(hd.get("FLFRCSAP", np.nan) or np.nan),
                                  cdpp1=float(hd.get("CDPP1_0", np.nan) or np.nan), exptime=float(h[1].header.get("TIMEDEL", np.nan) or np.nan) * 86400)
    if not cols["t"]:
        print("NO DATA", tic, fail, flush=True); continue
    np.savez_compressed(out, meta=json.dumps(dict(sectors=meta, failed=fail)), **{k: np.concatenate(v) for k, v in cols.items()})
    print(tic, len(meta), "sectors", "failed %d" % len(fail), flush=True)
