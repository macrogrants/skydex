import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd, pyarrow.parquet as pq, json
EE={"f062":0.80,"f087":0.79,"f106":0.78,"f129":0.71,"f158":0.62,"f184":0.52}
def mag(f,ee):
    f=np.asarray(f,float)*ee; out=np.full(len(f),np.nan); ok=np.isfinite(f)&(f>0); out[ok]=31.4-2.5*np.log10(f[ok]); return out
def emag(f,e):  # sigma mag
    f=np.asarray(f,float); e=np.asarray(e,float); out=np.full(len(f),np.nan); ok=np.isfinite(f)&np.isfinite(e)&(f>0); out[ok]=1.085736*e[ok]/f[ok]; return out
# theory locus points
piv={"f062":0.62,"f087":0.87,"f106":1.06,"f129":1.29,"f158":1.58,"f184":1.84}
h,c,k=6.626e-34,2.998e8,1.381e-23
def bbcol(T):
    m={}
    for f,um in piv.items():
        lam=um*1e-6; nu=c/lam; x=h*nu/(k*T); m[f]=31.4-2.5*np.log10(nu**3/(np.exp(x)-1))
    return m
Ts=np.linspace(5500,12000,27)
LOC={}
for prog,prim in [("1062","f062"),("1084","f087")]:
    pts=[]
    for T in Ts:
        mm=bbcol(T); pts.append([mm[prim]-mm["f158"], mm["f106"]-mm["f158"], mm["f158"]-mm["f184"]])
    LOC[prog]=np.array(pts)
def locus_dist(prog, X):
    if prog not in LOC or len(X)==0: return np.full(len(X),np.nan)
    P=LOC[prog]; out=np.empty(len(X))
    for i in range(0,len(X),20000):
        xb=X[i:i+20000]; d=((xb[:,None,:]-P[None,:,:])**2).sum(axis=2); out[i:i+len(xb)]=np.sqrt(d.min(axis=1))
    return out

calib=json.load(open("work/muse_bluecompact/calib.json"))
BOX={"1062":[("f062",-1.45,-0.05),("f106",-0.80,-0.10),("f184c",-0.45,-0.05)],
     "1084":[("f087",-1.05,-0.20),("f106",-0.80,-0.10),("f184c",-0.45,-0.05)],
     "1049":[("f062",-1.45,-0.30)]}
# f184c denotes F158-F184 colour
funnel=[]; allcand=[]; summ={}
for prog,filters in [("1062",["f062","f087","f106","f129","f158","f184"]),("1084",["f087","f106","f129","f158","f184"]),("1049",["f062","f158"])]:
    cols=["ra","dec","cell","x","y","nn_arcsec","brightdist_arcsec"]
    for f in filters: cols+=[f"f_{f}",f"e_{f}",f"ext_{f}",f"r50_{f}",f"fwhm_{f}",f"ndates_{f}",f"t0_{f}",f"ncov_{f}"]
    d=pq.read_table(f"work/muse_bluecompact/sample_{prog}.parquet",columns=cols).to_pandas()
    n0=len(d)
    for f in filters:
        d[f"m_{f}"]=mag(d[f"f_{f}"],EE[f]); d[f"em_{f}"]=emag(d[f"f_{f}"],d[f"e_{f}"]); d[f"sn_{f}"]=d[f"f_{f}"].values/d[f"e_{f}"].values
    rs=calib[prog]["f158"]["r50"]; fs=calib[prog]["f158"]["fwhm"]
    def step(name,mask,prev):
        funnel.append(dict(prog=prog,step=name,n=int(mask.sum()),n0=n0)); print(prog,name,int(mask.sum()),flush=True); return mask
    m=np.ones(len(d),bool)
    for f in filters: m&=np.isfinite(d[f"f_{f}"].values)&(d[f"f_{f}"].values>0)&(d[f"sn_{f}"].values>=5)
    m&=(d.sn_f158.values>=8); step("S0_detect_all_sn5_sn158_8",m,None)
    m1=m&(d.m_f158.values>=19)&(d.m_f158.values<=26); step("S1_mag19_26",m1,None)
    m2=m1&(d.ext_f158.values<0.5)&(d.r50_f158.values>=0.5*rs)&(d.r50_f158.values<=1.6*rs)&(d.fwhm_f158.values<=1.8*fs); step("S2_pointlike_f158",m2,None)
    m3=m2&((d.ndates_f158.values>=2)|(d.ncov_f158.values>=2)); step("S3_ndates_or_ncov>=2",m3,None)
    m4=m3&(d.nn_arcsec.values>=1.2)&(d.brightdist_arcsec.values>5); step("S4_nn1.2_brightdist5",m4,None)
    s=d[m4].copy().reset_index(drop=True)
    # colours real
    def colours(frame, src=None):
        # src dataframe providing fluxes for non-f158 (for shuffle); frame provides f158 + errs as needed
        out={}
        for key,lo,hi in BOX[prog]:
            if key=="f184c":
                fa = src["f_f184"].values if src is not None else frame["f_f184"].values
                ea = src["e_f184"].values if src is not None else frame["e_f184"].values
                ma=mag(fa,EE["f184"]); ema=emag(fa,ea)
                out[key]=frame["m_f158"].values-ma; out[key+"_sig"]=np.hypot(frame["em_f158"].values,ema)
            else:
                fa = src[f"f_{key}"].values if src is not None else frame[f"f_{key}"].values
                ea = src[f"e_{key}"].values if src is not None else frame[f"e_{key}"].values
                ma=mag(fa,EE[key]); ema=emag(fa,ea)
                out[key]=ma-frame["m_f158"].values; out[key+"_sig"]=np.hypot(frame["em_f158"].values,ema)
        return out
    def apply_box(frame, src=None, mirror=False):
        cc=colours(frame,src); ok=np.ones(len(frame),bool); sigsum=np.zeros(len(frame))
        for key,lo,hi in BOX[prog]:
            if mirror: lo,hi=-hi,-lo
            col=cc[key]; sig=cc[key+"_sig"]
            if mirror: ok&=(col>=lo)&(col<=hi)
            else:
                ok&=(col>=lo)&(col<=hi)&((hi-col)>=2.5*sig)  # >=2.5sigma from red edge (hi side for blue box; also require lo side? use red edge only frozen)
                sigsum+=(hi-col)/np.maximum(sig,1e-6)
        if prog in ("1062","1084") and not mirror:
            X=np.column_stack([cc[BOX[prog][0][0]],cc["f106"],cc["f184c"]])
            ld=locus_dist(prog,X); ok&=ld<=0.30
        else:
            X=None; ld=np.full(len(frame),np.nan)
            if prog in ("1062","1084") and mirror: pass
        return ok,cc,ld,sigsum
    ok,cc,ld,sigsum=apply_box(s)
    # tier
    tier=np.where(s.m_f158.values<22.5,"A",np.where(s.m_f158.values<=25.0,"B","C"))
    s["_tier"]=tier; s["_boxok"]=ok; s["_locusdist"]=ld; s["_sigsum"]=sigsum
    for key,_,_h in BOX[prog]: s[f"c_{key}"]=cc[key]; s[f"csig_{key}"]=cc[key+"_sig"]
    cand=s[ok].copy(); cand["prog"]=prog
    print(prog,"BOX passers",len(cand),"tiers",cand._tier.value_counts().to_dict(),flush=True)
    funnel.append(dict(prog=prog,step="BOX+locus",n=int(ok.sum()),n0=n0))
    allcand.append(cand)
    # red mirror (box only, no locus, no sigma-rededge)
    okm,_,_,_=apply_box(s,mirror=True)
    # shuffle x20 within cell on S sample
    rng=np.random.default_rng(20261212)
    non158=[f for f in filters if f!="f158"]
    sh_counts={t:[] for t in ("A","B","C")}
    # group indices by cell
    groups={}
    cells=s.cell.values
    for idx,cell in enumerate(cells): groups.setdefault(cell,[]).append(idx)
    gidx=[np.array(v) for v in groups.values()]
    raw={f: s[f"f_{f}"].values.copy() for f in non158}; rawe={f: s[f"e_{f}"].values.copy() for f in non158}
    base={f:s[f"f_{f}"] for f in non158}; basee={f:s[f"e_{f}"] for f in non158}
    for it in range(20):
        src=pd.DataFrame(index=s.index)
        for f in non158:
            fv=raw[f].copy(); ev=rawe[f].copy()
            for g in gidx:
                if len(g)>1:
                    p=rng.permutation(g); fv[g]=raw[f][p]; ev[g]=rawe[f][p]
            src[f"f_{f}"]=fv; src[f"e_{f}"]=ev
        for f in ("f087","f106","f129","f184","f062"):
            if f"f_{f}" not in src and f"f_{f}" in s.columns: src[f"f_{f}"]=s[f"f_{f}"].values; src[f"e_{f}"]=s[f"e_{f}"].values
        oks,_,_,_=apply_box(s,src=src)
        for t in ("A","B","C"): sh_counts[t].append(int((oks&(tier==t)).sum()))
    summ[prog]=dict(n0=int(n0),nS=int(len(s)),real={t:int((ok&(tier==t)).sum()) for t in ("A","B","C")},
                    mirror={t:int((okm&(tier==t)).sum()) for t in ("A","B","C")},
                    shuffle={t:[float(np.mean(sh_counts[t])),float(np.std(sh_counts[t]))] for t in ("A","B","C")})
    print(prog,"SUMM",summ[prog],flush=True)
    # free
    del d,s
C=pd.concat(allcand,ignore_index=True) if allcand else pd.DataFrame()
keep=["prog","cell","x","y","ra","dec","m_f158","sn_f158","ext_f158","r50_f158","fwhm_f158","nn_arcsec","brightdist_arcsec","ndates_f158","ncov_f158","t0_f158","_tier","_locusdist","_sigsum"]
for prog in ("1062","1084","1049"):
    for key,_,_h in BOX[prog]: keep+=[f"c_{key}",f"csig_{key}",f"m_{key if key!='f184c' else 'f184'}",f"sn_{key if key!='f184c' else 'f184'}"]
keep=list(dict.fromkeys(c for c in keep if c in C.columns))
C[keep].to_csv("work/muse_metalpoorstars/box_passers.csv",index=False)
C[keep].to_parquet("work/muse_metalpoorstars/box_passers.parquet",index=False)
pd.DataFrame(funnel).to_csv("work/muse_metalpoorstars/funnel.csv",index=False)
json.dump(summ,open("work/muse_metalpoorstars/select_summary.json","w"),indent=1)
print("DONE",summ)
