"""CatWISE2020 cones (IRSA TAP, 60 s timeout, 4 parallel, cached) around Euclid positions; propagate each CatWISE
source (epoch 2015.4) to the Euclid epoch and record the best positional match.
Usage: python catwise_check.py <in.csv> <out.csv> [radius_arcsec] [euclid_epoch]"""
import sys, os, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(__file__))
import irsa
COLS = ('source_name,ra,dec,ra_pm,dec_pm,sigra_pm,sigdec_pm,pmra,pmdec,sigpmra,sigpmdec,w1mpro,w1sigmpro,w2mpro,'
        'w2sigmpro,w1mpro_pm,w2mpro_pm,w2snr,w1snr,nb,ab_flags,cc_flags,par_pm,par_pmsig,meanobsmjd')
CACHE = 'work/cache_catwise'; os.makedirs(CACHE, exist_ok=True)

def cone(ra, de, r):
    fn = f'{CACHE}/{ra:.5f}_{de:+.5f}_{r:.0f}.csv'
    if os.path.exists(fn): return pd.read_csv(fn)
    for k in range(3):
        try:
            d = irsa.sync(f"SELECT {COLS} FROM catwise_2020 WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},{r/3600.}))=1", timeout=60)
            d.to_csv(fn, index=False); return d
        except Exception as e:
            err = e
    raise err

def sep(ra1, de1, ra2, de2):
    return 3600*np.hypot((ra1-ra2)*np.cos(np.radians(de1)), de1-de2)

def main():
    inp, out = sys.argv[1], sys.argv[2]
    r = float(sys.argv[3]) if len(sys.argv) > 3 else 15.; ep = float(sys.argv[4]) if len(sys.argv) > 4 else 2024.5
    e = pd.read_csv(inp).drop_duplicates('object_id').reset_index(drop=True)
    def one(i):
        row = e.iloc[i]
        try:
            c = cone(row.ra, row.dec, r)
        except Exception as ex:
            return dict(object_id=row.object_id, cw_err=str(ex)[:120])
        if len(c) == 0: return dict(object_id=row.object_id, cw_n=0)
        dt = ep - 2015.4
        rap = c.ra_pm + c.pmra/3600.*dt/np.cos(np.radians(c.dec_pm)); dep = c.dec_pm + c.pmdec/3600.*dt
        c['sep_prop'] = sep(row.ra, row.dec, rap, dep); c['sep_2015'] = sep(row.ra, row.dec, c.ra_pm, c.dec_pm)
        c['sig_prop'] = np.hypot(np.hypot(c.sigpmra, c.sigpmdec)*dt/np.sqrt(2), 0.3)
        b = c.sort_values('sep_prop').iloc[0]
        res = {'object_id': row.object_id, 'cw_n': len(c)}
        res.update({'cw_' + k: b[k] for k in ['source_name', 'ra_pm', 'dec_pm', 'pmra', 'pmdec', 'sigpmra', 'sigpmdec', 'w1mpro', 'w1sigmpro',
                                             'w2mpro', 'w2sigmpro', 'w1mpro_pm', 'w2mpro_pm', 'w2snr', 'w1snr', 'ab_flags', 'cc_flags',
                                             'par_pm', 'par_pmsig', 'sep_prop', 'sep_2015', 'sig_prop']})
        return res
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(one, range(len(e))))
    pd.DataFrame(res).to_csv(out, index=False); print('done', len(res))

if __name__ == '__main__':
    main()
