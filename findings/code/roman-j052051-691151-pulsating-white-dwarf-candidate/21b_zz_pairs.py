#!/usr/bin/env python
"""ZZ Ceti candidate RLMCV 09-011245: is the Roman(2026.91) - Gaia(2016.0) shift of the target what a close neighbour does to Gaia positions?
Post hoc, descriptive (rule Z3 in CUTS.md).  For every Gaia source (G < 19.6) within 2 arcmin that has a Gaia neighbour within 2 arcsec,
the displacement of its Gaia position toward that neighbour relative to its Roman position, and the same quantity predicted from its Gaia proper motion.
Reads work/lmcvar/zz/gaia_cone2_all.csv and roman_minus_gaia_2arcmin.csv (step 21); writes work/lmcvar/zz/gaia_pairs_test.csv.
usage (project root): python code/lmcvar/21b_zz_pairs.py
"""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[k]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
W='work/lmcvar/zz'; RA,DEC=80.213913,-69.197687; cd=np.cos(np.radians(DEC)); T=10.91; SID=4658274112845803520
g=pd.read_csv(f'{W}/gaia_cone2_all.csv'); m=pd.read_csv(f'{W}/roman_minus_gaia_2arcmin.csv')
print(len(g),len(m)); print(m[m.source_id.isin([SID,4658274117146098560])][['source_id','sid','phot_g_mean_mag','rmag','dx','dy','pmra','pmdec','ruwe']].to_string())
gx=(g.ra.values-RA)*cd*3600; gy=(g.dec.values-DEC)*3600; tr=cKDTree(np.c_[gx,gy])
G=g.set_index('source_id'); pos={int(s):(x,y) for s,x,y in zip(g.source_id,gx,gy)}
med=np.array([19.2,3.7])
rows=[]
for r in m.itertuples():
    if not np.isfinite(r.pmra) or r.phot_g_mean_mag>19.6: continue
    x,y=pos[int(r.source_id)]; idx=tr.query_ball_point([x,y],2.0)
    nb=[(np.hypot(gx[i]-x,gy[i]-y),i) for i in idx if g.source_id.values[i]!=r.source_id]
    if not nb: continue
    d,i=min(nb); dG=g.phot_g_mean_mag.values[i]-r.phot_g_mean_mag
    u=np.array([gx[i]-x,gy[i]-y])/d
    off=np.array([r.dx,r.dy])-med          # Roman - Gaia, LMC bulk removed
    pmrel=np.array([r.pmra-1.81,r.pmdec-0.37])
    rows.append(dict(source_id=r.source_id,G=r.phot_g_mean_mag,sep=d,dG=dG,par=-(off@u),perp=off[0]*u[1]-off[1]*u[0],pm_par=-(pmrel@u)*T,pm_perp=(pmrel[0]*u[1]-pmrel[1]*u[0])*T,ruwe=r.ruwe,offmag=np.hypot(*off),pmmag=np.hypot(*pmrel)))
P=pd.DataFrame(rows); P.to_csv(f'{W}/gaia_pairs_test.csv',index=False)
# 'par' = displacement of the GAIA position toward the neighbour relative to the Roman position (mas); pm_par = same predicted from Gaia PM (relative to LMC) x T
for lab,sel in [('sep 0.9-1.6, |dG|<0.8',(P.sep>0.9)&(P.sep<1.6)&(P.dG.abs()<0.8)),('sep 0.9-1.6, neighbour brighter by any amount',(P.sep>0.9)&(P.sep<1.6)&(P.dG<0)),('sep 0.6-0.9',(P.sep>0.6)&(P.sep<0.9)),('sep 1.6-2.0',(P.sep>1.6))]:
    s=P[sel]; print(lab,'n',len(s),'par median %.1f, 16-84%% [%.1f,%.1f], |par|>50: %d, |par|>70: %d; perp sd(MAD) %.1f; |pm_par|>50 mas: %d'%(s.par.median(),*np.percentile(s.par,[16,84]),(s.par.abs()>50).sum(),(s.par.abs()>70).sum(),1.4826*np.median(np.abs(s.perp-s.perp.median())),(s.pm_par.abs()>50).sum()))
s=P[(P.sep>0.9)&(P.sep<1.6)&(P.dG.abs()<0.8)]
print(s.sort_values('par',key=np.abs,ascending=False).head(15).round(2).to_string(index=False))
print('target row:'); print(P[P.source_id==SID].round(2).to_string(index=False))
# general: among all stars with offmag>50 mas, does Gaia PM predict it?
b=P[P.offmag>50]; print('stars with Roman-Gaia shift > 50 mas (LMC bulk removed):',len(b)); print(b.assign(pred=b.pmmag*T, agree=np.hypot(b.par-b.pm_par,b.perp-b.pm_perp)).round(1)[['source_id','G','sep','dG','ruwe','offmag','pred','agree','par','perp','pm_par','pm_perp']].to_string(index=False))
