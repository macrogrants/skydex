import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
W="work/muse_gaiavars"; R=W+"/raw"
OUT=W+"/results"; os.makedirs(OUT,exist_ok=True)
summ=pd.read_csv(R+"/vari_summary.csv")
srclog=[]
def load(name):
    p=R+"/"+name+".csv"
    try: return pd.read_csv(p)
    except Exception as e: print(name,"loadfail",e); return pd.DataFrame()
cls=load("vari_classifier_result"); rr=load("vari_rrlyrae"); cep=load("vari_cepheid"); ecl=load("vari_eclipsing_binary"); st=load("vari_short_timescale"); mso=load("vari_ms_oscillator")
g=summ.copy()
if len(cls): g=g.merge(cls,on="source_id",how="left")
per={}; psrc={}
def addper(df,fn,lab):
    if not len(df): return
    for _,r in df.iterrows():
        sid=int(r.source_id)
        try: v=fn(r)
        except Exception: v=np.nan
        if sid not in per and np.isfinite(v) and v>0: per[sid]=v; psrc[sid]=lab
addper(rr, lambda r: r.pf if np.isfinite(r.pf) else r.p1_o, "rrlyrae")
addper(cep, lambda r: r.pf if np.isfinite(r.pf) else r.p1_o, "cepheid")
addper(ecl, lambda r: 1.0/r.frequency if r.frequency>0 else np.nan, "eclipsing")
addper(st, lambda r: 1.0/r.frequency if r.frequency>0 else np.nan, "short_timescale")
addper(mso, lambda r: 1.0/r.frequency1 if r.frequency1>0 else np.nan, "ms_oscillator")
g["period_d"]=g.source_id.map(lambda x: per.get(int(x),np.nan))
g["period_src"]=g.source_id.map(lambda x: psrc.get(int(x),"missing"))
g=g.drop_duplicates(subset=["source_id"]).copy()
print(f"D_cone vari_summary rows={len(g)} period-known={np.isfinite(g.period_d).sum()} classifier-present={g.best_class_name.notna().sum() if chr(98)+chr(101)+chr(115)+chr(116)+chr(95)+chr(99)+chr(108)+chr(97)+chr(115)+chr(115)+chr(95)+chr(110)+chr(97)+chr(109)+chr(101) in g else 0}")
# wdvar/ucdvar overlap audit (coordinates only)
audit=[]
for lab,path in [("wdvar","work/muse_wdvar/results/targets.csv"),("ucdvar","work/muse_ucdvar/results/targets.csv")]:
    try:
        t=pd.read_csv(path); dra=(t.ra.values-264.094)*np.cos(np.deg2rad(73.103)); ddec=t.dec.values-73.103; sep=np.hypot(dra,ddec)
        audit.append(f"{lab} n={len(t)} within1degPFAC={int((sep<1.0).sum())} minsep_deg={sep.min():.3f}")
    except Exception as e: audit.append(f"{lab} FAILED {e!r}")
open(OUT+"/wd_ucd_audit.txt","w").write("\n".join(audit)+"\n"); print("\n".join(audit))
# PM propagation to 2026.75
fac=10.75; cosd=np.cos(np.deg2rad(73.103))
g["ra26"]=g.ra + (g.pmra*fac/3.6e6)/cosd; g["dec26"]=g.dec + g.pmdec*fac/3.6e6
g["pm_ok"]=np.isfinite(g.pmra)&np.isfinite(g.pmdec)&np.isfinite(g.ra)&np.isfinite(g.dec)
print(f"pm_ok={g.pm_ok.sum()}/{len(g)}")
def xy(ra,dec): return np.column_stack([np.asarray(ra)*cosd*3600.0, np.asarray(dec)*3600.0])
def match_to(df_ra,df_dec,tra,tdec,rad=0.3):
    tree=cKDTree(xy(tra,tdec)); d,idx=tree.query(xy(df_ra,df_dec),k=1); return d,idx
sample=pd.read_csv("work/muse_deepvar/results/sample.csv")
ls=pd.read_csv("work/muse_deepvar/results/ls_all.csv")
rng=pd.read_csv("work/muse_deepvar/results/range_stats.csv")
ok=g[g.pm_ok].copy()
d,idx=match_to(ok.ra26.values,ok.dec26.values,sample.ra.values,sample.dec.values)
ok["sep_sample"]=d; ok["sample_idx"]=np.where(d<0.3,idx,-1); ok["rid"]=np.where(d<0.3,sample.rid.values[idx],np.nan)
ok["roman_f158_ab"]=np.where(d<0.3, 31.4-2.5*np.log10(sample.f_f158.values[idx]), np.nan)
lsd=ls.set_index("rid"); rngd=rng.set_index("rid")
ok["searched"]=ok.rid.map(lambda r: (r in lsd.index) if np.isfinite(r) else False)
for c in ["P_best","power","fap_baluev","amp","amp_sig","phase_cov","screen_pass"]:
    ok["roman_"+c]=ok.rid.map(lambda r,c=c: lsd.loc[r,c] if np.isfinite(r) and r in lsd.index else np.nan)
ok["roman_p95p5"]=ok.rid.map(lambda r: rngd.loc[r,"p95p5"] if np.isfinite(r) and r in rngd.index else np.nan)
# master match (ra/dec/rid plus cut columns if present)
import pyarrow.parquet as pq
pf=pq.ParquetFile("work/ucd/p1084_p00/master.parquet"); names=[f.name for f in pf.schema_arrow]
want=[c for c in ["rid","ra","dec","f_f158","nn","ext_f158","nrow_f087","nrow_f106","nrow_f129","nrow_f158","nrow_f184"] if c in names]
master=pq.read_table("work/ucd/p1084_p00/master.parquet",columns=want).to_pandas()
print(f"master rows={len(master)} cols={want} ra {master.ra.min():.4f} {master.ra.max():.4f} dec {master.dec.min():.4f} {master.dec.max():.4f}")
dm,idxm=match_to(ok.ra26.values,ok.dec26.values,master.ra.values,master.dec.values)
ok["sep_master"]=dm; ok["in_master"]=dm<0.3; ok["master_rid"]=np.where(dm<0.3,master.rid.values[idxm],np.nan)
if "f_f158" in master: ok["master_f158_ab"]=np.where(dm<0.3,31.4-2.5*np.log10(master.f_f158.values[idxm]),np.nan)
else: ok["master_f158_ab"]=np.nan
# decompose in-master-not-sample
def reason(r):
    if np.isfinite(r.rid): return "in_sample"
    if not r.in_master: return "not_in_master"
    ab=r.master_f158_ab
    if np.isfinite(ab) and (ab<17.0 or ab>22.0): return "master_f158_outside_17_22"
    return "master_other_cuts"
ok["decomp"]=ok.apply(reason,axis=1)
# tiers reused
def period_ok(row):
    if not (np.isfinite(row.period_d) and np.isfinite(row.roman_P_best) and np.isfinite(row.roman_power) and np.isfinite(row.roman_amp)): return False
    ratio=row.roman_P_best/row.period_d
    return bool((0.97<=ratio<=1.03 or 0.485<=ratio<=0.515 or 1.94<=ratio<=2.06) and row.roman_power>=0.30 and row.roman_amp>=0.05)
ok["R_screen"]=ok.roman_screen_pass==1
ok["R_amp"]=ok.roman_amp>=0.15
ok["R_period"]=ok.apply(period_ok,axis=1)
ok["dup_rid"]=ok.duplicated(subset=["rid"],keep=False)&ok.rid.notna()
ok.to_csv(OUT+"/matched.csv",index=False)
print(f"D_sample matched={int(np.isfinite(ok.rid).sum())} searched={int(ok.searched.sum())} period-known matched={int((np.isfinite(ok.rid)&np.isfinite(ok.period_d)).sum())}")
print(f"D_sample tiers screen={int(ok.R_screen.sum())} amp={int((ok.R_amp==True).sum())} period={int(ok.R_period.sum())}")
print(ok.decomp.value_counts(dropna=False).to_dict())
print("sep_sample matched percentiles", np.percentile(ok.loc[np.isfinite(ok.rid),"sep_sample"].values,[0,50,90,100]) if np.isfinite(ok.rid).any() else "none")
# shifted controls (+10 arcsec RA, +10 Dec) on propagated positions
rows=[]
for lab,shift_ra,shift_dec in [("shift_ra10",10.0,0.0),("shift_dec10",0.0,10.0)]:
    ra_s=ok.ra26.values + shift_ra/3600.0/cosd; dec_s=ok.dec26.values + shift_dec/3600.0
    ds,ixs=match_to(ra_s,dec_s,sample.ra.values,sample.dec.values)
    mm=ds<0.3; rids=np.where(mm,sample.rid.values[ixs],np.nan)
    scr=np.array([lsd.loc[r,"screen_pass"] if np.isfinite(r) and r in lsd.index else np.nan for r in rids])
    amp=np.array([lsd.loc[r,"amp"] if np.isfinite(r) and r in lsd.index else np.nan for r in rids])
    pb=np.array([lsd.loc[r,"P_best"] if np.isfinite(r) and r in lsd.index else np.nan for r in rids])
    pw=np.array([lsd.loc[r,"power"] if np.isfinite(r) and r in lsd.index else np.nan for r in rids])
    okp=np.zeros(len(ok),dtype=bool)
    for i in range(len(ok)):
        if mm[i] and np.isfinite(ok.period_d.values[i]) and np.isfinite(pb[i]):
            ratio=pb[i]/ok.period_d.values[i]
            okp[i]=bool((0.97<=ratio<=1.03 or 0.485<=ratio<=0.515 or 1.94<=ratio<=2.06) and pw[i]>=0.30 and amp[i]>=0.05)
    rows.append(dict(control=lab,n_gaia=len(ok),n_matched=int(mm.sum()),screen=int(np.nansum(scr==1)),amp15=int(np.nansum(amp>=0.15)),period=int(okp.sum()),period_known_matched=int((mm&np.isfinite(ok.period_d.values)).sum())))
    print(rows[-1])
pd.DataFrame(rows).to_csv(OUT+"/shifted_controls.csv",index=False)
# all-sample baselines
print(f"ALLSAMPLE searched={len(ls)} screen={int(ls.screen_pass.sum())} amp15={int((ls.amp>=0.15).sum())} power30={int((ls.power>=0.30).sum())}")
open(OUT+"/match_summary.txt","w").write(f"D_cone={len(ok)} (pm_ok subset; pm missing excluded={len(g)-len(ok)})\nD_sample={int(np.isfinite(ok.rid).sum())} D_searched={int(ok.searched.sum())}\nperiod-known in cone={int(np.isfinite(ok.period_d).sum())} period-known in sample={int((np.isfinite(ok.rid)&np.isfinite(ok.period_d)).sum())}\ndecomp={ok.decomp.value_counts(dropna=False).to_dict()}\nALLSAMPLE searched={len(ls)} screen={int(ls.screen_pass.sum())} amp15={int((ls.amp>=0.15).sum())} power30={int((ls.power>=0.30).sum())}\n")
