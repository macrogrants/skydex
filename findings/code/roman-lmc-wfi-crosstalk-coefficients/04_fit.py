import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json
import numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lmccrosstalk/"
rng=np.random.default_rng(20261214)
def boot_med_se(v,nb=400):
    v=np.asarray(v,float); v=v[np.isfinite(v)]
    if len(v)<3: return np.nan
    idx=rng.integers(0,len(v),size=(nb,len(v)))
    return float(np.std(np.median(v[idx],axis=1),ddof=1))
def group_stats(g):
    # g clean rows of one group; rows with non-finite/non-positive fagg_L2 cannot form a
    # coefficient and are excluded from the fit (counted in n_clean, not n_used)
    n_clean0=len(g)
    ok=np.isfinite(g.fagg_L2.values)&(g.fagg_L2.values>0)&np.isfinite(g.f_corr.values)&np.isfinite(g.f_centre.values)
    g=g[ok]
    c=g.f_corr.values/g.fagg_L2.values
    med=float(np.median(c)) if len(c) else np.nan
    se_med=boot_med_se(c)
    shiftmean=np.nanmean(np.c_[g.f_shift1.values,g.f_shift2.values],axis=1)
    ok2=np.isfinite(shiftmean)
    dom_c=float((np.median(g.f_centre.values[ok2])-np.median(shiftmean[ok2]))/np.median(g.fagg_L2.values[ok2])) if ok2.sum() else np.nan
    if ok2.sum()>=3:
        fc=g.f_centre.values[ok2]; sm=shiftmean[ok2]; fa=g.fagg_L2.values[ok2]
        idx=rng.integers(0,len(fc),size=(400,len(fc)))
        doms=(np.median(fc[idx],axis=1)-np.median(sm[idx],axis=1))/np.median(fa[idx],axis=1)
        se_dom=float(np.std(doms,ddof=1))
    else: se_dom=np.nan
    return dict(n_clean=n_clean0,n_used=len(g),med_c=med,se_med_c=se_med,dom_c=dom_c,se_dom_c=se_dom,
                med_fagg=float(np.median(g.fagg_L2.values)) if len(g) else np.nan,
                ul95_med_c=float(med+1.645*se_med) if np.isfinite(med) and np.isfinite(se_med) else np.nan,
                ul95_dom_c=float(dom_c+1.645*se_dom) if np.isfinite(dom_c) and np.isfinite(se_dom) else np.nan)
R=pd.read_parquet(W+"measurements.parquet")
print("rows",len(R),"clean",int(R.clean.sum()),"aggressors",R.aggr_row.nunique(),flush=True)
out=[]; L=[]
L.append(f"rows total={len(R)} clean={int(R.clean.sum())} aggressor instances={R.aggr_row.nunique()}")
_nf=R.drop_duplicates("aggr_row"); L.append(f"aggressor instances with finite positive L2 aperture flux={int((np.isfinite(_nf.fagg_L2)&(_nf.fagg_L2>0)).sum())} of {len(_nf)}; clean rows with finite coefficient denominator={int((R.clean&np.isfinite(R.fagg_L2)&(R.fagg_L2>0)).sum())} of {int(R.clean.sum())}")
L.append(f"exposures={R.exp.nunique()} prog1006 rows={int((R.prog=='1006').sum())} prog1018 rows={int((R.prog=='1018').sum())}")
# inter groups
Ri=R[R.kind=="inter"]; Ric=Ri[Ri.clean]
detected=[]
for (adet,vdet,tr),g in Ric.groupby(["aggr_det","victim_det","transform"]):
    st=group_stats(g); st.update(kind="inter",aggr_det=int(adet),victim_det=int(vdet),transform=str(tr),
        n_all=int(len(Ri[(Ri.aggr_det==adet)&(Ri.victim_det==vdet)&(Ri["transform"]==tr)])))
    ok=bool(st["n_clean"]>=15 and st["n_used"]>=15 and st["med_c"]>0 and st["dom_c"]>0 and np.isfinite(st["se_med_c"]) and st["med_c"]>3*st["se_med_c"] and np.isfinite(st["se_dom_c"]) and st["dom_c"]>2*st["se_dom_c"])
    st["detected"]=ok
    if ok: detected.append(st)
    out.append(st)
C=pd.DataFrame(out); C.to_csv(W+"coefficients_inter.csv",index=False)
# geometry uniqueness per pair
geom=[]
for (adet,vdet),g in C.groupby(["aggr_det","victim_det"]):
    g=g.sort_values("dom_c",ascending=False)
    top=g.iloc[0]; ndet=int(g.detected.sum())
    geom.append(dict(aggr_det=int(adet),victim_det=int(vdet),top_transform=str(top["transform"]),top_dom_c=float(top.dom_c),
                     second_dom_c=float(g.iloc[1].dom_c) if len(g)>1 else np.nan,n_detected_transforms=ndet,
                     geometry_unique=bool(ndet==1 and bool(top.detected))))
G=pd.DataFrame(geom); G.to_csv(W+"geometry_pairs.csv",index=False)
# intra pooled per det/kind and overall
out2=[]
Ru=R[R.kind=="intra"]; Ruc=Ru[Ru.clean]
for (adet,tr),g in Ruc.groupby(["aggr_det","transform"]):
    st=group_stats(g); st.update(kind="intra",aggr_det=int(adet),victim_det=int(adet),transform=str(tr))
    st["detected"]=bool(st["med_c"]>0 and st["dom_c"]>0 and np.isfinite(st["se_med_c"]) and st["med_c"]>3*st["se_med_c"] and np.isfinite(st["se_dom_c"]) and st["dom_c"]>2*st["se_dom_c"] and st["n_clean"]>=15 and st["n_used"]>=15)
    out2.append(st)
for tr,g in Ruc.groupby("transform"):
    st=group_stats(g); st.update(kind="intra_pooled",aggr_det=-1,victim_det=-1,transform=str(tr))
    st["detected"]=bool(st["med_c"]>0 and st["dom_c"]>0 and np.isfinite(st["se_med_c"]) and st["med_c"]>3*st["se_med_c"] and np.isfinite(st["se_dom_c"]) and st["dom_c"]>2*st["se_dom_c"])
    out2.append(st)
CI=pd.DataFrame(out2); CI.to_csv(W+"coefficients_intra.csv",index=False)
# pooled summaries
def pooled(df,label):
    if len(df)==0: return
    m=np.isfinite(df.fagg_L2.values)&(df.fagg_L2.values>0)&np.isfinite(df.f_corr.values)
    c=df.f_corr.values[m]/df.fagg_L2.values[m]
    L.append(f"{label}: n={len(df)} n_used={int(m.sum())} med_c={np.median(c):.3g} se={boot_med_se(c):.3g} med_fcorr_nJy={np.median(df.f_corr.values[m]):.1f}")
L.append(""); L.append("== inter detections (frozen gate, clean) ==")
if len(C):
    d=C[C.detected].sort_values("med_c",ascending=False)
    L.append(f"n_detected_groups={len(d)} of {len(C)} tested (clean groups with any rows)")
    for _,r in d.iterrows(): L.append(f"  {int(r.aggr_det):02d}->{int(r.victim_det):02d} {r["transform"]} nclean={int(r.n_clean)} med_c={r.med_c:.3g} +- {r.se_med_c:.3g} dom_c={r.dom_c:.3g} +- {r.se_dom_c:.3g} med_fagg={r.med_fagg:.3g}")
    L.append(""); L.append("== geometry per pair (top DOM_c transform; unique iff exactly 1 detected and it is top) ==")
    L.append(f"pairs={len(G)} unique_geometry={int(G.geometry_unique.sum())}")
    for _,r in G[G.geometry_unique].iterrows(): L.append(f"  {int(r.aggr_det):02d}->{int(r.victim_det):02d} {r.top_transform} dom_c={r.top_dom_c:.3g} ndet={int(r.n_detected_transforms)}")
    L.append(""); L.append("== strongest inter groups by med_c (clean, n>=15) ==")
    q=C[C.n_clean>=15].sort_values("med_c",ascending=False).head(20)
    for _,r in q.iterrows(): L.append(f"  {int(r.aggr_det):02d}->{int(r.victim_det):02d} {r["transform"]} n={int(r.n_clean)} med_c={r.med_c:.3g} +- {r.se_med_c:.3g} dom_c={r.dom_c:.3g} +- {r.se_dom_c:.3g} det={bool(r.detected)}")
    L.append(""); L.append("== per-transform pooled (inter, clean, all pairs) ==")
    for tr,g in Ric.groupby("transform"): pooled(g,f"transform {tr}")
    L.append(""); L.append("== per-victim-detector pooled (inter, clean) ==")
    for vd,g in Ric.groupby("victim_det"): pooled(g,f"victim wfi{int(vd):02d}")
    L.append(""); L.append("== per-aggressor-detector pooled (inter, clean) ==")
    for ad,g in Ric.groupby("aggr_det"): pooled(g,f"aggressor wfi{int(ad):02d}")
    L.append(""); L.append("== per-program pooled (inter, clean) ==")
    for pg,g in Ric.groupby("prog"): pooled(g,f"prog {pg}")
    L.append(""); L.append("== per-filter pooled (inter, clean) ==")
    for ft,g in Ric.groupby("filt"): pooled(g,f"filt {ft}")
L.append(""); L.append("== intra-detector pooled ==")
for _,r in CI.iterrows():
    L.append(f"  {r.kind} det={int(r.aggr_det)} {r["transform"]} n={int(r.n_clean)} med_c={r.med_c:.3g} +- {r.se_med_c:.3g} dom_c={r.dom_c:.3g} +- {r.se_dom_c:.3g} det={bool(r.detected)}")
L.append(""); L.append("== 95% one-sided upper limits (inter pooled per transform) ==")
for tr,g in Ric.groupby("transform"):
    mm=np.isfinite(g.fagg_L2.values)&(g.fagg_L2.values>0)&np.isfinite(g.f_corr.values)
    c=g.f_corr.values[mm]/g.fagg_L2.values[mm]; m=float(np.median(c)); se=boot_med_se(c)
    L.append(f"  {tr}: med_c={m:.3g} se={se:.3g} ul95={m+1.645*se:.3g} n={len(g)} n_used={int(mm.sum())}")
# summary json for entry generator
summ=dict(n_rows=int(len(R)),n_clean=int(R.clean.sum()),n_aggressors=int(R.aggr_row.nunique()),n_exp=int(R.exp.nunique()),
          n_inter_groups=int(len(C)) if len(C) else 0,n_detected=int(C.detected.sum()) if len(C) else 0,
          n_pairs=int(len(G)) if len(G) else 0,n_unique_geom=int(G.geometry_unique.sum()) if len(G) else 0,
          n_intra_groups=int(len(CI)) if len(CI) else 0)
# top clean rows by coeff for stamps
if len(Ric):
    mfin=np.isfinite(Ric.fagg_L2.values)&(Ric.fagg_L2.values>0)
    rr=Ric[mfin].assign(cval=Ric.f_corr[mfin]/Ric.fagg_L2[mfin]).sort_values("cval",ascending=False).head(200)
    rr.to_csv(W+"top_clean_rows.csv",index=False)
open(W+"tables.txt","w").write("\n".join(L)+"\n")
json.dump(summ,open(W+"summary.json","w"),indent=1)
print("\n".join(L)); print(summ); print("DONE fit",flush=True)
