import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Frozen refit (RULES 2026-12-13 + A1): fine 1h/2h harmonic fits for screen.csv stars,
pointing model, alias flags; per-star 199-permutation scrambled FAP for stars passing
gates 1-5,7; one global scrambled control; sinusoid injections in 3 fixed units.
Detrending/errors imported read-only from code/bulge (lcproc, 04_search.prepare,
04b_varindex.clean_f) with varindex sigma per star."""
import sys, glob, importlib, numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
WORK=os.path.join(ROOT,"work","muse_bulgevarnew")
sys.path.insert(0,os.path.join(ROOT,"code","bulge"))
S04=importlib.import_module("04_search")
V04=importlib.import_module("04b_varindex")
SEED=20261213
FINE=np.exp(np.linspace(np.log(0.25),np.log(12.0),180))
COARSE=np.exp(np.linspace(np.log(0.4),np.log(12.0),48))
def harm_fit(t,f,e,periods,nharm):
    ok=np.isfinite(f)&np.isfinite(e)&(e>0)
    w=np.where(ok,1.0/np.where(ok,e,1.0)**2,0.0); fz=np.where(ok,f,0.0)
    wf=w*fz
    S1=w.sum(1); Sf=wf.sum(1); Sff=(wf*fz).sum(1)
    chi0=Sff-Sf**2/np.maximum(S1,1e-300)
    n=ok.sum(1)
    best=np.full(len(f),-np.inf); bi=np.full(len(f),-1)
    k=1+2*nharm
    for ip,P in enumerate(periods):
        ph=2*np.pi*t/P
        cols=[np.ones_like(t),np.cos(ph),np.sin(ph)]
        if nharm==2: cols+= [np.cos(2*ph),np.sin(2*ph)]
        B=np.stack(cols,1)
        A=np.einsum("ij,jk,jl->ikl",w,B,B)
        b=wf@B
        A[:,range(k),range(k)]+= (1e-9*S1)[:,None]+1e-12
        try: x=np.linalg.solve(A,b[:,:,None])[:,:,0]
        except np.linalg.LinAlgError: continue
        dchi=(x*b).sum(1)-Sf**2/np.maximum(S1,1e-300)
        m=dchi>best; best[m]=dchi[m]; bi[m]=ip
    # model semi-amplitude at best period
    amp=np.full(len(f),np.nan); coefP=np.full(len(f),np.nan)
    phg=np.linspace(0,2*np.pi,241)
    for ip in np.unique(bi[bi>=0]):
        m=bi==ip; P=periods[ip]; coefP[m]=P
        ph=2*np.pi*t/P
        cols=[np.ones_like(t),np.cos(ph),np.sin(ph)]
        if nharm==2: cols+= [np.cos(2*ph),np.sin(2*ph)]
        B=np.stack(cols,1)
        A=np.einsum("ij,jk,jl->ikl",w[m],B,B); b=wf[m]@B
        A[:,range(k),range(k)]+= (1e-9*S1[m])[:,None]+1e-12
        x=np.linalg.solve(A,b[:,:,None])[:,:,0]
        gcols=[np.ones_like(phg),np.cos(phg),np.sin(phg)]
        if nharm==2: gcols+= [np.cos(2*phg),np.sin(2*phg)]
        G=np.stack(gcols,1)
        curve=G@x.T
        amp[m]=(curve.max(0)-curve.min(0))/2.0
    return dict(P=coefP,dchi=best,amp=amp,chi0=chi0,n=n,bi=bi)
def point_dchi(f,e,lab):
    ok=np.isfinite(f)&np.isfinite(e)&(e>0)
    w=np.where(ok,1.0/np.where(ok,e,1.0)**2,0.0); fz=np.where(ok,f,0.0); wf=w*fz
    pd_=-(wf.sum(1)**2)/np.maximum(w.sum(1),1e-300)
    for q in range(5):
        c=(lab%5)==q
        pd_+=(wf[:,c].sum(1)**2)/np.maximum(w[:,c].sum(1),1e-300)
    return pd_
def load_unit(unit):
    z=np.load(os.path.join(ROOT,"work","bulge","lc",unit+".npz"))
    P=S04.prepare(z); sel,f,nbad=V04.clean_f(z,P)
    pos={int(s):i for i,s in enumerate(sel)}
    return z,P,sel,f,pos
def main():
    scr=pd.read_csv(os.path.join(WORK,"screen.csv"))
    units=sorted(scr.unit.unique()); uidx={u:i for i,u in enumerate(units)}
    rows=[]; glob_pass=0; glob_tot=0
    for unit in units:
        sub=scr[scr.unit==unit].copy()
        z,P,sel,f,pos=load_unit(unit)
        t=P["t"]; lab=P["lab"]
        ridx=np.array([pos[int(s)] for s in sub.star.values])
        ff=f[ridx].astype(np.float64); ee=sub.sig.values.astype(np.float64)[:,None]*P["sj"][None,:]
        r1=harm_fit(t,ff,ee,FINE,1); r2=harm_fit(t,ff,ee,FINE,2)
        pd_=point_dchi(ff,ee,lab)
        nobs=r1["n"]
        rchi1=(r1["chi0"]-r1["dchi"])/np.maximum(nobs-3,1)
        rchi2=(r2["chi0"]-r2["dchi"])/np.maximum(nobs-5,1)
        g1=(r1["dchi"]>=300)&(rchi1<=2.5)&(r1["P"]>=0.25)&(r1["P"]<=6.0)&(r1["amp"]>=0.02)&((r1["dchi"]-pd_)>=100)
        g2=(r2["dchi"]>=350)&((r2["dchi"]-r1["dchi"])>=80)&(rchi2<=2.5)&(r2["P"]>=0.25)&(r2["P"]<=6.0)&(r2["amp"]>=0.02)&((r2["dchi"]-pd_)>=100)
        claim=np.where(g1,"1h",np.where(g2,"2h",""))
        d=pd.DataFrame(dict(unit=unit,star=sub.star.values,track=sub.track.values,ra=sub.ra.values,dec=sub.dec.values,
            mag=sub.mag.values,sig=sub.sig.values,sin_P=sub.sin_P.values,sin_dchi=sub.sin_dchi.values,
            P1=r1["P"],dchi1=r1["dchi"],amp1=r1["amp"],rchi1=rchi1,P2=r2["P"],dchi2=r2["dchi"],amp2=r2["amp"],rchi2=rchi2,
            point_dchi=pd_,nobs=nobs,gate15_1h=g1,gate15_2h=g2,claim=claim))
        # alias flags on claiming model grid (fine, recompute dchi array cheaply via stored best only: use harm_fit bi not retained per period; approximate with P ratios from r1/r2)
        d["alias_edge"]=False
        m1=claim=="1h"; m2=claim=="2h"
        d.loc[m1,"alias_edge"]=(np.abs(np.log(d.loc[m1,"P1"]/0.25))<0.02)|(np.abs(np.log(d.loc[m1,"P1"]/6.0))<0.02)
        d.loc[m2,"alias_edge"]=(np.abs(np.log(d.loc[m2,"P2"]/0.25))<0.02)|(np.abs(np.log(d.loc[m2,"P2"]/6.0))<0.02)
        d["p_scr"]=np.nan; d["dchi_coarse_real"]=np.nan; d["dchi_coarse_scr_max"]=np.nan
        # per-star scrambles for gate passers
        for nh,mm,keyP,keyD in ((1,m1,"P1","dchi1"),(2,m2,"P2","dchi2")):
            idx=np.nonzero(mm)[0]
            if len(idx)==0: continue
            rc=harm_fit(t,ff[idx],ee[idx],COARSE,nh)
            d.loc[idx,"dchi_coarse_real"]=rc["dchi"]
            fscr=np.empty((len(idx)*199,ff.shape[1])); escr=np.empty_like(fscr)
            for ii,si in enumerate(idx):
                rng=np.random.default_rng([SEED,uidx[unit],int(sub.star.values[si])])
                for q in range(199):
                    fscr[ii*199+q]=ff[si,rng.permutation(ff.shape[1])]
                    escr[ii*199+q]=ee[si]
            rs=harm_fit(t,fscr,escr,COARSE,nh)
            ds=rs["dchi"].reshape(len(idx),199)
            d.loc[idx,"dchi_coarse_scr_max"]=ds.max(1)
            d.loc[idx,"p_scr"]=(1+(ds>=rc["dchi"][:,None]).sum(1))/200.0
        # global scrambled control (one permutation of exposures for the unit, seed differs)
        rngg=np.random.default_rng([777,uidx[unit]])
        perm=rngg.permutation(ff.shape[1])
        fg=ff[:,perm]
        c1=harm_fit(t,fg,ee,COARSE,1); c2=harm_fit(t,fg,ee,COARSE,2); pg=point_dchi(fg,ee,lab)
        ng1=(c1["dchi"]>=300)&(((c1["chi0"]-c1["dchi"])/np.maximum(c1["n"]-3,1))<=2.5)&(c1["P"]<=6.0)&(c1["amp"]>=0.02)&((c1["dchi"]-pg)>=100)
        ng2=(c2["dchi"]>=350)&((c2["dchi"]-c1["dchi"])>=80)&(((c2["chi0"]-c2["dchi"])/np.maximum(c2["n"]-5,1))<=2.5)&(c2["P"]<=6.0)&(c2["amp"]>=0.02)&((c2["dchi"]-pg)>=100)
        glob_pass+=int((ng1|ng2).sum()); glob_tot+=len(sub)
        rows.append(d)
        print(unit,"screen",len(sub),"gate15 1h",int(g1.sum()),"2h-only",int((g2&~g1).sum()),"globscr_pass",int((ng1|ng2).sum()),flush=True)
    R=pd.concat(rows,ignore_index=True)
    R["pass_all"]=(R.claim!="")&(R.p_scr<=0.01)
    R["tier"]=np.where(R.mag>=17.5,"CLEAN","SATRISK")
    R.to_csv(os.path.join(WORK,"refit.csv"),index=False)
    # injections
    inj=[]
    for unit in ["f0_n2_wfi01","f2_n2_wfi09","f4_n2_wfi14"]:
        v=pd.read_csv(os.path.join(ROOT,"work","bulge","varindex",unit+".csv"))
        q=v[(v.sin_dchi<10)&(v.nbad<=2)&(v.nvis==10)].sort_values("star").head(50)
        z,P,sel,f,pos=load_unit(unit); t=P["t"]; lab=P["lab"]
        ridx=np.array([pos[int(s)] for s in q.star.values])
        ff=f[ridx].astype(np.float64).copy(); ee=q.sig.values.astype(np.float64)[:,None]*P["sj"][None,:]
        pers=[0.5,1.0,2.0,4.0]; amps=[0.02,0.05,0.10]
        meta=[]
        for i in range(len(q)):
            Pin=pers[i%4]; Ain=amps[(i//4)%3]
            rng=np.random.default_rng([SEED,999,i]); ph=rng.uniform(0,2*np.pi)
            ff[i]=ff[i]+Ain*np.sin(2*np.pi*t/Pin+ph)
            meta.append((Pin,Ain))
        r1=harm_fit(t,ff,ee,FINE,1); r2=harm_fit(t,ff,ee,FINE,2); pd_=point_dchi(ff,ee,lab)
        rchi1=(r1["chi0"]-r1["dchi"])/np.maximum(r1["n"]-3,1); rchi2=(r2["chi0"]-r2["dchi"])/np.maximum(r2["n"]-5,1)
        g1=(r1["dchi"]>=300)&(rchi1<=2.5)&(r1["P"]<=6.0)&(r1["amp"]>=0.02)&((r1["dchi"]-pd_)>=100)
        g2=(r2["dchi"]>=350)&((r2["dchi"]-r1["dchi"])>=80)&(rchi2<=2.5)&(r2["P"]<=6.0)&(r2["amp"]>=0.02)&((r2["dchi"]-pd_)>=100)
        for i,(Pin,Ain) in enumerate(meta):
            inj.append(dict(unit=unit,star=int(q.star.values[i]),mag=float(q.mag.values[i]),P_in=Pin,amp_in=Ain,P1=float(r1["P"][i]),dchi1=float(r1["dchi"][i]),P2=float(r2["P"][i]),dchi2=float(r2["dchi"][i]),rec=bool(g1[i] or g2[i])))
        print("inject",unit,"rec",int((g1|g2).sum()),"/",len(q),flush=True)
    I=pd.DataFrame(inj); I.to_csv(os.path.join(WORK,"injections.csv"),index=False)
    lines=[]
    def P(s):
        print(s,flush=True); lines.append(str(s))
    P(f"screen stars={len(R)} gate15 pass={int((R.claim!='').sum())} (1h={int((R.claim=='1h').sum())} 2h={int((R.claim=='2h').sum())})")
    P(f"pass_all (incl p_scr<=0.01)={int(R.pass_all.sum())} 1h={int(((R.claim=='1h')&R.pass_all).sum())} 2h={int(((R.claim=='2h')&R.pass_all).sum())}")
    P(f"global scrambled control (coarse gates 1-5): pass={glob_pass} of {glob_tot} screen stars")
    for (tr,ti,cl),sub in R.groupby(["track","tier","claim"]):
        P(f"gate15 track={tr} tier={ti} claim={cl} n={len(sub)} pass_all={int(sub.pass_all.sum())}")
    P("injections:")
    for (pin,ain),sub in I.groupby(["P_in","amp_in"]):
        P(f" P_in={pin} amp_in={ain} rec={int(sub.rec.sum())}/{len(sub)}")
    open(os.path.join(WORK,"summary02.txt"),"w").write("\n".join(lines)+"\n")
if __name__=="__main__":
    main()
