import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, time, json, math
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..")); W=ROOT+"/work/muse_m13crosstalk/"
rng=np.random.default_rng(20261214)
def load1():
    try: return float(open("/proc/loadavg").read().split()[0])
    except Exception: return 0.0
def gate():
    while load1()>=40.0:
        print("GATE WAIT load",load1(),flush=True); time.sleep(15)
M=pd.read_csv(W+"measurements.csv")
print("measurement rows",len(M),flush=True)
agg=M[M.family=="aggressor"].drop_duplicates("agg_id").set_index("agg_id")
M["agg_flux02"]=M.agg_id.map(agg.flux02); M["agg_flux04"]=M.agg_id.map(agg.flux04)
print("aggressor rows",len(agg),"finite agg_flux02",int(np.isfinite(agg.flux02).sum()),flush=True)
V=M[(M.family!="aggressor")].copy()
V=V[np.isfinite(V.agg_flux02)&np.isfinite(V.flux02)].copy()
V["clean"]=V.nearest_dist>6.0
V["ndq0"]=V.ndq==0
# symmetric-clean for centre rows of primary families
look={}
diag=V[V.kind.isin(["diagA","diagB"])]
for r in diag.itertuples():
    look[(int(r.agg_id),str(r.family),int(r.det_vic),int(r.seg_vic),str(r.kind))]=float(r.nearest_dist)
def symclean(r):
    if r.kind!="centre": return bool(r.clean)
    if str(r.family) not in ("intra_primary","inter_primary"): return bool(r.clean)
    k=(int(r.agg_id),str(r.family),int(r.det_vic),int(r.seg_vic))
    da=look.get(k+("diagA",),np.nan); db=look.get(k+("diagB",),np.nan)
    return bool(r.clean and np.isfinite(da) and da>6.0 and np.isfinite(db) and db>6.0)
V["symclean"]=V.apply(symclean,axis=1)
V["core_in"]=V.core_arcsec<120.0
V.to_csv(W+"victim_rows.csv",index=False)
print("victim rows usable",len(V),flush=True)
print(V.groupby(["family","kind"]).size().to_string(),flush=True)

def ols(x,y):
    X=np.c_[np.ones(len(x)),x]; coef,*_=np.linalg.lstsq(X,y,rcond=None)
    return float(coef[1]),float(coef[0])
def fitclip(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float)
    if len(x)<5: return dict(b=np.nan,a=np.nan,n=int(len(x)),nused=0,keep=np.zeros(len(x),bool))
    keep=np.ones(len(x),bool)
    for _ in range(2):
        if keep.sum()<5: break
        b,a=ols(x[keep],y[keep]); resid=y-(a+b*x)
        sig=1.4826*np.median(np.abs(resid[keep]-np.median(resid[keep])))
        if not np.isfinite(sig) or sig<=0: break
        newkeep=np.abs(resid)<4*sig
        if newkeep.sum()<5: break
        keep=newkeep
    b,a=ols(x[keep],y[keep])
    resid=y[keep]-(a+b*x[keep]); dof=max(int(keep.sum())-2,1)
    s2=float(np.sum(resid**2)/dof); sxx=float(np.sum((x[keep]-x[keep].mean())**2))
    se=math.sqrt(s2/sxx) if sxx>0 else np.nan
    return dict(b=b,a=a,n=int(len(x)),nused=int(keep.sum()),se_ols=float(se),keep=keep)
def boot_se(x,y,codes,reps=400):
    x=np.asarray(x,float); y=np.asarray(y,float)
    _,code=np.unique(np.asarray(codes),return_inverse=True)
    I=int(code.max())+1 if len(code) else 0
    if I<10 or len(x)<20: return np.nan,I
    S=np.c_[np.bincount(code,weights=x,minlength=I),np.bincount(code,weights=y,minlength=I),
            np.bincount(code,weights=x*x,minlength=I),np.bincount(code,weights=x*y,minlength=I),
            np.bincount(code,minlength=I).astype(float)]
    bs=[]
    for _ in range(reps):
        draw=rng.integers(0,I,I); cnt=np.bincount(draw,minlength=I).astype(float)
        sx,sy,sxx,sxy,nn=cnt@S
        den=sxx-sx*sx/max(nn,1.0)
        if den>0: bs.append((sxy-sx*sy/max(nn,1.0))/den)
    return (float(np.std(bs)) if len(bs)>50 else np.nan),I
def group_fit(df,label):
    if df is None or len(df)==0:
        return dict(label=label,n=0,b=np.nan,se_boot=np.nan,ninst=0)
    f=fitclip(df.agg_flux02.values,df.flux02.values)
    keep=np.where(f["keep"])[0] if isinstance(f.get("keep"),np.ndarray) else np.array([],int)
    se,I=boot_se(df.agg_flux02.values[keep],df.flux02.values[keep],df.agg_id.values[keep]) if len(keep)>=20 else (np.nan,0)
    out=dict(label=label,n=int(f["n"]),nused=int(f.get("nused",0)),b=float(f["b"]) if np.isfinite(f["b"]) else None,
             a=float(f["a"]) if np.isfinite(f["a"]) else None,se_boot=(float(se) if np.isfinite(se) else None),
             se_ols=f.get("se_ols"),ninst=int(I))
    return out
def centre(fam,subset=None):
    d=V[(V.family==fam)&(V.kind=="centre")]
    if subset is not None: d=d[subset(d)] if callable(subset) else d
    return d
def clean0(d): return d[d.clean&d.ndq0]
def gate_eval(fam,g,ctrl_diag=None,ctrl_row=None,sym=None):
    reasons=[]
    b=g.get("b"); se=g.get("se_boot")
    if b is None or se is None or not np.isfinite(se) or se<=0: reasons.append("no bootstrap SE")
    elif abs(b)<=3*se: reasons.append("|b|<=3SE")
    if sym is not None:
        bs=sym.get("b"); ses=sym.get("se_boot")
        if bs is None or b is None or np.sign(bs)!=np.sign(b): reasons.append("sym-clean sign differs/missing")
        elif ses is None or abs(bs)<=2*ses: reasons.append("sym-clean |b|<=2SE")
    if ctrl_diag is not None and ctrl_diag.get("b") is not None and b is not None:
        if abs(ctrl_diag["b"])>abs(b)/2: reasons.append("diag control slope too large")
    if ctrl_row is not None and ctrl_row.get("b") is not None and b is not None:
        if abs(ctrl_row["b"])>abs(b)/2: reasons.append("row control slope too large")
    det=(len(reasons)==0)
    lim=(abs(b)+2*se) if (b is not None and se is not None and np.isfinite(se)) else None
    return dict(detection=bool(det),reasons=reasons,limit=(float(lim) if lim is not None else None))
L=[]; P=lambda s="": (L.append(str(s)), print(s,flush=True))
summary={"counts":{},"families":{}}
P("M13 1055 crosstalk coefficient measurement (program 1055 F146, 8 sampled exposures)")
P("measurement rows %d; aggressor instances %d; usable victim rows %d"%(len(M),len(agg),len(V)))
summary["counts"]["n_meas_rows"]=int(len(M)); summary["counts"]["n_agg_instances"]=int(len(agg)); summary["counts"]["n_victim_rows"]=int(len(V))
summary["counts"]["n_agg_finite"]=int(np.isfinite(agg.flux02).sum())
E=pd.read_csv(W+"sampled_exposures.csv",dtype={"exp":str}); summary["exposures"]=E.to_dict("records")
famlist=["intra_primary","intra_alt","inter_primary","inter_mx","inter_my","inter_mxy"]
for fam in famlist:
    gate()
    d=clean0(centre(fam))
    g=group_fit(d,fam+" pooled clean")
    dsym=d[d.symclean] if fam in ("intra_primary","inter_primary") else d
    gsym=group_fit(dsym,fam+" symclean") if fam in ("intra_primary","inter_primary") else g
    dall=group_fit(centre(fam),fam+" all rows")
    diag=None; row=None
    if fam in ("intra_primary","inter_primary"):
        dd=V[(V.family==fam)&V.kind.isin(["diagA","diagB"])]; dd=dd[dd.clean&dd.ndq0]
        diag=group_fit(dd,fam+" diag controls")
    if fam=="intra_primary":
        rr=V[(V.family==fam)&(V.kind=="row")]; rr=rr[rr.clean&rr.ndq0]
        row=group_fit(rr,fam+" row controls")
    ge=gate_eval(fam,g,diag,row,gsym)
    # median ratio estimator AB<16
    dab=d[d.ab<16]; medr=float(np.median(dab.flux02/dab.agg_flux02)) if len(dab) else None
    medr_ctrl=None
    if diag is not None:
        dd2=V[(V.family==fam)&V.kind.isin(["diagA","diagB"])&(V.ab<16)]; dd2=dd2[dd2.clean&dd2.ndq0]
        if len(dd2): medr_ctrl=float(np.median(dd2.flux02/dd2.agg_flux02))
    rec=dict(fit=g,symfit=gsym,allfit=dall,diag=diag,row=row,gate=ge,
             median_ratio_ABlt16=medr,median_ratio_ctrl=medr_ctrl,
             median_ratio_diff=(medr-medr_ctrl) if (medr is not None and medr_ctrl is not None) else None,
             n_clean=int(len(d)),n_clean_sym=int(len(dsym)))
    summary["families"][fam]=rec
    def fmt(v): return "n/a" if v is None else ("%.3e"%v if isinstance(v,float) and abs(v)<0.01 and v!=0 else "%.6g"%v)
    P(""); P("%s: clean n=%d b=%s +/- %s (boot) se_ols=%s ninst=%d | sym b=%s +/- %s | all-rows b=%s | diag b=%s | row b=%s"%(
        fam,len(d),fmt(g.get("b")),fmt(g.get("se_boot")),fmt(g.get("se_ols")),g.get("ninst",0),
        fmt(gsym.get("b")),fmt(gsym.get("se_boot")),fmt(dall.get("b")),fmt(diag.get("b") if diag else None),fmt(row.get("b") if row else None)))
    P("  median ratio AB<16 %s, control %s, diff %s; gate detection=%s reasons=%s limit|b|+2SE=%s"%(
        fmt(medr),fmt(medr_ctrl),fmt(rec["median_ratio_diff"]),ge["detection"],"; ".join(ge["reasons"]) if ge["reasons"] else "none",fmt(ge["limit"])))
# ---- splits ----
def do_group(label,df):
    g=group_fit(df,label); P("%-46s n=%5d b=%-12s se=%-12s ninst=%d"%(label,g["n"],("n/a" if g.get("b") is None else "%.3e"%g["b"]),("n/a" if g.get("se_boot") is None else "%.3e"%g["se_boot"]),g.get("ninst",0)))
    return g
splits={}
P(""); P("=== intra_primary splits (clean, ndq==0, centre) ===")
base=clean0(centre("intra_primary"))
splits["intra_by_relsep"]={}
for rel in range(1,32):
    d=base[(base.seg_vic-base.seg_agg).abs()==rel]
    if len(d)>=20: splits["intra_by_relsep"][str(rel)]=do_group(f"intra_primary |seg diff|={rel}",d)
splits["intra_by_det"]={}
for det in range(1,19):
    d=base[base.det_agg==det]
    if len(d)>=20: splits["intra_by_det"][str(det)]=do_group(f"intra_primary det_agg={det}",d)
splits["intra_by_abbin"]={}
for lab in ("lt15","15-16","16-17","17-18"):
    d=base[base.ab_bin==lab]
    if len(d)>=20: splits["intra_by_abbin"][lab]=do_group(f"intra_primary ab_bin={lab}",d)
splits["intra_blocks"]={}
for lab,sel in (("mosaic",base.mosaic.astype(bool)),("stare",~base.mosaic.astype(bool)),("core<120in",base.core_in),("core>=120in",~base.core_in)):
    splits["intra_blocks"][lab]=do_group("intra_primary "+lab,base[sel])
P(""); P("=== inter_primary splits (clean, ndq==0, centre) ===")
ibase=clean0(centre("inter_primary"))
splits["inter_by_detagg"]={}; splits["inter_by_detvic"]={}; splits["inter_by_abbin"]={}; splits["inter_blocks"]={}
for det in range(1,19):
    d=ibase[ibase.det_agg==det]
    if len(d)>=20: splits["inter_by_detagg"][str(det)]=do_group(f"inter_primary det_agg={det}",d)
for det in range(1,19):
    d=ibase[ibase.det_vic==det]
    if len(d)>=20: splits["inter_by_detvic"][str(det)]=do_group(f"inter_primary det_vic={det}",d)
for lab in ("lt15","15-16","16-17","17-18"):
    d=ibase[ibase.ab_bin==lab]
    if len(d)>=20: splits["inter_by_abbin"][lab]=do_group(f"inter_primary ab_bin={lab}",d)
for lab,sel in (("core<120in",ibase.core_in),("core>=120in",~ibase.core_in)):
    splits["inter_blocks"][lab]=do_group("inter_primary "+lab,ibase[sel])
summary["splits"]=splits
# ---- per-pair tables ----
P(""); P("=== per ordered intra channel pair (primary mapping, clean) ===")
pairrows=[]
for (sa,sv),d in base.groupby(["seg_agg","seg_vic"]):
    g=group_fit(d,f"{int(sa)}->{int(sv)}")
    g.update(seg_agg=int(sa),seg_vic=int(sv),relsep=int(abs(sv-sa)))
    lim=(abs(g["b"])+2*g["se_boot"]) if (g.get("b") is not None and g.get("se_boot")) else None
    g["limit"]=lim; g["pass3se"]=bool(g.get("b") is not None and g.get("se_boot") and abs(g["b"])>3*g["se_boot"])
    pairrows.append(g)
pairs=pd.DataFrame(pairrows); pairs.to_csv(W+"pairs_intra.csv",index=False)
P("intra pairs tabulated %d; |b|>3SE rows %d (expected false positives at 3 sigma ~ %.1f of %d)"%(len(pairs),int(pairs.pass3se.sum()) if len(pairs) else 0,0.0027*max(len(pairs),1),len(pairs)))
if len(pairs):
    top=pairs.reindex(pairs.b.abs().sort_values(ascending=False).index).head(15)
    for r in top.itertuples(): P("  pair %d->%d n=%d b=%s se=%s pass3=%s"%(r.seg_agg,r.seg_vic,r.n,("n/a" if r.b is None else "%.3e"%r.b),("n/a" if r.se_boot is None else "%.3e"%r.se_boot),r.pass3se))
P(""); P("=== per ordered inter detector pair (primary mapping, clean) ===")
dprows=[]
for (da,dv),d in ibase.groupby(["det_agg","det_vic"]):
    g=group_fit(d,f"{int(da)}->{int(dv)}")
    g.update(det_agg=int(da),det_vic=int(dv))
    lim=(abs(g["b"])+2*g["se_boot"]) if (g.get("b") is not None and g.get("se_boot")) else None
    g["limit"]=lim; g["pass3se"]=bool(g.get("b") is not None and g.get("se_boot") and abs(g["b"])>3*g["se_boot"])
    dprows.append(g)
dpairs=pd.DataFrame(dprows); dpairs.to_csv(W+"pairs_inter.csv",index=False)
P("inter detector pairs tabulated %d; |b|>3SE rows %d"%(len(dpairs),int(dpairs.pass3se.sum()) if len(dpairs) else 0))
if len(dpairs):
    top=dpairs.reindex(dpairs.b.abs().sort_values(ascending=False).index).head(15)
    for r in top.itertuples(): P("  detpair %d->%d n=%d b=%s se=%s pass3=%s"%(r.det_agg,r.det_vic,r.n,("n/a" if r.b is None else "%.3e"%r.b),("n/a" if r.se_boot is None else "%.3e"%r.se_boot),r.pass3se))
# planted
try:
    ps=pd.read_csv(W+"planted_summary.csv"); summary["planted"]=ps.to_dict("records")
    P(""); P("planted summary:"); P(ps.round(4).to_string(index=False))
except Exception as e:
    summary["planted"]=[]; P("planted summary missing: %r"%e)
# clean fraction / crowding diagnostics
summary["clean_counts"]={}
for fam in famlist:
    d=centre(fam); summary["clean_counts"][fam]=dict(n_centre=int(len(d)),n_clean_ndq0=int(len(clean0(d))),n_sym=int(len(d[d.symclean])) if fam in ("intra_primary","inter_primary") else int(len(clean0(d))))
P(""); P("clean counts: %s"%json.dumps(summary["clean_counts"]))
json.dump(summary,open(W+"summary.json","w"),indent=1,default=str)
# tables.txt = log + full pair tables
with open(W+"tables.txt","w") as f:
    f.write("\n".join(L)+"\n\n=== FULL intra ordered channel-pair table (seg_agg seg_vic relsep n b se_boot limit pass3se) ===\n")
    if len(pairs):
        f.write(pairs[["seg_agg","seg_vic","relsep","n","b","se_boot","limit","pass3se"]].to_string(index=False,float_format=lambda v: "%.4e"%v)+"\n")
    f.write("\n=== FULL inter ordered detector-pair table (det_agg det_vic n b se_boot limit pass3se) ===\n")
    if len(dpairs):
        f.write(dpairs[["det_agg","det_vic","n","b","se_boot","limit","pass3se"]].to_string(index=False,float_format=lambda v: "%.4e"%v)+"\n")
print("DONE fit; wrote summary.json tables.txt pairs_intra.csv pairs_inter.csv",flush=True)
