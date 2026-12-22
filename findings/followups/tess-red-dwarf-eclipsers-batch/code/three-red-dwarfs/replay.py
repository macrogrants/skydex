"""Run the three offline checks. Python 3.10+, NumPy, SciPy and pandas."""
from pathlib import Path
import ast
import subprocess
import sys
import numpy as np
import pandas as pd
from scipy.optimize import least_squares

root = Path(__file__).resolve().parent
subprocess.run([sys.executable, '-B', 'replay.py'], cwd=root/'lp', check=True)

# Parent catalog ephemerides. t and E are BJD (TDB) - 2457000.
P, E, sec, H = .51392, 1977.6215, .497, .79
d = pd.read_csv(root/'ztf.csv')
d['diff'] = d.delta_N - d.delta_S
print('\nTIC 233466569, pairs and nights', len(d), d.night.nunique())
cols = ['delta_N', 'delta_S', 'diff']

def compare(q, p=P, epoch=E, phase2=sec):
    for phase in (0, phase2):
        z = q.copy()
        z['cycle'] = ((z.t-epoch)/p-phase).round().astype(int)
        h = abs(z.t-epoch-p*(z.cycle+phase))*24
        a, b = z[h<H/4], z[(h>H)&(h<2*H)]
        shift = a[cols].median() - b[cols].median()
        print('phase, counts, median contrast N,S,N-S [mag]', round(phase,5),len(a),len(b),shift.to_numpy().round(5))
        keys = ['night','cycle','field','filtercode']
        matched = (a.groupby(keys)[cols].median()-b.groupby(keys)[cols].median()).dropna()
        paired = matched.groupby(level='night').median()
        print('matched nights, positive N-S, median N,S,N-S',len(paired),sum(paired['diff']>0),paired.median().to_numpy().round(5))

def offsets(t,p,epoch,phase2):
    return np.array([((t-epoch-p*f+.5*p)%p-.5*p)*24 for f in [0,phase2]])

# Diagnostic triangle fit to the northern source only, seeded near the published clock.
def fit(q):
 t=q.t.to_numpy();y=q.delta_N.to_numpy()
 def model(a):
  dp,de,secondary,h1,h2,y1,y2,c=a
  h=offsets(t,P+dp*1e-6,E+de/24,secondary)
  return c+np.maximum(1-abs(h[0])/h1,0)*y1+np.maximum(1-abs(h[1])/h2,0)*y2
 def score(a):return model(a)-y
 best=min([least_squares(score,[j,0,sec,.43,.43,.065,.032,0],bounds=([-18,-.4,.46,.15,.15,.005,.0,-.04],[18,.4,.54,.9,.9,.15,.15,.04]),loss='soft_l1',f_scale=.017,x_scale='jac') for j in [-6,0,6,9]],key=lambda x:x.cost)
 a=best.x
 return P+a[0]*1e-6,E+a[1]/24,a[2]

compare(d)
late = d[d.mjd>=59500]
print('Late data, published clock')
compare(late)
clock = fit(d[d.mjd<59500])
print('Late data, clock trained on MJD < 59500', clock)
compare(late,*clock)

P, E, H = 1.03034, 2500.684, .95
g = pd.read_csv(root/'gaia.csv')
g['cycle'] = np.rint(2*(g.t-E)/P)/2
g['minutes'] = (g.t-E-g.cycle*P)*1440
af = np.array([ast.literal_eval(x) for x in g.phot_ccd_proc_flags])[:,1:10]
for bit in (6,7):
    g[f'bit{bit}'] = np.any(af & (1<<bit),axis=1)
g['other'] = np.any(af & 319,axis=1)  # bits 0-5 or 8
for band in ('g','rp','bp'):
    flux = g[band+'_flux']
    g[band+'_loss'] = 100*(1-flux/flux.median())
    g[band+'_rank'] = flux.rank()
g['core'] = abs(g.minutes) < H*15
print('\nTIC 94917984, full window, percentages relative to per-band median')
print(g.loc[abs(g.minutes)<H*30,['t','cycle','minutes','core','g_rank','rp_rank','g_loss','rp_loss','bp_loss','bit6','bit7','other']].sort_values('g_rank').round(4).to_string(index=False))
for name,z in [('all',g),('drop bits 0-5/8',g[~g.other]),('drop bit 6',g[~g.bit6]),('drop bit 7',g[~g.bit7])]:
    for band in ('g_flux','rp_flux'):
        q=z.dropna(subset=[band])
        print(name,band,len(q),'core ranks',sorted(q[band].rank()[q.core].astype(int)))
