import os
os.environ.setdefault("OMP_NUM_THREADS","1")
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1")
os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import math, numpy as np, pandas as pd, pyarrow.parquet as pq

OUT="work/muse_zpconsist/results"
os.makedirs(OUT, exist_ok=True)
MIN_N=50; MIN_STARS=30; FLAG=0.02
summary=[]

def med_se(x):
    x=np.asarray(x,dtype=float); n=len(x)
    if n==0: return np.nan
    mad=np.median(np.abs(x-np.median(x)))
    return 1.2533*1.4826*mad/math.sqrt(n)

def cell_offsets(sample, pair):
    # sample: lab,epoch,det(f158det=detx),colour,refmag ; recompute epoch refs inside sample
    s=sample.copy()
    ref=s.groupby("epoch")["colour"].transform("median")
    s["adj"]=s["colour"]-ref
    rows=[]
    for det,g in s.groupby("det"):
        rows.append(dict(pair=pair,det=int(det),offset=float(g["adj"].median()),n_se=len(g),n_stars=int(g["lab"].nunique()),se=float(med_se(g["adj"].values)),mad=float(np.median(np.abs(g["adj"].values-np.median(g["adj"].values)))) if len(g) else np.nan))
    return pd.DataFrame(rows), s

def measure_field(prog,path,magmode):
    if magmode=="mag":
        cols=["lab","ie","det","filt","epoch","mag","sn","is_extended","psf_flags","image_flags","edge"]
        t=pq.read_table(path,columns=cols).to_pandas()
        t["magv"]=pd.to_numeric(t["mag"],errors="coerce")
    else:
        cols=["lab","ie","det","filt","epoch","psf_flux","sn","is_extended","psf_flags","image_flags","edge"]
        t=pq.read_table(path,columns=cols).to_pandas()
        fl=pd.to_numeric(t["psf_flux"],errors="coerce")
        t["magv"]=np.where(fl>0,31.4-2.5*np.log10(np.where(fl>0,fl,np.nan)),np.nan)
    n0=len(t)
    keep=(t["sn"]>=20)&(t["is_extended"]==False)&(t["psf_flags"]==0)&(t[chr(101)+chr(100)+chr(103)+chr(101)]>=20.0)&np.isfinite(t["magv"])&(t["magv"]>=17.0)&(t["magv"]<=22.0)
    k=t[keep].copy()
    frac_flag=float((k["image_flags"]!=0).mean()) if len(k) else np.nan
    summary.append("%s prog=%s rows=%d kept=%d (frac=%.4f) image_flags!=0 among kept=%.4f labs_kept=%d" % ("FIELD",prog,n0,len(k),len(k)/max(n0,1),frac_flag,k["lab"].nunique()))
    # aggregate median mag per lab,epoch,filt,det
    agg=k.groupby(["lab","epoch","filt","det"],observed=True)["magv"].median().reset_index().rename(columns={"magv":"magmed"})
    agg.to_parquet("%s/agg_%s.parquet"%(OUT,prog))
    filts=sorted(agg["filt"].unique().tolist())
    pairs=[f for f in filts if f!="f158"]
    allcells=[]; allepoch=[]; allcontrols=[]
    for xf in pairs:
        pair="%s-f158"%xf
        a=agg[agg["filt"]==xf][["lab","epoch","det","magmed"]].rename(columns={"magmed":"magx"})
        b=agg[agg["filt"]=="f158"][["lab","epoch","det","magmed"]].rename(columns={"magmed":"mag158"})
        m=a.merge(b,on=["lab","epoch","det"],how="inner")
        if len(m)==0:
            summary.append("%s prog=%s pair=%s EMPTY" % ("PAIR",prog,pair)); continue
        m["colour"]=m["magx"]-m["mag158"]; m["refmag"]=m["mag158"]
        cells,sadj=cell_offsets(m,pair)
        cells.insert(0,"prog",prog)
        # per-epoch
        for (ep,det),g in sadj.groupby(["epoch","det"],observed=True):
            if len(g)>=20:
                allepoch.append(dict(prog=prog,pair=pair,epoch=int(ep),det=int(det),offset=float(g["adj"].median()),n_se=len(g),n_stars=int(g["lab"].nunique())))
        # split-half by lab parity
        halves={}
        for h in (0,1):
            sub=m[(m["lab"]%2)==h]
            c,_=cell_offsets(sub,pair); halves[h]=c.set_index("det")["offset"].to_dict() if len(c) else {}
        cells["half0"]=cells["det"].map(halves.get(0,{})).astype(float)
        cells["half1"]=cells["det"].map(halves.get(1,{})).astype(float)
        cells["half_diff"]=(cells["half0"]-cells["half1"]).abs()
        # magnitude split
        medref=float(m["refmag"].median())
        mags={}
        for name,sub in (("bright",m[m["refmag"]<medref]),("faint",m[m["refmag"]>=medref])):
            c,_=cell_offsets(sub,pair); mags[name]=c.set_index("det")["offset"].to_dict() if len(c) else {}
        cells["off_bright"]=cells["det"].map(mags.get("bright",{})).astype(float)
        cells["off_faint"]=cells["det"].map(mags.get("faint",{})).astype(float)
        cells["mag_diff"]=(cells["off_bright"]-cells["off_faint"]).abs()
        cells["mag_signed_diff"]=cells["off_bright"]-cells["off_faint"]
        cells["measurable"]=(cells["n_se"]>=MIN_N)&(cells["n_stars"]>=MIN_STARS)
        cells["flagged"]=cells["measurable"]&(cells["offset"].abs()>FLAG)
        cells["strong"]=cells["measurable"]&(cells["offset"].abs()>0.05)
        cells["reproducible"]=cells["half0"].notna()&cells["half1"].notna()&(np.sign(cells["half0"])==np.sign(cells["offset"]))&(np.sign(cells["half1"])==np.sign(cells["offset"]))&(cells["half_diff"]<=FLAG)
        allcells.append(cells)
        summary.append("%s prog=%s pair=%s star_epochs=%d refmag_med=%.3f" % ("PAIR",prog,pair,len(m),medref))
    cells=pd.concat(allcells,ignore_index=True) if allcells else pd.DataFrame()
    epochs=pd.DataFrame(allepoch)
    # secondary same-star per filter,det
    sec_rows=[]
    agg2=agg.copy()
    # median across dets per lab,epoch,filt
    med=agg2.groupby(["lab","epoch","filt"],observed=True)["magmed"].transform("median")
    cnt=agg2.groupby(["lab","epoch","filt"],observed=True)["magmed"].transform("size")
    agg2["delta"]=agg2["magmed"]-med
    md=agg2[cnt>=2]
    for (filt,det),g in md.groupby(["filt","det"],observed=True):
        sec_rows.append(dict(prog=prog,filt=filt,det=int(det),offset=float(g["delta"].median()),n_se=len(g),n_stars=int(g["lab"].nunique()),se=float(med_se(g["delta"].values))))
    sec=pd.DataFrame(sec_rows)
    if len(sec):
        sec["measurable"]=(sec["n_se"]>=MIN_N)&(sec["n_stars"]>=MIN_STARS)
        for filt,g in sec.groupby("filt"):
            tot=md[md["filt"]==filt]
            summary.append("%s prog=%s filt=%s multi_det_star_epochs=%d stars=%d dets_with_rows=%d" % ("SEC",prog,filt,len(tot),int(tot["lab"].nunique()) if len(tot) else 0,len(g)))
    return cells,epochs,sec

results={}
allcells=[]; allepoch=[]; allsec=[]
for prog,path,mode in [("1049","work/pm/cosmos/roman_det.parquet","mag"),("1062","work/pm/edfs1062/roman_det.parquet","mag"),("1084","work/ucd/p1084_p00/det.parquet","flux")]:
    c,e,s=measure_field(prog,path,mode)
    if len(c): allcells.append(c)
    if len(e): allepoch.append(e)
    if len(s): allsec.append(s)
    print("done",prog,flush=True)
cells=pd.concat(allcells,ignore_index=True) if allcells else pd.DataFrame(columns=["prog","pair","det","offset","n_se","n_stars","se","measurable","flagged"])
epochs=pd.concat(allepoch,ignore_index=True) if allepoch else pd.DataFrame()
sec=pd.concat(allsec,ignore_index=True) if allsec else pd.DataFrame(columns=["prog","filt","det","offset","n_se","n_stars","se","measurable"])
cells.to_csv("%s/cells.csv"%OUT,index=False); epochs.to_csv("%s/epoch_cells.csv"%OUT,index=False); sec.to_csv("%s/secondary.csv"%OUT,index=False)
meas=cells[cells["measurable"]]
summary.append("GLOBAL measurable_cells=%d flagged=%d strong=%d" % (len(meas),int(meas["flagged"].sum()),int(meas["strong"].sum())))
summary.append("GLOBAL split_half_median_absdiff=%.5f magsplit_median_absdiff=%.5f magsplit_median_signed=%.5f" % (float(meas["half_diff"].median()),float(meas["mag_diff"].median()),float(meas["mag_signed_diff"].median())))
summary.append("GLOBAL offset_abs_median=%.5f offset_abs_p90=%.5f offset_abs_max=%.5f" % (float(meas["offset"].abs().median()),float(meas["offset"].abs().quantile(0.9)),float(meas["offset"].abs().max())))
flagged=meas[meas["flagged"]].sort_values("offset",key=lambda s: s.abs(),ascending=False)
summary.append("FLAGGED_LIST_BEGIN")
for _,r in flagged.iterrows():
    summary.append("FLAG prog=%s pair=%s det=%d offset=%.4f se=%.4f n=%d stars=%d half0=%.4f half1=%.4f haldiff=%.4f bright=%.4f faint=%.4f repro=%s" % (r["prog"],r["pair"],int(r["det"]),r["offset"],r["se"],int(r["n_se"]),int(r["n_stars"]),r["half0"],r["half1"],r["half_diff"],r["off_bright"],r["off_faint"],bool(r["reproducible"])))
summary.append("FLAGGED_LIST_END")
# secondary flagged at same threshold (measurable)
if len(sec):
    sm=sec[sec["measurable"]]
    sf=sm[sm["offset"].abs()>FLAG]
    summary.append("SECONDARY measurable=%d flagged_gt002=%d" % (len(sm),len(sf)))
    for _,r in sf.sort_values("offset",key=lambda s: s.abs(),ascending=False).iterrows():
        summary.append("SECFLAG prog=%s filt=%s det=%d offset=%.4f se=%.4f n=%d stars=%d" % (r["prog"],r["filt"],int(r["det"]),r["offset"],r["se"],int(r["n_se"]),int(r["n_stars"])))
open("%s/summary.txt"%OUT,"w").write(chr(10).join(summary)+chr(10))
print(chr(10).join(summary))
