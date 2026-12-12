"""False positives with 100 fresh visit-group permutations per detector at each detector's chosen cut (the cut was set on 20 other permutations). Written by the adversarial reviewer, 2026-12-12. Usage: python scripts/fresh_permutations.py > data/fresh_permutations_1054.txt"""
import numpy as np, pandas as pd, sys
def eta(m): return np.mean(np.diff(m)**2)/np.var(m)
cuts={'01':0.389,'02':0.390,'03':0.330,'04':0.310,'05':0.395}
tot=0
for det,cut in cuts.items():
    lc=pd.read_parquet(f'data/lightcurves_1054_wfi{det}_sat.parquet',columns=['exposure','start','star','mag_cal'])
    st=pd.read_parquet(f'data/varstats_1054_wfi{det}_sat.parquet')
    g=pd.read_parquet(f'data/group_control_1054_wfi{det}_sat.parquet')
    exps=lc.groupby('exposure').start.min().sort_values(); grp=(exps.diff().dt.total_seconds().fillna(0)>600).cumsum()
    big=((st.scatter_excess>2)|(st.p2p_excess>2)).to_numpy()
    piv=lc.pivot_table(index='exposure',columns='star',values='mag_cal').reindex(exps.index)[st.star]
    groups=[np.where(grp.to_numpy()==k)[0] for k in sorted(grp.unique())]
    A=piv.to_numpy(); real=np.array([eta(c[~np.isnan(c)]) for c in A.T])
    rng=np.random.default_rng(1000+int(det)); fps=[]
    for _ in range(100):
        o=np.concatenate([groups[i] for i in rng.permutation(len(groups))]); P=A[o]
        e=np.array([eta(c[~np.isnan(c)]) for c in P.T]); fps.append(((e<cut)&big).sum())
    fps=np.array(fps); nreal=int(((real<cut)&big).sum()); tot+=fps.mean()
    print(f"WFI{det}: groups {[len(x) for x in groups]} exps {len(exps)} stars {len(st)} big {big.sum()} cut {cut} real {nreal} (file pass {int(g.pass_group_cut.sum())})  fresh-100-perm FP mean {fps.mean():.2f} sd {fps.std():.2f} max {fps.max()}  P(FP>=3) {(fps>=3).mean():.2f}",flush=True)
print('total expected FP over 5 detectors',round(tot,2))
