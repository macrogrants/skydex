"""Fetch the one DECam detector containing each predicted position (NOIRLab SIA HDU search, matching on the
exposure core name so _v1 and _ls10 reprocessings both count). Usage: fetch_hdus.py PLAN_JSON FRAMES_DIR [threads]"""
import sys, json, warnings
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np, requests
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
SIA = "https://astroarchive.noirlab.edu/api/sia/vohdu"
UA = {"User-Agent": "astro-review/0.1"}
plan, out = json.load(open(sys.argv[1])), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
frames = plan["frames"] if isinstance(plan, dict) else plan


def contains(f, ra, dec, m=40):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            with fits.open(f) as hh:
                h = hh[1]
                x, y = WCS(h.header).all_world2pix(ra, dec, 0)
                ny, nx = h.data.shape
                return m < x < nx - m and m < y < ny - m
    except Exception:
        return False


def one(fr):
    core = "_".join(fr["image"].split("_")[:4])          # c4d_YYMMDD_HHMMSS_ooi
    dst = out / fr["image"]
    if dst.exists():
        return fr["image"], "have"
    for off in (0.5, 1.0, 0.0):
        cal = Time(fr["mjd"] - off, format="mjd").strftime("%Y-%m-%d")
        try:
            r = requests.get(SIA, params=dict(POS=f"{fr['ra']},{fr['dec']}", SIZE=0.003, instrument="decam", proc_type="instcal",
                                              prod_type="image", caldat=cal, format="json", limit=5000), timeout=180, headers=UA)
            rows = [x for x in r.json()[1:] if core in x.get("archive_filename", "")]
        except Exception as e:
            rows = []
        if rows:
            break
    if not rows:
        return fr["image"], "no SIA rows"
    rows.sort(key=lambda x: ("ls10" not in x["archive_filename"], x["archive_filename"]))
    tried = set()
    for x in rows:
        base, idx = x["url"].split("?hdus=0,")
        for k in (int(idx) + 1, int(idx), int(idx) + 2, int(idx) - 1):
            if (base, k) in tried or k < 1:
                continue
            tried.add((base, k))
            tmp = out / (fr["image"] + f".k{k}.tmp")
            try:
                g = requests.get(f"{base}?hdus=0,{k}", timeout=600, headers=UA)
                if g.status_code != 200:
                    continue
                tmp.write_bytes(g.content)
            except Exception:
                continue
            if contains(tmp, fr["ra"], fr["dec"]):
                tmp.rename(dst)
                return fr["image"], f"ok {x['archive_filename'].split('/')[-1]} hdu {k}"
            tmp.unlink(missing_ok=True)
    return fr["image"], "not on any returned detector"


with ThreadPoolExecutor(int(sys.argv[3]) if len(sys.argv) > 3 else 6) as ex:
    st = dict(ex.map(one, frames))
for k, v in st.items():
    print(k, v)
json.dump(st, open(out / "_status.json", "w"), indent=0)
