import sys, glob, numpy as np, pandas as pd
sys.path.insert(0, 'findings/code/euclid-dr1-faint-t-dwarf-candidates')
import stage_b as sb
d = pd.concat([pd.read_parquet(f) for f in glob.glob('work/scanA/parts/*.parquet')], ignore_index=True).drop_duplicates('object_id')
d = sb.mags(d)
c = sb.cuts(d, -99, 99)
m = c['B1_sn'] & c['B2_JH'] & c['B3_YJ'] & c['B4_vis'] & c['B5_spur'] & c['B7_flags']
x = d[m]
x.to_parquet('work/preB6.parquet')
print('pre-B6 passers', len(x), 'vis_det=0:', int((x.vis_det == 0).sum()))
# all NIR-only stage-A sources: mumax_minus_mag distribution by J bin
a = d[d.vis_det == 0]
for lo in [19, 20, 21, 22, 23, 24]:
    s = a[(a.J >= lo) & (a.J < lo+1)].mumax_minus_mag
    print(lo, len(s), np.percentile(s.dropna(), [1, 5, 10, 25, 50, 75]).round(2))
for lo in [19, 20, 21, 22, 23, 24]:
    s = x[(x.vis_det == 0) & (x.J >= lo) & (x.J < lo+1)].mumax_minus_mag
    if len(s): print('preB6 NIR-only', lo, len(s), np.histogram(s, bins=np.arange(-2.0, 1.01, 0.2))[0])
