"""Sensitivity to the Zhang et al. arXiv:2606.31539v3 Table 3 gates (exploratory).

The paper prints ten pairs. The team lists a total of 28,352 at
https://zcp521.github.io/fashi . The bounds assume a set of distinct pairs
from the same release tables and a particular gate. No uniqueness of
either ID on its own is needed. No membership is inferred for other rows.
"""
import pandas as pd
import numpy as np
from audit import ready, pairs, table, dest
def check():
    f,a=ready('fashi2'),ready('alfalfa')
    # Cover the whole box even at corners. Dec within 181 arcsec of
    # ALFALFA implies |Dec| < 37 deg. RA delta < 227 arcsec even with
    # cos(Dec) projection. A 320 arcsec radius safely encloses all pairs.
    assert a.dec.abs().max()+181/3600 < 37
    i,j,_=pairs(f,a,limit=320)
    v=table(f,a,i,j)
    assert not v.duplicated(['fid','A_AGC']).any()
    dra=abs((v.ra-v.A_ra+180)%360-180)*3600
    ddec=abs(v.dec-v.A_dec)*3600
    cosd=np.cos(np.deg2rad((v.dec+v.A_dec)/2))
    # Smallest cos at either end of a pair includes both endpoint choices.
    cmin=np.cos(np.deg2rad(np.maximum(abs(v.dec),abs(v.A_dec))))
    samples=[('circular',v.sep<=180,100),
             ('RA_Dec',np.maximum(dra,ddec)<=180+1e-8,100),
             ('projected_RA_Dec',np.maximum(dra*cosd,ddec)<=180+1e-8,100),
             ('padded_union',np.maximum(dra*cmin,ddec)<=181+1e-8,101)]
    printed=[(20260000000+n,a) for n,a in [(1,105367),(2,333313),(3,104570),(4,331061),(8,331060),
             (12,331405),(16,102896),(28,331066),(29,105368),(36,102571)]]
    p=v.set_index(['fid','A_AGC']).loc[printed].reset_index()
    assert len(p)==10 and p.sep.max()<=180 and p.dv.abs().max()<=100
    p[['fid','A_AGC','ra','dec','A_ra','A_dec','dv','sep','same']].to_csv(dest/'paper_examples.csv',index=False)
    r=[]
    for label,k,vel in samples:
        h=v[k & (v.dv.abs()<=vel)].sort_values(['sep','fid','A_AGC'])
        keep=h[~h.fid.duplicated() & ~h.A_AGC.duplicated()]
        n=len(h); nt=int(h.same.sum()); m=28352
        assert n>=m
        r.append(dict(gate=label,pairs=n,exact=nt,other=n-nt,
            mutual=len(keep),mutual_exact=int(keep.same.sum()),
            conditional_min=max(0,m-(n-nt)),conditional_max=min(nt,m)))
    pd.DataFrame(r).to_csv(dest/'selection.csv',index=False)
    # Exploratory transfer of the selection in Joseph Barbere's hiblend study
    # https://github.com/joebarbere/jansky-research/tree/bfb1b79771bfc318735bdc1cdff0607c5f2fc9ba/papers/hiblend
    # Use our original, full precision Cornell Table 2. Do not use this
    # comparison as an independent observation or a byte-level row match.
    mask=(f.S_sum>0)&(f.S_err>0)&np.isfinite(f.W50)&np.isfinite(f.cz)
    allowed=f.loc[mask,'fid']
    test=v[(v.sep<=90)&(v.dv.abs()<=100)&(v.A_HIcode==1)&v.fid.isin(allowed)].sort_values(['sep','fid','A_AGC'])
    sub=test[~test.fid.duplicated() & ~test.A_AGC.duplicated()]
    assert len(sub)==22889 and int(sub.same.sum())==8105
    pd.DataFrame([dict(source='Barbere hiblend selection on Cornell coordinates',
        fashi2=int(mask.sum()),alfalfa_code1=int((a.HIcode==1).sum()),mutual=len(sub),
        exact=int(sub.same.sum()),percent=100*sub.same.mean())]).to_csv(dest/'beam_sample.csv',index=False)
    print(pd.DataFrame(r).to_string(index=False))
    print('Published examples within cuts:',len(p),'with exact ties:',p.same.sum())
if __name__=='__main__':check()
