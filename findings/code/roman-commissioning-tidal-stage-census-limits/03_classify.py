"""Two independent tidalstage classifiers + frozen adjudication (RULES.md).
C_pix uses F158 stamp arrays only; C_cat uses catalogue medians only.
Features computed before any kind/visual tally. Outputs stages.csv, summary.txt.
usage: 03_classify.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
HALF=90; PX=0.055
def box3(a):
    p=np.pad(a,1,mode="edge"); out=np.zeros_like(a)
    for dy in range(3):
        for dx in range(3): out+=p[dy:dy+a.shape[0],dx:dx+a.shape[1]]
    return out/9.0
def pix_features(stamp):
    yy,xx=np.mgrid[0:stamp.shape[0],0:stamp.shape[1]]
    r=np.hypot(xx-HALF,yy-HALF)*PX
    cov=float(np.isfinite(stamp[r<=2.0]).mean())
    outer=stamp[(r>=3.0)&(r<=4.9)]; outer=outer[np.isfinite(outer)]
    bg=float(np.median(outer)) if len(outer) else 0.0
    sig=float(1.4826*np.median(np.abs(outer-np.median(outer)))) if len(outer) else 1.0
    if sig<=0: sig=1.0
    I=np.where(np.isfinite(stamp-bg),stamp-bg,0.0)
    # A exactly as mergers (clipped >=0)
    Ic=np.clip(I,0,None); rot=Ic[::-1,::-1]; mA=r<=2.0
    A=float(np.abs(Ic[mA]-rot[mA]).sum()/max(Ic[mA].sum(),1e-30))
    sm=np.pad(Ic,2,mode="edge"); sm5=np.zeros_like(Ic)
    for dy in range(5):
        for dx in range(5): sm5+=sm[dy:dy+Ic.shape[0],dx:dx+Ic.shape[1]]
    sm5/=25.0; mS=r<=1.0
    S=float(np.abs(Ic[mS]-sm5[mS]).sum()/max(Ic[mS].sum(),1e-30))
    Ism=box3(I)
    sig_sm=sig/3.0  # 3x3 boxcar noise reduction (approx, stated)
    cand=[]
    for y in range(1,180):
        for x in range(1,180):
            if r[y,x]>2.5: continue
            v=Ism[y,x]
            if v<8*sig_sm: continue
            if v>=Ism[y-1:y+2,x-1:x+2].max():
                cand.append((float(v),x,y))
    cand.sort(reverse=True)
    peaks=[]
    for v,x,y in cand:
        if all(np.hypot(x-px,y-py)>=6 for _,px,py in peaks): peaks.append((v,x,y))
        if len(peaks)>=6: break
    out=dict(coverage=cov,A_pix=A,S_pix=S,bg=bg,sig=sig,npeaks=len(peaks),peak1=0.0,peak2=0.0,sep=0.0,saddle_ratio=0.0)
    if not peaks: return out,"U"
    out["peak1"]=peaks[0][0]
    second=None
    for v,x,y in peaks[1:]:
        if v>=0.20*peaks[0][0]: second=(v,x,y); break
    if cov<0.5: return out,"X"
    if second is None:
        return out,("S3" if A>=1.0 else "S0")
    out["peak2"]=second[0]; out["sep"]=float(np.hypot(second[1]-peaks[0][1],second[2]-peaks[0][2])*PX)
    xs=np.linspace(peaks[0][1],second[1],41); ys=np.linspace(peaks[0][2],second[2],41)
    vals=[]
    for x,y in zip(xs,ys):
        xi=int(round(x)); yi=int(round(y)); vals.append(Ism[yi,xi])
    vals=np.array(vals); mid=vals[12:29]
    saddle=float(mid.min()) if len(mid) else 0.0
    sr=saddle/max(min(peaks[0][0],second[0]),1e-30); out["saddle_ratio"]=float(sr)
    if out["sep"]>=0.80 and sr<0.25: return out,"S1"
    return out,"S2"
def cat_stage(r):
    if r["semimajor"]>=2.5 and r["ellipticity"]>=0.75 and r["growth"]>=10 and r["segment_area"]>=10: return "X"
    if r["nn_distance"]<=2.0:
        return "S2" if (r["growth"]>=8 or r["segment_area"]>=8) else "S1"
    if r["ellipticity"]>=0.60 and r["semimajor"]>=0.80 and r["growth"]>=6: return "S3"
    return "S0"
def wilson(k,n):
    if n==0: return (0.0,0.0)
    p=k/n; z=1.96; den=1+z*z/n; c=(p+z*z/(2*n))/den; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return max(0.0,c-h),min(1.0,c+h)
def kappa(a,b):
    labs=sorted(set(a)|set(b)); n=len(a)
    if n==0: return float("nan")
    po=float(np.mean(np.array(a)==np.array(b)))
    pe=0.0
    for L in labs: pe+=(np.mean(np.array(a)==L)*np.mean(np.array(b)==L))
    return (po-pe)/(1-pe) if pe<1 else float("nan")
S=pd.read_csv("work/muse_tidalstage/sample.csv",dtype={"prog":str})
# attach new-render nvis
try:
    rl=pd.read_csv("work/muse_tidalstage/render_log.csv"); nv={r.ts_code:(int(r.nvis158),int(r.nvis106),r.status) for r in rl.itertuples()}
except Exception:
    nv={}
rows=[]
for r in S.to_dict("records"):
    path=r["stamp_path"]
    if not os.path.exists(path):
        rows.append(dict(ts_code=r["ts_code"],prog=r["prog"],kind=r["kind"],origin=r["origin"],legacy_code=r["legacy_code"],
            C_pix="U",C_cat=cat_stage(r),final="U",coverage=0.0,A_pix=np.nan,S_pix=np.nan,npeaks=0,peak1=0.0,peak2=0.0,sep=0.0,saddle_ratio=0.0,
            ra=r["ra"],dec=r["dec"],visual_class=r["visual_class"],nvis158=-1,nvis106=-1,stamp="/missing"))
        continue
    z=np.load(path); stamp=z["s_f158"]
    feat,c_pix=pix_features(stamp)
    c_cat=cat_stage(r)
    n158=r["nvis158_legacy"]; n106=r["nvis106_legacy"]
    if r["origin"]=="new" and r["ts_code"] in nv: n158,n106,_st=nv[r["ts_code"]]
    vis=str(r["visual_class"]) if pd.notna(r["visual_class"]) else ""
    # frozen adjudication
    if vis=="artefact_blend": final="X"
    elif c_pix==c_cat: final=c_pix
    elif vis=="clear_merger": final="S2"
    elif vis=="undisturbed": final="S0"
    elif vis=="disturbed":
        if "S3" in (c_pix,c_cat): final="S3"
        elif c_pix in ("S1","S2"): final=c_pix
        else: final="S3"
    else: final="U"
    rows.append(dict(ts_code=r["ts_code"],prog=r["prog"],kind=r["kind"],origin=r["origin"],legacy_code=r["legacy_code"],
        C_pix=c_pix,C_cat=c_cat,final=final,coverage=feat["coverage"],A_pix=feat["A_pix"],S_pix=feat["S_pix"],
        npeaks=feat["npeaks"],peak1=feat["peak1"],peak2=feat["peak2"],sep=feat["sep"],saddle_ratio=feat["saddle_ratio"],
        ra=r["ra"],dec=r["dec"],visual_class=vis,nvis158=int(n158),nvis106=int(n106),stamp=path,
        semimajor=r["semimajor"],ellipticity=r["ellipticity"],segment_area=r["segment_area"],nn_distance=r["nn_distance"],growth=r["growth"],m158=r["m158"],rank_parent=r["rank_parent"]))
    print(r["ts_code"],r["prog"],r["kind"],r["origin"],"Cpix",c_pix,"Ccat",c_cat,"final",final,"vis",vis,flush=True)
D=pd.DataFrame(rows); D.to_csv("work/muse_tidalstage/stages.csv",index=False)
lines=[]
lines.append("overlap subset: all 120 by both classifiers; legacy 90 also have visual class (stated in RULES)")
for name,sub in [("all120",D),("legacy90",D[D.origin=="legacy"]),("ranked60",D[D.kind=="ranked"]),("control60",D[D.kind=="control"])]:
    ag=float((sub.C_pix==sub.C_cat).mean()) if len(sub) else float("nan")
    lines.append(f"{name} n={len(sub)} Cpix=Ccat {ag:.3f} kappa_all={kappa(sub.C_pix.tolist(),sub.C_cat.tolist()):.3f}")
    sub2=sub[sub.C_pix.isin(["S0","S1","S2","S3"])&sub.C_cat.isin(["S0","S1","S2","S3"])]
    lines.append(f"  S-only n={len(sub2)} agree={float((sub2.C_pix==sub2.C_cat).mean()) if len(sub2) else float(chr(39)+chr(110)+chr(97)+chr(110)+chr(39))} kappa={kappa(sub2.C_pix.tolist(),sub2.C_cat.tolist()):.3f}")
lines.append("confusion C_pix(rows) x C_cat(cols):")
lines.append(pd.crosstab(D.C_pix,D.C_cat).to_string())
lines.append("")
PARENT={"1049":64073,"1062":90041,"1084":217586}
for (prog,kind),sub in D.groupby(["prog","kind"]):
    vc=sub.final.value_counts().to_dict()
    lines.append(f"{prog} {kind} n={len(sub)} "+str({k:int(vc.get(k,0)) for k in ["S0","S1","S2","S3","X","U"]}))
for kind in ["ranked","control"]:
    sub=D[D.kind==kind]; vc=sub.final.value_counts().to_dict(); n=len(sub)
    lines.append(f"POOLED {kind} n={n}")
    for st in ["S0","S1","S2","S3","X","U"]:
        k=int(vc.get(st,0)); lo,hi=wilson(k,n)
        lines.append(f"  {st}: {k}/{n} = {100*k/n:.1f}% Wilson95 {100*lo:.1f}-{100*hi:.1f}%")
    sub2=sub[~sub.final.isin(["X","U"])]
    lines.append(f"  non-X/U denominator n={len(sub2)}")
    for st in ["S0","S1","S2","S3"]:
        k=int((sub2.final==st).sum()); lo,hi=wilson(k,len(sub2)) if len(sub2) else (0,0)
        lines.append(f"    {st}: {k}/{len(sub2)} = {100*k/len(sub2) if len(sub2) else 0:.1f}% Wilson95 {100*lo:.1f}-{100*hi:.1f}%")
lines.append("parent-sample estimate from control60 per field (fraction x parent N, Wilson on fraction):")
for prog in ["1049","1062","1084"]:
    sub=D[(D.prog==prog)&(D.kind=="control")]; N=PARENT[prog]
    for st in ["S1","S2","S3"]:
        k=int((sub.final==st).sum()); lo,hi=wilson(k,len(sub))
        lines.append(f"  {prog} {st}: {k}/{len(sub)} -> parent est {k/len(sub)*N:.0f} (95% {lo*N:.0f}-{hi*N:.0f}) of {N}")
open("work/muse_tidalstage/summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
