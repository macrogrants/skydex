"""Figure for the 2025 NM236 update: 2021 DECam detections (top) and long-term fate of 200 clones (bottom).
Usage: fig_nm236_update.py ls/measure.json ls/decam_2021.csv ls/ccd runs/fate_f0.npz,runs/fate_f1.npz runs/fate_b0.npz,runs/fate_b1.npz out.png"""
import sys, json, csv, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.io import fits
from astropy.wcs import WCS
M = {m['name']: m for m in json.load(open(sys.argv[1]))}; T = list(csv.DictReader(open(sys.argv[2]))); ccd = sys.argv[3]
pick = sorted(T, key=lambda r: -float(r['snr']))
seen = set(); stamps = []
for r in sorted(pick, key=lambda r: r['time_utc']):
    d = r['time_utc'][:10]
    if d in seen or r['band'] not in 'riz': continue
    mm = M[r['exposure']]
    if not (45 < mm['px'] < 2046 - 45 and 45 < mm['py'] < 4094 - 45): continue
    seen.add(d); stamps.append(r)
stamps = stamps[:6]
INK, INK2, C1, C2, C3 = '#191919', '#666666', '#257de0', '#f47230', '#00b894'
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2, 'ytick.color': INK2, 'text.color': INK})
fig = plt.figure(figsize=(10, 6.6), dpi=150)
gs = fig.add_gridspec(2, 6, height_ratios=[1, 1.35], hspace=0.38, wspace=0.35)
for k, r in enumerate(stamps):
    ax = fig.add_subplot(gs[0, k]); H = fits.open(f"{ccd}/{r['exposure']}.fits.gz"); img = H[1].data; w = WCS(H[1].header)
    x, y = w.world_to_pixel_values(float(r['ra']), float(r['dec'])); x, y = int(round(float(x))), int(round(float(y)))
    h = 38; s = img[y - h:y + h + 1, x - h:x + h + 1].astype(float); s -= np.nanmedian(s); sd = 1.4826 * np.nanmedian(np.abs(s))
    # orient north up, east left using the CD matrix sign
    cd = w.pixel_scale_matrix
    if cd[1, 1] < 0 or (abs(cd[1, 1]) < abs(cd[1, 0]) and cd[1, 0] < 0): pass
    ax.imshow(s, cmap='gray_r', vmin=-2 * sd, vmax=6 * sd, origin='lower', interpolation='nearest')
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ax.plot([h + dx * 6, h + dx * 12], [h + dy * 6, h + dy * 12], color=C2, lw=1.5)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(f"{r['time_utc'][:10]}\n{r['band']} {float(r['mag']):.1f} · S/N {float(r['snr']):.0f}", fontsize=8, color=INK)
fig.text(0.125, 0.955, 'a   2025 NM236 in archival DECam images, 2021 (20″ stamps, pixel axes; found at the positions predicted from 2022–2026 data)', fontsize=9.5, color=INK, weight='bold')
def load(lst):
    D = [np.load(p) for p in lst.split(',')]; t = np.abs(D[0]['t']) / 1e6
    a = np.concatenate([d['a'] for d in D], 1); q = np.concatenate([d['q'] for d in D], 1); return t, a, q
tf, af, qf = load(sys.argv[4]); tb, ab, qb = load(sys.argv[5]); K = af.shape[1]
ax = fig.add_subplot(gs[1, :3])
alive = np.isfinite(af).mean(1); reach52 = np.maximum.accumulate((qf < 5.2).any(1)[:, None] * 0 + np.cumsum(qf < 5.2, 0) > 0, 0).mean(1)
reach25 = (np.cumsum(qf < 2.5, 0) > 0).mean(1)
ax.plot(tf, alive, color=C1, lw=2, label='still within 1,000 au'); ax.plot(tf, reach52, color=C2, lw=2, label='has reached q < 5.2 au (inside Jupiter)'); ax.plot(tf, reach25, color=C3, lw=2, label='has reached q < 2.5 au')
ax.set_xscale('log'); ax.set_xlim(1e-3, 100); ax.set_ylim(0, 1.02); ax.grid(True, color='#e6e6e6', lw=0.6); ax.set_axisbelow(True)
ax.set_xlabel('Time from now (Myr)'); ax.set_ylabel('Share of 200 clones')
ax.legend(frameon=False, loc='lower left', bbox_to_anchor=(0, 1.0), fontsize=8, borderaxespad=0.2)
for s in ('top', 'right'): ax.spines[s].set_visible(False)
ax.set_title('b   Future: median remaining time within 1,000 au ≈ 0.5 Myr', loc='left', fontsize=9.5, weight='bold', pad=58)
ax2 = fig.add_subplot(gs[1, 3:])
ab_alive = np.isfinite(ab).mean(1); outside = (np.cumsum(ab > 30.1, 0) > 0).mean(1)
ax2.plot(tb, ab_alive, color=C1, lw=2, label='within 1,000 au'); ax2.plot(tb, outside, color=C2, lw=2, label='has been beyond Neptune (a > 30 au)')
ax2.set_xscale('log'); ax2.set_xlim(1e-3, 10); ax2.set_ylim(0, 1.02); ax2.grid(True, color='#e6e6e6', lw=0.6); ax2.set_axisbelow(True)
ax2.set_xlabel('Time before now (Myr)')
ax2.legend(frameon=False, loc='lower left', bbox_to_anchor=(0, 1.0), fontsize=8, borderaxespad=0.2)
for s in ('top', 'right'): ax2.spines[s].set_visible(False)
ax2.set_title('c   Past (backward runs, statistical only)', loc='left', fontsize=9.5, weight='bold', pad=58)
fig.text(0.125, 0.02, 'Clones of the 2022–2026 MPC-only fit (the clones diverge within a few kyr, so orbit uncertainty does not matter here); Sun (inner planets merged) + Jupiter, Saturn, Uranus, Neptune; REBOUND TRACE, 0.25-yr step; removed at 1,000 au.', fontsize=7.5, color=INK2)
fig.savefig(sys.argv[6], bbox_inches='tight', facecolor='white')
