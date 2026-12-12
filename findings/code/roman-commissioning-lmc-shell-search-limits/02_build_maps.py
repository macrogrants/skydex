import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
"""Build retained 20x20-binned tiles (250x250, 1.10 arcsec bins) from the chosen
single-exposure F146 L3 coadd per sky cell (RULES.md sections 1-2).
Usage: 02_build_maps.py <parity 0|1>   (two workers split cells by parity)
One coadd on disk at a time; deleted after binning. Bright-star dilation is
implemented at binned level: bins with >20% native pixels above 50 nJy/pix are
invalid, then the invalid mask is dilated by 2 bins (2.2 arcsec)."""
import csv, json, math, sys, time
import numpy as np
sys.path.insert(0, "code")
from s3util import get

BIN = 20
def loadgate():
    return float(open("/proc/loadavg").read().split()[0])

def tan_wcs(wi):
    """TAN WCS for a sky cell validated against its s_region corners."""
    from astropy.wcs import WCS
    import re as _re
    nums = [float(x) for x in _re.findall(r"-?\d+\.\d+(?:e[+-]?\d+)?", wi["s_region"])]
    poly = [(nums[i], nums[i+1]) for i in range(0, len(nums)-1, 2)]
    ra0, dec0 = float(wi["ra"]), float(wi["dec"])
    scale = float(wi["pixel_scale"])  # deg/pix
    theta = math.radians(float(wi.get("orientation", 0.0)))
    corners_px = [(0, 4999), (4999, 4999), (4999, 0), (0, 0)]
    best = None
    for s1 in (1, -1):
        for s2 in (1, -1):
            for swap in (False, True):
                w = WCS(naxis=2)
                w.wcs.crpix = [2500.5, 2500.5]
                w.wcs.crval = [ra0, dec0]
                w.wcs.ctype = ["TAN", "TAN"]
                c, s = math.cos(theta), math.sin(theta)
                cd = scale * np.array([[s1*c, s2*s], [-s1*s, s2*c]])
                if swap:
                    cd = cd.T
                w.wcs.cd = cd
                got = []
                for (x, y) in corners_px:
                    try:
                        ra, dec = w.pixel_to_world_values(x, y)
                        got.append((float(ra), float(dec)))
                    except Exception:
                        got.append((1e9, 1e9))
                def sep(a, b):
                    return math.hypot((a[0]-b[0])*math.cos(math.radians(dec0)), a[1]-b[1])*3600
                err = min(sum(sep(got[i], poly[(i+k) % 4]) for i in range(4)) for k in range(4))
                if best is None or err < best[0]:
                    best = (err, w)
    return best[1], best[0]

def main():
    parity = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    rows = list(csv.DictReader(open("work/muse_snr/inventory.csv")))
    rows = [r for i, r in enumerate(rows) if i % 2 == parity]
    os.makedirs("work/muse_snr/tiles", exist_ok=True)
    import asdf
    from scipy import ndimage
    done = fail = 0
    for idx, r in enumerate(rows):
        out = f"work/muse_snr/tiles/{r['cell']}.npz"
        if os.path.exists(out):
            continue
        while loadgate() >= 26.0:   # load gate re-checked before each (re)launch step
            time.sleep(15)
        dest = f"work/muse_snr/dl/current{parity}.asdf"
        t0 = time.time()
        try:
            get(r["key"], dest)
            asn_key = r["key"].replace("_coadd.asdf", "_asn.json")
            import requests
            asn = requests.get("https://stpubdata.s3.amazonaws.com/" + asn_key,
                               timeout=60, headers={"User-Agent": "muse-snr-search/1.0"}).json()
            members = asn["products"][0]["members"]
            with asdf.open(dest) as af:
                m = af["roman"]
                data = np.array(m.data, dtype=np.float64)
                err = np.array(m.err, dtype=np.float64)
                wi = dict(m.meta.wcsinfo)
                exptime = float(m.meta.coadd_info.exposure_time)
                tfirst = str(m.meta.coadd_info.time_first)
            w, werr = tan_wcs(wi)
            valid = np.isfinite(data) & np.isfinite(err)
            bright = valid & (data > 50.0)
            d0 = np.where(valid, data, 0.0)
            e2 = np.where(valid, err**2, 0.0)
            sh = (250, BIN, 250, BIN)
            cnt = valid.reshape(sh).sum(axis=(1, 3))
            bsum = d0.reshape(sh).sum(axis=(1, 3))
            esum = e2.reshape(sh).sum(axis=(1, 3))
            brt = bright.reshape(sh).sum(axis=(1, 3))
            with np.errstate(invalid="ignore", divide="ignore"):
                bmean = np.where(cnt > 0, bsum / np.maximum(cnt, 1), np.nan)
                berr = np.where(cnt > 0, np.sqrt(esum) / np.maximum(cnt, 1), np.nan)
            bvalid = (cnt >= 180) & (brt <= 0.20 * 400)
            bvalid_d = ndimage.binary_dilation(~bvalid, iterations=2)  # dilate invalid by 2 bins
            bvalid = ~bvalid_d
            bmean_f = bmean.astype(np.float32)
            np.savez_compressed(out,
                data=bmean_f, err=berr.astype(np.float32), valid=bvalid,
                cell=r["cell"], visit=r["visit"], key=r["key"],
                n_asn_members=len(members), exptime=exptime, tfirst=tfirst,
                ra_c=float(wi["ra"]), dec_c=float(wi["dec"]),
                wcs_cd=w.wcs.cd, wcs_crpix=w.wcs.crpix, wcs_crval=w.wcs.crval,
                wcs_corner_err_arcsec=werr,
                valid_frac_native=float(valid.mean()), valid_frac_binned=float(bvalid.mean()))
            done += 1
            print(f"[{parity} {idx}] {r['cell']} ok {time.time()-t0:.1f}s "
                  f"validbin={bvalid.mean():.2f} members={len(members)}", flush=True)
        except Exception as e:
            fail += 1
            import traceback; traceback.print_exc()
            print(f"[{parity} {idx}] {r['cell']} FAIL {e!r}", flush=True)
        finally:
            if os.path.exists(dest):
                os.remove(dest)
    print(f"parity {parity}: done={done} fail={fail}", flush=True)

if __name__ == "__main__":
    main()
