"""Recalculate the 1929 result from reduced observations. Python 3.11+.
Joshua Wicoff, 2026. MIT. Data and full methods: doi:10.5281/zenodo.25320973.
Offsets are east and north in arcseconds. No annual parallax term is applied.
"""
from pathlib import Path
import csv
from datetime import datetime
from math import cos, radians, dist, hypot
from statistics import mean, quantiles

def rows(name):
    with Path(__file__).with_name(name + '.csv').open() as f:
        return list(csv.DictReader(f))

def quant(x, n, i):
    return quantiles(x, n=n, method="inclusive")[i-1]

def test():
    observations = {r['plate']:r for r in rows('plates')}
    t = {k:datetime.fromisoformat(r['mid_UT']) for k,r in observations.items()}
    bright = float(observations['RB00213']['B_phot'])
    early = ['MF12944','MF12945','MF12956']
    limit = float(observations['MF12900']['fainter_than'])
    fade = mean(float(observations[k]['B_phot']) for k in early)-bright
    rise_d = (t['RB00213']-t['MF12900']).total_seconds()/86400
    gap_d = (t['MF12944']-t['RB00213']).total_seconds()/86400
    trials = rows('limit')
    bg = [float(r['amplitude']) for r in trials if r['kind']=='background']
    cutoff = quant(bg, 1000, 995)
    injected = [r for r in trials if r['kind']=='injected']
    close = sum(float(r['amplitude'])>cutoff and float(r['offset_arcsec'])<3 for r in injected)
    assert all(float(r['amplitude'])>cutoff for r in injected)
    assert (len(bg),len(injected),close)==(1800,320,288)
    for ref in ('March_pre','other_years','pooled'):
        peaks = {r['plate_or_stack']:r for r in rows('peaks') if r['reference']==ref}
        assert all(peaks[k]['rank_inside_12as']=='1' for k in early)
        assert peaks['control1930']['rank_inside_12as']!='1'
    # Gaia DR4 ICRS at J2017.5, then mu_alpha* and mu_delta in mas/yr.
    P = (229.46949641454125,-61.954538336695855,-3.994286577747018,-4.247610712658484)
    NW = (229.46876986434134,-61.954288608227046,-5.164224400890674,-4.340907572987966)
    def xy(ra,dec):
        return ((ra-229.46954)*3600*cos(radians(-61.95452)),(dec+61.95452)*3600)
    def at(star, year):
        return tuple(a+b*(year-2017.5)/1000 for a,b in zip(xy(*star[:2]),star[2:]))
    def avg(r):
        return tuple(mean(float(r[k+'_'+ax]) for k in early) for ax in 'EN')
    pos = rows('positions')
    source = avg(next(r for r in pos if r['group']=='transient'))
    residuals = [avg(r) for r in pos if r['group']=='isolated']
    r68 = quant([hypot(*r) for r in residuals],100,68)
    dp,dnw = [dist(source,at(s,1929.25)) for s in [P,NW]]
    # The archival display fit is relative to P at 2003.80 (one image).
    old = tuple(a-b for a,b in zip(source,at(P,1929.25)))
    modern = (-0.2176,-0.3970)
    gap = dist(old,modern)
    controls = [(float(r['E']),float(r['N'])) for r in rows('controls')]
    paired = quant([dist(r,s) for r in residuals for s in controls],100,68)
    # Monard, IAUC 8221, RA 15:17:52.48, Dec -61:57:16.4, J2000 axes.
    circular = xy(15*(15+17/60+52.48/3600),-(61+57/60+16.4/3600))
    assert (len(residuals),len(controls))==(92,36)
    assert [round(x,2) for x in (dp,dnw,r68,gap,paired)]==[0.33,1.73,0.64,0.67,0.74]
    print(f'Nominal rise >{limit-bright:.1f} mag in {rise_d:.3f} d. Fade {fade:.1f} mag over {gap_d:.3f} d.')
    print(f'MF12900 recovery within 3 arcsec: {close}/{len(injected)} (threshold {cutoff:.3f}).')
    print('Pooled field maxima:',[int(peaks[k]['local_peaks']) for k in early])
    print(f'April to P/NW: {dp:.4f}/{dnw:.4f} arcsec. Isolated control r68: {r68:.4f}.')
    print('IAUC to P/NW:',[round(dist(circular,at(s,2003.8)),3) for s in [P,NW]])
    print(f'Display-to-April gap: {gap:.4f} arcsec. Paired control r68: {paired:.4f}.')
    return old, modern, tuple(a-b for a,b in zip(at(NW,1929.25),at(P,1929.25))), residuals
if __name__ == '__main__':
    test()
