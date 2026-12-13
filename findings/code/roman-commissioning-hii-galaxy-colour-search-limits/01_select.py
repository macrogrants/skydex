import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import json, numpy as np, pandas as pd
from scipy.spatial import cKDTree
EE=dict(f062=0.80,f087=0.79,f106=0.78,f129=0.71,f158=0.62,f184=0.52)
PIV=dict(f062=0.62,f087=0.87,f106=1.06,f129=1.29,f158=1.58,f184=1.84)
PROGS=["1062","1084"]
FILT={"1062":["f062","f087","f106","f129","f158","f184"],"1084":["f087","f106","f129","f158","f184"]}
INTERNAL={"1062":["f087","f106","f129","f158"],"1084":["f106","f129","f158"]}
ORDER={"1062":FILT["1062"],"1084":FILT["1084"]}
rng=np.random.default_rng(20261213)

def magerr(f,e,filt):
    fc=f/EE[filt]; ec=e/EE[filt]
    with np.errstate(divide="ignore",invalid="ignore"):
        m=31.4-2.5*np.log10(np.where(fc>0,fc,np.nan))
        me=np.where((fc>0)&(e>0),2.5/np.log(10)*ec/np.where(fc>0,fc,np.nan),np.nan)
        sn=np.where(e>0,f/np.where(e>0,e,1),np.nan)
    return m,me,sn

def compute(D,prog,flux_override=None):
    # flux_override dict filt->(f,e) arrays (shuffled); default from D
    C={}
    for filt in FILT[prog]:
        if flux_override is not None and filt in flux_override:
            f,e=flux_override[filt]
        else:
            f=D[f"f_{filt}"].to_numpy("f8"); e=D[f"e_{filt}"].to_numpy("f8")
        m,me,sn=magerr(f,e,filt); C[f"m_{filt}"]=m; C[f"me_{filt}"]=me; C[f"sn_{filt}"]=sn
    # excess internal
    ex={}; exs={}
    fl=FILT[prog]
    for filt in INTERNAL[prog]:
        i=fl.index(filt); a,b=fl[i-1],fl[i+1]
        w=(np.log(PIV[filt])-np.log(PIV[a]))/(np.log(PIV[b])-np.log(PIV[a]))
        interp=(1-w)*C[f"m_{a}"]+w*C[f"m_{b}"]
        var=(1-w)**2*C[f"me_{a}"]**2+w**2*C[f"me_{b}"]**2+C[f"me_{filt}"]**2
        ex[filt]=interp-C[f"m_{filt}"]; exs[filt]=np.sqrt(var)
    C["_ex"]=ex; C["_exs"]=exs
    return C

def kink_masks(C,prog,thr=0.20,mirror=False,blueedge=True):
    n=len(C["m_f158"]); internal=np.zeros(n,bool); band=np.array([""]*n,dtype=object)
    maxsig=np.full(n,np.nan)
    for filt in INTERNAL[prog]:
        ex=C["_ex"][filt]; es=C["_exs"][filt]
        if mirror:
            ok=(ex<=-thr)&(ex<=-3*es)&np.isfinite(ex)
        else:
            ok=(ex>=thr)&(ex>=3*es)&np.isfinite(ex)
        sig=np.where(es>0,np.abs(ex)/np.where(es>0,es,1),np.nan)
        better=ok&(np.isnan(maxsig)|(sig>maxsig))
        band[better]=filt; maxsig[better]=sig[better]; internal|=ok
    bedge=np.zeros(n,bool); bsig=np.full(n,np.nan)
    if blueedge and not mirror and thr==0.20:
        if prog=="1062":
            c=C["m_f062"]-C["m_f087"]; ce=np.sqrt(C["me_f062"]**2+C["me_f087"]**2); rev=C["m_f087"]-C["m_f106"]
            bedge=(c<=-0.25)&(c<=-3*ce)&(rev>=-0.10)&np.isfinite(c)
        else:
            c=C["m_f087"]-C["m_f106"]; ce=np.sqrt(C["me_f087"]**2+C["me_f106"]**2); rev=C["m_f106"]-C["m_f129"]
            bedge=(c<=-0.25)&(c<=-3*ce)&(rev>=-0.10)&np.isfinite(c)
        bsig=np.where(ce>0,np.abs(c)/np.where(ce>0,ce,1),np.nan)
        only=bedge&(band=="")
        band[only]="blueedge"; maxsig[only]=bsig[only]
    else:
        # for near-miss thr, blue edge thresholds scaled not applied here (internal only note); keep bedge False
        pass
    return internal|bedge, band, maxsig, internal, bedge

def shape_masks(D,cal):
    ext=D["ext_f158"].to_numpy("f8"); r50=D["r50_f158"].to_numpy("f8"); fwhm=D["fwhm_f158"].to_numpy("f8")
    r50m=cal["f158"]["r50"]; fwm=cal["f158"]["fwhm"]
    extended=(ext>=0.5)&(r50>=1.3*r50m)&(r50<=0.80)&(fwhm>=1.1*fwm)&(fwhm<=1.0)
    point=(ext<0.5)&(r50>=0.5*r50m)&(r50<=1.6*r50m)
    return extended,point

def base_masks(D,C,prog):
    n=len(D); h0=np.ones(n,bool)
    for f in FILT[prog]: h0&=np.isfinite(C[f"sn_{f}"])&(C[f"sn_{f}"]>=5)
    h0&=(C["sn_f158"]>=8)&(C["sn_f184"]>=8)
    h1=(C["m_f158"]>=19.0)&(C["m_f158"]<=25.5)&np.isfinite(C["m_f158"])
    rep=(D["ndet_f158"].to_numpy("f8")>=2)|(D["ndet_f184"].to_numpy("f8")>=2)
    h3=rep&(D["nn_arcsec"].to_numpy("f8")>=1.2)&(D["brightdist_arcsec"].to_numpy("f8")>5.0)
    return h0,h1,h3

def guard(C,shift=0.0):
    return ((C["m_f106"]-C["m_f184"]<=0.60+shift)&(C["m_f087"]-C["m_f184"]<=0.80+shift)&np.isfinite(C["m_f106"]))

def calib_for(D,prog):
    cal={}
    for filt in FILT[prog]:
        sn=D[f"sn_{filt}"].to_numpy("f8") if f"sn_{filt}" in D else D[f"f_{filt}"].to_numpy("f8")/D[f"e_{filt}"].to_numpy("f8")
        sel=(sn>=30)&(D[f"ext_{filt}"].to_numpy("f8")<0.5)
        cal[filt]=dict(r50=float(np.nanmedian(D[f"r50_{filt}"].to_numpy("f8")[sel])),fwhm=float(np.nanmedian(D[f"fwhm_{filt}"].to_numpy("f8")[sel])),n=int(sel.sum()))
    return cal

funnel=[]; cand_all=[]; calib_all={}; point_rows=[]; ctrl_rows=[]; pos_rows=[]
# bluecompact candidates for overlap flag
bc=None
try:
    bc=pd.read_csv("work/muse_bluecompact/candidates.csv",dtype={"prog":str})
except Exception as e:
    print("bluecompact candidates unavailable",e)
for prog in PROGS:
    fn=f"work/muse_bluecompact/sample_{prog}.parquet"
    print(prog,"loading",flush=True)
    D=pd.read_parquet(fn); n0=len(D)
    cal=calib_for(D,prog); calib_all[prog]=cal; print(prog,"calib",cal,flush=True)
    C=compute(D,prog); extm,ptm=shape_masks(D,cal); h0,h1,h3=base_masks(D,C,prog); g=guard(C)
    kink,band,maxsig,internal,bedge=kink_masks(C,prog)
    steps=[("H0_detect_all",h0),("H1_mag19_25p5",h0&h1),("H2_shape_primary",h0&h1&extm),("H3_repeat_nn_bright",h0&h1&extm&h3),("H4_guard",h0&h1&extm&h3&g),("H5_kink",h0&h1&extm&h3&g&kink)]
    for nm,mk in steps: funnel.append(dict(prog=prog,control="real_primary",step=nm,n=int(mk.sum()),n0=n0))
    final=steps[-1][1]
    # H5 subtypes at final
    funnel.append(dict(prog=prog,control="real_primary_H5a_internal",step="final",n=int((final&internal).sum()),n0=n0))
    funnel.append(dict(prog=prog,control="real_primary_H5b_blueedge_only",step="final",n=int((final&bedge&~internal).sum()),n0=n0))
    # shifted guard C1
    gs=guard(C,0.50); fin_s=h0&h1&extm&h3&gs&kink
    ctrl_rows.append(dict(prog=prog,control="C1_shifted_guard+0.5",n=int(fin_s.sum())))
    funnel.append(dict(prog=prog,control="C1_shifted_guard",step="final",n=int(fin_s.sum()),n0=n0))
    # absorption mirror C2
    kinkm,_,_,_,_=kink_masks(C,prog,mirror=True,blueedge=False)
    fin_m=h0&h1&extm&h3&g&kinkm
    ctrl_rows.append(dict(prog=prog,control="C2_absorption_excess<=-0.20",n=int(fin_m.sum())))
    funnel.append(dict(prog=prog,control="C2_absorption",step="final",n=int(fin_m.sum()),n0=n0))
    # near miss 0.15 internal only (blueedge unchanged would need separate; stated)
    kink15,_,_,_,_=kink_masks(C,prog,thr=0.15)
    fin15=h0&h1&extm&h3&g&kink15
    ctrl_rows.append(dict(prog=prog,control="nearmiss_excess0.15_internal_only",n=int(fin15.sum())))
    # point tier
    fin_pt=h0&h1&ptm&h3&g&kink
    funnel.append(dict(prog=prog,control="real_point_tier",step="final",n=int(fin_pt.sum()),n0=n0))
    bins=[(19,21),(21,22),(22,23),(23,24),(24,25.5)]
    m158=C["m_f158"]
    for lo,hi in bins:
        inbin=(m158>=lo)&(m158<hi)
        point_rows.append(dict(prog=prog,mag_lo=lo,mag_hi=hi,n_point_H5=int((fin_pt&inbin).sum()),n_primary_H5=int((final&inbin).sum()),n_H0H1H3_pointshape=int((h0&h1&ptm&h3&inbin).sum()),n_H0H1H3_extshape=int((h0&h1&extm&h3&inbin).sum())))
    # candidates table
    idx=np.where(final)[0]
    sub=D.iloc[idx].copy(); sub["prog"]=prog; sub["kink_band"]=band[idx]; sub["kink_sig"]=maxsig[idx]
    sub["is_internal"]=internal[idx]; sub["is_blueedge"]=bedge[idx]
    for filt in FILT[prog]:
        sub[f"m_{filt}"]=C[f"m_{filt}"][idx]; sub[f"me_{filt}"]=C[f"me_{filt}"][idx]; sub[f"sn_{filt}"]=C[f"sn_{filt}"][idx]; sub[f"ex_{filt}"]=C["_ex"][filt][idx] if filt in C["_ex"] else np.nan
    sub["c106_184"]=C["m_f106"][idx]-C["m_f184"][idx]; sub["c087_184"]=C["m_f087"][idx]-C["m_f184"][idx]
    # bluecompact overlap
    sub["bluecompact_overlap_1p5as"]=False
    if bc is not None and len(bc):
        b=bc[bc.prog.astype(str)==prog]
        if len(b):
            pts=np.c_[b.ra.to_numpy()*np.cos(np.deg2rad(b.dec.to_numpy())),b.dec.to_numpy()]*3600
            q=np.c_[sub.ra.to_numpy()*np.cos(np.deg2rad(sub.dec.to_numpy())),sub.dec.to_numpy()]*3600
            d,_=cKDTree(pts).query(q,k=1); sub["bluecompact_overlap_1p5as"]=d<=1.5
    cand_all.append(sub)
    print(prog,"real final",int(final.sum()),"point",int(fin_pt.sum()),"shifted",int(fin_s.sum()),"mirror",int(fin_m.sum()),"nearmiss",int(fin15.sum()),flush=True)
    # C3 shuffle x10
    cells=D["cell"].to_numpy(); uniq=np.unique(cells)
    # pool indices per cell: sn158>=8 and all non158 finite (original fluxes)
    pool_base=np.isfinite(C["sn_f158"])&(C["sn_f158"]>=8)
    orig={f:(D[f"f_{f}"].to_numpy("f8"),D[f"e_{f}"].to_numpy("f8")) for f in FILT[prog]}
    for f in FILT[prog]:
        if f!="f158": pool_base&=np.isfinite(orig[f][0])&(orig[f][1]>0)
    cell_idx={c:np.where(cells==c)[0] for c in uniq}
    sh_counts=[]
    for it in range(10):
        ov={}
        for filt in FILT[prog]:
            if filt=="f158": continue
            farr=np.empty(n0); earr=np.empty(n0)
            for c,ii in cell_idx.items():
                pi=ii[pool_base[ii]]
                if len(pi)<2:
                    farr[ii]=orig[filt][0][ii]; earr[ii]=orig[filt][1][ii]; continue
                src=rng.choice(pi,size=len(pi),replace=False) if False else rng.permutation(pi)
                # assign permuted fluxes to pool positions; non-pool keep own (they fail base anyway mostly)
                farr[ii]=orig[filt][0][ii]; earr[ii]=orig[filt][1][ii]
                farr[pi]=orig[filt][0][src]; earr[pi]=orig[filt][1][src]
            ov[filt]=(farr,earr)
        Cs=compute(D,prog,flux_override=ov)
        h0s,h1s,h3s=base_masks(D,Cs,prog)  # h1 uses f158 unchanged; h3 shape/ndet original
        ks,_,_,_,_=kink_masks(Cs,prog)
        fins=h0s&h1s&extm&h3s&guard(Cs)&ks
        sh_counts.append(int(fins.sum())); print(prog,"shuffle",it,sh_counts[-1],flush=True)
    ctrl_rows.append(dict(prog=prog,control="C3_shuffle_x10_mean",n=float(np.mean(sh_counts)),sd=float(np.std(sh_counts,ddof=1)) if len(sh_counts)>1 else 0.0,detail=";".join(map(str,sh_counts))))
    # positive control PR726 only for 1084
    if prog=="1084":
        try:
            P=pd.read_csv("work/muse_grism/final_passers_table.csv")
            P=P[P.verdict=="pass"].reset_index(drop=True)
            pts=np.c_[D.ra.to_numpy()*np.cos(np.deg2rad(D.dec.to_numpy())),D.dec.to_numpy()]*3600
            tree=cKDTree(pts)
            for _,r in P.iterrows():
                q=np.array([r.ra*np.cos(np.deg2rad(r.dec)),r.dec])*3600
                d,j=tree.query(q,k=1)
                rec=dict(cid=r.cid,ra=r.ra,dec=r.dec,sep_arcsec=float(d),in_sample=bool(d<=1.5))
                if d<=1.5:
                    filtlist=FILT[prog]
                    rec["all_filters_finite"]=bool(all(np.isfinite(C[f"m_{f}"][j]) for f in filtlist))
                    rec["H0"]=bool(h0[j]); rec["H1"]=bool(h1[j]); rec["H2_primary"]=bool(extm[j]); rec["H2_point"]=bool(ptm[j]); rec["H3"]=bool(h3[j]); rec["H4"]=bool(g[j])
                    kk,bb,ss,ii2,be2=kink_masks({k:(v[j:j+1] if isinstance(v,np.ndarray) else {kk2:vv[j:j+1] for kk2,vv in v.items()}) for k,v in C.items()},prog) if False else (None,None,None,None,None)
                    # direct scalar eval
                    gx=float(C["m_f106"][j]-C["m_f184"][j]); rec["c106_184"]=gx
                    exv={}
                    for filt in INTERNAL[prog]:
                        exv[filt]=float(C["_ex"][filt][j]); rec[f"ex_{filt}"]=exv[filt]
                    kink_scalar=bool(kink[j])
                    rec["H5_kink"]=kink_scalar; rec["kink_band"]=str(band[j])
                    rec["colour_only_H4H5"]=bool(g[j] and kink_scalar)
                    rec["all_H0_H5_primary"]=bool(h0[j] and h1[j] and extm[j] and h3[j] and g[j] and kink_scalar)
                    rec["m_f158"]=float(C["m_f158"][j])
                    for filt in filtlist: rec[f"m_{filt}"]=float(C[f"m_{filt}"][j])
                pos_rows.append(rec)
            print("PR726 matched",sum(x["in_sample"] for x in pos_rows),"of",len(pos_rows),flush=True)
        except Exception as e:
            print("PR726 control failed",repr(e),flush=True)
    del D,C

pd.DataFrame(funnel).to_csv("work/muse_hiigal/funnel.csv",index=False)
if cand_all:
    CA=pd.concat(cand_all,ignore_index=True); CA.to_csv("work/muse_hiigal/candidates.csv",index=False)
    print("candidates total",len(CA))
else:
    CA=pd.DataFrame(); CA.to_csv("work/muse_hiigal/candidates.csv",index=False)
pd.DataFrame(point_rows).to_csv("work/muse_hiigal/point_tier_per_mag.csv",index=False)
pd.DataFrame(ctrl_rows).to_csv("work/muse_hiigal/controls.csv",index=False)
pd.DataFrame(pos_rows).to_csv("work/muse_hiigal/positive_control_pr726.csv",index=False)
json.dump(calib_all,open("work/muse_hiigal/calib.json","w"),indent=2)
print(open("work/muse_hiigal/controls.csv").read())
print(open("work/muse_hiigal/point_tier_per_mag.csv").read())
