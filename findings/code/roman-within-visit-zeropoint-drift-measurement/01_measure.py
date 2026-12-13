import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd, pyarrow.parquet as pq, math, json
OUT="work/muse_zpdrift/results"; os.makedirs(OUT,exist_ok=True)
SEED=20261213
log=[]
def say(s):
    s=str(s); log.append(s); print(s,flush=True)
def wls_slope(x,y,se):
    x=np.asarray(x,float); y=np.asarray(y,float); se=np.asarray(se,float)
    ok=np.isfinite(x)&np.isfinite(y); x,y,se=x[ok],y[ok],se[ok]
    if len(x)<3 or np.ptp(x)<=0: return np.nan,np.nan,np.nan,"none"
    if np.all(np.isfinite(se)) and np.all(se>0):
        w=1.0/se**2; mode="wls"
    else:
        w=np.ones_like(x); mode="ols_fallback"
    sw=w.sum(); xm=(w*x).sum()/sw; ym=(w*y).sum()/sw; sxx=(w*(x-xm)**2).sum()
    if sxx<=0: return np.nan,np.nan,np.nan,mode
    slope=(w*(x-xm)*(y-ym)).sum()/sxx
    if mode=="wls": var=1.0/sxx
    else:
        resid=y-(ym+slope*(x-xm)); dof=max(len(x)-2,1); var=(resid**2).sum()/dof/sxx
    return float(slope), float(math.sqrt(var)), float(slope/math.sqrt(var)) if var>0 else np.nan, mode
def ols_slope(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); ok=np.isfinite(x)&np.isfinite(y); x,y=x[ok],y[ok]
    if len(x)<3 or np.ptp(x)<=0: return np.nan
    return float(np.polyfit(x,y,1)[0])
def cells_from(df, groupkeys):
    med=df.groupby(groupkeys,observed=True,sort=False)["delta"].transform("median")
    tmp=df[groupkeys].copy(); tmp["delta"]=df["delta"].values; tmp["dev"]=(df["delta"].values-med.values)
    tmp["dev"]=np.abs(tmp["dev"].values)
    agg=tmp.groupby(groupkeys,observed=True,sort=False).agg(offset=("delta","median"),mad=("dev","median"),n=("delta","size")).reset_index()
    agg["se"]=1.2533*1.4826*agg["mad"]/np.sqrt(agg["n"])
    return agg
def series_table(cells, keycols, prog):
    rows=[]
    for keys,g in cells.groupby(keycols,observed=True,sort=False):
        if not isinstance(keys,tuple): keys=(keys,)
        g=g.sort_values("mjd"); x=(g["mjd"].values-g["mjd"].values.min())*24.0
        span=float(x.max()) if len(x) else np.nan
        slope,se,t,mode=wls_slope(x,g["offset"].values,g["se"].values)
        r=dict(zip(keycols,keys)); r.update(dict(prog=str(prog),n_exp=int(len(g)),span_h=span,slope_mag_per_h=slope,slope_se=se,t_slope=t,mode=mode,ols_slope=ols_slope(x,g["offset"].values),amplitude_mag=(slope*span if np.isfinite(slope) and np.isfinite(span) else np.nan),ptp_mag=float(np.ptp(g["offset"].values)) if len(g) else np.nan,rms_about_median=float(np.sqrt(np.mean((g["offset"].values-np.median(g["offset"].values))**2))) if len(g) else np.nan,median_n=float(np.median(g["n"].values)) if len(g) else np.nan,min_n=int(g["n"].min()) if len(g) else 0,median_se=float(np.median(g["se"].values)) if len(g) else np.nan,mjdmin=float(g["mjd"].min()) if len(g) else np.nan))
        r["measurable"]=bool(r["n_exp"]>=4 and r["median_n"]>=30 and r["min_n"]>=10 and span>0)
        rows.append(r)
    return pd.DataFrame(rows)
def load_prog(prog,path,exppath,magmode):
    ex=pd.read_csv(exppath); mjdmap=dict(zip(ex.ie.values.astype(int), ex.mjd.values.astype(float)))
    base=["lab","ie","det","filt","epoch","is_extended","psf_flags","image_flags","edge"]
    cols=base+(["mag","sn"] if magmode=="mag" else ["psf_flux","psf_flux_err"])
    t=pq.read_table(path,columns=cols).to_pandas(); n0=len(t)
    if magmode=="mag":
        magv=pd.to_numeric(t["mag"],errors="coerce").values; snv=pd.to_numeric(t["sn"],errors="coerce").values
    else:
        fl=pd.to_numeric(t["psf_flux"],errors="coerce").values; er=pd.to_numeric(t["psf_flux_err"],errors="coerce").values
        snv=fl/np.where(er>0,er,np.nan); magv=np.where(fl>0,31.4-2.5*np.log10(np.where(fl>0,fl,np.nan)),np.nan)
    keep=np.isfinite(magv)&np.isfinite(snv)&(snv>=20)&(~t["is_extended"].values.astype(bool))&(t["psf_flags"].values==0)&(t["edge"].values>=20.0)
    fracimg=float((t["image_flags"].values[keep]!=0).mean()) if keep.sum() else np.nan
    df=t.loc[keep,["lab","ie","det","filt","epoch"]].copy(); df["magv"]=magv[keep]; del t
    say(f"{prog}: rows={n0} kept_sn20={len(df)} imageflag_frac={fracimg:.4f}")
    gk=["epoch","filt","det","lab"]; grp=df.groupby(gk,observed=True,sort=False)
    df["group_med"]=grp["magv"].transform("median"); df["gsize"]=grp["magv"].transform("size")
    df=df[(df["gsize"]>=3)&(df["group_med"]>=17.0)&(df["group_med"]<=22.0)].copy()
    say(f"{prog}: repeat>=3 mag17-22 kept={len(df)} groups={df.groupby(gk,observed=True).ngroups}")
    df["delta"]=df["magv"].values-df["group_med"].values
    df["mjd"]=[mjdmap.get(int(v),np.nan) for v in df["ie"].values]
    medfilt=df.groupby(["epoch","lab","filt"],observed=True)["magv"].median().rename("medfilt").reset_index()
    piv=medfilt.pivot_table(index=["epoch","lab"],columns="filt",values="medfilt")
    idx=df.set_index(["epoch","lab"]).index
    colours=np.full(len(df),np.nan)
    for f in df["filt"].unique():
        f=str(f); ref="f106" if (f=="f158" and "f106" in piv.columns) else ("f062" if f=="f158" else "f158")
        if f in piv.columns and ref in piv.columns:
            vals=piv[f].reindex(idx).values-piv[ref].reindex(idx).values
            m=(df["filt"].values==f); colours[m]=vals[m]
    df["colour"]=colours; df["half"]=df["lab"].values%2
    return df
SPECS=[("1049","work/pm/cosmos/roman_det.parquet","work/pm/cosmos/exposures.csv","mag"),
("1062","work/ucd/edfs1062/det.parquet","work/ucd/edfs1062/exposures.csv","flux"),
("1084","work/ucd/p1084_p00/det.parquet","work/ucd/p1084_p00/exposures.csv","flux")]
all_cells=[]; all_pooled_cells=[]; all_series=[]; all_pooled=[]; all_colour=[]; kept_store={}
for prog,path,exppath,mode in SPECS:
    df=load_prog(prog,path,exppath,mode); kept_store[prog]=df
    cells=cells_from(df,["epoch","filt","det","ie","mjd"]); cells.insert(0,"prog",prog); all_cells.append(cells)
    pcells=cells_from(df,["epoch","filt","ie","mjd"]); pcells.insert(0,"prog",prog); all_pooled_cells.append(pcells)
    ser=series_table(cells,["epoch","filt","det"],prog); all_series.append(ser)
    pser=series_table(pcells,["epoch","filt"],prog); all_pooled.append(pser)
    half_rows={}
    for h in (0,1):
        hc=cells_from(df[df["half"]==h],["epoch","filt","det","ie","mjd"]); hs=series_table(hc,["epoch","filt","det"],prog)
        for _,r in hs.iterrows(): half_rows.setdefault((r.epoch,r.filt,int(r.det)),{})[h]=r.slope_mag_per_h
    for i,r in ser.iterrows():
        d=half_rows.get((r.epoch,r.filt,int(r.det)),{}); ser.loc[i,"slope_half0"]=d.get(0,np.nan); ser.loc[i,"slope_half1"]=d.get(1,np.nan)
    dc=df[np.isfinite(df["colour"].values)].copy()
    if len(dc):
        medc=dc.groupby(["epoch","filt"],observed=True)["colour"].transform("median")
        dc["cgroup"]=np.where(dc["colour"].values>=medc.values,"red","blue")
        cc=cells_from(dc,["epoch","filt","det","cgroup","ie","mjd"]); all_colour.append(series_table(cc,["epoch","filt","det","cgroup"],prog))
    say(f"{prog}: cells={len(cells)} pooled_cells={len(pcells)} series={len(ser)} meas={int(ser.measurable.sum())} pooled_meas={int(pser.measurable.sum())}")
cells_all=pd.concat(all_cells,ignore_index=True); cells_all.to_csv(OUT+"/cells.csv",index=False)
pcells_all=pd.concat(all_pooled_cells,ignore_index=True); pcells_all.to_csv(OUT+"/pooled_cells.csv",index=False)
series=pd.concat(all_series,ignore_index=True); pooled=pd.concat(all_pooled,ignore_index=True)
for c in ["slope_half0","slope_half1"]:
    if c not in series.columns: series[c]=np.nan
series["half_sign_agree"]=np.sign(series["slope_half0"].values)==np.sign(series["slope_half1"].values)
series["half_both_finite"]=np.isfinite(series["slope_half0"].values)&np.isfinite(series["slope_half1"].values)
def shuffle_p(cells_df, ser_df, keycols):
    out=ser_df.copy(); out["p_shuffle"]=np.nan
    meas=ser_df[ser_df["measurable"]==True]
    for j,(_,r) in enumerate(meas.iterrows()):
        m=(cells_df["prog"]==r["prog"])
        for kc in keycols: m=m&(cells_df[kc]==r[kc])
        g=cells_df[m].sort_values("mjd"); x=(g["mjd"].values-g["mjd"].values.min())*24.0; y=g["offset"].values; se=g["se"].values
        rng=np.random.default_rng(SEED+100000*j+int(str(r["prog"])))
        cnt=0
        for _ in range(200):
            s,_,_,_=wls_slope(rng.permutation(x),y,se)
            if np.isfinite(s) and np.isfinite(r["slope_mag_per_h"]) and abs(s)>=abs(r["slope_mag_per_h"]): cnt+=1
        out.loc[r.name,"p_shuffle"]=(1+cnt)/201.0
    return out
series=shuffle_p(cells_all,series,["epoch","filt","det"])
pooled=shuffle_p(pcells_all,pooled,["epoch","filt"])
for d_ in (series,pooled): d_["flag_amp_t"]=d_["measurable"]&(d_["amplitude_mag"].abs()>0.02)&(d_["t_slope"].abs()>=3)
series["flagged"]=series["flag_amp_t"]&(series["p_shuffle"]<=0.01)
series["flagged_repro"]=series["flagged"]&series["half_both_finite"]&series["half_sign_agree"]
pooled["flagged"]=pooled["flag_amp_t"]&(pooled["p_shuffle"]<=0.01)
series.to_csv(OUT+"/series.csv",index=False); pooled.to_csv(OUT+"/pooled_series.csv",index=False)
colour=pd.concat(all_colour,ignore_index=True) if all_colour else pd.DataFrame()
if len(colour): colour.to_csv(OUT+"/colour_series.csv",index=False)
swap_summary=[]
for prog,path,exppath,mode in SPECS:
    df=kept_store[prog]; ie_vals=df["ie"].values; det_vals=df["det"].values.copy()
    order=np.argsort(ie_vals,kind="mergesort"); sorted_ie=ie_vals[order]; uniq=np.unique(sorted_ie); bounds=np.searchsorted(sorted_ie,uniq)
    starts={int(v):int(bounds[i]) for i,v in enumerate(uniq)}; ends={int(v):(int(bounds[i+1]) if i+1<len(bounds) else len(order)) for i,v in enumerate(uniq)}
    for rep in range(5):
        rng=np.random.default_rng(SEED+5000+rep*17+int(prog)); fake_det=det_vals.copy()
        for v in uniq:
            idx=order[starts[int(v)]:ends[int(v)]]; fake_det[idx]=rng.permutation(det_vals[idx])
        d2=df[["epoch","filt","ie","mjd","delta"]].copy(); d2["det"]=fake_det; d2.insert(0,"prog",prog)
        fc=cells_from(d2,["epoch","filt","det","ie","mjd"]); fs=series_table(fc,["epoch","filt","det"],prog); fm=fs[fs["measurable"]==True]
        fakeflag=int(((fm["amplitude_mag"].abs()>0.02)&(fm["t_slope"].abs()>=3)).sum()) if len(fm) else 0
        swap_summary.append(dict(prog=prog,rep=rep,n_measurable=len(fm),rms_slope=float(np.sqrt(np.mean(fm["slope_mag_per_h"].values**2))) if len(fm) else np.nan,median_abs_slope=float(np.median(np.abs(fm["slope_mag_per_h"].values))) if len(fm) else np.nan,median_abs_amp=float(np.median(np.abs(fm["amplitude_mag"].values))) if len(fm) else np.nan,p90_abs_amp=float(np.quantile(np.abs(fm["amplitude_mag"].values),0.9)) if len(fm) else np.nan,n_flag_amp_t=fakeflag))
        say(f"swap {prog} rep{rep} meas={len(fm)} flag={fakeflag}")
swap=pd.DataFrame(swap_summary); swap.to_csv(OUT+"/detector_swap.csv",index=False)
def planted(pcharge,path,exppath,mode,prefer,amp):
    cand=series[(series["prog"]==str(pcharge))&(series["measurable"]==True)].sort_values(["epoch","filt","det"]); chosen=None
    if prefer is not None:
        m=cand[(cand["epoch"]==prefer[0])&(cand["filt"]==prefer[1])&(cand["det"]==prefer[2])]
        if len(m): chosen=prefer
    if chosen is None:
        if len(cand)==0: return dict(prog=pcharge,chosen="none_measurable")
        r=cand.iloc[0]; chosen=(int(r["epoch"]),str(r["filt"]),int(r["det"]))
    epoch,filt,det=chosen; ex=pd.read_csv(exppath); mjdmap=dict(zip(ex.ie.values.astype(int),ex.mjd.values.astype(float)))
    base=["lab","ie","det","filt","epoch","is_extended","psf_flags","edge"]; cols=base+(["mag","sn"] if mode=="mag" else ["psf_flux","psf_flux_err"])
    t=pq.read_table(path,columns=cols).to_pandas()
    if mode=="mag": magv=pd.to_numeric(t["mag"],errors="coerce").values; snv=pd.to_numeric(t["sn"],errors="coerce").values
    else:
        fl=pd.to_numeric(t["psf_flux"],errors="coerce").values; er=pd.to_numeric(t["psf_flux_err"],errors="coerce").values
        snv=fl/np.where(er>0,er,np.nan); magv=np.where(fl>0,31.4-2.5*np.log10(np.where(fl>0,fl,np.nan)),np.nan)
    keep=np.isfinite(magv)&np.isfinite(snv)&(snv>=20)&(~t["is_extended"].values.astype(bool))&(t["psf_flags"].values==0)&(t["edge"].values>=20.0)
    df=t.loc[keep,["lab","ie","det","filt","epoch"]].copy(); df["magv"]=magv[keep]; del t
    df=df[(df["epoch"]==epoch)&(df["filt"]==filt)&(df["det"]==det)].copy()
    grp=df.groupby(["lab"],observed=True,sort=False); df["group_med"]=grp["magv"].transform("median"); df["gsize"]=grp["magv"].transform("size")
    df=df[(df["gsize"]>=3)&(df["group_med"]>=17)&(df["group_med"]<=22)].copy()
    df["mjd"]=[mjdmap[int(v)] for v in df["ie"].values]; span_h=(df["mjd"].max()-df["mjd"].min())*24
    frac=(df["mjd"].values-df["mjd"].min())*24/span_h if span_h>0 else np.zeros(len(df))
    df["mag_inj"]=df["magv"].values+amp*frac; df["group_med_inj"]=df.groupby(["lab"],observed=True,sort=False)["mag_inj"].transform("median")
    df["delta"]=df["mag_inj"].values-df["group_med_inj"].values
    cc=cells_from(df,["epoch","filt","det","ie","mjd"]); ss=series_table(cc,["epoch","filt","det"],str(pcharge))
    if len(ss)==0: return dict(prog=pcharge,chosen=str(chosen),note="no_series_after_plant")
    r=ss.iloc[0]
    return dict(prog=pcharge,chosen_epoch=int(epoch),chosen_filt=str(filt),chosen_det=int(det),injected_amp=float(amp),span_h=float(span_h),recovered_slope=float(r["slope_mag_per_h"]),recovered_amp=float(r["amplitude_mag"]),expected_slope=float(amp/span_h) if span_h>0 else np.nan,n_exp=int(r["n_exp"]),median_n=float(r["median_n"]))
plant_info=[planted("1084","work/ucd/p1084_p00/det.parquet","work/ucd/p1084_p00/exposures.csv","flux",(9,"f158",1),0.10),
planted("1062","work/ucd/edfs1062/det.parquet","work/ucd/edfs1062/exposures.csv","flux",(0,"f062",1),0.0)]
open(OUT+"/planted.json","w").write(json.dumps(plant_info,indent=1)); say("PLANTED "+json.dumps(plant_info))
meas=series[series["measurable"]==True]; lines=[]
lines.append(f"cells det-level={len(cells_all)} pooled={len(pcells_all)}")
lines.append(f"series total={len(series)} measurable={int(series.measurable.sum())} pooled_total={len(pooled)} pooled_meas={int(pooled.measurable.sum())}")
lines.append(f"FLAGGED={int(series.flagged.sum())} flagged_repro={int(series.flagged_repro.sum())} pooled_flagged={int(pooled.flagged.sum())}")
for prog,g in meas.groupby("prog"):
    lines.append(f"{prog}: meas={len(g)} flagged={int(g.flagged.sum())} repro={int(g.flagged_repro.sum())} median_abs_amp={g.amplitude_mag.abs().median():.4f} p90_abs_amp={g.amplitude_mag.abs().quantile(0.9):.4f} max_abs_amp={g.amplitude_mag.abs().max():.4f} median_slope_se={g.slope_se.median():.5f} rms_slope={np.sqrt(np.mean(g.slope_mag_per_h.values**2)):.5f}")
for prog,g in pooled[pooled.measurable==True].groupby("prog"):
    lines.append(f"POOLED {prog}: meas={len(g)} flagged={int(g.flagged.sum())} median_abs_amp={g.amplitude_mag.abs().median():.4f} max_abs_amp={g.amplitude_mag.abs().max():.4f}")
lines.append("FLAGGED_LIST_BEGIN")
for _,r in series[series.flagged].sort_values("amplitude_mag",key=lambda s:s.abs(),ascending=False).iterrows():
    lines.append(f"FLAG prog={r.prog} epoch={int(r.epoch)} filt={r.filt} det={int(r.det)} amp={r.amplitude_mag:+.4f} slope={r.slope_mag_per_h:+.5f} t={r.t_slope:+.1f} p={r.p_shuffle:.3f} span={r.span_h:.2f}h n_exp={int(r.n_exp)} half0={r.slope_half0:+.5f} half1={r.slope_half1:+.5f}")
lines.append("FLAGGED_LIST_END")
lines.append("POOLED_FLAGGED_BEGIN")
for _,r in pooled[pooled.flagged].sort_values("amplitude_mag",key=lambda s:s.abs(),ascending=False).iterrows():
    lines.append(f"PFLAG prog={r.prog} epoch={int(r.epoch)} filt={r.filt} amp={r.amplitude_mag:+.4f} slope={r.slope_mag_per_h:+.5f} t={r.t_slope:+.1f} p={r.p_shuffle:.3f} span={r.span_h:.2f}h")
lines.append("POOLED_FLAGGED_END")
if len(swap):
    lines.append("SWAP rms_median_by_prog: "+"; ".join(f"{p}={g.rms_slope.median():.5f}" for p,g in swap.groupby("prog")))
    lines.append(f"SWAP total_fake_flag_amp_t={int(swap.n_flag_amp_t.sum())} meas_fake={int(swap.n_measurable.sum())}")
if len(colour):
    cm=colour[colour.measurable==True]; piv=cm.pivot_table(index=["prog","epoch","filt","det"],columns="cgroup",values="slope_mag_per_h")
    if "red" in piv and "blue" in piv:
        both=piv.dropna(); lines.append(f"COLOUR pairs={len(both)} median(red-blue)={float((both.red-both.blue).median()):+.5f} corr={float(both.red.corr(both.blue)):.3f} sign_agree={float((np.sign(both.red)==np.sign(both.blue)).mean()):.3f}")
lines.append("PLANTED "+json.dumps(plant_info))
open(OUT+"/summary.txt","w").write("\n".join(lines)+"\n"); open("work/muse_zpdrift/measure_log.txt","w").write("\n".join(log)+"\n"); print("\n".join(lines))
