"""How many unrelated sources would pass as the second star of a Euclid pair? Needs numpy and pandas.
field_sources.csv: Euclid catalogue sources 3 to 30 arcsec from 66 of the 69 stars. searched_stars.csv: all 24,172 white dwarf candidates from which the fitted stars were taken, counted by magnitude and colour.
Each searched star gets each field source as a neighbour, scaled to the area 0.13-0.6 arcsec; the pair must pass our limits on brightness ratio (over 0.08) and joint colour (excess under 0.3 mag)."""
import numpy as np
import pandas as pd
e = pd.read_csv('euclid_pairs.csv').dropna(subset=['bp_rp_mag', 'vis_minus_h_ab'])
f = pd.read_csv('field_sources.csv')
s = pd.read_csv('searched_stars.csv')
single = (e.vis_minus_h_ab - e.vis_minus_h_excess).to_numpy()   # visible minus H of a single white dwarf of that Gaia colour
v, h = f.vis_flux_microjansky.to_numpy(), f.h_flux_microjansky.clip(lower=0).to_numpy()
point = f.point_like_probability.fillna(0).to_numpy() > .5
n = dict.fromkeys(['passes', 'passes, under a fifth of the star', 'passes, looks point-like'], 0.)
for g, c, k in s.itertuples(index=False):
    fv = 10**(-.4 * (g - 23.9)); fh = fv * 10**(.4 * np.median(single[np.argsort(abs(e.bp_rp_mag.to_numpy() - c))[:5]]))
    r = v / fv; excess = 2.5 * np.log10(1 + h / fh) - 2.5 * np.log10(1 + r)
    ok = (r > .08) & (r < 1) & (excess < .3)
    for name, q in zip(n, (ok, ok & (r < .2), ok & point)):
        n[name] += k * q.sum()
area = (.6**2 - .13**2) / (30**2 - 3**2) / f.star.nunique() / s.stars.sum()
print(f'{len(f)} field sources around {f.star.nunique()} stars; {s.stars.sum()} searched stars')
for stars, name in ((3415, 'the 3,415 fitted stars, if neighbours had no part in the choice'), (20000, 'all of about 20,000 stars with a picture, as if every neighbour had led to a fit')):
    print(name + ': ' + '; '.join(f'{a} {b * area * stars:.1f}' for a, b in n.items()))
