import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
"""Counts and areas from tiles + candidate files (no new searching)."""
import collections, csv, math
import numpy as np

BIN_AS = 1.0990587311217596
tiles = sorted(os.listdir("work/muse_snr/tiles"))
areas = {}
members = collections.Counter()
valid_native = []
for fn in tiles:
    d = np.load(f"work/muse_snr/tiles/{fn}", allow_pickle=True)
    cell = str(d["cell"])
    members[int(d["n_asn_members"])] += 1
    valid_native.append(float(d["valid_frac_native"]))
    v = np.array(d["valid"], dtype=bool)
    cov_as2 = v.sum() * BIN_AS**2
    areas[cell] = {}
    for R in (12.0, 18.0, 27.0, 40.0, 60.0):
        m = int(math.ceil(1.95*R/BIN_AS))
        c = v.copy()
        c[:m,:] = False; c[-m:,:] = False; c[:,:m] = False; c[:,-m:] = False
        areas[cell][R] = c.sum() * BIN_AS**2
print(f"tiles={len(tiles)} asn_members_dist={dict(members)}")
print(f"valid native frac: mean {np.mean(valid_native):.3f} min {np.min(valid_native):.3f}")
tot_cov = sum(sum(1 for _ in [0]) * 0 for _ in [])
print(f"total binned-valid cell area sqdeg = {sum(np.load(f'work/muse_snr/tiles/{fn}',allow_pickle=True)['valid'].sum()*BIN_AS**2 for fn in tiles)/3600**2:.3f}")
for R in (12.0, 18.0, 27.0, 40.0, 60.0):
    a = sum(areas[c][R] for c in areas)
    print(f" centre-search area R={R:g}as: {a/3600**2:.3f} sqdeg")

for par in (0,1):
    p = f"work/muse_snr/candidates_parity{par}.csv"
    if not os.path.exists(p): continue
    rows = list(csv.DictReader(open(p)))
    cnt = collections.Counter((r["variant"], r["radius_as"]) for r in rows)
    print(f"parity {par} rows={len(rows)}")
    for k in sorted(cnt): print("  ", k, cnt[k])
