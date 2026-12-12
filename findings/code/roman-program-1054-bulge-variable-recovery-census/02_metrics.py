import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Frozen flags, binned recovery fractions, shifted-position controls.
RULES frozen 2026-12-12T20:34Z. Inputs: matched_*.csv from 01_catalogues.py.
Usage: 02_metrics.py"""
import glob, json, numpy as np, pandas as pd
from scipy.spatial import cKDTree
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); WORK=os.path.join(ROOT,"work/muse_bulgecross")
C0=np.cos(np.radians(-29.4))

def wilson(k,n,z=1.959964):
    if n==0: return (np.nan,np.nan,np.nan)
    p=k/n; den=1+z*z/n; c=(p+z*z/(2*n))/den; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return p,max(0,c-h),min(1,c+h)

def add_flags(d):
    d=d.copy()
    # te_sel may be bool/str
    sel=d.te_sel.values
    d["M_within"]=d.match_varindex.values & (pd.to_numeric(d.roman_vchi2,errors="coerce").values>THR99)
    d["M_within999"]=d.match_varindex.values & (pd.to_numeric(d.roman_vchi2,errors="coerce").values>THR999)
    d["M_cross"]=d.match_twoepoch.values & (np.abs(pd.to_numeric(d.te_dm_aper04,errors="coerce").values)>=0.25) & (np.abs(pd.to_numeric(d.te_z,errors="coerce").values)>=5)
    d["M_cross_sel"]=d.match_twoepoch.values & pd.Series(sel).astype(str).str.lower().isin(["true","1","1.0"]).values
    d["recovered_any"]=d.M_within|d.M_cross
    d["r5"]=d.match_varindex.values & (pd.to_numeric(d.roman_vrange,errors="coerce").values>0.05)
    return d

def summ(d, groupcol, denom="matched"):
    rows=[]
    for g,sub in d.groupby(groupcol,dropna=False):
        if denom=="matched": den=sub[sub.match_either]
        elif denom=="foot": den=sub[sub.in_foot]
        elif denom=="varindex": den=sub[sub.match_varindex]
        elif denom=="twoepoch": den=sub[sub.match_twoepoch]
        n=len(den); k=int(den.recovered_any.sum()) if n else 0
        p,lo,hi=wilson(k,n)
        rows.append(dict(group=str(g),catalogue=sub.catalogue.iloc[0],denom=denom,n=int(n),n_recovered=k,
            frac=p,lo95=lo,hi95=hi,
            frac_within=float(den.M_within.mean()) if n else np.nan,
            frac_cross=float(den.M_cross.mean()) if n else np.nan,
            frac_within999=float(den.M_within999.mean()) if n else np.nan,
            frac_cross_sel=float(den.M_cross_sel.mean()) if n else np.nan))
    return pd.DataFrame(rows)

def period_bin(p):
    if not np.isfinite(p): return "(missing)"
    if p<0.1: return "<0.1"
    if p<0.5: return "0.1-0.5"
    if p<1: return "0.5-1"
    if p<5: return "1-5"
    if p<30: return "5-30"
    if p<100: return "30-100"
    return ">=100"
def amp_bin(a):
    if not np.isfinite(a): return "(missing)"
    if a<0.1: return "<0.1"
    if a<0.3: return "0.1-0.3"
    if a<1: return "0.3-1"
    return ">=1"
def mag_bin(m,edges):
    if not np.isfinite(m): return "(missing)"
    for i in range(len(edges)-1):
        if edges[i]<=m<edges[i+1]: return f"{edges[i]:g}-{edges[i+1]:g}"
    return ">=%g"%edges[-1]

base=json.load(open(os.path.join(WORK,"baselines.json")))
THR99=base["thr99"]; THR999=base["thr999"]
def main():
    lines=[]
    def P(s): print(s,flush=True); lines.append(str(s))
    P("T99=%.2f T999=%.2f all-star M_cross frac=%.5f sel frac=%.5f"%(THR99,THR999,base["frac_te_E1"],base["frac_te_sel"]))
    tables={}
    allsumm=[]
    for fn,cat in [("matched_VSX.csv","VSX"),("matched_VIVACE.csv","VIVACE"),("matched_OGLE_OCVS.csv","OGLE-OCVS")]:
        d=add_flags(pd.read_csv(os.path.join(WORK,fn),low_memory=False))
        d.to_csv(os.path.join(WORK,fn.replace("matched_","flagged_")),index=False)
        tables[cat]=d
        P(f"\n{cat}: rows={len(d)} in_foot={int(d.in_foot.sum())} matched_either={int(d.match_either.sum())} match_varindex={int(d.match_varindex.sum())} match_twoepoch={int(d.match_twoepoch.sum())}")
        for den_name,den in [("matched_either",d[d.match_either]),("in_foot",d[d.in_foot]),
                             ("match_varindex",d[d.match_varindex]),("match_twoepoch",d[d.match_twoepoch])]:
            if len(den):
                P(f"  denom={den_name} n={len(den)} recovered_any={int(den.recovered_any.sum())} frac={den.recovered_any.mean():.4f} "
                  f"within={den.M_within.mean():.4f} within999={den.M_within999.mean():.4f} cross={den.M_cross.mean():.4f} cross_sel={den.M_cross_sel.mean():.4f} r5={den.r5.mean():.4f}")
        foot=d[d.in_foot]
        P(f"  in_foot decomposition: unmatched={int((~foot.match_either).sum())} matched_not_flagged={int((foot.match_either&~foot.recovered_any).sum())} recovered={int(foot.recovered_any.sum())}")
        sep=d.sep_varindex_arcsec.dropna()
        if len(sep): P(f"  varindex match separations arcsec pct [50,90,99,max]= {[round(float(np.percentile(sep,x)),3) for x in (50,90,99)]}, {float(sep.max()):.3f}")
    # binned tables (matched denominator unless stated)
    V=tables["VSX"]; VV=tables["VIVACE"]; OC=tables["OGLE-OCVS"]
    V["period_bin"]=V.Period.map(period_bin); V["amp_bin"]=V.amp.map(amp_bin)
    V["catmag_bin"]=V.cat_mag.map(lambda m: mag_bin(m,[ -99,16,18,20,99]) if np.isfinite(m) else "(missing)")
    V["romanmag_bin"]=pd.to_numeric(V.roman_mag,errors="coerce").map(lambda m: mag_bin(m,[-99,16,17,18,19,21]))
    VV["period_bin"]=VV.Period.map(period_bin)
    out=[]
    def add(df,gc,denom,label):
        t=summ(df,gc,denom); t["table"]=label; out.append(t); return t
    add(V,"cls","matched","VSX_by_class_matched"); add(V,"cls","foot","VSX_by_class_foot")
    add(V,"period_bin","matched","VSX_by_period_matched"); add(V,"period_bin","foot","VSX_by_period_foot")
    add(V,"amp_bin","matched","VSX_by_amp_matched"); add(V,"catmag_bin","matched","VSX_by_catmag_matched")
    add(V,"romanmag_bin","matched","VSX_by_romanmag_matched")
    add(VV,"cls","matched","VIVACE_by_class_matched"); add(VV,"period_bin","matched","VIVACE_by_period_matched")
    add(VV,"cls","foot","VIVACE_by_class_foot")
    add(OC,"cls","matched","OCVS_by_class_matched"); add(OC,"cls","foot","OCVS_by_class_foot")
    T=pd.concat(out,ignore_index=True)
    T.to_csv(os.path.join(WORK,"recovery_tables.csv"),index=False)
    for lab in T.table.unique():
        t=T[T.table==lab].sort_values("n",ascending=False)
        P(f"\n[{lab}]"); P(t.round(4).to_string(index=False))
    for cat,d in [("VSX",V),("VIVACE",VV)]:
        q=d[d.match_varindex & (d.Period<1.0)]
        fw=float(q.M_within.mean()) if len(q) else float(chr(110)+chr(97)+chr(110))
        fw9=float(q.M_within999.mean()) if len(q) else fw
        P("earlier-slice ("+cat+" P<1d, varindex-matched): n="+str(len(q))+" M_within frac=%.4f T999 frac=%.4f"%(fw,fw9))
    # shifted controls
    usecols=["ra","dec","vchi2"]
    S=pd.concat([pd.read_csv(f,usecols=usecols) for f in sorted(glob.glob(os.path.join(ROOT,"work/bulge/varindex/f?_n2_wfi??.csv")))],ignore_index=True)
    S=S[np.isfinite(S.ra)&np.isfinite(S.dec)].reset_index(drop=True)
    TT=pd.read_parquet(os.path.join(ROOT,"work/bulge/twoepoch/selected_all.parquet"),columns=["ra","dec","dm_aper04","z","sel"])
    tS=cKDTree(np.c_[S.ra.values*C0,S.dec.values]*3600); tT=cKDTree(np.c_[TT.ra.values*C0,TT.dec.values]*3600)
    offs=json.load(open(os.path.join(WORK,"match_offsets.json")))
    srows=[]
    for cat,d in tables.items():
        o=offs[cat]; ora,ode=o["ora_deg"],o["ode_deg"]
        for lab,dra,ddec in [("+10as_RA",10/3600/C0,0),("+10as_Dec",0,10/3600)]:
            ra=d.ra.values+ora+dra; dec=d.dec.values+ode+ddec
            dv,jv=tS.query(np.c_[ra*C0,dec]*3600,distance_upper_bound=0.2); mv=np.isfinite(dv)
            dt,jt=tT.query(np.c_[ra*C0,dec]*3600,distance_upper_bound=0.25); mt=np.isfinite(dt)
            wflag=float((S.vchi2.values[np.clip(jv,0,len(S)-1)][mv]>THR99).mean()) if mv.sum() else np.nan
            cflag=0
            if mt.sum():
                sub=TT.iloc[jt[mt]]; cflag=float(((sub.dm_aper04.abs()>=0.25)&(sub.z.abs()>=5)).mean())
            srows.append(dict(catalogue=cat,shift=lab,n_cat=len(d),n_match_varindex=int(mv.sum()),frac_within_at_T99=wflag,
                              n_match_twoepoch=int(mt.sum()),frac_cross=cflag))
            P(f"shift {cat} {lab}: varindex matches={int(mv.sum())} within-flag frac={wflag:.4f} twoepoch matches={int(mt.sum())} cross-flag frac={cflag:.5f}")
    pd.DataFrame(srows).to_csv(os.path.join(WORK,"shifted_controls.csv"),index=False)
    # LPV control diagnostics
    d=V; sel=d[d.Name.astype(str).str.contains("253773",na=False)]
    for _,r in sel.iterrows():
        dv,jv=tS.query(np.c_[r.ra*C0,r.dec]*3600,k=1)
        dt,jt=tT.query(np.c_[r.ra*C0,r.dec]*3600,k=1)
        P("LPV-253773 diagnostics: cat_max="+str(r.cat_mag)+" band="+str(r.cat_mag_band)+" P_d="+str(r.Period)+" amp="+str(r.amp)+" nearest_varindex_sep_as=%.2f nearest_twoepoch_sep_as=%.2f"%(float(dv),float(dt)))
    # figures
    fig,axes=plt.subplots(1,3,figsize=(11,3.4))
    for ax,lab,xlab in [(axes[0],"VSX_by_period_matched","VSX period (d)"),(axes[1],"VSX_by_amp_matched","VSX amplitude (mag)"),(axes[2],"VSX_by_romanmag_matched","Roman F146 mag")]:
        t=T[T.table==lab]
        order={"<0.1":0,"0.1-0.5":1,"0.5-1":2,"1-5":3,"5-30":4,"30-100":5,">=100":6,"(missing)":7,
               "0.1-0.3":1,"0.3-1":2,">=1":3,"16-17":1,"17-18":2,"18-19":3,"19-21":4,"-99-16":0}
        t=t.assign(o=t.group.map(lambda g: order.get(str(g),8))).sort_values("o")
        x=np.arange(len(t)); y=t.frac.values
        ax.errorbar(x,y,yerr=[y-t.lo95.values,t.hi95.values-y],fmt="o-",color="#1f4e79",ecolor="#888888",capsize=3)
        ax.set_xticks(x); ax.set_xticklabels(t.group,rotation=40,ha="right",fontsize=7)
        ax.set_xlabel(xlab,fontsize=8); ax.set_ylim(-0.03,1.03); ax.grid(alpha=0.3)
        ax.set_title(lab,fontsize=9)
    axes[0].set_ylabel("recovered fraction (matched denom.)")
    fig.suptitle("Program 1054 recovery census (VSX, frozen flags)",fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(WORK,"recovery_vs_period_amp_mag.png"),dpi=130); plt.close(fig)
    fig2,ax=plt.subplots(figsize=(8,3.6))
    t=T[T.table=="VSX_by_class_matched"].sort_values("n",ascending=False).head(18)
    y=np.arange(len(t))[::-1]
    ax.errorbar(t.frac,y,xerr=[t.frac-t.lo95,t.hi95-t.frac],fmt="o",color="#1f4e79",ecolor="#888888",capsize=3)
    ax.set_yticks(y); ax.set_yticklabels(t.group,fontsize=8); ax.set_xlabel("recovered fraction (VSX matched denominator)"); ax.set_xlim(-0.03,1.03); ax.grid(alpha=0.3,axis="x")
    ax.set_title("Recovery by VSX class (n>= largest 18 classes)",fontsize=10)
    fig2.tight_layout(); fig2.savefig(os.path.join(WORK,"recovery_by_class.png"),dpi=130); plt.close(fig2)
    open(os.path.join(WORK,"summary02.txt"),"w").write("\n".join(lines)+"\n")
    print("WROTE summary02.txt")

if __name__=="__main__":
    main()
