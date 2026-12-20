"""Download unTimely (neo7) epoch catalogues for the unWISE tile containing each object, keep only
primary sources within CUT_ARCMIN of the object, and save the cut to cache/untimely_cut/.
Full tile files are deleted after cutting unless KEEP=1.

Usage: untimely_fetch.py <objects.csv with columns name,ra,dec>
"""
import io, os, sys, gzip, time
from pathlib import Path
import numpy as np, pandas as pd, requests
from astropy.io import fits

ROOT = Path(__file__).resolve().parents[1]
FULL = ROOT / "cache" / "untimely"; FULL.mkdir(parents=True, exist_ok=True)
CUT = ROOT / "cache" / "untimely_cut"; CUT.mkdir(parents=True, exist_ok=True)
BASE = "https://portal.nersc.gov/project/cosmo/data/unwise/neo7/untimely-catalog"
CUT_ARCMIN = 25.0
KEEP = os.environ.get("KEEP") == "1"

def tile_for(ra, dec):
    """unWISE tile = AllWISE Atlas tile; take it from the nearest AllWISE source id."""
    for r in (3, 10, 30):
        resp = requests.get("https://irsa.ipac.caltech.edu/SCS", timeout=300,
                            params=dict(table="allwise_p3as_psd", RA=ra, DEC=dec, SR=r / 3600, format="csv"))
        resp.raise_for_status()
        t = pd.read_csv(io.StringIO(resp.text))
        if len(t):
            d = np.hypot((t.ra - ra) * np.cos(np.radians(dec)), t.dec - dec)
            return t.designation.iloc[0] if False else t.source_id.iloc[int(np.argmin(d))].split("_")[0]
    raise RuntimeError("no AllWISE source within 30 arcsec")

def cut_epoch(path, ra, dec):
    d = fits.getdata(path, 1)
    d = d[d["primary"] == 1]
    dra = (d["ra"] - ra + 180) % 360 - 180
    sep = np.hypot(dra * np.cos(np.radians(dec)), d["dec"] - dec) * 60
    d = d[sep < CUT_ARCMIN]
    cols = ["ra", "dec", "flux", "dflux", "qf", "rchi2", "fracflux", "flags_unwise", "EPOCH", "FORWARD", "MJDMEAN"]
    return pd.DataFrame({c: np.asarray(d[c]).astype(float if c not in ("flags_unwise", "EPOCH", "FORWARD") else int)
                         for c in cols})

objs = pd.read_csv(sys.argv[1])
log = []
for _, o in objs.iterrows():
    name, ra, dec = o["name"], float(o["ra"]), float(o["dec"])
    if len(list(CUT.glob(f"{name}_w2_e*.csv.gz"))) >= 10:
        print(name, "already cut"); continue
    try:
        tile = tile_for(ra, dec)
    except Exception as e:
        print(name, "tile lookup FAILED", e); log.append(dict(name=name, status="tile FAILED")); continue
    n = 0
    for band in ("w1", "w2"):
        for e in range(25):
            f = f"{tile}_{band}_e{e:03d}.cat.fits.gz"
            p = FULL / f
            if not p.exists():
                r = requests.get(f"{BASE}/{tile[:3]}/{tile}/{f}", timeout=600)
                if r.status_code == 404:
                    break
                r.raise_for_status(); p.write_bytes(r.content)
            cut_epoch(p, ra, dec).to_csv(CUT / f"{name}_{band}_e{e:03d}.csv.gz", index=False)
            n += 1
            if not KEEP and not o.get("keep_full", False):
                p.unlink()
    print(f"{name}: tile {tile}, {n} epoch files cut", flush=True)
    log.append(dict(name=name, tile=tile, n_files=n, status="ok"))
pd.DataFrame(log).to_csv(ROOT / "results" / f"untimely_fetch_log_{Path(sys.argv[1]).stem}.csv", index=False)
