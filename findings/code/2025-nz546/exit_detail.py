# Per-exit details for the entry: Mahalanobis distance of the clone's initial state and libration growth before exit.
# usage: exit_detail.py stability_4p5Gyr.json exits.json fit_nz546.json "work/nz546_4p5Gyr_s{s}.npz"
import json, glob, sys, numpy as np
F = json.load(open(sys.argv[3]))['rubin+decam+alert']
x = np.array(F['state']); cov = np.array(F['cov'])
C = np.vstack([x, np.random.default_rng(11).multivariate_normal(x, cov, 39)])
ic = np.linalg.inv(cov); md = np.array([np.sqrt((c - x) @ ic @ (c - x)) for c in C])
rank = {int(i): r + 1 for r, i in enumerate(np.argsort(md[1:])[::-1] + 1)}
S = json.load(open(sys.argv[1])); W = 1.0  # Myr per window
out = []
for e in S['exits']:
    i = e['id']; s = i % 4; k = i // 4
    f = sys.argv[4].format(s=s)
    try:
        d = np.load(f); ok = 'phimax' in d.files and np.isfinite(d['phimax'][:, k]).sum() > 0 and d['phimax'].shape[0] == 4500
    except Exception: ok = False
    if not ok: d = np.load(f + '.ckpt.npz')
    h = d['phimax'][:, k] - d['phimean'][:, k]
    w0 = int(e['left_L5_myr'] / W)
    early = float(np.nanmedian(h[:100])); late = float(np.nanmax(h[max(0, w0 - 50):w0]))
    out.append(dict(**e, md=round(float(md[i]), 2), rank=rank[i], h_first100=round(early, 0), h_before=round(late, 0)))
print(json.dumps(out, indent=1))
json.dump(out, open(sys.argv[2], 'w'), indent=1)
