import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import numpy as np, pandas as pd, time
from astropy.timeseries import LombScargle
from scipy.stats import chi2 as chi2dist
ROOT="."; DV=f"{ROOT}/work/muse_deepvar/results"; OUT=f"{ROOT}/work/muse_bddvar/results"
log=[]
def say(s): print(s,flush=True); log.append(str(s))
bd=pd.read_csv(f"{OUT}/bd_candidates.csv"); ctl=pd.read_csv(f"{OUT}/controls.csv"); adj=pd.read_csv(f"{OUT}/box_adjacent.csv")
groups={}
for r in bd.itertuples(): groups[int(r.rid)]="BD"
for r in ctl.itertuples(): groups[int(r.rid)]="CTL"
for r in adj.itertuples(): groups[int(r.rid)]="ADJ61772"
say(f"BD={sum(v=='BD' for v in groups.values())} CTL={sum(v=='CTL' for v in groups.values())} ADJ={sum(v=='ADJ61772' for v in groups.values())}")
lc=pd.read_parquet(f"{DV}/lightcurves.parquet")
lc=lc[lc.rid.isin(groups)].copy()
off=pd.read_csv(f"{DV}/ensemble_offsets.csv")
corr={(r.date,r.filt):(r.offset if abs(r.offset)>=0.02 else 0.0) for r in off.itertuples()}
lc["c"]=[corr.get((d,f),0.0) for d,f in zip(lc.date.values,lc.filt.values)]
lc["fluxc"]=lc.flux.values/(1+lc.c.values); lc["errc"]=lc.err.values/(1+lc.c.values)
med=lc.groupby(["rid","filt"],observed=True)["fluxc"].transform("median")
lc["med"]=med.values; lc["y"]=lc.fluxc.values/med.values-1.0; lc["dy"]=lc.errc.values/med.values
# jitter: recompute identically to deepvar 02_search (on full sample logic restricted here would differ;
# RULES sec.2 says reuse deepvar jitter exactly -> read jitter.csv, and verify recompute on full curves separately)
jit=pd.read_csv(f"{DV}/jitter.csv").set_index("filt")["jitter"].to_dict()
say(f"jitter reused exactly: {jit}")
lc["dyt"]=np.sqrt(lc.dy.values**2+np.array([jit[x] for x in lc.filt.values])**2)
# flag fractions
for bit,nm in [(1<<30,"bit30"),(1,"bit0")]:
    say(f"FLAG {nm} frac points={float(((lc.image_flags.values.astype(np.int64)&bit)!=0).mean()):.4f}")
T=float(lc.mjd.max()-lc.mjd.min()); freq=np.arange(1/30.0,1/0.15,1.0/(10*T))
say(f"T={T:.2f} nfreq={len(freq)}")
def ls_screen(t,y,dy):
    ls=LombScargle(t,y,dy,fit_mean=True,center_data=True,normalization="standard")
    pwr=ls.power(freq,method="auto"); k=int(np.argmax(pwr)); fb=freq[k]; pb=float(pwr[k])
    try: fap=float(ls.false_alarm_probability(pb,method="baluev"))
    except Exception: fap=np.nan
    ms=ls.model(t,fb); A=float((ms.max()-ms.min())/2)
    sigA=float(np.sqrt(2.0/np.sum(1.0/dy**2)))
    return dict(P_best=1.0/fb,power=pb,fap=fap,amp=A,sig_amp=sigA,screen_pass=int((pb>=0.30) and (fap<=1e-4) and (A>=0.15) and (A/max(sigA,1e-12)>=6)))
rows=[]; t0=time.time()
lc_by=dict(tuple(lc.groupby("rid",observed=True)))
for rid,grp in sorted(groups.items()):
    g=lc_by[rid]; r=ls_screen(g.mjd.values,g.y.values,g.dyt.values)
    # epoch diagnostic per filter
    ep=[]
    for f,gf in g.groupby("filt",observed=True):
        em=gf.groupby("date",observed=True).apply(lambda d: np.average(d.y.values,weights=1/d.dyt.values**2),include_groups=False)
        ee=gf.groupby("date",observed=True).apply(lambda d: 1/np.sqrt(np.sum(1/d.dyt.values**2)),include_groups=False)
        if len(em)>=2:
            wm=np.average(em.values,weights=1/ee.values**2)
            c2=float(np.sum(((em.values-wm)/ee.values)**2)); dof=len(em)-1
            ep.append((f,c2,dof,float(chi2dist.sf(c2,dof)),float((em.max()-em.min()))))
    best_ep=max(ep,key=lambda x:-np.log10(max(x[3],1e-300))) if ep else (None,np.nan,0,np.nan,np.nan)
    ep_pass=sum(1 for f,c2,dof,p,af in ep if p<1e-4 and af>=0.15)
    rows.append(dict(rid=rid,group=grp,n=len(g),ndate=int(g.date.nunique()),**r,
                     ep_best_filt=best_ep[0],ep_chi2=best_ep[1],ep_dof=best_ep[2],ep_p=best_ep[3],ep_ampfrac=best_ep[4],ep_nfilt_pass=int(ep_pass),
                     ep_detail=";".join(f"{f}:chi2={c2:.1f}/{dof},p={p:.1e},amp={af:.3f}" for f,c2,dof,p,af in ep)))
    if len(rows)%10==0: say(f"screen {len(rows)}/{len(groups)} elapsed {time.time()-t0:.0f}s")
res=pd.DataFrame(rows)
# cross-check vs deepvar ls_all
lsall=pd.read_csv(f"{DV}/ls_all.csv").set_index("rid")
res["dv_power"]=[lsall.loc[r,"power"] if r in lsall.index else np.nan for r in res.rid]
res["dv_P"]=[lsall.loc[r,"P_best"] if r in lsall.index else np.nan for r in res.rid]
res["dv_amp"]=[lsall.loc[r,"amp"] if r in lsall.index else np.nan for r in res.rid]
res["dv_pass"]=[int(lsall.loc[r,"screen_pass"]) if r in lsall.index else -1 for r in res.rid]
res["dpower_absdiff"]=(res.power-res.dv_power).abs()
say(f"ls_all cross-check: max |dpower|={res.dpower_absdiff.max():.2e} pass mismatches={int((res.screen_pass!=res.dv_pass).sum())}")
res.to_csv(f"{OUT}/screen_all.csv",index=False)
say(res.sort_values(["group","power"],ascending=[True,False]).to_string(index=False))
# scrambles: BD+ADJ 200 each; CTL 5 each
rng=np.random.default_rng(20261212); srows=[]
for rid,grp in sorted(groups.items()):
    g=lc_by[rid]; r0=res[res.rid==rid].iloc[0]; nscr=200 if grp!="CTL" else 5
    t=g.mjd.values; dy=g.dyt.values; filts=g.filt.values
    for si in range(nscr):
        y=g.y.values.copy()
        for f in np.unique(filts):
            m=filts==f; y[m]=rng.permutation(y[m])
        rr=ls_screen(t,y,dy)
        srows.append(dict(rid=rid,group=grp,seed_idx=si,P_best=rr["P_best"],power=rr["power"],amp=rr["amp"],screen_pass=rr["screen_pass"]))
    say(f"scrambles {grp} rid={rid} done elapsed {time.time()-t0:.0f}s")
scr=pd.DataFrame(srows); scr.to_csv(f"{OUT}/scrambles.csv",index=False)
say(f"scramble passes: {int(scr.screen_pass.sum())} of {len(scr)}; BD max power {scr[scr.group=='BD'].power.max():.3f}")
# subset injections into flattened BD+CTL curves (real times/errors/filts, y=0 base + signal in y)
irows=[]
for rid,grp in sorted(groups.items()):
    if grp=="ADJ61772": continue
    g=lc_by[rid]; t=g.mjd.values; dy=g.dyt.values
    for (typ,P,A) in [("sine",0.5,0.10),("sine",0.5,0.20),("sine",0.5,0.40),("sine",3.5,0.10),("sine",3.5,0.20),("sine",3.5,0.40),("sine",20.0,0.10),("sine",20.0,0.20),("sine",20.0,0.40),("eclipse",3.5,0.30),("eclipse",3.5,0.50)]:
        ph=rng.uniform(0,2*np.pi)
        if typ=="sine": y=A*np.sin(2*np.pi*t/P+ph)
        else:
            phase=((t/P+ph/(2*np.pi))%1.0); y=np.where(phase<0.05,-A,0.0)
        rr=ls_screen(t,y,dy)
        prec=int(abs(rr["P_best"]-P)/P<0.03); harm=int(abs(rr["P_best"]-P/2)/(P/2)<0.03)
        irows.append(dict(rid=rid,group=grp,type=typ,P_inj=P,A_inj=A,P_best=rr["P_best"],power=rr["power"],amp=rr["amp"],screen_pass=rr["screen_pass"],period_recovered=prec,harmonic_recovered=harm))
    say(f"injections {grp} rid={rid} done elapsed {time.time()-t0:.0f}s")
inj=pd.DataFrame(irows); inj.to_csv(f"{OUT}/injections_subset.csv",index=False)
say(inj.groupby(["group","type","P_inj","A_inj"]).agg(n=("screen_pass","size"),passfrac=("screen_pass","mean"),prec=("period_recovered","mean")).to_string())
open(f"{OUT}/screen_log.txt","w").write("\n".join(log))
print(f"DONE elapsed {time.time()-t0:.0f}s")
