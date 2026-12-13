import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
# Uniformity stats + faintcounts cross-check. Scope = keys inventory (scope_cells.csv).
T=pd.read_csv("work/muse_depthmaps/depth_table.csv",dtype={"prog":str})
S=pd.read_csv("work/muse_depthmaps/scope_cells.csv",dtype={"prog":str})
S["in_scope"]=True
M=S.merge(T,on=["prog","filt","cell"],how="left",indicator=True)
M["cache_present"]=M._merge=="both"
M=M.drop(columns=["_merge"])
M["in_scope"]=True
# depth_table_scope.csv: scope rows only (5513), cache extras kept separate file
M.to_csv("work/muse_depthmaps/depth_table_scope.csv",index=False)
extra=T.merge(S,on=["prog","filt","cell"],how="left",indicator=True)
extra=extra[extra._merge=="left_only"].drop(columns=["_merge"])
extra.to_csv("work/muse_depthmaps/cache_extra_rows.csv",index=False)
print(f"scope {len(M)} cache_present {int(M.cache_present.sum())} cache_extra {len(extra)}",flush=True)
print("extra by filt:",extra.groupby(["prog","filt"]).size().to_dict(),flush=True)
if len(extra):
    print(extra.groupby(["prog","filt"]).mag5_psf.agg(["count","median"]).to_string(),flush=True)
def stats(df):
    rows=[]
    for (prog,filt),g in df.groupby(["prog","filt"]):
        v=g[g.mag5_psf.notna()]
        if len(v)==0: continue
        med=float(v.mag5_psf.median()); q=np.quantile(v.mag5_psf,[0.1,0.25,0.5,0.75,0.9])
        w=v.nsmallest(5,"mag5_psf"); d=v.nlargest(5,"mag5_psf")
        # nvisit splits
        splits={}
        for lab,m in [("nv1",v.nvisit_valid==1),("nv2-3",(v.nvisit_valid>=2)&(v.nvisit_valid<=3)),("nvge4",v.nvisit_valid>=4)]:
            splits[lab]=float(v.loc[m,"mag5_psf"].median()) if m.sum() else np.nan
            splits[lab+"_n"]=int(m.sum())
        rows.append(dict(prog=prog,filt=filt,n_scope=len(g),n_cache=int(g.cache_present.sum()) if "cache_present" in g else np.nan,
            n_valid=len(v),frac_valid=len(v)/len(g),median=med,iqr=float(q[3]-q[1]),p10=float(q[0]),p25=float(q[1]),p75=float(q[3]),p90=float(q[4]),
            min=float(v.mag5_psf.min()),max=float(v.mag5_psf.max()),
            frac_within_025=float(((v.mag5_psf-med).abs()<=0.25).mean()),frac_within_05=float(((v.mag5_psf-med).abs()<=0.5).mean()),
            recipe_diff_faintq=float((v.mag5_psf-v.mag5_faintq).median()),recipe_diff_pool=float((v.mag5_psf-v.mag5_pool).median()),
            kron_diff=float((v.mag5_psf-v.mag5_kron).median()),
            nv1_med=splits.get("nv1",np.nan),nv1_n=splits.get("nv1_n",0),nv23_med=splits.get("nv2-3",np.nan),nv23_n=splits.get("nv2-3_n",0),
            nvge4_med=splits.get("nvge4",np.nan),nvge4_n=splits.get("nvge4_n",0),
            worst5=";".join([f"{r.cell}:{r.mag5_psf:.2f}(nv{int(r.nvisit_valid)},n{int(r.n_rows)})" for r in w.itertuples()]),
            deepest5=";".join([f"{r.cell}:{r.mag5_psf:.2f}(nv{int(r.nvisit_valid)},n{int(r.n_rows)})" for r in d.itertuples()])))
    return pd.DataFrame(rows)
U=stats(M); U.to_csv("work/muse_depthmaps/uniformity.csv",index=False)
print(U.to_string(index=False),flush=True)
# independent second pass: read scope table back and recompute medians/IQR only
M2=pd.read_csv("work/muse_depthmaps/depth_table_scope.csv",dtype={"prog":str})
ok=True
for r in U.itertuples():
    v=M2[(M2.prog==r.prog)&(M2.filt==r.filt)&(M2.mag5_psf.notna())].mag5_psf
    med2=float(v.median()); iqr2=float(np.quantile(v,0.75)-np.quantile(v,0.25))
    if abs(med2-r.median)>1e-9 or abs(iqr2-r.iqr)>1e-9 or len(v)!=r.n_valid:
        ok=False; print("MISMATCH",r.prog,r.filt,med2,r.median,iqr2,r.iqr,len(v),r.n_valid,flush=True)
print("second_pass_match",ok,flush=True)
with open("work/muse_depthmaps/second_pass.txt","w") as fh: fh.write(f"match={ok}\n")
# faintcounts cross-check (F158)
C=pd.read_csv("work/muse_faintcounts/results/counts.csv",dtype={"prog":str})
cf=[]
for prog in ["1049","1062","1084"]:
    c=C[(C.prog==prog)].sort_values("mag_c")
    def mag_at(target):
        x=c.mag_c.values; y=c.C_gal.values
        # linear interp on monotone segment where y crosses target descending-ish; use np.interp on reversed
        order=np.argsort(y)
        return float(np.interp(target,y[order],x[order]))
    m50=mag_at(0.5); m30=mag_at(0.3)
    v=M[(M.prog==prog)&(M.filt=="f158")]; vv=v[v.mag5_psf.notna()]
    row=dict(prog=prog,faintcounts_mag_at_C05=m50,faintcounts_mag_at_C03=m30,
        cell_mag5_median=float(vv.mag5_psf.median()),cell_mag5_p10=float(np.quantile(vv.mag5_psf,0.1)),cell_mag5_p90=float(np.quantile(vv.mag5_psf,0.9)),
        cell_mag5_min=float(vv.mag5_psf.min()),cell_mag5_max=float(vv.mag5_psf.max()),
        offset_median_minus_C05=float(vv.mag5_psf.median()-m50), offset_median_minus_C03=float(vv.mag5_psf.median()-m30))
    cf.append(row)
    for _,b in c.iterrows():
        frac=float((vv.mag5_psf>=b.mag_c).mean()) if len(vv) else np.nan
        row2=dict(prog=prog,mag_c=b.mag_c,C_gal_faintcounts=b.C_gal,frac_cells_mag5_ge_magcentre=frac,
            reliable_faintcounts=bool(b.reliable))
        cf.append(row2) if False else None
        # store separately below
    print(row,flush=True)
CF=pd.DataFrame([r for r in cf]); CF.to_csv("work/muse_depthmaps/crosscheck_faintcounts_summary.csv",index=False)
rows=[]
for prog in ["1049","1062","1084"]:
    c=C[C.prog==prog].sort_values("mag_c"); vv=M[(M.prog==prog)&(M.filt=="f158")]; vv=vv[vv.mag5_psf.notna()]
    for _,b in c.iterrows():
        rows.append(dict(prog=prog,mag_lo=b.mag_lo,mag_hi=b.mag_hi,mag_c=b.mag_c,C_gal=b.C_gal,reliable=b.reliable,
            frac_cells_mag5_ge=float((vv.mag5_psf>=b.mag_c).mean())))
CR=pd.DataFrame(rows); CR.to_csv("work/muse_depthmaps/crosscheck_faintcounts_bybin.csv",index=False)
print(CR.to_string(index=False),flush=True)
# invalid breakdown in scope
inv=M[M.mag5_psf.isna()]
print("scope invalid",len(inv),"cache_absent",int((~inv.cache_present).sum()),flush=True)
print(inv.groupby(["prog","filt"]).size().to_string(),flush=True)
print("invalid with cache: n_rows median",float(inv[inv.cache_present].n_rows.median()),"n510pool median",float(inv[inv.cache_present].n510_pool.median()),flush=True)
print("done",flush=True)
