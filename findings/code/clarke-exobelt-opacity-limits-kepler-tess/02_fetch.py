"""Download the light curves of the targets from the public STScI bucket (anonymous HTTPS), reduce each
target to one compact npz, and delete the FITS files.  Run with `python -I` (reads downloaded files).

  Kepler short cadence: *_slc.fits   Kepler long cadence: *_llc.fits   TESS: 2-minute *_lc.fits
  (TESS sectors observed at 20 s also have a 2-minute file; the 2-minute product is used throughout.)
Kept per point: TIME (mission days), PDCSAP_FLUX and SAP_FLUX each divided by the file median,
quality == 0 and finite only; `seg` is the file index.
"""
import os, sys, json, re, shutil
import numpy as np, pandas as pd, requests
from astropy.io import fits

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
W = os.path.join(ROOT, "work", "exobelt")
B = "https://stpubdata.s3.amazonaws.com/"
s = requests.Session(); s.headers["User-Agent"] = "exobelt-search/0.1"


def get(key, dest):
    for a in range(6):
        try:
            r = s.get(B + key, timeout=300); r.raise_for_status()
            open(dest, "wb").write(r.content); return
        except Exception as e:
            if a == 5: raise


def slug(name): return re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_")


def main():
    tg = pd.read_csv(os.path.join(W, "targets", "targets.csv"))
    inv = json.load(open(os.path.join(W, "targets", "s3_inventory.json")))
    os.makedirs(os.path.join(W, "lc"), exist_ok=True)
    done = set()
    for _, r in tg.iterrows():
        host = slug(r.hostname) + "__" + r.cadence
        if host in done: continue
        done.add(host)
        out = os.path.join(W, "lc", host + ".npz")
        if os.path.exists(out): continue
        if r.cadence == "kepler_sc": keys = inv[f"kep{int(r.kepid)}"]["slc"]
        elif r.cadence == "kepler_lc": keys = inv[f"kep{int(r.kepid)}"]["llc"]
        else: keys = [k for k in inv[f"tic{int(r.tic)}"]["lc"] if "fast-lc" not in k]
        raw = os.path.join(W, "raw", host); os.makedirs(raw, exist_ok=True)
        T, F, S, G = [], [], [], []
        for i, k in enumerate(sorted(keys)):
            dest = os.path.join(raw, os.path.basename(k))
            get(k, dest)
            with fits.open(dest) as h:
                d = h[1].data
                q = d["SAP_QUALITY"] if "SAP_QUALITY" in d.names else d["QUALITY"]
                t = np.array(d["TIME"], float); f = np.array(d["PDCSAP_FLUX"], float); sp = np.array(d["SAP_FLUX"], float)
            ok = (q == 0) & np.isfinite(t) & np.isfinite(f) & np.isfinite(sp)
            if ok.sum() < 50: os.remove(dest); continue
            T.append(t[ok]); F.append(f[ok] / np.nanmedian(f[ok])); S.append(sp[ok] / np.nanmedian(sp[ok])); G.append(np.full(ok.sum(), i))
            os.remove(dest)
        shutil.rmtree(raw, ignore_errors=True)
        t = np.concatenate(T); o = np.argsort(t)
        np.savez_compressed(out, t=t[o], f=np.concatenate(F)[o].astype("f8"), sap=np.concatenate(S)[o].astype("f8"),
                            seg=np.concatenate(G)[o].astype("i4"), files=np.array(sorted(keys)))
        print(host, len(keys), "files", t.size, "points", f"{t.min():.2f}-{t.max():.2f}", flush=True)


if __name__ == "__main__":
    main()
