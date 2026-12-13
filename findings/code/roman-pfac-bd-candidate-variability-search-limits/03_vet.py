import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import numpy as np, pandas as pd
from astropy.timeseries import LombScargle
ROOT="."; DV=f"{ROOT}/work/muse_deepvar/results"; OUT=f"{ROOT}/work/muse_bddvar/results"
log=[]
def say(s): print(s,flush=True); log.append(str(s))
scr_res=pd.read_csv(f"{OUT}/screen_all.csv").set_index("rid")
scr=pd.read_csv(f"{OUT}/scrambles.csv")
lc=pd.read_parquet(f"{DV}/lightcurves.parquet")
rids=sorted(scr_res.index.tolist())
lc=lc[lc.rid.isin(rids)].copy()
off=pd.read_csv(f"{DV}/ensemble_offsets.csv")
corr={(r.date,r.filt):(r.offset if abs(r.offset)>=0.02 else 0.0) for r in off.itertuples()}
lc["c"]=[corr.get((d,f),0.0) for d,f in zip(lc.date.values,lc.filt.values)]
lc["fluxc"]=lc.flux.values/(1+lc.c.values); lc["errc"]=lc.err.values/(1+lc.c.values)
med=lc.groupby(["rid","filt"],observed=True)["fluxc"].transform("median")
lc["y"]=lc.fluxc.values/med.values-1.0; lc["dy"]=lc.errc.values/med.values
jit=pd.read_csv(f"{DV}/jitter.csv").set_index("filt")["jitter"].to_dict()
lc["dyt"]=np.sqrt(lc.dy.values**2+np.array([jit[x] for x in lc.filt.values])**2)
lc["yu"]=lc.flux.values/med.values-1.0  # uncorrected (approx: median of corrected, as deepvar vet sensitivity)
T=float(lc.mjd.max()-lc.mjd.min()); freq=np.arange(1/30.0,1/0.15,1.0/(10*T))
def ls_best(t,y,dy):
    if len(t)<12: return dict(P=np.nan,power=np.nan,amp=np.nan)
    ls=LombScargle(t,y,dy,fit_mean=True,center_data=True,normalization="standard")
    pwr=ls.power(freq,method="auto"); k=int(np.argmax(pwr))
    ms=ls.model(t,freq[k]); return dict(P=1.0/freq[k],power=float(pwr[k]),amp=float((ms.max()-ms.min())/2))
vet_dv=pd.read_csv(f"{DV}/vet_diagnostics.csv"); dv_rids=set(vet_dv.rid)
rows=[]
for rid in rids:
    grp=scr_res.loc[rid,"group"]; r0=scr_res.loc[rid]
    g=lc[lc.rid==rid].copy()
    cells=g.groupby(["date","filt"],observed=True)["y"].agg(["median","count"]).reset_index()
    wild=cells[cells["median"].abs()>=0.25]
    # per-filter
    pf={}
    for f,gf in g.groupby("filt",observed=True):
        if len(gf)>=12: pf[f]=ls_best(gf.mjd.values,gf.y.values,gf.dyt.values)
    agree=[f for f,b in pf.items() if np.isfinite(b["P"]) and abs(b["P"]-r0.P_best)/r0.P_best<0.03]
    dates=sorted(g.date.unique()); halves=[]
    for par in (0,1):
        ds=[d for i,d in enumerate(dates) if i%2==par]; gh=g[g.date.isin(ds)]
        halves.append(ls_best(gh.mjd.values,gh.y.values,gh.dyt.values))
    gf2=g[(g.image_flags.values.astype(np.int64)&(1<<30))==0]
    bf=ls_best(gf2.mjd.values,gf2.y.values,gf2.dyt.values)
    bu=ls_best(g.mjd.values,g.yu.values,g.dyt.values)
    ph=(g.mjd.values/r0.P_best)%1.0
    ghi=g[np.cos(2*np.pi*ph)>0.5]; glo=g[np.cos(2*np.pi*ph)<-0.5]
    def ratio(dd): return float(np.median(dd.aper02.values/dd.fluxc.values)) if len(dd) else np.nan
    ssub=scr[(scr.rid==rid)]
    p_scr=(1+int((ssub.power.values>=r0.power).sum()))/(len(ssub)+1) if len(ssub) else np.nan
    rows.append(dict(rid=int(rid),group=grp,P_best=float(r0.P_best),power=float(r0.power),amp=float(r0.amp),screen_pass=int(r0.screen_pass),
        ep_nfilt_pass=int(r0.ep_nfilt_pass),ep_best_filt=r0.ep_best_filt,ep_ampfrac=float(r0.ep_ampfrac),
        n_wild_cells=len(wild),wild_cells=";".join(f"{d}/{f}:{m:+.2f}(n{int(c)})" for d,f,m,c in zip(wild.date,wild.filt,wild["median"],wild["count"])),
        perfilter_agree=",".join(agree),split_P0=halves[0]["P"],split_P1=halves[1]["P"],split_amp0=halves[0]["amp"],split_amp1=halves[1]["amp"],
        p_scramble=p_scr,flag_P=bf["P"],flag_amp=bf["amp"],uncorr_P=bu["P"],uncorr_amp=bu["amp"],
        aper_bright=ratio(ghi),aper_faint=ratio(glo),in_deepvar_vet=int(rid in dv_rids),
        perdate=";".join(f"{d}/{f}:{m:+.2f}(n{int(c)})" for d,f,m,c in zip(cells.date,cells.filt,cells["median"],cells["count"])) if rid in (72523,61772) else ""))
    say(f"{grp} rid={rid} P={r0.P_best:.3g} pow={r0.power:.3f} amp={r0.amp:.3f} wild={len(wild)} agree={agree} halves={halves[0]['P']:.3g}/{halves[1]['P']:.3g} pscr={p_scr:.3f} flagP={bf['P']:.3g} uncorrP={bu['P']:.3g}")
out=pd.DataFrame(rows); out.to_csv(f"{OUT}/vet_bd_ctl.csv",index=False)
bd=out[out.group.str.startswith("BD")| (out.group=="ADJ61772")]
say("\nBD+ADJ vet:\n"+bd.to_string(index=False))
# dedupe summary
say(f"\nDedupe: BD/ADJ in deepvar vet11: {sorted(set(bd.rid)&dv_rids)}; amp>=0.15 deepvar three={{18560,61772,72628}} overlap BD={sorted(set(bd.rid)&{18560,61772,72628})}")
say(f"CTL in deepvar vet11: {sorted(set(out[out.group=='CTL'].rid)&dv_rids)}")
# scramble summary
for grp,gg in scr.groupby("group"):
    rids_g=gg.rid.unique()
    say(f"scrambles {grp}: {len(gg)} trials over {len(rids_g)} stars, passes={int(gg.screen_pass.sum())}, maxpower={gg.power.max():.3f}, p99={gg.power.quantile(0.99):.3f}, maxamp={gg.amp.max():.3f}")
open(f"{OUT}/vet_log.txt","w").write("\n".join(log))
print("DONE")
