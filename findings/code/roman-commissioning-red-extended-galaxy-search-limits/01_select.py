import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# Frozen selection per work/muse_redextended/RULES.md (2026-12-12 20:15 UTC).
import json, numpy as np, pandas as pd
from scipy.spatial import cKDTree
EE=dict(f062=0.80,f087=0.79,f106=0.78,f129=0.71,f158=0.62,f184=0.52)
PROGS={"1062":["work/highz/master/1062_0.parquet","work/highz/master/1062_1.parquet"],
"1084":[f"work/highz/master/1084_{i}.parquet" for i in range(4)],
"1049":["work/muse_compactgal/master/1049_0.parquet"]}
FILTS=["f062","f087","f106","f129","f158","f184"]
def load(prog,files):
    D=pd.concat([pd.read_parquet(p) for p in files],ignore_index=True)
    for f in FILTS:
        for pre in ["f2_","e2_","f4_","e4_","r50_","fwhm_","ext_","nsn5_","ndet_","ncov_","t0_","t1_","flag_"]:
            c=pre+f
            if c not in D: D[c]=0.0 if pre in ("nsn5_","ndet_","ncov_","flag_") else np.nan
    return D
def dedup(D):
    f=D.f2_f158.to_numpy(float); order=np.argsort(-np.nan_to_num(f))
    keep=np.zeros(len(D),bool); seen={}; ra=D.ra.to_numpy(float); dec=D.dec.to_numpy(float); cell=1.5/3600.0
    for ii in order:
        if not np.isfinite(ra[ii]): continue
        gx=int((ra[ii]*np.cos(np.radians(dec[ii])))/cell); gy=int(dec[ii]/cell); dup=False
        for ax in (gx-1,gx,gx+1):
            for ay in (gy-1,gy,gy+1):
                for jj in seen.get((ax,ay),()):
                    if np.hypot((ra[ii]-ra[jj])*np.cos(np.radians(dec[ii])),dec[ii]-dec[jj])*3600<1.5: dup=True
                if dup: break
            if dup: break
        if not dup: keep[ii]=True; seen.setdefault((gx,gy),[]).append(ii)
    return D[keep].reset_index(drop=True)
def mag_ap(f):
    f=np.asarray(f,float); return np.where(f>0,31.4-2.5*np.log10(np.where(f>0,f,np.nan)),np.nan)
def mag_ee(f,e,filt):
    f=np.asarray(f,float); e=np.asarray(e,float)
    m=np.where(f>0,31.4-2.5*np.log10(np.where(f>0,f,np.nan)/EE[filt]),np.nan)
    me=np.where((f>0)&(e>0),2.5/np.log(10)*np.where(e>0,e,1)/np.where(f>0,f,np.nan),np.nan)
    return m,me
def sn(D,f):
    e=D["e2_"+f].to_numpy(float); v=D["f2_"+f].to_numpy(float)
    return np.where(e>0,v/np.where(e>0,e,1),np.nan)
def robust(v):
    v=v[np.isfinite(v)]
    if len(v)<20: return np.nan,np.nan,int(len(v))
    med=float(np.median(v)); return med,float(1.4826*np.median(np.abs(v-med))),int(len(v))
def neighbourBright(D,m158):
    nn=np.full(len(D),np.nan); bd=np.full(len(D),np.nan)
    xy_all=np.c_[D.x.to_numpy(float),D.y.to_numpy(float)]
    cells=D.cell.to_numpy(str)
    for cell,idx in pd.Series(np.arange(len(D))).groupby(cells).groups.items():
        idx=np.asarray(idx); pts=xy_all[idx]*0.055
        if len(idx)>=2:
            dd,_=cKDTree(pts).query(pts,k=2); nn[idx]=dd[:,1]
        bidx=idx[m158[idx]<17.5]
        if len(bidx):
            dd,_=cKDTree(pts[m158[idx]<17.5]).query(pts,k=1); bd[idx]=dd
    return nn,bd
def dedupe_flags(sub,prog):
    sub=sub.copy()
    files={"redcompact_cand":"work/muse_redcompact/candidates.csv","redcompact_pixel":"work/muse_redcompact/pixel_passed_unique.csv",
           "compactgal_A3":"work/muse_compactgal/results/candidates_A3.csv"}
    for name,fn in files.items():
        flag=np.zeros(len(sub),bool)
        if os.path.exists(fn):
            try:
                R=pd.read_csv(fn)
                if name=="compactgal_A3" and "A3_pass" in R: R=R[R.A3_pass==True]
                if "prog" in R: R=R[R.prog.astype(str)==str(prog)]
                if len(R) and len(sub) and "ra" in R and "dec" in R:
                    dec0=np.radians(np.median(sub.dec.to_numpy(float)))
                    rp=np.c_[np.nan_to_num(R.ra.to_numpy(float))*np.cos(dec0)*3600,np.nan_to_num(R.dec.to_numpy(float))*3600]
                    sp=np.c_[sub.ra.to_numpy(float)*np.cos(dec0)*3600,sub.dec.to_numpy(float)*3600]
                    dd,_=cKDTree(rp).query(sp,k=1); flag=dd<2.0
            except Exception as e:
                print("dedupe",name,"fail",e,flush=True)
        sub[name+"_2as"]=flag
    # sizeoutliers passers if present
    flag=np.zeros(len(sub),bool); fn=f"work/muse_sizeoutliers/results/passers_{prog}.csv"
    if os.path.exists(fn) and len(sub):
        try:
            R=pd.read_csv(fn)
            if len(R):
                dec0=np.radians(np.median(sub.dec.to_numpy(float)))
                rp=np.c_[R.ra.to_numpy(float)*np.cos(dec0)*3600,R.dec.to_numpy(float)*3600]; sp=np.c_[sub.ra.to_numpy(float)*np.cos(dec0)*3600,sub.dec.to_numpy(float)*3600]
                dd,_=cKDTree(rp).query(sp,k=1); flag=dd<2.0
        except Exception as e: print("dedupe sizeoutliers fail",e,flush=True)
    sub["sizeoutliers_2as"]=flag
    return sub
os.makedirs("work/muse_redextended/results",exist_ok=True)
rng=np.random.default_rng(20261212)
summary={}; counts_rows=[]; inj_rows=[]
for prog,files in PROGS.items():
    D=load(prog,files); n0=len(D); D=dedup(D); print(prog,"master",n0,"dedup",len(D),flush=True)
    m158=mag_ap(D.f2_f158); sn158=sn(D,"f158")
    M={}; ME={}
    for f in FILTS:
        M[f],ME[f]=mag_ee(D["f2_"+f],D["e2_"+f],f)
    def col(a,b):
        c=M[a]-M[b]; ce=np.sqrt(ME[a]**2+ME[b]**2); return c,ce
    c158_184,e158_184=col("f158","f184"); c129_158,e129_158=col("f129","f158"); c106_158,e106_158=col("f106","f158"); c062_158,e062_158=col("f062","f158")
    q=np.where(D.f2_f158>0,D.f4_f158/np.where(D.f2_f158>0,D.f2_f158,1),np.nan)
    r50=D.r50_f158.to_numpy(float); ext=D.ext_f158.to_numpy(float)
    dates=D.t1_f158.to_numpy(float)-D.t0_f158.to_numpy(float)
    magcap=23.5 if prog=="1049" else 24.5
    Q=(sn158>=8)&(m158>=19.0)&(m158<=magcap)&((D.nsn5_f158.to_numpy(float)>=2)|((D.ndet_f158.to_numpy(float)>=2)&(dates>1)))&(D.x.to_numpy(float)>=200)&(D.x.to_numpy(float)<=4800)&(D.y.to_numpy(float)>=200)&(D.y.to_numpy(float)<=4800)
    if prog!="1049": Q=Q&(sn(D,"f184")>=8)
    # star locus per bin
    bins=np.clip(np.floor(np.where(np.isfinite(m158),m158,0)).astype(int),18,24)
    star={}; last=None
    for b in range(18,25):
        sel=(sn158>=8)&(m158>=19)&(m158<=24.5)&(ext<0.10)&(bins==b)
        rm,rs,n=robust(r50[sel])
        if n>=50 and np.isfinite(rm): last=(rm,rs); star[b]=dict(n=n,r50_med=rm,r50_sig=rs,inherited=False)
        elif last: star[b]=dict(n=n,r50_med=last[0],r50_sig=last[1],inherited=True)
        else: star[b]=dict(n=n,r50_med=np.nan,r50_sig=np.nan,inherited=False)
    rlo=np.array([star[b]["r50_med"]+4*star[b]["r50_sig"] if np.isfinite(star[b]["r50_med"]) else np.nan for b in bins])
    E=(ext>=0.50)&(r50>0.45)&(r50>rlo)
    nn,bd=neighbourBright(D,m158)
    A=(nn>=1.0)&(~(bd<=5.0))
    parent=Q&E&A
    def redmask(c1,e1,c2,e2,s2a,c2b,e2b,s2b,mirror=False,shifted=False):
        if prog=="1049":
            cc=e1 if False else c062_158  # placeholder unused
            return None
        if mirror: c1=-c1; c2=-c2; c2b=-c2b
        # shifted (A1 fix): test ORIGINAL second colour blue; do not flip
        r1=(c1>=0.80)&(c1>=3*e1)
        r2=((np.isfinite(c2)&(s2a>=5)&(c2>=0.50)&(c2>=3*e2))|(np.isfinite(c2b)&(s2b>=5)&(c2b>=0.80)&(c2b>=3*e2b)))
        if shifted: r2=((np.isfinite(c2)&(s2a>=5)&(c2<=-0.50))|(np.isfinite(c2b)&(s2b>=5)&(c2b<=-0.80)))
        return r1&r2
    sn129=sn(D,"f129"); sn106=sn(D,"f106"); sn062=sn(D,"f062")
    if prog=="1049":
        Rreal=(c062_158>=2.0)&(c062_158>=3*e062_158)&(sn062>=3)
        score=np.where(np.isfinite(c062_158)&(e062_158>0),c062_158/e062_158,np.nan)
    else:
        Rreal=redmask(c158_184,e158_184,c129_158,e129_158,sn129,c106_158,e106_158,sn106)
        z1=np.where(e158_184>0,c158_184/e158_184,np.nan); z2a=np.where(e129_158>0,c129_158/e129_158,np.nan); z2b=np.where(e106_158>0,c106_158/e106_158,np.nan)
        z2=np.where((sn129>=5)&np.isfinite(z2a),z2a,np.where((sn106>=5)&np.isfinite(z2b),z2b,np.nan)); score=np.fmin(z1,z2)
    cand=np.where(parent&Rreal)[0]
    # reservoirs among Q (not parent morphology)
    starbox=int(np.sum(Q&(ext<0.10)&Rreal)); compactbox=int(np.sum(Q&(ext>=0.50)&(r50<=0.30)&Rreal)); pointbox=int(np.sum(Q&(ext<0.50)&(r50<=0.25)&Rreal))
    # controls
    pidx=np.where(parent)[0]
    ctrl={}
    # C2 mirror, C3 shifted (1062/1084); 1049 mirror only
    if prog=="1049":
        ctrl["C2_mirror"]=int(np.sum(parent&((-c062_158)>=2.0)&((-c062_158)>=3*e062_158)&(sn062>=3)))
        ctrl["C3_shifted"]=ctrl["C2_mirror"]
    else:
        ctrl["C2_mirror"]=int(np.sum(parent&redmask(c158_184,e158_184,c129_158,e129_158,sn129,c106_158,e106_158,sn106,mirror=True)))
        ctrl["C3_shifted"]=int(np.sum(parent&redmask(c158_184,e158_184,c129_158,e129_158,sn129,c106_158,e106_158,sn106,shifted=True)))
    # C1 shuffle x5 within mag bins among ALL Q (A1 fix), then apply E+A via parent
    c1vals=[]
    qidx=np.where(Q)[0]
    mbins=np.clip(np.floor(m158[qidx]).astype(int),19,24)
    for it in range(5):
        perm=np.arange(len(qidx))
        for b in np.unique(mbins):
            ii=np.where(mbins==b)[0]
            if len(ii)>1: perm[ii]=rng.permutation(ii)
        src=qidx[perm]
        def permarr(v):
            o=v.copy(); o[qidx]=v[src]; return o
        if prog=="1049":
            cc=permarr(c062_158); ss=permarr(sn062)
            cnt=int(np.sum(parent&((cc>=2.0)&(cc>=3*e062_158)&(ss>=3))))
        else:
            cnt=int(np.sum(parent&redmask(permarr(c158_184),e158_184,permarr(c129_158),e129_158,permarr(sn129),permarr(c106_158),e106_158,permarr(sn106))))
        c1vals.append(cnt)
    ctrl["C1_shuffle_mean"]=float(np.mean(c1vals)); ctrl["C1_shuffle_sd"]=float(np.std(c1vals,ddof=1)) if len(c1vals)>1 else 0.0; ctrl["C1_shuffle_vals"]=c1vals
    # per mag-bin counts real/C1mean(approx by recomputing last? use stored per-bin real + overall ctrl; per-bin ctrl via one more shuffle for 1084? compute 5 shuffles per bin counts inline above not stored) -> do quick per-bin mirror + real
    for lo,hi in [(19,21),(21,23),(23,24.5)]:
        inbin=(m158>=lo)&(m158<hi if hi<24.5 else m158<=hi)&(m158<=magcap)
        counts_rows.append(dict(prog=prog,magbin=f"{lo}-{hi}",n_dedup=int(np.sum(inbin)),n_Q=int(np.sum(Q&inbin)),n_parent=int(np.sum(parent&inbin)),real=int(np.sum(parent&Rreal&inbin))))
    # injections (catalogue-level, colour noise only) pool=parent with measurable partner colours
    if prog=="1049":
        pool=np.where(parent&(sn062>=3)&np.isfinite(c062_158)&np.isfinite(e062_158))[0]
        grid=[(2.0,),(2.5,),(3.0,)]
        for (tc,) in grid:
            for lo,hi in [(19,21),(21,23),(23,23.5)]:
                pp=pool[(m158[pool]>=lo)&(m158[pool]<=hi)]
                if len(pp)<20: inj_rows.append(dict(prog=prog,true_c1=tc,true_c2=np.nan,magbin=f"{lo}-{hi}",n_pool=int(len(pp)),recovery=np.nan)); continue
                obs=rng.normal(tc,1.0,size=(2000,len(pp)))*e062_158[pp][None,:]+tc
                rec=float(np.mean((obs>=2.0)&(obs>=3*e062_158[pp][None,:]))); inj_rows.append(dict(prog=prog,true_c1=tc,true_c2=np.nan,magbin=f"{lo}-{hi}",n_pool=int(len(pp)),recovery=rec))
    else:
        pool=np.where(parent&(sn129>=5)&np.isfinite(c129_158)&np.isfinite(c158_184))[0]
        for tc1,tc2 in [(0.8,0.5),(1.0,0.8),(1.3,1.2)]:
            for lo,hi in [(19,21),(21,23),(23,24.5)]:
                pp=pool[(m158[pool]>=lo)&(m158[pool]<hi if hi<24.5 else m158[pool]<=hi)]
                if len(pp)<20: inj_rows.append(dict(prog=prog,true_c1=tc1,true_c2=tc2,magbin=f"{lo}-{hi}",n_pool=int(len(pp)),recovery=np.nan)); continue
                o1=rng.normal(tc1,1.0,size=(2000,len(pp)))*e158_184[pp][None,:]+tc1
                o2=rng.normal(tc2,1.0,size=(2000,len(pp)))*e129_158[pp][None,:]+tc2
                rec=float(np.mean((o1>=0.80)&(o1>=3*e158_184[pp][None,:])&(o2>=0.50)&(o2>=3*e129_158[pp][None,:])))
                inj_rows.append(dict(prog=prog,true_c1=tc1,true_c2=tc2,magbin=f"{lo}-{hi}",n_pool=int(len(pp)),recovery=rec))
    flagfrac=float(np.nanmean(np.asarray(D.flag_f158)[parent]!=0)) if parent.sum() else np.nan
    info=dict(n_master=n0,n_dedup=int(len(D)),n_Q=int(Q.sum()),n_QE=int(np.sum(Q&E)),n_parent=int(parent.sum()),n_pass=int(len(cand)),
              reservoirs=dict(starbox=starbox,compactbox=compactbox,pointbox=pointbox),controls=ctrl,flag_nonzero_frac_parent=flagfrac,
              star_locus={str(k):v for k,v in star.items()},magcap=magcap)
    summary[prog]=info; print(prog,info,flush=True)
    if len(cand):
        sub=D.iloc[cand].copy().reset_index(drop=True)
        sub["prog"]=prog; sub["m158_ap"]=m158[cand]; sub["q_f158"]=q[cand]; sub["nn_arcsec"]=nn[cand]; sub["brightdist_arcsec"]=bd[cand]
        sub["date_span_d"]=dates[cand]; sub["single_date"]=dates[cand]<=1
        sub["c158_184"]=c158_184[cand]; sub["c129_158"]=c129_158[cand]; sub["c106_158"]=c106_158[cand]; sub["c062_158"]=c062_158[cand] if prog=="1049" else np.nan
        sub["ec158_184"]=e158_184[cand]; sub["score"]=score[cand]; sub["sn_f158"]=sn158[cand]
        for f in FILTS: sub["mEE_"+f]=M[f][cand]
        order=np.argsort(-np.nan_to_num(sub.score.to_numpy(float)))
        ranked=np.zeros(len(sub),bool); ranked[order[:40]]=True; sub["in_ranked"]=ranked; sub["rank"]=np.arange(len(sub)); sub.loc[order,"rank"]=np.arange(len(sub))
        sub=dedupe_flags(sub,prog)
        keep=["prog","cell","x","y","ra","dec","m158_ap","sn_f158","r50_f158","r50_f106","r50_f129","r50_f184","r50_f062","ext_f158","ext_f184","ext_f062","q_f158","fwhm_f158","nsn5_f158","ndet_f158","ncov_f158","t0_f158","t1_f158","date_span_d","single_date","nn_arcsec","brightdist_arcsec","c158_184","c129_158","c106_158","c062_158","ec158_184","score","in_ranked","rank","redcompact_cand_2as","redcompact_pixel_2as","compactgal_A3_2as","sizeoutliers_2as"]+[c for c in sub.columns if c.startswith("mEE_")]+[c for c in sub.columns if c.startswith(("f2_","e2_"))]
        sub=sub[[c for c in dict.fromkeys(keep) if c in sub.columns]].sort_values("rank")
        sub.to_csv(f"work/muse_redextended/results/passers_{prog}.csv",index=False)
    else:
        pd.DataFrame(columns=["prog","ra","dec"]).to_csv(f"work/muse_redextended/results/passers_{prog}.csv",index=False)
# 1061 positive-control aggregate
try:
    D=load("1061",["work/muse_compactgal/master/1061_0.parquet"])  # A1: no dedup for aggregate PC (slow loop; duplicates affect inner/annulus alike, stated)
    m158=mag_ap(D.f2_f158); sn158=sn(D,"f158"); c106ap=mag_ap(D.f2_f106)-m158; c062ap=mag_ap(D.f2_f062)-m158
    ra=D.ra.to_numpy(float); dec=D.dec.to_numpy(float); dist=np.hypot((ra-52.725)*np.cos(np.radians(-52.39))*3600,(dec+52.39)*3600)
    base=(sn158>=8)&(m158>=19)&(m158<=24.5)&(D.ext_f158.to_numpy(float)>=0.5)
    pc={}
    for lab,dsel in [("inner600",dist<600),("annulus600_1200",(dist>=600)&(dist<1200)),("inner180",dist<180)]:
        sel=base&dsel
        pc[lab]=dict(n=int(sel.sum()),frac_r50gt045=float(np.nanmean(D.r50_f158.to_numpy(float)[sel]>0.45)) if sel.sum() else None,
                     frac_c106ap_ge04=float(np.nanmean(c106ap[sel]>=0.40)) if sel.sum() else None,
                     frac_c062ap_ge20=float(np.nanmean(c062ap[sel]>=2.0)) if sel.sum() else None,
                     frac_both_moderate=float(np.nanmean((c106ap[sel]>=0.40)&(D.r50_f158.to_numpy(float)[sel]>0.45))) if sel.sum() else None)
    summary["1061_positivecontrol"]=pc; print("1061PC",pc,flush=True)
except Exception as e:
    summary["1061_positivecontrol"]={"error":repr(e)}; print("1061PC fail",e,flush=True)
json.dump(summary,open("work/muse_redextended/results/selection_summary.json","w"),indent=1,default=float)
pd.DataFrame(counts_rows).to_csv("work/muse_redextended/results/counts_by_magbin.csv",index=False)
pd.DataFrame(inj_rows).to_csv("work/muse_redextended/results/injections.csv",index=False)
print("DONE")
