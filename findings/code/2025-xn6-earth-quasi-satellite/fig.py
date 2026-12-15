"""Figure: resonant angle of 2025 XN6 with and without Earth's mass, and its semimajor axis.
usage: fig.py CLONE_DIR OUT_PNG"""
import sys, os, glob, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qslib import wrap
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d, out = sys.argv[1], sys.argv[2]
yr = lambda jd: 2000 + (jd - 2451545.0) / 365.25
def load(tag):
    T = None; P = []; A = []; I = []
    for f in sorted(glob.glob(os.path.join(d, f'cl_{tag}_c?_f.npz'))):
        zf = dict(np.load(f)); zb = dict(np.load(f.replace('_f.npz', '_b.npz')))
        T = np.r_[zb['T'][::-1], zf['T'][1:]]
        P.append(np.r_[zb['PHI'][::-1], zf['PHI'][1:]]); A.append(np.r_[zb['A'][::-1], zf['A'][1:]]); I.append(zf['idx'])
    P = np.hstack(P); A = np.hstack(A); I = np.concatenate(I); o = np.argsort(I)
    return yr(T), P[:, o], A[:, o]
def brk(y):  # break lines at wraps
    y = np.degrees(np.asarray(y, float)).copy(); j = np.flatnonzero(np.abs(np.diff(y)) > 180); y[j] = np.nan; return y
Y, P, A = load('2025XN6'); _, Pm, Am = load('2025XN6_ml')
ph = json.load(open(os.path.join(d, 'phases_2025XN6_60.json')))
nqs = sum(1 for r in ph.values() if any(p['y0'] <= 2026.95 <= p['y1'] for p in r['phases']))
phm = json.load(open(os.path.join(d, 'phases_2025XN6_ml_60.json')))
nqm = sum(1 for r in phm.values() if any(p['y0'] <= 2026.95 <= p['y1'] for p in r['phases']))
s = slice(None, None, 4)  # 20-day sampling for plotting
m = (Y >= 1900)
BLUE, GREY, INK, INK2 = '#257de0', '#b9b9b9', '#191919', '#666666'
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': '#999999', 'axes.labelcolor': INK, 'xtick.color': INK2, 'ytick.color': INK2,
                     'axes.spines.top': False, 'axes.spines.right': False})
fig, ax = plt.subplots(3, 1, figsize=(7.2, 7.0), sharex=True, gridspec_kw=dict(height_ratios=[1.15, 1.15, 0.8], hspace=0.12))
sel = np.r_[1:101]
for k, (PP, n, title) in enumerate(((P, nqs, 'Full model'), (Pm, nqm, 'Control: Earth and Moon massless'))):
    a = ax[k]
    for j in sel:
        a.plot(Y[m][s], brk(PP[m, j][s]), color=GREY, lw=0.4, alpha=0.5)
    a.plot(Y[m][s], brk(PP[m, 0][s]), color=BLUE, lw=1.6)
    a.axhline(0, color=INK2, lw=0.6)
    a.set_ylim(-180, 180); a.set_yticks([-180, -90, -60, 0, 60, 90, 180])
    a.set_ylabel(r'$\lambda - \lambda_{\oplus}$ (deg)')
    a.text(0.01, 0.97, f'{title}: quasi-satellite in {n} of 501 clones now', transform=a.transAxes, va='top', fontsize=9, color=INK,
           bbox=dict(fc='white', ec='none', alpha=0.85, pad=1.5))
for j in sel:
    ax[2].plot(Y[m][s], A[m, j][s], color=GREY, lw=0.4, alpha=0.5)
ax[2].plot(Y[m][s], A[m, 0][s], color=BLUE, lw=1.6)
ax[2].axhline(1.0, color=INK2, lw=0.6); ax[2].set_ylabel('a (au)'); ax[2].set_ylim(0.982, 1.012)
for a in ax:
    a.axvline(2025.95, color=INK, lw=0.8, ls=':')
ax[0].annotate('2025 Dec 13 flyby, 0.0029 au', xy=(2025.95, -150), xytext=(2040, -150), fontsize=8, color=INK, va='center',
               arrowprops=dict(arrowstyle='-', color=INK2, lw=0.6))
ax[2].text(2395, 0.9835, 'blue: nominal JPL orbit · grey: 100 covariance clones', ha='right', fontsize=8, color=INK2)
ax[2].set_xlim(1900, 2400); ax[2].set_xlabel('year')
fig.suptitle('2025 XN6: mean longitude relative to Earth, and semimajor axis', x=0.08, y=0.93, ha='left', fontsize=10.5, color=INK)
plt.savefig(out, dpi=150, bbox_inches='tight', facecolor='white')
