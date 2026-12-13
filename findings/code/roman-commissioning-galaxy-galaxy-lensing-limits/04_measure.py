import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
EDGES=np.array([30.,60.,120.,240.,480.,900.])
NB=5; NROT=20; CAP=400
def src_path(prog):
    if prog=="1049": return "work/muse_gglens/results/sources_1049.parquet"
    return f"work/muse_shear2pt/results/sources_{prog}.parquet"
lens_rows=[]; counts=[]
ET=[]; EX=[]; ETU=[]; CNT=[]; PLANT=[]; ROT=[]; SET=[]; SEX=[]; SCNT=[]
rp_rows=[]
rng_rot=np.random.default_rng(20261213)
for prog in ["1049","1062","1084"]:
    M=pd.read_parquet(src_path(prog)).reset_index(drop=True)
    S=pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet")
    dec0=np.radians(np.median(S.dec.values))
    cos0=np.cos(dec0)
    def xy(ra,dec): return np.column_stack([np.asarray(ra)*cos0,np.asarray(dec)])
    # lens candidates
    cand_mask=(M.m158.values>=18)&(M.m158.values<22)&(M.frac_ext.values>=0.5)&(M.semi_med.values>=0.20)&(M.nn_med.values>=1.0)&(M.eabs_c.values<0.9)&(M.n_det.values>=1)&np.isfinite(M.m158.values)
    cand=M[cand_mask].copy().reset_index(drop=True)
    # isolation: no sample2 m<=20 within 30 arcsec (exclude self r<=1)
    stree=cKDTree(xy(S.ra.values,S.dec.values))
    idxs=stree.query_ball_point(xy(cand.ra.values,cand.dec.values),r=30/3600.0)
    iso=np.ones(len(cand),bool)
    for i,nb in enumerate(idxs):
        if not nb: continue
        nb=np.asarray(nb)
        r=np.hypot((S.ra.values[nb]-cand.ra.values[i])*cos0*3600,(S.dec.values[nb]-cand.dec.values[i])*3600)
        if ((r>1.0)&(S.m158.values[nb]<=20.0)).any(): iso[i]=False
    cand=cand[iso].reset_index(drop=True)
    # sources and stars
    smask=(M.m158.values>=20.0)&(M.m158.values<=24.0)&np.isfinite(M.m158.values)&(M.frac_ext.values>=0.5)&(M.semi_med.values>=0.20)&(M.nn_med.values>=1.0)&(M.eabs_c.values<0.9)&(M.n_det.values>=1)
    SRC=M[smask].reset_index(drop=True)
    starmask=(M.frac_ext.values<0.5)&(M.m158.values>=17.5)&(M.m158.values<=21.5)&(M.eabs_c.values<0.9)&(M.n_det.values>=1)
    STAR=M[starmask].reset_index(drop=True)
    s_ra=SRC.ra.values; s_dec=SRC.dec.values; s_mag=SRC.m158.values; s_sidx=SRC.sidx.values
    s_e=(SRC.e1c.values+1j*SRC.e2c.values); s_eu=(SRC.e1u.values+1j*SRC.e2u.values)
    tree=cKDTree(xy(s_ra,s_dec))
    t_ra=STAR.ra.values; t_dec=STAR.dec.values; t_e=(STAR.e1c.values+1j*STAR.e2c.values)
    ttree=cKDTree(xy(t_ra,t_dec)) if len(STAR) else None
    rot_mult=np.exp(2j*rng_rot.uniform(0,np.pi,size=(len(SRC),NROT)))
    # capped lenses
    field_lens=[]
    for bi,(lo,hi,name) in enumerate([(18,20,"L1"),(20,21,"L2"),(21,22,"L3")]):
        sub=cand[(cand.m158.values>=lo)&(cand.m158.values<hi)].sort_values(["ra","dec"]).reset_index(drop=True)
        n_elig=len(sub)
        rng=np.random.default_rng(20261213)
        perm=rng.permutation(n_elig)[:CAP] if n_elig>CAP else np.arange(n_elig)
        chosen=sub.iloc[perm].reset_index(drop=True)
        counts.append(dict(prog=prog,lens_bin=name,lo=lo,hi=hi,n_eligible_iso=n_elig,n_lenses=len(chosen),n_sources=len(SRC),n_stars=len(STAR)))
        for _,row in chosen.iterrows():
            field_lens.append((name,float(row.ra),float(row.dec),float(row.m158),int(row.sidx)))
    print(prog,"lenses",len(field_lens),"sources",len(SRC),"stars",len(STAR),flush=True)
    for (bname,lra,ldec,lmag,lsidx) in field_lens:
        nb=tree.query_ball_point([lra*cos0,ldec],r=900/3600.0)
        et=np.zeros(NB); ex=np.zeros(NB); etu=np.zeros(NB); cnt=np.zeros(NB); pl=np.zeros(NB); rot=np.zeros((NB,NROT))
        if nb:
            ii=np.asarray(nb)
            dE=(s_ra[ii]-lra)*np.cos(np.radians(ldec))*3600; dN=(s_dec[ii]-ldec)*3600
            r=np.hypot(dE,dN); phi=np.arctan2(dN,dE)
            m=(r>=30)&(r<900)&(s_mag[ii]>=lmag+0.5)&(s_sidx[ii]!=lsidx)
            if m.any():
                jj=ii[m]; rr=r[m]; ph=phi[m]
                b=np.digitize(rr,EDGES)-1
                u=s_e[jj]*np.exp(-2j*ph)
                cnt=np.bincount(b,minlength=NB).astype(float)
                et=np.bincount(b,weights=-u.real,minlength=NB)
                ex=np.bincount(b,weights=-u.imag,minlength=NB)
                uu=s_eu[jj]*np.exp(-2j*ph)
                etu=np.bincount(b,weights=-uu.real,minlength=NB)
                g=np.minimum(0.03*(rr/100.0)**-1,0.10)
                up=(s_e[jj]-g*np.exp(2j*ph))*np.exp(-2j*ph)
                pl=np.bincount(b,weights=-up.real,minlength=NB)
                etr=-np.real(u[:,None]*rot_mult[jj,:])
                for t in range(NROT):
                    rot[:,t]=np.bincount(b,weights=etr[:,t],minlength=NB)
        # stars
        set_=np.zeros(NB); sex=np.zeros(NB); scnt=np.zeros(NB)
        if ttree is not None:
            nb2=ttree.query_ball_point([lra*cos0,ldec],r=900/3600.0)
            if nb2:
                ii=np.asarray(nb2); dE=(t_ra[ii]-lra)*np.cos(np.radians(ldec))*3600; dN=(t_dec[ii]-ldec)*3600
                r=np.hypot(dE,dN); phi=np.arctan2(dN,dE); m=(r>=30)&(r<900)
                if m.any():
                    b=np.digitize(r[m],EDGES)-1; u=t_e[ii[m]]*np.exp(-2j*phi[m])
                    scnt=np.bincount(b,minlength=NB).astype(float); set_=np.bincount(b,weights=-u.real,minlength=NB); sex=np.bincount(b,weights=-u.imag,minlength=NB)
        lens_rows.append(dict(prog=prog,lens_bin=bname,ra=lra,dec=ldec,mag=lmag,sidx=lsidx))
        ET.append(et); EX.append(ex); ETU.append(etu); CNT.append(cnt); PLANT.append(pl); ROT.append(rot); SET.append(set_); SEX.append(sex); SCNT.append(scnt)
    # random points: 3 sets, positions from primary sources, mags shuffled real lens mags
    fl=np.array(field_lens,dtype=object)
    if len(field_lens):
        lens_mags=np.array([x[3] for x in field_lens],float)
        for s in range(3):
            rng=np.random.default_rng(20261213+s)
            cidx=rng.choice(len(SRC),size=len(field_lens),replace=False)
            cra=s_ra[cidx]; cdec=s_dec[cidx]; cmag=rng.permutation(lens_mags)
            tot_et=np.zeros(NB); tot_ex=np.zeros(NB); tot_n=np.zeros(NB)
            for k in range(len(field_lens)):
                nb=tree.query_ball_point([cra[k]*cos0,cdec[k]],r=900/3600.0)
                if not nb: continue
                ii=np.asarray(nb); dE=(s_ra[ii]-cra[k])*np.cos(np.radians(cdec[k]))*3600; dN=(s_dec[ii]-cdec[k])*3600
                r=np.hypot(dE,dN); phi=np.arctan2(dN,dE); m=(r>=30)&(r<900)&(s_mag[ii]>=cmag[k]+0.5)
                if not m.any(): continue
                b=np.digitize(r[m],EDGES)-1; u=s_e[ii[m]]*np.exp(-2j*phi[m])
                tot_n+=np.bincount(b,minlength=NB); tot_et+=np.bincount(b,weights=-u.real,minlength=NB); tot_ex+=np.bincount(b,weights=-u.imag,minlength=NB)
            for b in range(NB):
                rp_rows.append(dict(prog=prog,set_id=s,bin=b,rlo=EDGES[b],rhi=EDGES[b+1],et_sum=tot_et[b],ex_sum=tot_ex[b],n=tot_n[b],et_mean=(tot_et[b]/tot_n[b] if tot_n[b] else np.nan)))
    print(prog,"done",flush=True)
LENS=pd.DataFrame(lens_rows)
LENS.to_csv("work/muse_gglens/results/lens_table.csv",index=False)
pd.DataFrame(counts).to_csv("work/muse_gglens/results/source_counts_measure.csv",index=False)
pd.DataFrame(rp_rows).to_csv("work/muse_gglens/results/random_points.csv",index=False)
np.savez("work/muse_gglens/results/lens_sums.npz",
    et=np.array(ET),ex=np.array(EX),etu=np.array(ETU),cnt=np.array(CNT),plant=np.array(PLANT),rot=np.array(ROT),star_et=np.array(SET),star_ex=np.array(SEX),star_cnt=np.array(SCNT))
print("lenses total",len(LENS)); print(pd.DataFrame(counts).to_string())
