"""Run offline with python3, numpy, pandas and astropy. No network calls."""
from pathlib import Path

import numpy as np
import pandas as pd
from astropy.coordinates import EarthLocation, SkyCoord
from astropy.time import Time
from astropy.utils import iers

iers.conf.auto_download = False
here = Path(__file__).resolve().parent
A, B = 598958585569477120, 598958581274116608
C, D = 598958581274075392, 598958551210905600
T, P, W = 2457160.2333494, 36.0861607, 0.116  # BJD TDB, days
def offset(t):
    return (t - T + P/2) % P - P/2

def gaia():
    d = pd.read_csv(here / 'gaia.csv')
    d['bjd'] = Time(d.g_obs_time.values + 2455197.5, scale='tcb', format='jd').tdb.jd
    d['dt'] = offset(d.bjd)
    d['dm'] = d.g_mag - d.groupby('source_id').g_mag.transform('median')
    d['loss'] = 100 * (1 - 10**(-0.4 * d.dm))
    d['err'] = 2.5 / np.log(10) / d.g_flux_over_error
    a, b = [d[d.source_id == j].sort_values('bjd').reset_index(drop=True) for j in [A,B]]
    assert len(a) == len(b) == 71 and np.max(abs(a.bjd-b.bjd)) * 86400 < 2
    inside = b.dt.abs() < W/2
    v = b[inside]
    assert len(v) == 2 and b[~inside].dm.max() < v.dm.min()
    assert np.all(np.rint((v.bjd - T) / P) == 41)
    np.testing.assert_allclose(v.dm, [.078018, .089033], atol=.000002)
    np.testing.assert_allclose(a[inside].dm, [.001088, .000297], atol=.000002)
    for star in [a,b]:
        print(star[inside][['source_id','bjd','dt','dm','err','loss','g_n_obs']].to_string(index=False, float_format=lambda x: f'{x:.7f}'))
    for flags in v.phot_ccd_proc_flags:
        assert not np.any(np.fromstring(flags.strip('[]'), sep=' ', dtype=int)[:10] & 128)
    # Previously selected nearest available comparison stars, >8 arcsec away,
    # within 1.1 G mag and observed within 180 seconds of both field transits.
    comparisons = []
    for sid, s in pd.read_csv(here / 'comparison.csv').groupby('source_id'):
        assert len(s) >= 20 and s.sep.min() > 8
        i = [(s.g_obs_time-u).abs().idxmin() for u in v.g_obs_time]
        assert len(set(i)) == 2
        assert max(abs(s.loc[i].g_obs_time.values-v.g_obs_time.values))*86400 < 180
        comparisons.append(s.loc[i].g_mag.median()-s.drop(i).g_mag.median())
    assert len(comparisons) == 50
    print('Median and maximum paired dimming of comparison stars', np.median(comparisons), max(comparisons))
    # A proxy for projected orientation from relative transit ID fields.
    ac = abs(b.transit_id % 4096 - a.transit_id % 4096)
    al = abs(b.transit_id // 131072 - a.transit_id // 131072)
    distance = np.hypot((ac-ac[inside].median())*.177, (al-al[inside].median())*.012288)
    idx = distance[~inside].nsmallest(10).index
    print('Largest dimming at comparable projected orientation', b.dm[idx].max())
    t = b.bjd.to_numpy()
    gap = (t[None,:] - t[:,None])*1440
    i,j = np.where((gap>85)&(gap<130))
    ok = ~(inside.values[i] | inside.values[j])
    print('Outside pairs and largest minimum', sum(ok), max(np.minimum(b.dm.values[i[ok]],b.dm.values[j[ok]])))
    phase = np.arange(20000)/20000
    sel = np.abs((b.dt.values[None,:] - phase[:,None]*P + P/2) % P - P/2) < W/2
    good = (np.minimum(phase,1-phase)*P >= W) & (sel.sum(axis=1) >= 2)
    scores = np.array([np.median(b.dm.values[j]) for j in sel[good]])
    print('Shifted windows and matches', len(scores), sum(scores>=v.dm.median()))
    return a,b,np.array(comparisons)

def cfht():
    q = pd.read_csv(here / 'cfht.csv')
    assert (q.peak<58000).all() and (q.fwhm<10).all()
    df = q[q.source==B].set_index('obs').sort_index()
    site = EarthLocation.from_geodetic(-155.468,19.826,4204)
    t = Time(((df.t_min+df.t_max)/2).values,scale='utc',format='mjd',location=site)
    sky = SkyCoord(132.3022511,11.758684,unit='deg')
    df['bjd'] = (t.tdb+t.light_travel_time(sky)).jd
    df['dt'] = offset(df.bjd)
    df['event'] = abs(df.dt)<W/2
    assert set(df.index[df.event]) == set(range(2453296,2453301))
    off = df['first'] & ~df.event
    assert sum(off) == 107
    print('CFHT event offsets, minutes', (df.dt[df.event]*1440).values)
    for col in ('f6','f10'):
        s = q.pivot(index='obs',columns='source',values=col).reindex(df.index)
        for name,z in [(col,s[B]/np.sqrt(s[C]*s[D])),(col+'_control',s[C]/s[D])]:
            df[name] = z/z[off].median()
            event = df.loc[df.event,name].median()
            print(name,'loss and comparisons as faint',1-event,sum(df.loc[off,name]<=event))
    np.testing.assert_allclose(df.loc[df.event,'f6'].median(),.88149038,atol=1e-6)
    return df[off|df.event]

def k2():
    # Input time series are derived two-source coefficients, not original pixels.
    d = pd.read_csv(here / 'k2.csv')
    rows = []
    for n in [0,1,27,28,31]:
        for safe,s in [(False,d),(True,d[d.safe])]:
            x = (s.t-T-P*n)/W
            parts = [s[(x>=lo)&(x<hi)] for lo,hi in [(-2,-1),(-.35,.35),(1,2)]]
            assert min(map(len,parts)) >= 2
            a,b,c = [v[['a','b','gb']].median() for v in parts]
            rows.append([n,safe,*(b-(a+c)/2)])
    r = pd.DataFrame(rows,columns=['cycle','pointing_cut','bright','faint','gaussian_faint'])
    print(r.round(2).to_string(index=False))
    assert (r.faint>0).all()
    return r

if __name__ == '__main__':
    gaia()
    cfht()
    k2()
