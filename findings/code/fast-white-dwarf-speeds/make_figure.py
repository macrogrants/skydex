"""Draws the figure from the tables. Run: uv run --with numpy --with matplotlib --with pillow python make_figure.py [output.webp]"""
import os, sys
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
from check_speeds import TIMES, draw, draw_real, err, every, fit_law, hyd, n, rank, share, twins, twins_h, v

BLUE, ORANGE, INK, GREY, MUTE = '#257de0', '#f47230', '#191919', '#666666', '#b9b9b9'
plt.rcParams.update({'font.size': 13, 'font.family': 'DejaVu Sans', 'axes.edgecolor': MUTE, 'axes.labelcolor': INK, 'xtick.color': GREY, 'ytick.color': GREY, 'axes.spines.top': False, 'axes.spines.right': False, 'text.color': INK})
F = plt.figure(figsize=(12.6, 11.4))
head = dict(loc='left', fontsize=15, fontweight='bold')

# speeds
a = F.add_axes([.085, .575, .885, .375])
y, x = (np.arange(n) + 1) / n, np.arange(0, 121, .5)
merged = draw('Cheng')
sim = np.sort(merged, 1)
lo, hi = np.percentile(sim, [2.5, 97.5], 0)
a.fill_betweenx(y, lo, hi, color=ORANGE, alpha=.2, lw=0, label='simulated: all old merged pairs, 95% of runs')
a.plot(np.median(sim, 0), y, color=ORANGE, lw=2, label='the same, middle run (merger times of Cheng et al. 2020)')
a.plot(x, np.mean([np.searchsorted(t, x) / len(t) for t in twins], 0), color=GREY, lw=2, ls=(0, (5, 2)), label='quiet stars of the same mass, temperature and distance')
a.step(np.r_[0, np.sort(v)], np.r_[0, y], where='post', color=BLUE, lw=2.6, label=f'{n} stars that vary within 3 hours')
a.set(xlim=(0, 120), ylim=(0, 1.01), xlabel='Speed across the sky (km/s)', ylabel='Share of stars slower than this')
a.grid(color='#ececec', lw=.8)
a.set_axisbelow(True)
a.legend(frameon=False, loc='lower right', fontsize=13)
a.set_title('White dwarfs of 0.75 to 1.05 solar masses: fast-varying ones and quiet ones', **head)

# mean ranks
b = F.add_axes([.085, .085, .36, .36])
for i, (tw, k) in enumerate(((twins, every), (twins_h, hyd))):
    z = [np.array([rank(tw, s, k) for s in q]) for q in (merged, draw_real('Cheng', .66, .75), draw_real('Cheng', .75, .96))]
    z = np.concatenate(z)
    q = np.percentile(z, [2.5, 97.5])
    b.plot([i + .13] * 2, q, color=ORANGE, lw=9, alpha=.35, solid_capstyle='butt', label='simulated: all old merged pairs, 95% of runs' if i == 0 else None)
    b.plot(i + .13, np.median(z), '_', color=ORANGE, ms=16, mew=2.5)
    r = rank(tw, v, k)
    b.errorbar(i - .13, r, err(k), color=BLUE, fmt='o', ms=9, lw=2.2, label='measured, with its error' if i == 0 else None)
    b.text(i - .2, r, f'{r:.2f}', ha='right', va='center', fontsize=12)
b.axhline(.5, color=GREY, lw=1.6, ls=(0, (5, 2)))
b.text(1.47, .492, 'no difference', ha='right', va='top', fontsize=11.5, color=GREY)
b.set(xlim=(-.5, 1.5), ylim=(.4, .88), ylabel='Mean speed rank among matched quiet stars')
b.set_xticks([0, 1], [f'all {n} against\nall quiet stars', f'{hyd.sum()} hydrogen stars against\nquiet hydrogen stars'], fontsize=12)
b.tick_params(axis='x', length=0)
b.grid(axis='y', color='#ececec', lw=.8)
b.set_axisbelow(True)
b.legend(frameon=False, loc='upper left', fontsize=12)
b.set_title('Speed rank: 1 = faster than all quiet stars', **head)

# upper limits
c = F.add_axes([.655, .085, .315, .36])
own = fit_law()[0]
names = ('Merger times of Cheng et al. 2020', 'Merger times falling as 1/t, 0.1 to 10 billion years', 'The same, all within 3 billion years')
p, ticks, labels = 0, [], []
for name, (_, times) in zip(names, TIMES):
    p += .5
    c.text(0, p + .1, name, ha='left', va='center', fontsize=11.5, color=GREY)
    p += .85
    for label, kw in ((f'all {n} stars', {}), (f'{hyd.sum()} hydrogen stars', dict(k=hyd)), ('all, fitted law', dict(law=own)), ('all, law 10% lower', dict(scale=.9))):
        u = share(times, **kw)[2]
        c.barh(p, u, height=.62, color=BLUE, lw=0)
        c.text(u + .015, p, f'{u:.2f}', va='center', fontsize=11.5)
        ticks.append(p)
        labels.append(label)
        p += .8
c.set_yticks(ticks, labels, fontsize=11.5)
c.tick_params(axis='y', length=0)
c.set(ylim=(p - .1, 0), xlim=(0, 1.12), xlabel='Largest share of old merged pairs (95% range)')
c.set_xticks([0, .25, .5, .75, 1])
c.grid(axis='x', color='#ececec', lw=.8)
c.set_axisbelow(True)
c.set_title('The limit depends on merger times and speed law', x=-.42, **head)

out = sys.argv[1] if len(sys.argv) > 1 else 'figure.webp'
png = out.replace('.webp', '.png')
F.savefig(png, dpi=130)
Image.open(png).convert('RGB').save(out, quality=86, method=6)
os.remove(png)
print(os.path.getsize(out))
