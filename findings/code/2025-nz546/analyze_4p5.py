"""Statistics and figure for the 4.5 Gyr clone run (integrate_resumable.py, 4 shards of nominal + 39 clones).
Usage (repository root): python3 findings/code/2025-nz546/analyze_4p5.py './work/nz546_4p5Gyr_s*.npz' ./work/
Reads the final .npz files (4500 one-Myr windows each) (or the .ckpt.npz checkpoints of an unfinished run, if the finals are missing)."""
import sys, glob, json, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
pat, outdir = sys.argv[1], sys.argv[2]
NW = int(sys.argv[3]) if len(sys.argv) > 3 else 4500  # windows (Myr) in a finished run
files = [f for f in sorted(glob.glob(pat)) if 'ckpt' not in f]; ck = False
if not files or any(np.load(f)['a'].shape[0] < NW for f in files): files = sorted(glob.glob(pat + '.ckpt.npz')); ck = True
D = [np.load(f) for f in files]
nw = min(int(d['w_next']) for d in D) if ck else min(d['a'].shape[0] for d in D)
ids = np.concatenate([np.arange(40)[s::4] for s in range(4)][:len(D)]) if ck else np.concatenate([d['ids'] for d in D])
o = np.argsort(ids); ids = ids[o]
cat = lambda k: np.concatenate([d[k][:nw] for d in D], axis=1)[:, o]
pmin, pmax, circ, a = cat('phimin'), cat('phimax'), cat('circ'), cat('a')
tesc = np.concatenate([d['t_esc'] for d in D])[o]
L5 = (pmin > 180) & (pmax < 360) & ~circ & np.isfinite(pmin)
n = L5.shape[1]; T = np.arange(nw) + 0.5  # Myr (1 Myr windows)
first_exit = np.array([np.argmax(~L5[:, j]) if (~L5[:, j]).any() else nw for j in range(n)])
alive_L5 = np.array([(first_exit > k).sum() for k in range(nw)])
stay = first_exit == nw
half = (np.nanmax(np.where(L5, pmax, np.nan), 0) - np.nanmin(np.where(L5, pmin, np.nan), 0)) / 2
res = dict(span_myr=int(nw), n_clones_incl_nominal=int(n), still_L5=int(stay.sum()), nominal_still_L5=bool(stay[0]),
           exits=[dict(id=int(ids[j]), left_L5_myr=float(first_exit[j]), escaped_myr=(None if not np.isfinite(tesc[j]) else round(float(tesc[j]) / 1e6, 1))) for j in np.where(~stay)[0]],
           survivors_at_myr={str(m): int(alive_L5[m - 1]) for m in (1000, 2000, 3000, 4000, 4500) if m <= nw},
           half_amplitude_deg_while_L5=dict(nominal=round(float(half[0]), 1), median=round(float(np.median(half)), 1), p16=round(float(np.percentile(half, 16)), 1), p84=round(float(np.percentile(half, 84)), 1), max_survivor=round(float(np.max(half[stay])), 1) if stay.any() else None),
           checkpoint=ck)
print(json.dumps(res, indent=1)); json.dump(res, open(outdir + 'stability_4p5Gyr.json', 'w'), indent=1)
B, LB, G, T2 = '#257de0', '#a9cdf6', '#666666', '#191919'
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 3.9), dpi=110, gridspec_kw=dict(width_ratios=[1.7, 1], wspace=0.25))
ok = L5 & stay[None, :]
lo = np.nanmin(np.where(ok, pmin, np.nan), 1); hi = np.nanmax(np.where(ok, pmax, np.nan), 1)
step = max(1, nw // 1500)
ax1.fill_between(T[::step], lo[::step], hi[::step], color=LB, lw=0, label=f'{int(stay.sum())} clones that stay at L5')
ax1.fill_between(T[::step], pmin[::step, 0], pmax[::step, 0], color=B, lw=0, label='nominal orbit')
gone = np.where(~stay)[0]
for m, j in enumerate(gone):
    k = first_exit[j]
    ax1.plot(T[:k:step], pmin[:k:step, j], color=G, lw=0.6, label=f'{len(gone)} clones that left L5 (shown until they left)' if m == 0 else None)
    ax1.plot(T[:k:step], pmax[:k:step, j], color=G, lw=0.6)
    if len(gone) <= 2:
        ax1.annotate(f'clone {ids[j]} leaves L5\n({first_exit[j]} Myr)', xy=(first_exit[j], 330), xytext=(first_exit[j] + nw * 0.03, 338), fontsize=7.5, color=T2, arrowprops=dict(arrowstyle='-', color=G, lw=0.6))
ax1.set_ylim(200, 360); ax1.set_xlim(0, nw); ax1.axhline(300, color=G, lw=0.5, ls=':')
ax1.set_xlabel('time (Myr)', fontsize=9); ax1.set_ylabel('min–max of λ − λ$_{Neptune}$ per Myr (deg)', fontsize=9)
ax1.set_title(f'Resonant angle over {nw/1000:.1f} Gyr (WHFast, Sun + giant planets, 0.5 yr step)', fontsize=9.5, loc='left')
ax1.legend(fontsize=7.5, frameon=False, loc='lower right'); ax1.tick_params(labelsize=8)
ax2.step(T, alive_L5, where='post', color=B, lw=2); ax2.set_ylim(0, n + 2); ax2.set_xlim(0, nw)
ax2.set_xlabel('time (Myr)', fontsize=9); ax2.set_ylabel('clones still librating at L5', fontsize=9)
ax2.set_title(f'{alive_L5[-1]} of {n} at {nw/1000:.1f} Gyr (nominal + covariance clones)', fontsize=9.5, loc='left'); ax2.tick_params(labelsize=8)
for ax in (ax1, ax2): [s.set_visible(False) for s in (ax.spines['top'], ax.spines['right'])]
fig.savefig(outdir + 'libration_4p5Gyr.png', bbox_inches='tight')
from PIL import Image
Image.open(outdir + 'libration_4p5Gyr.png').convert('RGB').save(outdir + 'libration_4p5Gyr.webp', quality=82, method=6)
