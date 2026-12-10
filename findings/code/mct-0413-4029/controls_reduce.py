"""Control-star metrics from Gaia DR4 transits: writes controls.csv (one row per control star).

Usage:  uv run --with numpy --with pandas --with pyarrow python controls_reduce.py CONTROLS_DIR [OUT_CSV]
Dependencies: numpy, pandas, pyarrow. CONTROLS_DIR (not in this folder; parquet is not allowed in the repository) holds,
for each sample, <sample>_lc.parquet (DR4 epoch photometry of every control, same columns as gaia_dr4_epoch.csv but
g_obs_time for time_tcb_d; fetched from the public Gaia file server as in fetch_gaia_dr4.py) and <sample>_sel.csv
(source_id, bp_rp, g = Gaia catalogue G).
Samples: singles = 651 hot single stars (BP-RP -0.57 to -0.20, G 15.1-17.6); pairs_main (229) and pairs_faint (295) =
stars with a close neighbour (neighbour at most 1.5 mag fainter, or 1.5-3.2 mag fainter; MCT 0413's own companion is the
second kind); ordinary = 400 ordinary-colour stars (BP-RP 0.57-1.5). Stars with fewer than 15 visits are dropped. Metrics A, S, D100: see visit_metrics.py.
"""
import sys
import numpy as np
import pandas as pd
from visit_metrics import metrics

SAMPLES = ['singles', 'pairs_main', 'pairs_faint', 'ordinary']


def main(cdir, out='controls.csv'):
    res = []
    for k in SAMPLES:
        lc = pd.read_parquet(f'{cdir}/{k}_lc.parquet').rename(columns={'g_obs_time': 'time_tcb_d'})
        sel = pd.read_csv(f'{cdir}/{k}_sel.csv')[['source_id', 'bp_rp', 'g']].set_index('source_id')
        for sid, d in lc.groupby('source_id'):
            r = metrics(d)
            if r is None:
                continue
            r.update(source_id=int(sid), sample=k, bp_rp=float(sel.bp_rp.get(sid, np.nan)), g_catalogue=float(sel.g.get(sid, np.nan)))
            res.append(r)
    df = pd.DataFrame(res)
    df = df[['source_id', 'sample', 'bp_rp', 'g_catalogue', 'G_dr4', 'n_visits', 'A', 'S', 'D100', 'D100_from', 'D100_to',
             'D100_n_visits', 'visit_scatter']]
    for c in ['G_dr4', 'A', 'S', 'D100', 'visit_scatter']:   # derived values are rounded; the catalogue columns bp_rp and g_catalogue are kept exactly as given
        df[c] = df[c].round(5)
    for c in ['D100_from', 'D100_to']:
        df[c] = df[c].round(3)
    df.rename(columns={'A': 'A_2016_level_change', 'S': 'S_dec2018_step', 'D100': 'D100_deepest_fade'}).to_csv(out, index=False)
    print('wrote', out, len(df), 'stars')


if __name__ == '__main__':
    main(*sys.argv[1:3])
