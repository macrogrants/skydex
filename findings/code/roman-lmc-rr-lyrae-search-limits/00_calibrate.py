import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import numpy as np, pandas as pd
ROOT="."
om=pd.read_csv(f"{ROOT}/work/lmc/results/ogle_match.csv")
om=om[(om.date==1)&(om.cls=="rrlyr")].copy()
print("OGLE RRL dateB on searched (c1 subset below):", len(om), om.c1.sum())
print(om.groupby("subtype").agg(n=("ogle_id","size"), mag_med=("mag","median"), mag_p2=("mag",lambda s:s.quantile(.02)), mag_p98=("mag",lambda s:s.quantile(.98)), mag_min=("mag","min"), mag_max=("mag","max"), Pmed=("period","median"), Pmin=("period","min"), Pmax=("period","max"), ampI_med=("amp_I","median")).round(3).to_string())
print("\nmag percentiles all:", {q:round(float(om.mag.quantile(q)),3) for q in [0,.01,.02,.05,.5,.95,.98,.99,1]})
print("period percentiles by subtype")
for st,g in om.groupby("subtype"):
    print(st, len(g), {q:round(float(g.period.quantile(q)),4) for q in [0,.05,.5,.95,1]})
col=pd.read_parquet(f"{ROOT}/work/lmcvar/colors.parquet", columns=["det","sid","m_f062","m_f106","m_f158"])
col["col62_158"]=col.m_f062-col.m_f158; col["col62_106"]=col.m_f062-col.m_f106
m=om.merge(col,on=["det","sid"],how="left")
print("\nwith colour:", m.col62_158.notna().sum(), "/", len(m))
for st,g in m.groupby("subtype"):
    gg=g[g.col62_158.notna()]
    print(st, len(gg), "F062-F158", {q:round(float(gg.col62_158.quantile(q)),3) for q in [0,.02,.05,.5,.95,.98,1]}, "F062-F106 med", round(float(gg.col62_106.median()),3) if len(gg) else None)
print("\nall colour percentiles:", {q:round(float(m.col62_158.quantile(q)),3) for q in [0,.01,.02,.05,.5,.95,.98,.99,1]})
# HB box counts in searched dateB stars (sample definition, not survivors)
stars=[]
for det_i in range(1,19):
    d=pd.read_parquet(f"{ROOT}/work/lmcvar/s1/wfi{det_i:02d}_d1_stars.parquet", columns=["det","sid","mag","searched"])
    stars.append(d[d.searched])
stars=pd.concat(stars)
sm=stars.merge(col,on=["det","sid"],how="left")
sm["col"]=sm.m_f062-sm.m_f158
print("\nsearched dateB:", len(sm), "with colour:", sm.col.notna().sum())
for name,mask in [
 ("lmcvarHB 19.3-20.2,-0.80..0.20",(sm.mag>=19.3)&(sm.mag<=20.2)&(sm.col>=-0.80)&(sm.col<=0.20)),
 ("wideHB 19.0-20.6,-0.90..0.30",(sm.mag>=19.0)&(sm.mag<=20.6)&(sm.col>=-0.90)&(sm.col<=0.30)),
 ("wideHB+noColourMagOnly",(sm.mag>=19.0)&(sm.mag<=20.6)),
]:
    print(name, int(mask.sum()))
# slow variables columns/counts by mag
try:
    sv=pd.read_parquet(f"{ROOT}/work/lmcvar/sel/slow_variables.parquet")
    print("\nslow_variables columns:", list(sv.columns))
    print("slow n=",len(sv))
    if "mag" in sv: print(sv.mag.describe().round(2).to_string())
    # overlap with wide HB box by det/sid if present
    if "det" in sv and "sid" in columns if False else ("det" in sv.columns and "sid" in sv.columns):
        mm=sv.merge(sm[["det","sid","mag","col"]],on=["det","sid"],how="left",suffixes=("","_sm"))
        hb=(mm.mag_sm>=19.0)&(mm.mag_sm<=20.6)&(mm.col>=-0.90)&(mm.col<=0.30)
        print("slow in wideHB:", int(hb.fillna(False).sum()), " slow in magbox only:", int(((mm.mag_sm>=19.0)&(mm.mag_sm<=20.6)).sum()))
except Exception as e:
    print("slow err",repr(e))
# lmcvar catalogue RRL overlap with OGLE
cat=pd.read_parquet(f"{ROOT}/work/lmcvar/sel/catalogue_periodic.parquet", columns=["det","sid","cls","Ph","p2p","mag"])
print("\nlmcvar catalogue cls counts:\n", cat.cls.value_counts().to_string())
print("RRL Ph describe:\n", cat[cat.cls=="RRL"].Ph.describe().round(3).to_string() if (cat.cls=="RRL").any() else "none")
