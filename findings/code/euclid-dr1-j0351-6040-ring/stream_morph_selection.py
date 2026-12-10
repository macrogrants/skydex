"""Stream every Euclid DR1 MER FINAL-MORPH catalogue from the public IRSA S3 bucket
(nasa-irsa-euclid-dr1) and keep only rows that pass loose pre-selection cuts, plus a
0.2% random control of galaxies that have Zoobot predictions.

Usage: python3 -I 01_stream_morph.py morphkeys.txt OUTDIR [NTHREADS]
morphkeys.txt: "<s3 key> <size>" per line (from an S3 ListObjectsV2 of
dr1/catalogs/MER_FINAL_CATALOG/). Where a tile has more than one file, the newest
(timestamp in the file name) is used.

Flags (bit mask in column SEL):
 1 RINGLIKE  : Sersic n(VIS) < 0.6 and concentration < 2.3 and FLUX_RADIUS > 8 px
               (central light deficit; collisional/polar rings and ring-dominated systems)
 2 DISTURBED : Zoobot MERGING_MERGER > 60 or MERGING_MAJOR_DISTURBANCE > 50 (percent)
 4 ASYM      : CAS asymmetry > 0.6 and FLUX_RADIUS > 10 px
 8 CONTROL   : random 0.2% of rows with Zoobot predictions (seeded per tile)
Only rows with Zoobot predictions (the bright, resolved subset) are considered.
"""
import io, os, sys, re, json, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from astropy.io import fits

B = "https://nasa-irsa-euclid-dr1.s3.us-east-1.amazonaws.com/"
KEEP = ['OBJECT_ID', 'CONCENTRATION', 'ASYMMETRY', 'SMOOTHNESS', 'GINI', 'MOMENT_20', 'FLUX_RADIUS',
        'SERSIC_SERSIC_VIS_RADIUS', 'SERSIC_SERSIC_VIS_AXIS_RATIO', 'SERSIC_SERSIC_VIS_INDEX',
        'SERSIC_VISNIR_REDUCED_CHI2', 'SERSIC_ANGLE', 'MERGING_MERGER', 'MERGING_MAJOR_DISTURBANCE',
        'MERGING_MINOR_DISTURBANCE', 'MERGING_NONE', 'SMOOTH_OR_FEATURED_SMOOTH',
        'SMOOTH_OR_FEATURED_FEATURED_OR_DISK', 'DISK_EDGE_ON_YES', 'HAS_SPIRAL_ARMS_YES', 'BAR_STRONG',
        'BAR_WEAK', 'BULGE_SIZE_NONE', 'HOW_ROUNDED_IN_BETWEEN']


def newest_per_tile(lines):
    best = {}
    for ln in lines:
        key = ln.split()[0]
        tile = key.split('/')[3]
        ts = re.search(r'_(\d{8}T\d{6})', key).group(1)
        if tile not in best or ts > best[tile][0]:
            best[tile] = (ts, key)
    return {t: v[1] for t, v in best.items()}


def get(key, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(B + key, timeout=300) as r:
                return r.read()
        except Exception as e:  # noqa
            err = e
            time.sleep(2 * (i + 1))
    raise err


def process(tile, key, outdir):
    out = os.path.join(outdir, f"{tile}.npz")
    if os.path.exists(out):
        return tile, 'skip'
    raw = get(key)
    d = fits.open(io.BytesIO(raw), memmap=False)[1].data
    z = np.isfinite(d['MERGING_MERGER'])
    n = d['SERSIC_SERSIC_VIS_INDEX'];
    c = d['CONCENTRATION']; fr = d['FLUX_RADIUS']; a = d['ASYMMETRY']
    with np.errstate(invalid='ignore'):
        sel = np.zeros(len(d), int)
        sel |= 1 * (z & (n < 0.6) & (c < 2.3) & (fr > 8))
        sel |= 2 * (z & ((d['MERGING_MERGER'] > 60) | (d['MERGING_MAJOR_DISTURBANCE'] > 50)))
        sel |= 4 * (z & (a > 0.6) & (fr > 10))
        rng = np.random.default_rng(int(tile))
        sel |= 8 * (z & (rng.random(len(d)) < 0.002))
    m = sel > 0
    np.savez_compressed(out, SEL=sel[m], TILE=np.full(m.sum(), int(tile)),
                        N_ZOO=np.array([z.sum()]), N_ALL=np.array([len(d)]),
                        **{k: np.asarray(d[k][m]) for k in KEEP})
    return tile, int(m.sum())


def main():
    keys = newest_per_tile([ln for ln in open(sys.argv[1]).read().splitlines() if ln.strip()])
    outdir = sys.argv[2]; os.makedirs(outdir, exist_ok=True)
    nt = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    print(len(keys), 'tiles', flush=True)
    done = 0
    with ThreadPoolExecutor(nt) as ex:
        futs = [ex.submit(process, t, k, outdir) for t, k in sorted(keys.items())]
        for f in futs:
            try:
                t, r = f.result()
            except Exception as e:
                print('ERR', e, flush=True); continue
            done += 1
            if done % 200 == 0:
                print(time.strftime('%H:%M:%S'), done, flush=True)


if __name__ == '__main__':
    main()
