import os
for k in ["OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"]: os.environ[k]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="."; OUT=ROOT+"/work/muse_m13wd/results"; os.makedirs(OUT,exist_ok=True)
RA0,DEC0=250.4218,36.4599
st=pd.read_parquet(ROOT+"/work/m13/results/startable.parquet")
print("startable",len(st))
d1=st[(st.date==1)&st.qual].copy(); print("date1 qual",len(d1))
def tier(m):
 return np.select([(m>=18)&(m<23),(m>=23)&(m<24.5),(m>=24.5)&(m<26)],["C","A","B"],"out")
def zone(r):
 return np.select([r<=2,(r>2)&(r<=5),(r>5)&(r<=8),(r>8)&(r<15),r>=15],["r0-2","r2-5","r5-8","r8-15","r15+"],"out")
d1["tier"]=tier(d1.mag.values); d1["rzone"]=zone(d1.r_arcmin.values)
d1["major_zone"]=np.where(d1.r_arcmin<=8,"cluster",np.where(d1.r_arcmin>=15,"field","inter"))
d1["C1"]=d1.m_f062-d1.m_f213; d1["C2"]=d1.m_f106-d1.m_f213
clean_mask=(np.isfinite(d1.m_f062)&np.isfinite(d1.m_f106)&np.isfinite(d1.m_f213)&np.isfinite(d1.mag)
 &(d1.e_f062<0.15)&(d1.e_f106<0.15)&(d1.e_f213<0.15))  # A1: is_ext/sat cuts dropped (recorded per passer)
clean=d1[clean_mask].copy(); print("CLEAN",len(clean))
print("clean by tier",clean.tier.value_counts().to_dict()); print("clean by major",clean.major_zone.value_counts().to_dict())
print("clean by rzone x tier\n",pd.crosstab(clean.rzone,clean.tier).to_string())
print("flag fractions clean: ref_iflag!=0",float((clean.ref_iflag!=0).mean()),"ref_pflag!=0",float((clean.ref_pflag!=0).mean()),"obp_frac median",float(clean.obp_frac.median()))
def inbox(df,c1lo=-2.20,c1hi=-0.35,c2lo=-1.60,c2hi=-0.35,shift1=0.0,shift2=0.0):
 return (df.C1>=c1lo+shift1)&(df.C1<=c1hi+shift1)&(df.C2>=c2lo+shift2)&(df.C2<=c2hi+shift2)
rows=[]
def count_table(df,label):
 out=[]
 for mz in ["cluster","inter","field"]:
  for t in ["A","B","C"]:
   s=df[(df.major_zone==mz)&(df.tier==t)]
   out.append(dict(sample=label,zone=mz,tier=t,nclean=len(s),nbox=int(inbox(s).sum())))
 for rz in ["r0-2","r2-5","r5-8","r8-15","r15+"]:
  for t in ["A","B","C"]:
   s=df[(df.rzone==rz)&(df.tier==t)]
   out.append(dict(sample=label,zone=rz,tier=t,nclean=len(s),nbox=int(inbox(s).sum())))
 return out
allrows=[]
allrows+=count_table(clean,"real")
for nm,s1,s2 in [("shiftC1+0.7",0.7,0),("shiftC1-0.7",-0.7,0),("shiftC1+1.4",1.4,0),("shiftC1+0.7C2+0.7",0.7,0.7)]:
 out=[]
 for mz in ["cluster","inter","field"]:
  for t in ["A","B","C"]:
   s=clean[(clean.major_zone==mz)&(clean.tier==t)]
   out.append(dict(sample=nm,zone=mz,tier=t,nclean=len(s),nbox=int(inbox(s,shift1=s1,shift2=s2).sum())))
 allrows+=out
counts=pd.DataFrame(allrows); counts.to_csv(OUT+"/counts_a1.csv",index=False); print(counts.to_string(index=False))
# scramble C1 within major_zone x tier, 20 perms seed 20261213
rng=np.random.default_rng(20261213); scr=[]
for mz in ["cluster","inter","field"]:
 for t in ["A","B","C"]:
  mask=(clean.major_zone==mz)&(clean.tier==t); idx=np.where(mask.values)[0]; c1=clean.C1.values[idx]; c2=clean.C2.values[idx]; ns=[]
  for i in range(20):
   p=rng.permutation(len(idx)); cc1=c1[p]
   ns.append(int(((cc1>=-2.20)&(cc1<=-0.35)&(c2>=-1.60)&(c2<=-0.35)).sum()))
  scr.append(dict(zone=mz,tier=t,scr_mean=float(np.mean(ns)),scr_std=float(np.std(ns)),scr_min=int(np.min(ns)),scr_max=int(np.max(ns)),n=len(idx)))
scr=pd.DataFrame(scr); scr.to_csv(OUT+"/scramble_a1.csv",index=False); print("SCRAMBLE\n",scr.to_string(index=False))
# extended gauge
extd=d1[(np.isfinite(d1.m_f062)&np.isfinite(d1.m_f106)&np.isfinite(d1.m_f213)&(d1.e_f062<0.15)&(d1.e_f106<0.15)&(d1.e_f213<0.15)&(d1.is_ext==True))].copy()
extd["tier"]=tier(extd.mag.values); extd["major_zone"]=np.where(extd.r_arcmin<=8,"cluster",np.where(extd.r_arcmin>=15,"field","inter"))
erows=[]
for mz in ["cluster","inter","field"]:
 for t in ["A","B","C"]:
  s=extd[(extd.major_zone==mz)&(extd.tier==t)]; erows.append(dict(zone=mz,tier=t,nextext=len(s),nbox_ext=int(inbox(s).sum())))
pd.DataFrame(erows).to_csv(OUT+"/extended_a1.csv",index=False); print("EXTENDED",erows)
# passers tier A/B cluster + all zones for reporting; save clean passers A/B/C all zones
pas=clean[inbox(clean)].copy(); pas.to_parquet(OUT+"/passers_a1.parquet")
print("PASSERS all tiers/zones",len(pas),pas.groupby(["major_zone","tier"]).size().to_dict())
print(pas.sort_values("mag")[["ra","dec","mag","C1","C2","tier","major_zone","r_arcmin","nn","pm_member"]].head(40).to_string(index=False))
# excess tests tier A/B cluster
def pois_sig(real,ctrl): return (real-ctrl)/np.sqrt(real+ctrl) if real+ctrl>0 else 0.0
tests=[]
for t in ["A","B"]:
 real=int(((pas.major_zone=="cluster")&(pas.tier==t)).sum())
 sh={}
 for nm in ["shiftC1+0.7","shiftC1-0.7"]:
  sh[nm]=int(counts[(counts["sample"]==nm)&(counts.zone=="cluster")&(counts.tier==t)].nbox.iloc[0])
 mc=np.mean(list(sh.values()))
 cl_clean=int(((clean.major_zone=="cluster")&(clean.tier==t)).sum()); fi_clean=int(((clean.major_zone=="field")&(clean.tier==t)).sum())
 fi_box=int(((pas.major_zone=="field")&(pas.tier==t)).sum())
 field_exp=fi_box*cl_clean/fi_clean if fi_clean else np.nan
 scr_mean=float(scr[(scr.zone=="cluster")&(scr.tier==t)].scr_mean.iloc[0])
 tests.append(dict(tier=t,real_cluster=real,shift_p07=sh["shiftC1+0.7"],shift_m07=sh["shiftC1-0.7"],shift_mean=mc,ratio_shift=real/mc if mc else np.nan,sig_shift=pois_sig(real,mc),field_box=fi_box,field_clean=fi_clean,cluster_clean=cl_clean,field_expected=field_exp,ratio_field=real/field_exp if field_exp else np.nan,sig_field=(real-field_exp)/np.sqrt(real+field_exp) if field_exp==field_exp else np.nan,scramble_mean=scr_mean))
tests=pd.DataFrame(tests); tests.to_csv(OUT+"/excess_tests_a1.csv",index=False); print("EXCESS\n",tests.to_string(index=False))
# PC1 SIMBAD
simb=pd.read_csv(ROOT+"/work/m13/ext/simbad_field_0p75deg.csv"); wd=simb[simb.otype.isin(["WD*","WD?"])].copy()
cosd=np.cos(np.radians(DEC0))
def tp(ra,dec): return np.c_[(ra-RA0)*cosd*3600,(dec-DEC0)*3600]
for lab,pool in [("d1qual",d1),("clean",clean)]:
 tree=cKDTree(tp(pool.ra.values,pool.dec.values)); dd,idx=tree.query(tp(wd.ra.values,wd.dec.values),k=1)
 wd[f"sep_{lab}"]=dd; wd[f"idx_{lab}"]=idx
wd["r_arcmin"]=np.hypot((wd.ra.values-RA0)*cosd,(wd.dec.values-DEC0))*60
wd["in_footprint_r25"]=wd.r_arcmin<25
# clean match colours/box
rec=[]
for i,r in wd.iterrows():
 row=dict(name=r.main_id,otype=r.otype,sp=r.sp_type,r_arcmin=r.r_arcmin,sep_d1qual=r.sep_d1qual,sep_clean=r.sep_clean,matched_clean=bool(r.sep_clean<0.5),matched_d1=bool(r.sep_d1qual<0.5))
 if r.sep_clean<0.5:
  srow=clean.iloc[int(r.idx_clean)]; row.update(ra=float(srow.ra),dec=float(srow.dec),mag=float(srow.mag),C1=float(srow.C1),C2=float(srow.C2),tier=srow.tier,major_zone=srow.major_zone,inbox=bool(inbox(clean.iloc[[int(r.idx_clean)]]).iloc[0]))
 rec.append(row)
# fix inbox for matched: recompute via clean index position
# (inbox above used single-row df - works)
rec=pd.DataFrame(rec); rec.to_csv(OUT+"/pc1_simbad_recovery_a1.csv",index=False); print("PC1\n",rec.to_string(index=False))
print("PC1 matched clean<0.5as",int((rec.sep_clean<0.5).sum()),"/",len(rec))
if "inbox" in rec: print("PC1 inbox among matched",int(rec.inbox.fillna(False).sum()))
# PC2 Gaia strict in startable gaia cols, pool d1
g=d1.copy(); plx=g.gaia_parallax; mg=g.gaia_phot_g_mean_mag+5*np.log10(np.where(plx>0,plx,np.nan)/1000)+5
strict=(plx>3)&(plx/g.gaia_parallax_error>5)&(g.gaia_phot_g_mean_mag<21)&(g.gaia_bp_rp<1.0)&(mg>9.5)
pc2=g[strict].copy(); pc2["MG"]=mg[strict]
print(f"PC2 strict Gaia WD in d1qual n={len(pc2)}")
if len(pc2):
 pc2["C1v"]=pc2.m_f062-pc2.m_f213; pc2["C2v"]=pc2.m_f106-pc2.m_f213
 pc2["inbox"]=(pc2.C1v>=-2.20)&(pc2.C1v<=-0.35)&(pc2.C2v>=-1.60)&(pc2.C2v<=-0.35)
 pc2["clean_err"]=(pc2.e_f062<0.15)&(pc2.e_f106<0.15)&(pc2.e_f213<0.15)&np.isfinite(pc2.m_f062)&np.isfinite(pc2.m_f106)&np.isfinite(pc2.m_f213)
 print("PC2 by tier inbox/cleanerr\n",pc2.groupby("tier")[["inbox","clean_err"]].sum().to_string())
 pc2.to_parquet(OUT+"/pc2_gaia_strict_a1.parquet")
print("SELECT_DONE")
