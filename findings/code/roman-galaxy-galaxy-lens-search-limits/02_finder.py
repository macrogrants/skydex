import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

TOL0={"f062":0.35,"f106":0.25,"f129":0.20}
DELTA={"f062":0.8,"f106":0.5,"f129":0.4}
REDCUT={"f062":1.5,"f106":0.8,"f129":0.4}
EXCL=[(263.570746,73.300260,"PR580"),(58.92575,-48.95660,"Hendrik1062A")]

def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
def sep_arcsec(ra1,dec1,ra2,dec2):
    return 3600*np.hypot((np.asarray(ra1)-ra2)*np.cos(np.radians(dec2)),np.asarray(dec1)-dec2)

def known_positions():
    rows=[]
    try:
        lc=pd.read_csv("work/lens/known/lenscat.csv")
        for _,r in lc.iterrows():
            try: rows.append((str(r["name"]),float(r["RA [deg]"]),float(r["DEC [deg]"])))
            except Exception: pass
    except Exception as e: print("lenscat read fail",e)
    try:
        g=pd.read_csv("work/lens/known/known_1049_graded.csv",usecols=["name","ra","dec"])
        for _,r in g.iterrows(): rows.append((str(r["name"]),float(r["ra"]),float(r["dec"])))
    except Exception as e: print("known1049 read fail",e)
    return rows

def find(lens, feats, mode, prog, control_name):
    feats=feats.reset_index(drop=True)
    tree=cKDTree(unit(feats.ra,feats.dec))
    rchord=2*np.sin(np.radians(10.0/3600)/2)
    hits=tree.query_ball_point(unit(lens.ra,lens.dec),rchord)
    Ira=feats.ra.to_numpy(float); Idec=feats.dec.to_numpy(float); IC=feats.C.to_numpy(float); IeC=feats.eC.to_numpy(float)
    IB=feats.B.to_numpy(object); If2=feats.f2_f158.to_numpy(float); Isn=feats.sn158f2.to_numpy(float)
    Ir50=feats.r50_f158.to_numpy(float); Ir50B=feats.r50_B.to_numpy(float)
    Lra=lens.ra.to_numpy(float); Ldec=lens.dec.to_numpy(float); LC=lens.C.to_numpy(float); LB=lens.B.to_numpy(object)
    out=[]; n_point_single=0; n_lens_with_feat=0
    for li,idxs in enumerate(hits):
        if not idxs: continue
        idxs=np.array(idxs)
        cosd=np.cos(np.radians(Ldec[li]))
        dra=((Ira[idxs]-Lra[li]+180)%360-180)*cosd*3600; ddec=(Idec[idxs]-Ldec[li])*3600
        rho=np.hypot(dra,ddec); keep=(rho>=2.0)&(rho<=10.0)&(IB[idxs]==LB[li])
        idxs=idxs[keep]; dra=dra[keep]; ddec=ddec[keep]; rho=rho[keep]
        if len(idxs)==0: continue
        if mode=="real":
            cmask=IC[idxs]<=LC[li]-DELTA[LB[li]]
        else:
            cmask=IC[idxs]<=LC[li]
        idxs=idxs[cmask]; dra=dra[cmask]; ddec=ddec[cmask]; rho=rho[cmask]
        if len(idxs)==0: continue
        n_lens_with_feat+=1
        is_ext=(Ir50[idxs]>0.22)|(Ir50B[idxs]>0.22)
        best=None
        # doubles
        for a in range(len(idxs)):
            for b in range(a+1,len(idxs)):
                dot=np.clip((dra[a]*dra[b]+ddec[a]*ddec[b])/(rho[a]*rho[b]),-1,1)
                ang=float(np.degrees(np.arccos(dot)))
                if ang<120: continue
                if max(rho[a],rho[b])/min(rho[a],rho[b])>4: continue
                vx,vy=dra[b]-dra[a],ddec[b]-ddec[a]; L2=vx*vx+vy*vy
                if L2<=0: continue
                frac=(-(dra[a]*vx+ddec[a]*vy))/L2
                if not (0.15<=frac<=0.85): continue
                px,py=dra[a]+frac*vx,ddec[a]+frac*vy; perp=float(np.hypot(px,py))
                sep=float(np.hypot(vx,vy))
                if perp>0.30+0.10*sep: continue
                dc=abs(IC[idxs[a]]-IC[idxs[b]]); ed=np.sqrt(IeC[idxs[a]]**2+IeC[idxs[b]]**2)
                if dc>max(TOL0[LB[li]],2.5*ed): continue
                fr=float(max(If2[idxs[a]],If2[idxs[b]])/min(If2[idxs[a]],If2[idxs[b]])) if min(If2[idxs[a]],If2[idxs[b]])>0 else np.inf
                if fr>10: continue
                sc=float(min(Isn[idxs[a]],Isn[idxs[b]]))
                cand=dict(pair=(int(idxs[a]),int(idxs[b])),angle=ang,sep=sep,perp=perp,proj=float(frac),fluxratio=fr,score=sc,
                          rho1=float(rho[a]),rho2=float(rho[b]))
                if best is None or sc>best["score"]: best=cand
        ext_idx=idxs[is_ext]
        massproxy=float((21.0-lens.mag158_f4.iloc[li])+max(0.0,LC[li]-REDCUT[LB[li]])) if mode=="real" else float(21.0-lens.mag158_f4.iloc[li])
        base=dict(prog=prog,control=control_name,lens_idx=int(li),lens_ra=float(Lra[li]),lens_dec=float(Ldec[li]),
                  lens_cell=str(lens.cell.iloc[li]),lens_x=float(lens.x.iloc[li]),lens_y=float(lens.y.iloc[li]),
                  lens_C=float(LC[li]),lens_B=str(LB[li]),lens_mag158f4=float(lens.mag158_f4.iloc[li]),
                  lens_r50=float(lens.r50_f158.iloc[li]),massproxy=massproxy,n_feat_pass=int(len(idxs)))
        if best is not None:
            i,j=best["pair"]
            out.append({**base,"tier":"D","feat1_idx":i,"feat2_idx":j,"feat1_ra":float(Ira[i]),"feat1_dec":float(Idec[i]),
                        "feat2_ra":float(Ira[j]),"feat2_dec":float(Idec[j]),"feat1_x":float(feats.x.iloc[i]),"feat1_y":float(feats.y.iloc[i]),
                        "feat2_x":float(feats.x.iloc[j]),"feat2_y":float(feats.y.iloc[j]),
                        "C1":float(IC[i]),"C2":float(IC[j]),"mag1":float(feats.mag158_f2.iloc[i]),"mag2":float(feats.mag158_f2.iloc[j]),
                        "r50_1":float(Ir50[i]),"r50_2":float(Ir50[j]),"r50B_1":float(Ir50B[i]),"r50B_2":float(Ir50B[j]),
                        "sn1":float(Isn[i]),"sn2":float(Isn[j]),"score":best["score"],"angle":best["angle"],"sep":best["sep"],
                        "perp":best["perp"],"proj":best["proj"],"fluxratio":best["fluxratio"],"rho1":best["rho1"],"rho2":best["rho2"]})
        elif len(ext_idx)>0:
            k=int(ext_idx[np.argmax(Isn[ext_idx])]); pos=int(np.where(idxs==k)[0][0])
            out.append({**base,"tier":"A1","feat1_idx":k,"feat2_idx":-1,"feat1_ra":float(Ira[k]),"feat1_dec":float(Idec[k]),
                        "feat2_ra":np.nan,"feat2_dec":np.nan,"feat1_x":float(feats.x.iloc[k]),"feat1_y":float(feats.y.iloc[k]),
                        "feat2_x":np.nan,"feat2_y":np.nan,"C1":float(IC[k]),"C2":np.nan,"mag1":float(feats.mag158_f2.iloc[k]),"mag2":np.nan,
                        "r50_1":float(Ir50[k]),"r50_2":np.nan,"r50B_1":float(Ir50B[k]),"r50B_2":np.nan,
                        "sn1":float(Isn[k]),"sn2":np.nan,"score":float(Isn[k]),"angle":np.nan,"sep":np.nan,"perp":np.nan,"proj":np.nan,
                        "fluxratio":np.nan,"rho1":float(rho[pos]),"rho2":np.nan})
        else:
            n_point_single+=1
    return pd.DataFrame(out), n_point_single, n_lens_with_feat

def shifted(lens,dra,ddec):
    L=lens.copy()
    L["ra"]=lens.ra.to_numpy(float)+dra/3600/np.cos(np.radians(lens.dec.to_numpy(float)))
    L["dec"]=lens.dec.to_numpy(float)+ddec/3600
    return L

allrows=[]; summ=[]
known=known_positions()
print("known positions",len(known),flush=True)
des=[k for k in known if "0352" in k[0] or "4928" in k[0]]
print("DESJ0352-like known entries:",des,flush=True)

for prog in ["1062","1084","1049"]:
    lens=pd.read_csv(f"work/muse_lensedgal/lens_{prog}.csv",low_memory=False)
    blue=pd.read_csv(f"work/muse_lensedgal/bluegal_{prog}.csv",low_memory=False)
    feats=pd.read_csv(f"work/muse_lensedgal/features_{prog}.csv",low_memory=False)
    print(prog,"lens",len(lens),"bluegal",len(blue),"feats",len(feats),flush=True)
    jobs=[("real",lens,feats,"real"),("shift_p60p60",shifted(lens,60,60),feats,"real"),
          ("shift_m60m30",shifted(lens,-60,-30),feats,"real"),("bluegal",blue,feats,"bluegal")]
    rng=np.random.default_rng(20261212)
    for seed in [1,2,3]:
        f2=feats.copy()
        for bt,g in f2.groupby("B"):
            perm=rng.permutation(g.index.to_numpy())
            f2.loc[g.index,"C"]=f2.loc[perm,"C"].to_numpy(); f2.loc[g.index,"eC"]=f2.loc[perm,"eC"].to_numpy()
        jobs.append((f"colshuffle{seed}",lens,f2,"real"))
    for name,L,I,mode in jobs:
        res,nps,nlf=find(L,I,mode,prog,name)
        nD=int((res.tier=="D").sum()) if len(res) else 0
        nA=int((res.tier=="A1").sum()) if len(res) else 0
        summ.append(dict(prog=prog,control=name,n_lens_input=len(L),n_D=nD,n_A1=nA,n_point_singles=nps,n_lens_with_passing_feat=nlf))
        print(" ",name,"D",nD,"A1",nA,"ptsingle",nps,flush=True)
        if len(res): allrows.append(res)

systems=pd.concat(allrows,ignore_index=True) if allrows else pd.DataFrame()
# known / exclusion flags (real positions; for shifted controls flags use shifted ra/dec as stored)
if len(systems):
    kra=np.array([k[1] for k in known]); kdec=np.array([k[2] for k in known]); knm=[k[0] for k in known]
    ktree=cKDTree(unit(kra,kdec))
    d,ix=ktree.query(unit(systems.lens_ra,systems.lens_dec),k=1)
    sepk=2*np.degrees(np.arcsin(np.minimum(d/2,1)))*3600
    systems["known_sep"]=sepk; systems["known_name"]=[knm[i] for i in ix]
    systems["known_flag"]=sepk<=5.0
    systems["excl_flag"]=False; systems["excl_name"]=""
    for era,edec,enm in EXCL:
        m=sep_arcsec(systems.lens_ra,systems.lens_dec,era,edec)<=10.0
        systems.loc[m,"excl_flag"]=True; systems.loc[m,"excl_name"]=enm
systems.to_csv("work/muse_lensedgal/systems_all.csv",index=False)
pd.DataFrame(summ).to_csv("work/muse_lensedgal/control_counts.csv",index=False)
print(pd.DataFrame(summ).pivot(index="prog",columns="control",values="n_D").to_string())
print(pd.DataFrame(summ).pivot(index="prog",columns="control",values="n_A1").to_string())

# pixel selection: real D then A1, excl/known removed; bluegal D then A1 (known/excl also removed)
sel=[]
for ctrl in ["real","bluegal"]:
    s=systems[(systems.control==ctrl)&(~systems.excl_flag)&(~systems.known_flag)].copy() if len(systems) else systems
    if len(s)==0: continue
    s["tier_rank"]=np.where(s.tier=="D",0,1)
    s=s.sort_values(["tier_rank","massproxy","score","lens_ra"],ascending=[True,False,False,True]).head(48)
    s=s.copy(); s["pixel_rank"]=range(1,len(s)+1); sel.append(s)
pixelsel=pd.concat(sel,ignore_index=True) if sel else pd.DataFrame()
pixelsel.to_csv("work/muse_lensedgal/pixel_list.csv",index=False)
print("pixel_list:",pixelsel.groupby(["control","tier"]).size().to_dict() if len(pixelsel) else "empty")
print("excluded/known real systems:", int(((systems.control=="real")&(systems.excl_flag|systems.known_flag)).sum()) if len(systems) else 0)
