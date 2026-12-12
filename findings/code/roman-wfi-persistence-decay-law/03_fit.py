import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=ROOT+"/work/muse_persistence/"
T=pd.read_csv(W+"targets.csv",dtype={"prog":str}); TR=pd.read_csv(W+"triples.csv",dtype={"prog":str})
M=pd.read_csv(W+"measurements.csv",dtype={"prog":str}); C=pd.read_csv(W+"controls_targets.csv",dtype={"prog":str})
out=open(W+"summary.txt","w")
def P(*a):
    s=" ".join(str(x) for x in a); print(s); out.write(s+"\n")
def wstat(df):
    # df columns ratio, ratio_err ; returns wmean, werr_formal, boot_err, median, p16,p84,n
    d=df[np.isfinite(df.ratio)&np.isfinite(df.ratio_err)&(df.ratio_err>0)]
    if len(d)==0: return (np.nan,)*7
    w=1/d.ratio_err.to_numpy()**2; x=d.ratio.to_numpy()
    wm=np.sum(w*x)/np.sum(w); we=np.sqrt(1/np.sum(w))
    rng=np.random.default_rng(20261212); boots=[]
    for _ in range(200):
        idx=rng.integers(0,len(x),len(x)); boots.append(np.sum(w[idx]*x[idx])/np.sum(w[idx]))
    be=np.std(boots)
    return wm,we,be,float(np.median(x)),*np.percentile(x,[16,84]),len(d)
def fmtrow(lab,df):
    wm,we,be,med,p16,p84,n=wstat(df)
    P("%-46s n=%-6d wmean=%.4e +- %.2e (boot %.2e) median=%.4e [%.2e, %.2e]"%(lab,n,wm,we,be,med,p16,p84))
    return dict(label=lab,n=n,wmean=wm,werr=we,boot=be,median=med,p16=p16,p84=p84)
# merge target info
M1=M.merge(T,left_on="target_row",right_index=True,suffixes=("","_t"),how="left")
# for targets kind only; controls separate
A=M1[(M1.kind=="target")].copy()
A["ratio"]=A.flux02/A.kron; A["ratio_err"]=A.err02/A.kron
A["ratio04"]=A.flux04/A.kron; A["ratio04_err"]=A.err04/A.kron
# intervening contamination for lag>=2: recompute from targets contam? use succ1 catalogue flag stored contam1 only for lag1.
# For lag2 rows, mark excl if the lag1 centre measurement at same target has flux02 > 0.005*kron (real star at pixel in intervening exp)
lag1=A[(A.lag==1)&(A["shift"]=="centre")][["target_row","flux02"]].rename(columns={"flux02":"flux_lag1centre"})
A=A.merge(lag1,on="target_row",how="left")
A["interv_bad"]=(A.lag>=2)&(A.flux_lag1centre>0.005*A.kron)
clean=A[(A.ndq==0)&(~A.interv_bad)&(~A.contam1.fillna(False))&np.isfinite(A.flux02)].copy()
P("measurements rows",len(M),"target centre rows clean",len(clean[clean["shift"]=='centre']),"of",len(A[A["shift"]=='centre']))
P("unique triples",TR.triple_id.nunique(),TR.prog.value_counts().to_dict(),"dates",sorted(TR.date.unique()))
P("targets measured: pred AB bins"); P(clean[clean["shift"]=='centre'].groupby(["prog","ab_bin"]).size().to_string())
rows=[]
cen=clean[clean["shift"]=="centre"]
for lag in (1,2,3):
    rows.append(fmtrow("ALL lags centre lag=%d AB<=19"%lag, cen[(cen.lag==lag)&(cen.ab<=19)]))
    rows.append(fmtrow("SAT lag=%d AB<=19"%lag, cen[(cen.lag==lag)&(cen.ab<=19)&(cen.sat==True)]))
    rows.append(fmtrow("UNSAT lag=%d AB<=19"%lag, cen[(cen.lag==lag)&(cen.ab<=19)&(cen.sat!=True)]))
for b in ["-99-15","15-16","16-17","17-18","18-19","19-20","20-21"]:
    for lag in (1,2):
        rows.append(fmtrow("ABbin %s lag=%d"%(b,lag), cen[(cen.lag==lag)&(cen.ab_bin==b)]))
for (prog,filt),g in cen[cen.lag==1].groupby(["prog","filt"]):
    rows.append(fmtrow("lag1 %s %s AB<=19"%(prog,filt), g[g.ab<=19]))
for det,g in cen[(cen.lag==1)&(cen.ab<=19)].groupby("det"):
    if len(g)>=30: rows.append(fmtrow("lag1 det%02d AB<=19"%det,g))
for sh in ("shiftA","shiftB"):
    s=clean[clean["shift"]==sh]
    for lag in (1,2,3):
        rows.append(fmtrow("%s lag=%d AB<=19"%(sh,lag), s[(s.lag==lag)&(s.ab<=19)]))
# decay ratios from pooled wmeans (saturated AB<=19 and all AB<=19)
res=pd.DataFrame(rows); res.to_csv(W+"fit_bins.csv",index=False)
def get(lab): 
    r=res[res.label==lab]; return (float(r.wmean.iloc[0]),float(r.werr.iloc[0])) if len(r) else (np.nan,np.nan)
for lab in ["ALL lags centre lag=1 AB<=19","SAT lag=1 AB<=19"]:
    w1,e1=get(lab); lag=lab.replace("lag=1","lag=2").replace("lag=1","lag=2")
    lab2=lab.replace("lag=1","lag=2"); w2,e2=get(lab2)
    if np.isfinite(w1) and w1>0:
        P("DECAY %s lag2/lag1 = %.4f +- %.4f"%(lab,w2/w1,(w2/w1)*np.sqrt((e2/w2)**2+(e1/w1)**2) if w2!=0 else np.nan))
    lab3=lab.replace("lag=1","lag=3"); w3,e3=get(lab3)
    if np.isfinite(w1) and w1>0: P("DECAY %s lag3/lag1 = %.4f +- %.4f"%(lab,w3/w1,(w3/w1)*np.hypot(e3/max(w3,1e-30),e1/w1) if w3!=0 else np.nan))
# brightness power law from binned wmeans lag1 (bins up to 19, and to 21)
for abmax in (19,21):
    pts=[]
    for b,g in cen[(cen.lag==1)].groupby("ab_bin"):
        gg=g[g.ab<=abmax]; wm,we,be,med,p16,p84,n=wstat(gg)
        if n>=20 and wm>0: pts.append((np.median(gg.kron),wm,we))
    if len(pts)>=3:
        x=np.log10([p[0] for p in pts]); y=np.log10([p[1] for p in pts]); ye=np.array([p[2]/p[1]/np.log(10) for p in pts])
        xm=np.average(x,weights=1/ye**2); ym=np.average(y,weights=1/ye**2)
        slope=np.sum((x-xm)*(y-ym)/ye**2)/np.sum((x-xm)**2/ye**2); serr=np.sqrt(1/np.sum((x-xm)**2/ye**2))
        P("POWERLAW lag1 binned AB<=%d: slope dlogF/dlogKron = %.3f +- %.3f (n_bins=%d)"%(abmax,slope,serr,len(pts)))
# saturation threshold: wmean ratio by sat within AB bins lag1
for b,g in cen[cen.lag==1].groupby("ab_bin"):
    if g.sat.nunique()>1:
        for sv,gg in g.groupby("sat"): fmtrow("  sat=%s ABbin %s lag1"%(sv,b),gg)
# detector chi2 vs pooled (lag1 AB<=19, n>=30)
pool=cen[(cen.lag==1)&(cen.ab<=19)]; wm,we,be,med,p16,p84,n=wstat(pool)
chi2=0; dof=0
for det,g in pool.groupby("det"):
    if len(g)>=30:
        a,b2,c,_,_,_,_=wstat(g); chi2+=((a-wm)/b2)**2; dof+=1
P("DETECTOR chi2 vs pooled lag1: chi2=%.1f dof=%d (pooled %.4e)"%(chi2,max(dof-1,0),wm))
# controls recovery
Mc=M[M.kind=="control"].merge(C,left_on="target_row",right_index=True,suffixes=("","_c"))
# columns: filt/det from control file may clash; use suffix handling conservatively
try:
    Mc["meas_ratio_cat"]=Mc.flux02/Mc.cat_ap02
    rec=(Mc.flux02>3*Mc.err02)
    P("POSITIVE CONTROLS: %d measured, %d with flux>3sigma (recovery %.2f); median measured/cat_ap02=%.3f"%(
        len(Mc),int(rec.sum()),float(rec.mean()) if len(Mc) else np.nan,float(np.nanmedian(Mc.meas_ratio_cat))))
    P(Mc[["control","succ_exp","det","flux02","err02","cat_ap02","meas_ratio_cat"]].to_string(index=False))
    Mc.to_csv(W+"controls_measured.csv",index=False)
except Exception as e:
    P("controls summary FAILED",repr(e))
# aperture growth diagnostic: flux04/flux02 for detected lag1 saturated
d=cen[(cen.lag==1)&(cen.sat==True)&(cen.flux02>3*cen.err02)]
if len(d): P("GROWTH lag1 sat detected: median flux04/flux02=%.3f n=%d"%(float(np.median(d.flux04/d.flux02)),len(d)))
# figures
try:
    fig,axes=plt.subplots(1,2,figsize=(11,4.2))
    b=cen[(cen.lag==1)&(cen["shift"]=="centre")]
    for lag,lab in [(1,"lag1"),(2,"lag2"),(3,"lag3")]:
        g=cen[(cen.lag==lag)&(cen["shift"]=="centre")&(cen.ab<=19)]
        pts=[]
        for bb in ["-99-15","15-16","16-17","17-18","18-19","19-20","20-21"]:
            gg=g[g.ab_bin==bb]
            if len(gg)>=10:
                wm,we,be,med,p16,p84,n=wstat(gg); pts.append((np.median(gg.ab),wm,max(we,be)))
        if pts:
            x,y,e=zip(*pts); axes[0].errorbar(x,y,yerr=e,marker="o",capsize=3,label=lab)
    axes[0].set_xscale("linear"); axes[0].set_yscale("log"); axes[0].set_xlabel("predecessor AB (kron) bin median"); axes[0].set_ylabel("latent / predecessor kron ratio"); axes[0].legend(); axes[0].grid(alpha=.3)
    dd=cen[(cen.lag==1)&(cen.ab<=19)]
    for det,g in dd.groupby("det"):
        if len(g)>=30:
            wm,we,be,med,p16,p84,n=wstat(g); axes[1].errorbar(det,wm,yerr=max(we,be),marker="o",capsize=2)
    axes[1].axhline(wm,color="k",lw=1); axes[1].set_yscale("log"); axes[1].set_xlabel("detector"); axes[1].set_ylabel("lag1 ratio AB<=19"); axes[1].grid(alpha=.3)
    fig.tight_layout(); fig.savefig(W+"persistence_law.png",dpi=130); plt.close(fig)
    P("figure persistence_law.png written")
except Exception as e: P("figure FAILED",repr(e))
out.close(); print(open(W+"summary.txt").read())
