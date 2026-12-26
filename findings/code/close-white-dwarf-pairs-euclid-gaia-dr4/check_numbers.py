"""Recomputes the numbers quoted in the entry from the tables beside this file. Needs numpy and pandas."""
from math import erfc
import numpy as np
import pandas as pd

rng = np.random.default_rng(1)
e = pd.read_csv('euclid_pairs.csv')
g = pd.read_csv('gaia_pairs.csv', keep_default_na=False, na_values=[''])
yes = lambda c: c == 'yes'

print('1. PAIRS SPLIT IN EUCLID PICTURES')
d = e[e.projected_au.notna()]
print(f'  {len(e)} pairs, {e.separation_arcsec.min():.2f}-{e.separation_arcsec.max():.2f} arcsec; with a distance {len(d)}: {d.projected_au.min():.0f}-{d.projected_au.max():.0f} au, median {d.projected_au.median():.0f}; {1000/d.parallax_mas.max():.0f}-{1000/d.parallax_mas.min():.0f} pc')
print(f'  no second source in the DR4 table gaia_source: {e.gaia_dr4_second_source_id.isna().sum()}; in ESA\'s resolved-pair table: {yes(e.in_esa_resolved_pairs).sum()}; least proper motion {e.proper_motion_over_error.min():.0f} sigma')
s = e[e.single_exposures >= 2]
dp = abs((s.single_position_angle_deg - s.position_angle_deg + 90) % 180 - 90)
rep = (abs(s.single_separation_arcsec - s.separation_arcsec) < .03) & (dp < 15)
print(f'  two or more single exposures: {len(s)}, same pair again: {rep.sum()}; the other {len(e)-len(s)} with a Gaia second source: {e[e.single_exposures < 2].gaia_dr4_second_source_id.notna().sum()}')
i = e[e.second_code_separation_arcsec.notna()]
ds = i.second_code_separation_arcsec - i.separation_arcsec
print(f'  second code: {len(i)} pairs, separation within 0.03 arcsec for {(abs(ds) < .03).sum()}, scatter {1.4826*abs(ds-ds.median()).median():.3f} arcsec; over its gain limit {(i.second_code_gain > 2).sum()}')
c = e.dropna(subset=['gaia_separation_arcsec'])
print(f'  Gaia against Euclid separation, {len(c)} pairs: median difference {abs(c.gaia_separation_arcsec-c.separation_arcsec).median():.3f} arcsec')

print('2. PAIRS SELECTED IN GAIA DR4')
k = g[yes(g.kept)]
print(f'  {len(g)} by the rule; taken out: {g.removed_because.value_counts().to_dict()}; {len(k)} kept, {pd.concat([k.gaia_dr4_source_id_1, k.gaia_dr4_source_id_2]).duplicated().sum()} stars twice; {k.separation_arcsec.min():.2f}-{k.separation_arcsec.max():.2f} arcsec, median {k.projected_au.median():.0f} au, median distance {1000/k.parallax_mas.median():.0f} pc')
known = (k.in_esa_resolved_pairs != 'no') | yes(k.in_el_badry_2021) | yes(k.simbad_double)
print(f'  in ESA\'s resolved-pair table {yes(k.in_esa_resolved_pairs).sum()} (one more with another second star), El-Badry et al. 2021 {yes(k.in_el_badry_2021).sum()}, SIMBAD double or composite {yes(k.simbad_double).sum()}; in none {(~known).sum()}')
print(f'  a star with Gaia\'s unreliable_astrometry flag: {yes(k.unreliable_astrometry).sum()}; no Pan-STARRS r-z test: {k.pan_starrs_r_minus_z_excess.isna().sum()}')
ps = g.pan_starrs_r_minus_z_excess
print(f'  Pan-STARRS r-z over 0.4 mag above the white dwarf track: {(ps > .4).sum()} of {ps.notna().sum()} before the cut; largest left {k.pan_starrs_r_minus_z_excess.max():.2f}')
print(f'  no Gaia colour for the second star: {k.bp_rp_2.isna().sum()}; parallaxes differ by 3 to 4 times the error: {(k.parallax_difference_over_error > 3).sum()}, largest {k.parallax_difference_over_error.max():.2f}, by chance {len(k)*erfc(3/2**.5):.1f}')
print(f'  also in Skydex entry j1946-2708: {yes(k.in_skydex_j1946_2708).sum()} here, {yes(e.in_skydex_j1946_2708).sum()} of the Euclid pairs')
t = ps.isna()
print(f'  red partners expected among the {t.sum()} without that test {t.sum()*(ps > .4).sum()/ps.notna().sum():.0f}, taken out by other tests {(t & (g.removed_because == "red dwarf partner")).sum()}')
print(f'  another DR4 source within 0.7 arcsec: {yes(k.further_gaia_source_within_0p7_arcsec).sum()}')
seen = lambda c: c.fillna('').str.startswith("second star at Gaia's place")
q = k[yes(k.in_euclid_tiles)]
a1, a2 = q.euclid.notna(), q.euclid_second_analysis.fillna('').str.contains("Gaia's place")
print(f'  inside Euclid DR1 tiles: {len(q)}; measured by the first analysis {a1.sum()}, seen {seen(q.euclid).sum()}; measured only by the second {(a2 & ~a1).sum()}, seen {seen(q.euclid_second_analysis)[~a1].sum()}; together {(a1 | a2).sum()}, {(seen(q.euclid) | (seen(q.euclid_second_analysis) & ~a1)).sum()}; gap in the picture {(q.euclid_second_analysis == "gap in the picture")[~a1].sum()}, not measured {(~a1 & q.euclid_second_analysis.isna()).sum()}')
q = k[k.spectrum.notna()]
print(f'  spectra: {len(q)}:', q.spectrum_note.value_counts().to_dict())
ids = set(k.gaia_dr4_source_id_1) | set(k.gaia_dr4_source_id_2)
both = e.gaia_dr4_source_id.isin(ids).sum()
print(f'  pairs in both lists: {both}; different pairs in all: {len(e)+len(k)-both}')

print('3. DO THE STARS OF A PAIR ORBIT EACH OTHER?')
o = pd.read_csv('orbit_sample.csv')
o['v'] = np.sqrt(np.maximum(o.relative_speed_km_s**2 - o.relative_speed_error_km_s**2, 0))
def slope(t):
    t = t[t.v > 0]
    return np.polyfit(np.log10(t.projected_au), np.log10(t.v), 1)[0]
def report(t, name):
    b = np.std([slope(t.sample(frac=1, replace=True, random_state=int(rng.integers(1 << 31)))) for _ in range(500)])
    z = [slope(t.assign(v=rng.permutation(t.v.values))) for _ in range(500)]
    print(f'  {name}: {len(t)} pairs, speed ~ separation^{slope(t):.2f} +- {b:.2f}; speeds shuffled {np.mean(z):.2f} +- {np.std(z):.2f}')
report(o, 'all'); f = yes(o.second_star_unreliable_astrometry)
key = lambda t: {tuple(sorted(x)) for x in zip(t.gaia_dr4_source_id_1, t.gaia_dr4_source_id_2)}
print(f'  of these, in the list of section 2: {len(key(o) & key(k))}')
def fit2(t):   # relative motion (mas/yr) against angle and parallax separately; orbits give -0.5 and 1.5
    t = t[t.v > 0]
    return np.linalg.lstsq(np.c_[np.ones(len(t)), np.log10(t.separation_arcsec), np.log10(t.parallax_mas)], np.log10(t.v * t.parallax_mas / 4.74047), rcond=None)[0][1:]
b2 = np.std([fit2(o.sample(frac=1, replace=True, random_state=i)) for i in range(500)], axis=0)
print('  relative motion ~ angle^{:.2f} x parallax^{:.2f}, errors {:.2f} and {:.2f}'.format(*fit2(o), *b2))
report(o[~f], 'second star not flagged unreliable by Gaia'); report(o[f], 'second star flagged')

print('4. DOES THE SECOND STAR MOVE AS GAIA SAYS?')
m = pd.read_csv('motion_test.csv')
print(f'  {len(m)} pairs with both a Euclid and a Gaia place; nearer to the moved place {(m.miss_if_moved_mas < m.miss_if_still_mas).sum()}, nearer to the reversed one {(m.miss_if_reversed_mas < m.miss_if_still_mas).sum()}; median miss moved {m.miss_if_moved_mas.median():.0f}, still {m.miss_if_still_mas.median():.0f}, reversed {m.miss_if_reversed_mas.median():.0f} mas')

w = m[['first_star_from_gaia_place_mas', 'second_star_from_gaia_place_mas']].max(axis=1)
print(f'  both stars within 40 mas of Gaia\'s two places (motion applied): {(w < 40).sum()} of {len(m)}; in {(yes(m.gaia_first_star_is_fainter_in_euclid) & (w < 40)).sum()} of these Gaia\'s first star is the fainter one in Euclid; exceptions {m[w >= 40].gaia_dr4_source_id.tolist()}')

a = pd.read_csv('image_angle_test.csv').merge(e[['gaia_dr4_source_id', 'gaia_dr4_second_source_id', 'brightness_ratio']], on='gaia_dr4_source_id')
z = a.gaia_dr4_second_source_id.isna()
for q, name in ((z, 'no'), (~z, 'a')):
    t = a[q & yes(a.testable)]
    print(f'  direction of Gaia\'s stretched image, pairs with {name} second source in gaia_source: {len(t)} can be tested, {(t.off_if_moving_together_deg < t.off_if_still_deg).sum()} fit a second star that moves along; median {t.off_if_moving_together_deg.median():.0f} against {t.off_if_still_deg.median():.0f} degrees')
mv = np.hypot(a.pm_ra_mas_yr, a.pm_dec_mas_yr)*(a.euclid_epoch - 2017.5)/1000
turn = abs((a.euclid_position_angle_deg - a.angle_if_still_deg + 90) % 180 - 90)
t = a[z & (mv > .5*a.separation_arcsec) & (turn > 25)]
print(f'  the same for pairs with no second source, without the limit on amplitude: {(t.off_if_moving_together_deg < t.off_if_still_deg).sum()} of {len(t)}')
print(f'  second star under a fifth as bright, among the {z.sum()} with no second source: {(a[z].brightness_ratio < .2).sum()}')

print('5. KNOWN PAIRS')
n = pd.read_csv('known_pairs.csv')
ok = yes(n.recovered)
print(f'  {len(n)} pairs of ESA\'s table fitted: {ok.sum()} recovered with the final rule, {(ok & yes(n.passes_first_rule)).sum()} with the first one; separation scatter {(n.euclid_separation_arcsec-n.gaia_separation_arcsec)[ok].std():.3f} arcsec')
