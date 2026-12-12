import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, json, sys
from scipy.spatial import cKDTree

def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]

TOL0={"f062":0.35,"f106":0.25,"f129":0.20}
CONTRAST={"f062":0.8,"f106":0.5,"f129":0.4}

def find_pairs(lens, imgs, mode="real", seed=1):
    """lens: df ra,dec,C,B,cell ; imgs: df ra,dec,C,eC,B,mag158_f2,f2_f158,sn158f2 (+pool idx)
       mode real/bluegal : contrast rule differs for bluegal (see RULES).
       For shuffled mode, caller passes imgs with C/eC already permuted, mode=real."""
    imgs=imgs.reset_index(drop=True)
    tree=cKDTree(unit(imgs.ra,imgs.dec))
    rchord=2*np.sin(np.radians(3.0/3600)/2)
    hits=tree.query_ball_point(unit(lens.ra,lens.dec),rchord)
    out=[]
    cosd=np.cos(np.radians(lens.dec.to_numpy(float)))
    Ira=imgs.ra.to_numpy(float); Idec=imgs.dec.to_numpy(float); IC=imgs.C.to_numpy(float); IeC=imgs.eC.to_numpy(float)
    IB=imgs.B.to_numpy(object); If2=imgs.f2_f158.to_numpy(float); Isn=imgs.sn158f2.to_numpy(float)
    Lra=lens.ra.to_numpy(float); Ldec=lens.dec.to_numpy(float); LC=lens.C.to_numpy(float); LB=lens.B.to_numpy(object)
    for li,idxs in enumerate(hits):
        if len(idxs)<2: continue
        idxs=np.array(idxs)
        # local offsets arcsec
        dra=((Ira[idxs]-Lra[li]+180)%360-180)*cosd[li]*3600; ddec=(Idec[idxs]-Ldec[li])*3600
        rho=np.hypot(dra,ddec); keep=(rho>=0.5)&(rho<=3.0)
        idxs=idxs[keep]; dra=dra[keep]; ddec=ddec[keep]; rho=rho[keep]
        if len(idxs)<2: continue
        for a in range(len(idxs)):
            for b in range(a+1,len(idxs)):
                # B types must match lens/ each other for colour comparison (use lens B; images with other B excluded for this pair)
                if IB[idxs[a]]!=LB[li] or IB[idxs[b]]!=LB[li]: continue
                if mode=="real":
                    if not (IC[idxs[a]]<=LC[li]-CONTRAST[LB[li]] and IC[idxs[b]]<=LC[li]-CONTRAST[LB[li]]): continue
                elif mode=="bluegal":
                    if not (IC[idxs[a]]<=LC[li]+0.0 and IC[idxs[b]]<=LC[li]+0.0): continue
                # angle at lens
                dot=(dra[a]*dra[b]+ddec[a]*ddec[b])/(rho[a]*rho[b]); dot=np.clip(dot,-1,1)
                ang=np.degrees(np.arccos(dot))
                if ang<140: continue
                sep=np.hypot(dra[a]-dra[b],ddec[a]-ddec[b])
                if not (0.8<=sep<=5.5): continue
                if max(rho[a],rho[b])/min(rho[a],rho[b])>3.5: continue
                # lens projection onto segment i-j, image a at 0, b at 1, lens at origin
                vx,vy=dra[b]-dra[a],ddec[b]-ddec[a]; L2=vx*vx+vy*vy
                frac=(-(dra[a]*vx+ddec[a]*vy))/L2  # vector a->lens = -dra[a]; proj/L2
                if not (0.15<=frac<=0.85): continue
                px,py=dra[a]+frac*vx,ddec[a]+frac*vy; perp=np.hypot(px,py)
                if perp>0.40: continue
                dc=abs(IC[idxs[a]]-IC[idxs[b]]); ed=np.sqrt(IeC[idxs[a]]**2+IeC[idxs[b]]**2)
                if dc>max(TOL0[LB[li]],2.5*ed): continue
                fr=max(If2[idxs[a]],If2[idxs[b]])/min(If2[idxs[a]],If2[idxs[b]]) if min(If2[idxs[a]],If2[idxs[b]])>0 else np.inf
                if fr>10: continue
                out.append(dict(prog=str(lens.prog.iloc[li]) if "prog" in lens else "",lens_idx=int(li),lens_ra=float(Lra[li]),lens_dec=float(Ldec[li]),lens_C=float(LC[li]),lens_B=str(LB[li]),lens_cell=str(lens.cell.iloc[li]) if "cell" in lens else "",
                    img1_idx=int(idxs[a]),img2_idx=int(idxs[b]),img1_ra=float(Ira[idxs[a]]),img1_dec=float(Idec[idxs[a]]),img2_ra=float(Ira[idxs[b]]),img2_dec=float(Idec[idxs[b]]),
                    C1=float(IC[idxs[a]]),C2=float(IC[idxs[b]]),eC1=float(IeC[idxs[a]]),eC2=float(IeC[idxs[b]]),
                    mag158_1=float(imgs.mag158_f2.iloc[idxs[a]]),mag158_2=float(imgs.mag158_f2.iloc[idxs[b]]),
                    rho1=float(rho[a]),rho2=float(rho[b]),sep=float(sep),angle=float(ang),perp=float(perp),proj=float(frac),
                    fluxratio=float(fr),score=float(min(Isn[idxs[a]],Isn[idxs[b]])),n_in_annulus=int(len(idxs))))
    return pd.DataFrame(out)

def shifted(lens,dra_arcsec,ddec_arcsec,name):
    L=lens.copy(); dec=L.dec.to_numpy(float)+ddec_arcsec/3600
    # RA shift corrected by cos(dec) approximately using original dec
    L["ra"]=L.ra.to_numpy(float)+dra_arcsec/3600/np.cos(np.radians(L.dec.to_numpy(float)))
    L["dec"]=dec; L["lens_label"]=name; return L

def run_all():
    rows=[]; summ=[]
    for prog in ["1062","1084","1049"]:
        lens=pd.read_csv(f"work/muse_lensedqso/lens_{prog}.csv",low_memory=False)
        blue=pd.read_csv(f"work/muse_lensedqso/bluegal_{prog}.csv",low_memory=False)
        imgs=pd.read_csv(f"work/muse_lensedqso/images_{prog}.csv",low_memory=False)
        print(prog,"lens",len(lens),"bluegal",len(blue),"images",len(imgs),flush=True)
        jobs=[]
        jobs.append(("real",lens,imgs,"real"))
        jobs.append(("shift_p60p60",shifted(lens,60,60,"s1"),imgs,"real"))
        jobs.append(("shift_m60m30",shifted(lens,-60,-30,"s2"),imgs,"real"))
        jobs.append(("bluegal",blue.assign(prog=prog),imgs,"bluegal"))
        rng=np.random.default_rng(20261212)
        for seed in [1,2,3]:
            im2=imgs.copy()
            for bt,g in im2.groupby("B"):
                perm=rng.permutation(g.index.to_numpy())
                im2.loc[g.index,"C"]=im2.loc[perm,"C"].to_numpy(); im2.loc[g.index,"eC"]=im2.loc[perm,"eC"].to_numpy()
            jobs.append((f"colshuffle{seed}",lens,im2,"real"))
        for name,L,I,mode in jobs:
            L=L.copy(); 
            if "prog" not in L: L["prog"]=prog
            res=find_pairs(L,I,mode=mode)
            # unique systems (lens) count and pairs
            nlens=res.lens_idx.nunique() if len(res) else 0
            summ.append(dict(prog=prog,control=name,n_pairs=len(res),n_systems=int(nlens),n_lens_input=len(L)))
            print(" ",name,len(res),"pairs",nlens,"systems",flush=True)
            if len(res): res["control"]=name; rows.append(res)
    allr=pd.concat(rows,ignore_index=True) if rows else pd.DataFrame()
    allr.to_csv("work/muse_lensedqso/pairs_all.csv",index=False)
    pd.DataFrame(summ).to_csv("work/muse_lensedqso/control_counts.csv",index=False)
    real=allr[allr.control=="real"] if len(allr) else allr
    if len(real): real=real.sort_values("score",ascending=False)
    real.to_csv("work/muse_lensedqso/passers_real.csv",index=False)
    print(pd.DataFrame(summ).pivot(index="prog",columns="control",values="n_systems").to_string())
    print("real passers rows",len(real))
    if len(real): print(real.head(20).to_string(index=False))

if __name__=="__main__":
    run_all()
