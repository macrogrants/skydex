"""Rebuilds the numbers of the entry from the tables in this folder.  Run: uv run --with numpy,pandas,scipy python check.py"""
import json
import numpy as np, pandas as pd
from scipy.stats import chi2, ttest_1samp

C, OH, OH2, HI = 299792.458, 1667.35903, 1665.40184, 1420.40575177   # km/s, MHz
c = pd.read_csv('candidates.csv'); c['short'] = c.name.str[:7]; out = {}

def sep(r1, d1, r2, d2):
    r1, d1, r2, d2 = map(np.radians, (r1, d1, r2, d2))
    h = np.sin((d2-d1)/2)**2 + np.cos(d1)*np.cos(d2)*np.sin((r2-r1)/2)**2
    return np.degrees(2*np.arcsin(np.sqrt(h)))*3600
def dist(z, H0=70.):                                                  # luminosity distance, Mpc, flat, 0.3 matter
    x = np.linspace(0, z, 4000); y = 1/np.sqrt(.3*(1+x)**3+.7)
    return (1+z)*C/H0*np.sum((y[1:]+y[:-1])/2*np.diff(x))
def log_loh(z, s, zhi, H0=70.):                                        # catalogue flux is in mJy km/s on the hydrogen scale. The survey's own mass formula, 2.356e5 D^2 S/(1+z), means rest-frame velocity: one factor 1+z_HI
    return np.log10(4*np.pi*(dist(z, H0)*3.0857e22)**2*s*1e-29*HI*1e6/C/(1+zhi)/3.828e26)
def log_lfir(z, f60, f100): return np.log10(3.96e11*(dist(z)/1e3)**2*(2.58*f60+f100))

# 1. redshift if the line is OH, against the measured redshift of the galaxy
c['z_oh'] = OH/c.freq_mhz-1
c['z_oh_1665'] = OH2/c.freq_mhz-1
c['line_minus_host'] = (c.z_oh-c.host_z)/(1+c.z_oh)*C
c['line_minus_other'] = (c.z_oh-c.other_z)/(1+c.z_oh)*C
c['line_minus_host_if_1665'] = (c.z_oh_1665-c.host_z)/(1+c.z_oh_1665)*C
c['offset_arcsec'] = sep(c.ra, c.dec, c.host_ra, c.host_dec)
c['other_offset_arcsec'] = sep(c.ra, c.dec, c.other_ra, c.other_dec)
c['z_hi'] = HI/c.freq_mhz-1
c['log_LOH'] = [log_loh(z, s, h) for z, s, h in zip(c.host_z, c.flux_mJy_kms, c.z_hi)]
c['log_LOH_H075'] = [log_loh(z, s, h, 75.) for z, s, h in zip(c.host_z, c.flux_mJy_kms, c.z_hi)]     # scale used by Zhang et al. (2024)
c['log_LFIR'] = [log_lfir(z, a, b) for z, a, b in zip(c.host_z, c.f60_jy, c.f100_jy)]
c['expected_1665_mhz'] = c.freq_mhz*OH2/OH
c['in_window'] = (c.expected_1665_mhz > c.window_low_mhz) & (c.expected_1665_mhz < c.window_high_mhz)   # does the catalogue's own flux window reach the second line?
show = ['short', 'found_by', 'snr', 'W50', 'z_oh', 'host_z', 'line_minus_host', 'line_minus_other', 'line_minus_host_if_1665', 'offset_arcsec', 'other_offset_arcsec', 'log_LOH', 'log_LOH_H075', 'log_LFIR', 'expected_1665_mhz', 'in_window']
print(c[show].round(4).to_string(index=False))
eight = c[c.short != 'J131353']
out['candidates'] = {r.short: dict(z_oh=round(r.z_oh, 5), host_z=round(r.host_z, 5), line_minus_host_kms=round(r.line_minus_host), offset_arcsec=round(r.offset_arcsec), log_LOH=round(r.log_LOH, 2), log_LOH_H0_75=round(r.log_LOH_H075, 2), log_LFIR=round(r.log_LFIR, 2), expected_1665_mhz=round(r.expected_1665_mhz, 3), expected_1665_inside_catalogue_window=bool(r.in_window)) for r in c.itertuples()}
out['line_minus_host_eight'] = dict(mean=round(eight.line_minus_host.mean()), blueward=int((eight.line_minus_host < 0).sum()), of=len(eight), p_mean_zero=float('%.2g' % ttest_1samp(eight.line_minus_host, 0).pvalue))

# 1b. the three FASHI rows of J131353: velocity against the quasar, and where the 1665 MHz partner of each would be
j = pd.read_csv('j131353_rows.csv'); q = c[c.short == 'J131353'].iloc[0]; out['J131353_rows'] = {}
for x in j.itertuples():
    z = OH/x.freq_mhz-1; e = x.freq_mhz*OH2/OH
    out['J131353_rows'][x.name] = dict(freq_mhz=x.freq_mhz, W50=round(x.W50), snr=x.snr, flux_mJy_kms=round(x.flux_mJy_kms), line_minus_quasar_kms=round((z-q.host_z)/(1+z)*C), offset_arcsec=round(float(sep(x.ra, x.dec, q.host_ra, q.host_dec))), expected_1665_mhz=round(e, 3),
        other_rows_within_60_kms_of_that={y.name: round(C*(y.freq_mhz/e-1)) for y in j.itertuples() if y.name != x.name and abs(C*(y.freq_mhz/e-1)) < 60})

# 2. same rule at the candidates, at shifted positions and at ordinary lines
k = pd.read_csv('controls.csv')
for col in ('oh_redshift_match', 'oh_match_and_red_infrared', 'hydrogen_redshift_match', 'hydrogen_match_wide'):
    out[col] = {a: f'{int(g.sum())} of {len(g)}' for a, g in k.groupby('kind')[col]}
out['ordinary_lines_without_any_galaxy_redshift_in_reach'] = int((k[k.kind == 'ordinary line'].galaxies_with_redshift == 0).sum())
q = k[(k.kind == 'ordinary line') & (k.oh_redshift_match == 1)]; out['ordinary_lines_with_oh_match_but_no_hydrogen_match'] = int((q.hydrogen_redshift_match == 0).sum())

# 3. red-galaxy match: which lines, which colour cut
m = pd.read_csv('red_host_matches.csv'); n = m[(m.sep_arcsec <= 75) & (m.line_minus_host_kms.abs() < 400)]
out['red_match_75arcsec_400kms'] = dict(strict=int((n.cut == 'strict').sum()), all=len(n), names=dict(zip(n.name, n.cut+'; '+n.note.fillna(''))))

# 4. gas test. Ordinary A, B, C: three separate samples of FASHI lines, by three separate scripts
g = pd.read_csv('gas_test.csv'); own = g.galaxy_at_hydrogen_velocity.astype(str) == 'True'; share = {}
for col in ('gas_per_light', 'gas_per_light_any_photoz'):
    v = pd.to_numeric(g[col].replace('none', np.inf)); over = (v > 9.5) & ~((g.set == 'ordinary B') & own)      # B: a line with a galaxy at its own velocity does not count
    out[col+'_above_9.5'] = {a: f'{int(over[i].sum())} of {len(i)}' for a, i in g.groupby('set').groups.items()}
    if col == 'gas_per_light': share = {a: (int(over[i].sum()), len(i)) for a, i in g.groupby('set').groups.items() if a != 'candidate'}
print(g[g.set == 'candidate'][['name', 'gas_per_light', 'gas_per_light_any_photoz']].to_string(index=False))
share['A, B and C together'] = tuple(map(sum, zip(*share.values())))
out['chance_cases_among_ten_strong_lines'] = {f'{a}: {n} of {m}': [round(k*n/m, 2) for k in (5.93, 7.00)] for a, (n, m) in share.items()}      # 5.93 and 7.00: lowest and highest number of loose matches expected by chance (match_red_hosts.py and match_second_check.py)

# 5. isolation, if the lines were hydrogen (Fisher's method)
i = pd.read_csv('isolation.csv'); F = lambda p: float('%.2g' % chi2.sf(-2*np.log(p).sum(), 2*len(p)))
out['isolation'] = {f'{a} | {b}': dict(n=len(x), as_hydrogen=F(x.p_hydrogen), as_hydrogen_all_comparison_lines=F(x.p_hydrogen_all), as_random_place=F(x.p_random) if x.p_random.notna().all() else None) for (a, b), x in i.groupby(['test', 'set'])}
json.dump(out, open('numbers.json', 'w'), indent=1); print(json.dumps(out, indent=1))
