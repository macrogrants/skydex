"""Figure: 2003 QD112 with and without Uranus/Saturn (IAS15, nominal orbit) and clone shares, with the 2007 RW10 control."""
import sys, os, json, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qsclass as C
BLUE, ORANGE, AQUA, GREY = '#257de0', '#f47230', '#00b894', '#9c9c9c'
TXT, TXT2 = '#191919', '#666666'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#c8c8c8', 'axes.labelcolor': TXT2, 'xtick.color': TXT2,
                     'ytick.color': TXT2, 'axes.spines.top': False, 'axes.spines.right': False})
fig = plt.figure(figsize=(10, 7.6))
gs = fig.add_gridspec(3, 2, height_ratios=[1.15, 1, 0.9], hspace=0.45, wspace=0.62)
a0 = fig.add_subplot(gs[0, :]); a1 = fig.add_subplot(gs[1, :], sharex=a0)
runs = [('all 8 planets', 'ctrl/qd112_ias15_all.npz', BLUE, '-'), ('Uranus massless', 'ctrl/qd112_ias15_noU.npz', ORANGE, '--'),
        ('Saturn massless', 'ctrl/qd112_ias15_noS.npz', AQUA, '-')]
for lab, f, col, ls in runs:
    d = np.load(f); t = d['t']; m = (t >= -2000) & (t <= 2600)
    ps = np.degrees(C.smooth(d['phiU'], 84))
    psw = np.where(np.abs(np.diff(ps, prepend=ps[0])) > 180, np.nan, ps)
    a0.plot(t[m], psw[m], ls, color=col, lw=2, label=lab)
    a1.plot(t[m], d['a'][m], ls, color=col, lw=1.2)
dU = np.load('ctrl/qd112_ias15_all.npz')
a1.axhline(19.19, color=GREY, lw=1); a1.text(2600, 19.21, 'Uranus', color=TXT2, ha='right', va='bottom', fontsize=9)
for ax in (a0, a1):
    ax.axvline(-356, color=GREY, lw=0.8, ls=':'); ax.axvline(1058, color=GREY, lw=0.8, ls=':')
a0.text(-340, 150, 'Saturn passes\n1.5 au away', fontsize=8.5, color=TXT2, va='top')
a0.text(1074, 150, 'Saturn\n1.05 au', fontsize=8.5, color=TXT2, va='top')
a0.axhline(0, color=GREY, lw=0.6); a0.set_ylim(-180, 180); a0.set_yticks([-180, -90, 0, 90, 180])
a0.set_ylabel('λ − λ(Uranus), deg\nsmoothed over 84 yr')
a0.legend(loc='center left', bbox_to_anchor=(0.01, 0.5), frameon=False, fontsize=9, ncol=1)
a0.set_title('2003 QD112, nominal orbit, IAS15 with all 8 planets as separate bodies', loc='left', fontsize=10.5, color=TXT)
a1.set_ylabel('semimajor axis (au)'); a1.set_xlabel('years from 2026'); a1.set_ylim(18.8, 21.0)
st = {o: json.load(open(f'ctrl/{o}_stats.json')) for o in ('2003_QD112', '309239')}
for k, (o, title, host) in enumerate((('2003_QD112', '2003 QD112: clones within 90° of Uranus\nnow, with a turning point', 'Uranus'),
                                       ('309239', '2007 RW10 (known Neptune QS): same test\nagainst Neptune', 'Neptune'))):
    ax = fig.add_subplot(gs[2, k]); s = st[o]
    labs = ['all planets', f'{host} massless', 'Saturn massless', 'Jupiter massless']
    vals = [s[c]['in90_tp1'] for c in ('base', 'host', '6', '5')]
    n = s['base']['n']
    y = np.arange(4)[::-1]
    ax.barh(y, vals, height=0.55, color=[BLUE, ORANGE, AQUA, GREY])
    for yy, v in zip(y, vals):
        ax.text(v + 2, yy, f'{v}/{n}', va='center', fontsize=9, color=TXT)
    ax.set_yticks(y); ax.set_yticklabels(labs); ax.set_xlim(0, 125); ax.set_xticks([0, 50, 100])
    ax.set_title(title, loc='left', fontsize=9.5, color=TXT)
fig.savefig(sys.argv[1], dpi=110, bbox_inches='tight', facecolor='white')
