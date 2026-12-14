import pickle, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
AUKM = 149597870.7; E2 = (AUKM / 86400) ** 2; LD = 384400 / AUKM
def load(f):
    r = pickle.load(open(f, 'rb')); return r[:, 0], r[:, 1], r[:, 2]
series = [('2024 PT5, Sep–Nov 2024, 57 d (published)', 'out/edet_2024_PT5_2460500.pkl', '#9a9a9a', '--'),
          ('2006 RH120, Jul–Sep 2028, 46 d', 'out/edet_2006_RH120_2461900.pkl', '#257de0', '-'),
          ('2020 CD3, Mar–Apr 2044, 50 d', 'out/edet_2020_CD3_2467200.pkl', '#f47230', '-')]
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10.5, 'axes.edgecolor': '#bbbbbb', 'axes.linewidth': 0.8,
                     'xtick.color': '#555555', 'ytick.color': '#555555', 'axes.labelcolor': '#333333'})
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.2, 6.0), sharex=True, gridspec_kw={'height_ratios': [1.25, 1]})
for lab, f, col, ls in series:
    t, r, E = load(f)
    bound = (E < 0) & (r < 0.03)
    t0 = t[np.flatnonzero(bound)[0]]
    x = t - t0
    m = (x > -60) & (x < 110)
    ax1.plot(x[m], E[m] * E2, color=col, lw=2, ls=ls, label=lab)
    ax2.plot(x[m], r[m] / LD, color=col, lw=2, ls=ls)
    xe = x[bound]
ax1.axhline(0, color='#555555', lw=0.8)
ax1.axhspan(-0.25, 0, color='#eef3fa', zorder=0)
ax1.text(60, -0.03, 'bound to the Earth–Moon system', color='#555555', fontsize=9)
ax1.set_ylim(-0.20, 0.12)
ax1.set_ylabel('two-body energy\nrelative to Earth–Moon (km²/s²)')

ax2.axhline(0.03 / LD, color='#555555', lw=0.8, ls=':')
ax2.text(22, 0.03 / LD + 0.3, '3 Hill radii (0.03 au)', color='#555555', fontsize=9)
ax2.axhline(0.01 / LD, color='#555555', lw=0.8, ls=':')
ax2.text(-18, 0.01 / LD + 0.3, 'Hill radius', color='#555555', fontsize=9)
ax2.set_ylim(0, 14)
ax1.legend(frameon=False, loc='lower left', fontsize=9)
ax2.set_ylabel('distance from\nEarth–Moon (lunar distances)')
ax2.set_xlabel('days from start of capture')
for a in (ax1, ax2):
    a.spines['top'].set_visible(False); a.spines['right'].set_visible(False); a.grid(axis='y', color='#eeeeee', lw=0.6)
fig.suptitle('Two known minimoons will be captured again, as deeply as 2024 PT5 was', x=0.02, ha='left', fontsize=12, color='#191919')
fig.tight_layout()
fig.savefig('captures.png', dpi=150)
