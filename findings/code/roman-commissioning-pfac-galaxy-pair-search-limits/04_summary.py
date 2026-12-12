import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, json
res=json.load(open('work/muse_galaxypairs/pair_summary.json'))
G=pd.read_csv('work/muse_galaxypairs/grid_real.csv')
rows=[]
for tier in ['P21','P22']:
    C=np.load(f'work/muse_galaxypairs/C1_{tier}.npz'); grid=C['grid']
    sub=G[G.tier==tier].reset_index(drop=True)
    for k,r in sub.iterrows():
        arr=grid[:,k]; sd=float(arr.std(ddof=1)); mean=float(arr.mean())
        sig=(float(r['count'])-mean)/sd if sd>0 else 0.0
        rows.append(dict(tier=tier,theta=r.theta_bin,dz=r.dz_bin,z=r.z_bin,real=int(r['count']),C1_mean=mean,C1_sd=sd,sigma_C1=sig))
R=pd.DataFrame(rows); R.to_csv('work/muse_galaxypairs/grid_vs_C1.csv',index=False)
print(R.sort_values('sigma_C1',ascending=False).head(15).to_string(index=False))
for tier in ['P21','P22']:
    d=res[tier]; real=d['primary']
    print(tier,'real primary',real,'C1 mean/sd/sig',(real-d['C1_primary_mean'])/d['C1_primary_sd'] if d['C1_primary_sd'] else None,
          'C2a mean/max',d.get('C2a_primary_mean'),d.get('C2a_primary_max'),'C2bmax',d.get('C2b_max'))
    if 'C3_sigma0.086_mean' in d: print(' C3 0.086 mean/sd',d['C3_sigma0.086_mean'],d['C3_sigma0.086_sd'])
# excess upper bound (P21): 95% approx using C1 sd and Poisson-ish: excess_ul = max(0, real-C1mean)+1.645*sqrt(real+ C1sd^2)?? state formula in summary txt
p=res['P21']; excess=p['primary']-p['C1_primary_mean']
ul95=max(0.0,excess)+1.645*np.sqrt(max(p['primary'],1)+p['C1_primary_sd']**2)
print('P21 excess',excess,'approx95UL',ul95)
with open('work/muse_galaxypairs/summary.txt','w') as f:
    f.write(f"P21 N={p['N']} spatial<40as={p['pairs_lt40']} primary(real)={p['primary']}\n")
    f.write(f"C1 randomised-z x200 mean={p['C1_primary_mean']:.1f} sd={p['C1_primary_sd']:.2f} excess={excess:.1f} sigma={(excess/p['C1_primary_sd'] if p['C1_primary_sd'] else 0):.2f}\n")
    f.write(f"C2a displaced300as x20 mean={p['C2a_primary_mean']:.1f} sd={p['C2a_primary_sd']:.1f} max={p['C2a_primary_max']}\n")
    f.write(f"C2b cross-shift/2 values={p['C2b_primary_div2']} max={p['C2b_max']}\n")
    f.write(f"C3 scatter sigma0.086 mean={p['C3_sigma0.086_mean']:.1f} sd={p['C3_sigma0.086_sd']:.1f}; sigma0.093 mean={p['C3_sigma0.093_mean']:.1f} sd={p['C3_sigma0.093_sd']:.1f}\n")
    f.write(f"Approx 95% upper bound on excess over randomised-z (max(0,excess)+1.645*sqrt(real+C1sd^2)) = {ul95:.1f} pairs\n")
    f.write(f"P22 N={res['P22']['N']} primary={res['P22']['primary']} C1mean={res['P22']['C1_primary_mean']:.1f} C1sd={res['P22']['C1_primary_sd']:.1f}\n")
    f.write("Interpretation: C1 preserves positions/clustering and destroys z correlation; C2 destroys clustering too. Real~C1 means no detectable photo-z-consistent excess beyond chance z agreement given NMAD=0.086 and concentrated z_phot distribution. Real>>C2 reflects ordinary galaxy clustering at <300as, not specifically physical pairs.\n")
print(open('work/muse_galaxypairs/summary.txt').read())
