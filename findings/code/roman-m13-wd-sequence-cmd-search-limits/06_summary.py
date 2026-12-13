import os
for k in ["OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"]: os.environ[k]="1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT="."; OUT=ROOT+"/work/muse_m13wd/results"; FIG=ROOT+"/work/muse_m13wd/figs"; os.makedirs(FIG,exist_ok=True)
counts=pd.read_csv(OUT+"/counts_a1.csv"); tests=pd.read_csv(OUT+"/excess_tests_a1.csv"); scr=pd.read_csv(OUT+"/scramble_a1.csv")
pas=pd.read_parquet(OUT+"/passers_a1.parquet"); pix=pd.read_csv(OUT+"/pixel.csv"); inj=pd.read_csv(OUT+"/injection_model.csv")
st=pd.read_parquet(ROOT+"/work/m13/results/startable.parquet"); d1=st[(st.date==1)&st.qual].copy()
# A1 clean reconstruction for CMD plot
clean=d1[np.isfinite(d1.m_f062)&np.isfinite(d1.m_f106)&np.isfinite(d1.m_f213)&(d1.e_f062<0.15)&(d1.e_f106<0.15)&(d1.e_f213<0.15)].copy()
clean["C1"]=clean.m_f062-clean.m_f213; clean["C2"]=clean.m_f106-clean.m_f213
cl=clean[clean.r_arcmin<=8]
print("A1 clean cluster",len(cl),"all",len(clean))
# area proxy: occupied 1arcmin cells from d1 positions per zone
def occupied(df):
 x=np.floor((df.ra.values-250.4218)*np.cos(np.radians(36.4599))*60); y=np.floor((df.dec.values-36.4599)*60)
 return len(set(zip(x.astype(int),y.astype(int))))
areas={}
for lab,m in [("cluster",d1.r_arcmin<=8),("inter",(d1.r_arcmin>8)&(d1.r_arcmin<15)),("field",d1.r_arcmin>=15)]:
 areas[lab]=occupied(d1[m]); print("occupied 1arcmin cells",lab,areas[lab])
# CMD figure
fig,ax=plt.subplots(figsize=(7,8))
sub=cl[(cl.mag>=16)&(cl.mag<=26)&(cl.C1>=-3)&(cl.C1<=3)]
ax.plot(sub.C1,sub.mag,".",ms=0.7,color="0.65",alpha=0.45,rasterized=True,label="A1 clean, r<=8 arcmin")
ax.add_patch(plt.Rectangle((-2.20,23.0),1.85,1.5,fill=False,ec="red",lw=1.5,label="WD box tier A (C1 only shown)"))
ax.plot([-2.20,-0.35,-0.35,-2.20,-2.20],[24.5,24.5,26,26,24.5],color="red",lw=1.2)
pc2=pd.read_parquet(OUT+"/pc2_gaia_strict_a1.parquet"); pc2i=pc2[pc2.inbox]
ax.plot(pc2i.C1v,pc2i.mag,"o",ms=5,mfc="none",mec="blue",label="PC2 Gaia WD in box")
a3=pas[(pas.tier=="A")&(pas.major_zone=="cluster")]
ax.plot(a3.C1,a3.mag,"s",ms=8,mfc="none",mec="red",mew=1.6,label="tier A cluster passers (3)")
ax.set_xlim(-3,3); ax.set_ylim(26,16); ax.set_xlabel("F062-F213 (AB mag)"); ax.set_ylabel("F146 lc mag"); ax.legend(fontsize=8); ax.grid(alpha=0.3); ax.set_title("M13 WD CMD search (1055, A1 clean)",fontsize=11)
fig.tight_layout(); fig.savefig(FIG+"/cmd.png",dpi=110); plt.close(fig)
# counts figure
fig,ax=plt.subplots(figsize=(8,4.5))
tiers=["A","B"]; x=np.arange(len(tiers)); w=0.22
real=[int(((pas.major_zone=="cluster")&(pas.tier==t)).sum()) for t in tiers]
shp=[int(counts[(counts["sample"]=="shiftC1+0.7")&(counts.zone=="cluster")&(counts.tier==t)].nbox.iloc[0]) for t in tiers]
shm=[int(counts[(counts["sample"]=="shiftC1-0.7")&(counts.zone=="cluster")&(counts.tier==t)].nbox.iloc[0]) for t in tiers]
field=[int(((pas.major_zone=="field")&(pas.tier==t)).sum()) for t in tiers]
ax.bar(x-1.5*w,real,w,label="real cluster"); ax.bar(x-0.5*w,shp,w,label="shift +0.7"); ax.bar(x+0.5*w,shm,w,label="shift -0.7"); ax.bar(x+1.5*w,field,w,label="field zone (raw)")
for i,v in enumerate(real+shp+shm+field): pass
ax.set_xticks(x); ax.set_xticklabels(["Tier A 23-24.5","Tier B 24.5-26"]); ax.set_ylabel("box count"); ax.legend(fontsize=8); ax.grid(axis="y",alpha=0.3); ax.set_title("M13 WD box counts: real vs shifted vs field (A1)",fontsize=11)
fig.tight_layout(); fig.savefig(FIG+"/counts.png",dpi=110); plt.close(fig)
# summary text
lines=[]
def P(s): lines.append(s); print(s)
P("M13WD SUMMARY (A1 primary; v1 frozen-clean in select.out/counts.csv)")
P(f"A1 clean total {len(clean)} cluster(r<=8) {len(cl)}")
for t in ["A","B","C"]:
 r=int(((pas.major_zone=="cluster")&(pas.tier==t)).sum()); f=int(((pas.major_zone=="field")&(pas.tier==t)).sum()); i=int(((pas.major_zone=="inter")&(pas.tier==t)).sum())
 P(f"tier {t}: real cluster {r} inter {i} field(raw) {f}")
P(tests.to_string(index=False)); P("scramble A1\n"+scr.to_string(index=False)); P("counts A1\n"+counts.to_string(index=False))
P(f"occupied 1arcmin cells (area proxy): {areas}")
for t in ["A","B"]:
 cln=int(((clean.r_arcmin<=8)&(((clean.mag>=23)&(clean.mag<24.5)) if t=="A" else ((clean.mag>=24.5)&(clean.mag<26)))) .sum())
 fln=int(((clean.r_arcmin>=15)&(((clean.mag>=23)&(clean.mag<24.5)) if t=="A" else ((clean.mag>=24.5)&(clean.mag<26)))) .sum())
 fb=int(((pas.major_zone=="field")&(pas.tier==t)).sum()); rb=int(((pas.major_zone=="cluster")&(pas.tier==t)).sum())
 exp_clean=fb*cln/fln if fln else np.nan; exp_area=fb*areas["cluster"]/areas["field"] if areas["field"] else np.nan
 P(f"tier {t} field-scaled expected: per-clean {exp_clean:.2f} (field clean {fln}, cluster clean {cln}); per-area {exp_area:.2f} (areas {areas[chr(99)+chr(108)+chr(117)+chr(115)+chr(116)+chr(101)+chr(114)]}/{areas[chr(102)+chr(105)+chr(101)+chr(108)+chr(100)]}); real {rb}")
P("radial A1 clean/box by rzone x tier:")
for rz in ["r0-2","r2-5","r5-8","r8-15","r15+"]:
 for t in ["A","B","C"]:
  row=counts[(counts["sample"]=="real")&(counts.zone==rz)&(counts.tier==t)]
  if len(row): P(f" {rz} tier {t}: clean {int(row.nclean.iloc[0])} box {int(row.nbox.iloc[0])}")
P("pixel sample:\n"+pix[["role","ra","dec","mag","det","sid","status","growth","growth_comp_med","centroid_off_pix","peak_off_pix","second_peak_frac","latent_frac","pix_pass"]].to_string(index=False))
P(f"pixel pass {int(pix.pix_pass.fillna(False).sum())}/{len(pix)} by role: "+str(pix.groupby(chr(114)+chr(111)+chr(108)+chr(101)).pix_pass.sum().to_dict()))
P("injection model (catalogue level): recovery_cluster at m146=23.5/24.0: ")
for T in [6000,8000,10000,12000]:
 s=inj[(inj[chr(84)]==T)&(inj.m146.isin([23.5,24.0,24.5]))]; P(f" T{T}: "+str([(float(r.m146),round(float(r.recovery_cluster),3)) for r in s.itertuples()]))
open(OUT+"/summary.txt","w").write("\n".join(lines)+"\n")
print("SUMMARY_DONE")
