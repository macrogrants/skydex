import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Frozen reporting (RULES, PR1061 lesson built in before seeing 1043 profiles):
# bright-minus-offset excess per epoch/filter and per filter; wing crossings
# searched only in bins<=6 for bright-mean and excess profiles.
import json
import numpy as np, pandas as pd
OUT="work/muse_1043halo"; PIX_AS=0.11; PIX_AREA=PIX_AS**2
def mu_of(v):
    v=np.asarray(v,float)/PIX_AREA
    return np.where(v>0,31.4-2.5*np.log10(np.where(v>0,v,np.nan)),np.nan)
def crossings(g, col):
    g=g.sort_values("r_cen_as"); sub=g[g.bin<=6]
    out={}
    for thr in (26.0,27.0,28.0):
        rr=None; mus=sub[col].values.astype(float); rs=sub.r_cen_as.values.astype(float)
        if len(mus) and np.isfinite(mus[0]) and mus[0]>=thr: rr=float(rs[0])
        else:
            for i in range(1,len(sub)):
                if np.isfinite(mus[i]) and np.isfinite(mus[i-1]) and mus[i-1]<thr<=mus[i]:
                    f=(thr-mus[i-1])/(mus[i]-mus[i-1]); rr=float(10**(np.log10(rs[i-1])+f*(np.log10(rs[i])-np.log10(rs[i-1])))); break
        out[f"r_mu{int(thr)}"]=rr
    return out
def excess_table(pooled_path, offset_path, group_cols, out_path):
    pooled=pd.read_csv(pooled_path); off=pd.read_csv(offset_path)
    mrg=pooled.merge(off,on=group_cols+["bin","r_lo_as","r_hi_as","r_cen_as"],suffixes=("_b","_o"),how="left")
    rows=[]
    for r in mrg.itertuples():
        exc=float(r.mean_njy_pix_med_b-r.mean_njy_pix_med_o) if np.isfinite(r.mean_njy_pix_med_o) else np.nan
        d={c:getattr(r,c) for c in group_cols}
        d.update(bin=int(r.bin),r_cen_as=float(r.r_cen_as),bright_mean=float(r.mean_njy_pix_med_b),bright_median=float(r.median_njy_pix_med_b),offset_mean=float(r.mean_njy_pix_med_o) if np.isfinite(r.mean_njy_pix_med_o) else np.nan,excess_over_offset=exc,mu_bright=float(mu_of(r.mean_njy_pix_med_b)),mu_excess=float(mu_of(exc)) if exc==exc else np.nan,n_bright=int(r.n_stars_b),n_offset=int(r.n_stars_o) if np.isfinite(r.n_stars_o) else 0)
        rows.append(d)
    ex=pd.DataFrame(rows); ex.to_csv(out_path,index=False); return ex
def main():
    ex_ef=excess_table(f"{OUT}/stack_epoch_filt.csv",f"{OUT}/stack_offset_epoch.csv",["epoch","filt"],f"{OUT}/stack_excess_epoch.csv")
    ex_f=excess_table(f"{OUT}/stack_filt.csv",f"{OUT}/stack_offset_filt.csv",["filt"],f"{OUT}/stack_excess_filt.csv")
    wl={}
    for (epoch,filt),g in ex_ef.groupby(["epoch","filt"]):
        wl[f"E{int(epoch)}_{filt}"]={"bright":crossings(g,"mu_bright"),"excess":crossings(g,"mu_excess")}
    for filt,g in ex_f.groupby(["filt"]):
        fk=filt[0] if isinstance(filt,tuple) else filt
        wl[f"ALL_{fk}"]={"bright":crossings(g,"mu_bright"),"excess":crossings(g,"mu_excess")}
    json.dump(wl,open(f"{OUT}/summary2.json","w"),indent=1)
    lines=[]
    for k in sorted(wl): lines.append(f"{k}: "+json.dumps(wl[k]))
    for filt in ("F062","F158","F213"):
        g=ex_f[ex_f.filt==filt]
        for b in (6,9,12,15):
            r=g[g.bin==b]
            if len(r): lines.append(f"excess filt {filt} bin{b}: bright={float(r.bright_mean.iloc[0]):.3f} offset={float(r.offset_mean.iloc[0]):.3f} excess={float(r.excess_over_offset.iloc[0]):.3f} nJy/pix")
        ge=ex_ef[(ex_ef.filt==filt)]
        for b in (12,15):
            r=ge[ge.bin==b]
            for _,x in r.iterrows(): lines.append(f"excess E{int(x.epoch)} {filt} bin{b}: bright={float(x.bright_mean):.3f} offset={float(x.offset_mean):.3f} excess={float(x.excess_over_offset):.3f} nJy/pix")
    open(f"{OUT}/summary2.txt","w").write("\n".join(lines)+"\n")
    print("\n".join(lines))
if __name__=="__main__": main()
