import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Shared EB-template machinery for muse_bulgeebnative (RULES frozen 2026-12-13).
Detrending imported read-only from code/bulge (lcproc via 04_search.prepare,
04b_varindex.clean_f). Trigger + binned + exact two-box template implemented here."""
import sys, importlib, numpy as np
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
sys.path.insert(0,os.path.join(ROOT,"code","bulge"))
S04=importlib.import_module("04_search")
V04=importlib.import_module("04b_varindex")

DUTIES=(0.03,0.06,0.12,0.20)
WIDTHS_BINS=(2,3,6,10)
NBINS=50
P_MIN,P_MAX=0.03,0.21

def load_unit(unit, night=2):
    z=np.load(os.path.join(ROOT,"work","bulge","lc",f"{unit}.npz"))
    P=S04.prepare(z)
    selidx,f,nbad=V04.clean_f(z,P)
    sig_all=1.4826*np.nanmedian(np.abs(f-np.nanmedian(f,1)[:,None]),1)
    lab=P["lab"]
    r=np.full(f.shape,np.nan)
    for k in range(lab.max()+1):
        c=lab==k
        r[:,c]=f[:,c]-np.nanmedian(f[:,c],1)[:,None]
    sig_w=1.4826*np.nanmedian(np.abs(r),1)
    ins=P["sel"][selidx]
    ok=np.isfinite(sig_w)&(sig_w>0)&np.isfinite(sig_all)&(sig_all>0)
    scale=np.nanmedian((sig_all/sig_w)[ins&ok]) if np.any(ins&ok) else 1.0
    sig_w_scaled=sig_w*scale
    sig=np.where(np.isfinite(sig_w_scaled)&(sig_w_scaled>0),np.minimum(sig_all,sig_w_scaled),sig_all)
    sig=np.maximum(sig,0.7*P["medsig"][selidx])
    sig=np.where(np.isfinite(sig)&(sig>0),sig,np.nanmedian(sig[np.isfinite(sig)]))
    g=P["g"]
    return dict(z=z,P=P,selidx=selidx,f=f.astype(np.float64),nbad=nbad,
                sig=sig.astype(np.float64),e=(sig[:,None]*P["sj"][None,:]).astype(np.float64),
                t_h=P["t"].astype(np.float64),t_day=(P["t"]/24.0).astype(np.float64),
                mjd=z["mjd"][g].astype(np.float64),mag=P["mref"][selidx].astype(np.float64),
                ra=z["ra"][selidx].astype(np.float64),dec=z["dec"][selidx].astype(np.float64),
                x=z["x"][selidx].astype(np.float64),y=z["y"][selidx].astype(np.float64),
                dx=z["dx"][selidx][:,g].astype(np.float64),dy=z["dy"][selidx][:,g].astype(np.float64),
                nn=z["nn_distance"][selidx].astype(np.float64),lab=lab)

def _wmean_sums(f,e):
    ok=np.isfinite(f)&np.isfinite(e)&(e>0)
    w=np.where(ok,1.0/np.where(ok,e,1.0)**2,0.0)
    wf=np.where(ok,w*np.where(ok,f,0.0),0.0)
    return w,wf,ok

def trigger_block(f,e,t_h):
    """Sliding-box trigger (RULES + A1). f,e: (n,T). Returns dict of per-star best
    S/depth/W/start and the full window S matrix list per width for A2 greedy.
    Windows kept: for each W, arrays S_w (n,nwin), depth_w, valid_w."""
    n,T=f.shape
    w,wf,ok=_wmean_sums(f,e)
    cw=np.concatenate([np.zeros((n,1)),np.cumsum(w,1)],1)
    cwf=np.concatenate([np.zeros((n,1)),np.cumsum(wf,1)],1)
    cc=np.concatenate([np.zeros((n,1)),np.cumsum(ok.astype(np.float64),1)],1)
    med_dt=np.median(np.diff(t_h)) if T>1 else 1.0
    bestS=np.full(n,-np.inf); bestD=np.full(n,np.nan); bestW=np.zeros(n,int); bestJ=np.zeros(n,int)
    wins=[]
    for W in (1,2,3):
        nw=T-W+1
        sw=cw[:,W:W+nw]-cw[:,:nw]; swf=cwf[:,W:W+nw]-cwf[:,:nw]; cnt=cc[:,W:W+nw]-cc[:,:nw]
        # local out: +-15 exposures around window [j, j+W), excluding window
        lo=np.maximum(0,np.arange(nw)-15); hi=np.minimum(T,np.arange(nw)+W+15)
        # out sums via cumsums gathered per j (vectorised over j with advanced indexing)
        ow=cw[:,hi]-cw[:,lo]; owf=cwf[:,hi]-cwf[:,lo]; ocnt=cc[:,hi]-cc[:,lo]
        ow2=ow-sw; owf2=owf-swf; ocnt2=ocnt-cnt
        with np.errstate(all="ignore"):
            mean_in=np.where(sw>0,swf/np.maximum(sw,1e-300),np.nan)
            mean_out=np.where(ow2>0,owf2/np.maximum(ow2,1e-300),np.nan)
            depth=mean_out-mean_in
            var=np.where((sw>0)&(ow2>0),1.0/np.maximum(sw,1e-300)+1.0/np.maximum(ow2,1e-300),np.nan)
            S=depth/np.sqrt(var)
        span=t_h[W-1:W-1+nw]-t_h[:nw]
        valid=(cnt>=W)&(ocnt2>=5)&(span<=(W+1)*3*med_dt)&np.isfinite(S)
        S=np.where(valid,S,-np.inf); depth=np.where(valid,depth,np.nan)
        wins.append((W,S,depth))
        jbest=np.argmax(np.where(np.isfinite(S),S,-np.inf),1)
        sbest=S[np.arange(n),jbest]
        m=sbest>bestS
        bestS[m]=sbest[m]; bestW[m]=W; bestJ[m]=jbest[m]
        bestD[m]=depth[np.arange(n),jbest][m]
    return dict(bestS=bestS,bestD=bestD,bestW=bestW,bestJ=bestJ,wins=wins)

def a2_windows(trig,i,T):
    """Greedy distinct windows for star i from trigger_block output. Returns list of
    (j,W,S,depth) and n_windows with S>=4.5."""
    cand=[]
    for W,S,depth in trig["wins"]:
        cand.append((S[i],W,depth[i]))
    candS=np.concatenate([c[0] for c in cand]) if cand else np.array([])
    # rebuild flat list
    flat=[]
    for W,S,depth in trig["wins"]:
        for j in range(S.shape[1]):
            if np.isfinite(S[i,j]):
                flat.append((float(S[i,j]),W,j,float(depth[i,j])))
    flat.sort(reverse=True)
    chosen=[]; masked=np.zeros(T,bool)
    for S,W,j,d in flat:
        if S<4.5: break
        if masked[j:j+W].any(): continue
        chosen.append((j,W,S,d))
        a=max(0,j-(W+2)); b=min(T,j+W+(W+2)); masked[a:b]=True
        if len(chosen)>=5: break
    return chosen

def binned_best(f,e,t_day,freqs):
    """Binned box search over freqs (1/d). Returns per-star best snr, depth, P,
    width_bins, bin_start, n_in_bins."""
    n,T=f.shape
    w,wf,ok=_wmean_sums(f,e)
    wf0=np.where(ok,wf,0.0)
    best_snr=np.full(n,-np.inf); best_dep=np.full(n,np.nan); best_P=np.full(n,np.nan)
    best_wb=np.zeros(n,int); best_bs=np.zeros(n,int)
    totw=w.sum(1); totf=wf0.sum(1); totc=ok.sum(1).astype(np.float64)
    offs=(np.arange(n)*NBINS)[:,None]
    for fr in freqs:
        ph=(t_day*fr)%1.0
        bi=(ph*NBINS).astype(int)%NBINS
        idx=(offs+bi[None,:]).ravel()
        wb=np.bincount(idx,weights=w.ravel(),minlength=n*NBINS).reshape(n,NBINS)
        wfb=np.bincount(idx,weights=wf0.ravel(),minlength=n*NBINS).reshape(n,NBINS)
        cb=np.bincount(idx,weights=ok.astype(np.float64).ravel(),minlength=n*NBINS).reshape(n,NBINS)
        cw=np.concatenate([np.zeros((n,1)),np.cumsum(wb,1),np.cumsum(wb,1)],1)
        cwf=np.concatenate([np.zeros((n,1)),np.cumsum(wfb,1),np.cumsum(wfb,1)],1)
        cc=np.concatenate([np.zeros((n,1)),np.cumsum(cb,1),np.cumsum(cb,1)],1)
        for WB in WIDTHS_BINS:
            sw=cw[:,WB:WB+NBINS]-cw[:,:NBINS]; swf=cwf[:,WB:WB+NBINS]-cwf[:,:NBINS]; sc=cc[:,WB:WB+NBINS]-cc[:,:NBINS]
            with np.errstate(all="ignore"):
                dep=(totf[:,None]-swf)/np.maximum(totw[:,None]-sw,1e-300)-swf/np.maximum(sw,1e-300)
                var=1.0/np.maximum(sw,1e-300)+1.0/np.maximum(totw[:,None]-sw,1e-300)
                snr=np.where((sw>0)&(sc>=2)&((totw[:,None]-sw)>0)&((totc[:,None]-sc)>=5)&np.isfinite(dep),dep/np.sqrt(var),-np.inf)
            j=np.argmax(snr,1); sb=snr[np.arange(n),j]
            m=sb>best_snr
            if np.any(m):
                best_snr[m]=sb[m]; best_dep[m]=dep[np.arange(n),j][m]; best_P[m]=1.0/fr
                best_wb[m]=WB; best_bs[m]=j[m]
    return dict(snr=best_snr,depth=best_dep,P=best_P,width_bins=best_wb,bin_start=best_bs)

def _exact_at_P(t_day,r,e,P,duty_abs):
    """Exact single-box scan over t0 at fixed P and absolute duration (days), vectorised over starts."""
    ok=np.isfinite(r)&np.isfinite(e)&(e>0)
    if ok.sum()<8: return (-np.inf,np.nan,np.nan,0)
    ph=((t_day/P)%1.0)[ok]; rr=r[ok]; ee=e[ok]
    w=1.0/ee**2; wf=w*rr
    order=np.argsort(ph); phs=ph[order]; ws=w[order]; wfs=wf[order]
    ph2=np.concatenate([phs,phs+1.0]); w2=np.concatenate([ws,ws]); wf2=np.concatenate([wfs,wfs])
    cw=np.concatenate([[0.0],np.cumsum(w2)]); cwf=np.concatenate([[0.0],np.cumsum(wf2)])
    totw=ws.sum(); totf=wfs.sum()
    duty_frac=duty_abs/P
    ends=np.searchsorted(ph2,phs+duty_frac,side="left")
    starts2=np.searchsorted(ph2,phs+0.5,side="left")
    ends2=np.searchsorted(ph2,phs+0.5+duty_frac,side="left")
    ar=np.arange(len(phs))
    sw=cw[ends]-cw[ar]; swf=cwf[ends]-cwf[ar]
    sw2=cw[ends2]-cw[starts2]; swf2=cwf[ends2]-cwf[starts2]
    ow=totw-sw-sw2; owf=totf-swf-swf2
    nin=ends-ar
    with np.errstate(all="ignore"):
        dep=np.where((sw>0)&(ow>0),owf/np.maximum(ow,1e-300)-swf/np.maximum(sw,1e-300),-np.inf)
        snr=np.where((sw>0)&(ow>0)&(nin>=2),dep/np.sqrt(1.0/np.maximum(sw,1e-300)+1.0/np.maximum(ow,1e-300)),-np.inf)
    i=int(np.argmax(snr))
    if not np.isfinite(snr[i]): return (-np.inf,np.nan,np.nan,0)
    return (float(snr[i]),float(dep[i]),float(phs[i]*P),int(nin[i]))

def exact_refit(t_day,r,e,P0):
    """Local exact scan around P0. Returns dict best by primary SNR (n_in>=3 required in scan)."""
    best=dict(snr=-np.inf,depth=np.nan,P=np.nan,duty=np.nan,t0_off=np.nan,n_in=0)
    for P in P0*np.exp(np.linspace(-0.01,0.01,11)):
        if P<P_MIN*0.98 or P>P_MAX*1.02: continue
        for duty in DUTIES:
            snr,dep,t0off,nin=_exact_at_P(t_day,r,e,P,duty*P)
            if nin>=3 and snr>best["snr"]:
                best=dict(snr=float(snr),depth=float(dep),P=float(P),duty=float(duty),t0_off=float(t0off),n_in=int(nin))
    return best

def fold_stats(t_day,r,e,P,t0_off,duty_abs,dx=None,dy=None):
    """Statistics at fixed ephemeris. phase=((t-t0_off)/P)%1 with t0_off days offset
    such that primary centre phase 0 corresponds to window start phs in _exact_at_P:
    there primary window = phase in [0,duty_frac) when phase measured from t0_off.
    Here primary = circular distance to duty_frac/2 ... simpler: define u=((t_day-t0_off)/P)%1,
    primary u<duty_frac, secondary |u-0.5|circ<duty_frac/2 with centre 0.5+duty_frac/2?"""
    # NOTE: _exact_at_P window starts at phase phs[i]; t0_off=phs[i]*P means at t=t0_off+P*k phase0.
    # Primary window in u: u in [0,duty_frac). Secondary centre at u=0.5+duty_frac/2 handled by
    # excluding points with circ dist to (0.5+duty_frac/2) < duty_frac/2 from out; secondary
    # mask = that window.
    ok=np.isfinite(r)&np.isfinite(e)&(e>0)
    duty_frac=duty_abs/P
    u=np.full(len(r),np.nan); u[ok]=((t_day[ok]-t0_off)/P)%1.0
    inp=ok&(u<duty_frac)
    c2=0.5+duty_frac/2.0
    d2=np.abs(u-c2); d2=np.minimum(d2,1-d2)
    ins=ok&(d2<duty_frac/2.0)
    out=ok&(~inp)&(~ins)
    def wmean(m):
        if m.sum()==0: return np.nan,np.nan,0
        w=1.0/e[m]**2; return float((w*r[m]).sum()/w.sum()),float(w.sum()),int(m.sum())
    mi,wi,ni=wmean(inp); mo,wo,no=wmean(out); ms,ws,ns=wmean(ins)
    dep=(mo-mi) if np.isfinite(mi) and np.isfinite(mo) else np.nan
    snr=dep/np.sqrt(1.0/wi+1.0/wo) if wi>0 and wo>0 else np.nan
    dep2=(mo-ms) if np.isfinite(ms) else np.nan
    snr2=dep2/np.sqrt(1.0/ws+1.0/wo) if ws>0 and wo>0 else np.nan
    # events: cycles of primary points
    cyc=np.floor((t_day-t0_off)/P).astype(int)
    z=np.where(ok,r/np.where(ok,e,1.0),np.nan)
    ev={}
    for c in np.unique(cyc[inp]):
        m=inp&(cyc==c)
        ev[int(c)]=dict(n=int(m.sum()),depth=float(mo-np.average(r[m],weights=1/e[m]**2)) if m.sum() else np.nan,
                        zmin=float(np.nanmin(z[m])) if m.sum() else np.nan)
    # drop best event
    snr_drop=np.nan; dep_drop=np.nan
    if len(ev)>=2:
        # best event = max per-event SNR approx depth_event * sqrt(sumw_event)
        scores={}
        for c,dd in ev.items():
            m=inp&(cyc==c); scores[c]=dd["depth"]*np.sqrt((1.0/e[m]**2).sum()) if m.sum() else -np.inf
        cb=max(scores,key=scores.get)
        m2=inp&(cyc!=cb)
        if m2.sum()>=1:
            mm,ww,nn=wmean(m2); dep_drop=mo-mm; snr_drop=dep_drop/np.sqrt(1.0/ww+1.0/wo) if ww>0 else np.nan
    # odd/even (cycle parity at P)
    oe={}
    for par in (0,1):
        m=inp&((cyc%2)==par)
        if m.sum():
            mm,ww,nn=wmean(m); oe[par]=(float(mo-mm),float(1.0/np.sqrt(ww)),int(nn),int(len(np.unique(cyc[m]))))
        else: oe[par]=(np.nan,np.nan,0,0)
    # sine guard: 10 phase bins excluding in-primary bins
    binmed=[]
    for b in range(10):
        m=out&(u>=b/10)&(u<(b+1)/10)
        if m.sum()>=1: binmed.append(float(np.nanmedian(r[m])))
    sine_range=(max(binmed)-min(binmed)) if len(binmed)>=5 else np.nan
    # centroid guard
    cdx=np.nan; cdy=np.nan; cdxs=np.nan; cdys=np.nan
    if dx is not None and inp.sum()>=2 and out.sum()>=3:
        sig=np.nanmedian(e[ok]) if ok.sum() else np.nan
        for arr,key in ((dx,"x"),(dy,"y")):
            di=np.nanmedian(arr[inp])-np.nanmedian(arr[out])
            si=np.nanstd(arr[out])/np.sqrt(max(inp.sum(),1)) if np.isfinite(sig) else np.nan
            if key=="x": cdx,cdxs=float(di),float(di/si) if si and si>0 else np.nan
            else: cdy,cdys=float(di),float(di/si) if si and si>0 else np.nan
    medz=float(np.nanmedian(z[inp])) if inp.sum() else np.nan
    return dict(depth=dep,snr=snr,n_in=int(inp.sum()),n_out=int(out.sum()),depth2=dep2,snr2=snr2,n_in2=int(ins.sum()),
                events=ev,oe=oe,medz_in=medz,sine_range=sine_range,snr_dropbest=snr_drop,depth_dropbest=dep_drop,
                cdx=cdx,cdy=cdy,cdx_sig=cdxs,cdy_sig=cdys,inp=inp,ins=ins,out=out,u=u)
