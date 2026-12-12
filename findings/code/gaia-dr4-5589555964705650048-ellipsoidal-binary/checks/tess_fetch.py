"""Download TESS full-frame-image cutouts from MAST (TESSCut) for a target list.

TESSCut cuts a small pixel stack out of the calibrated full-frame images of
every sector that saw the position. Anonymous, read-only. The FITS files go
to a cache folder given on the command line; they are raw data and are not
part of the deliverable.

Usage:
  uv run --no-project --with numpy --with astropy python -I checks/tess_fetch.py \
      checks/targets.json <cache_dir> [size_pixels]
"""
import io
import json
import os
import sys
import time
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor

API = "https://mast.stsci.edu/tesscut/api/v0.1"
UA = {"User-Agent": "astro-check/1.0"}


def get(url, timeout=900, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
            time.sleep(10 * (i + 1))
    raise RuntimeError(last)


def sectors(ra, dec):
    d = json.loads(get(f"{API}/sector?ra={ra}&dec={dec}", timeout=120))
    return sorted(int(r["sector"]) for r in d["results"])


def fetch_one(job):
    key, ra, dec, sector, size, cache = job
    dest = os.path.join(cache, key, f"s{sector:04d}.fits")
    if os.path.exists(dest) and os.path.getsize(dest) > 10000:
        return key, sector, "cached", os.path.getsize(dest)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    try:
        blob = get(f"{API}/astrocut?ra={ra}&dec={dec}&y={size}&x={size}&sector={sector}")
        z = zipfile.ZipFile(io.BytesIO(blob))
        names = [n for n in z.namelist() if n.endswith(".fits")]
        if not names:
            return key, sector, "empty (no pixels on a detector)", 0
        data = z.read(names[0])
        with open(dest + ".part", "wb") as f:
            f.write(data)
        os.replace(dest + ".part", dest)
        return key, sector, "ok", len(data)
    except Exception as e:
        return key, sector, f"error: {e}", 0


def main():
    targets = json.load(open(sys.argv[1], encoding="utf-8"))
    cache = sys.argv[2]
    default_size = int(sys.argv[3]) if len(sys.argv) > 3 else 35
    jobs, log = [], {}
    for key, t in targets.items():
        try:
            secs = sectors(t["ra"], t["dec"])
        except Exception as e:
            log[key] = {"sectors": f"error: {e}"}
            continue
        log[key] = {"sectors_listed": secs, "fetched": {}}
        for s in secs:
            jobs.append((key, t["ra"], t["dec"], s, t.get("size", default_size), cache))
    with ThreadPoolExecutor(max_workers=3) as ex:
        for key, sector, status, nbytes in ex.map(fetch_one, jobs):
            log[key]["fetched"][str(sector)] = {"status": status, "bytes": nbytes}
            print(key, sector, status, nbytes, flush=True)
    json.dump(log, open(os.path.join(cache, "fetch_log.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
