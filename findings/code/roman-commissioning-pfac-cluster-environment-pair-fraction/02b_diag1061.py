import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, json
from scipy.spatial import cKDTree
# --- diagnostics on P21 deduped ---
G=pd.read_csv("work/muse_clusterpairs/galaxies_env_P21.csv")
pairs=pd.read_parquet("work/muse_clusterpairs/pairs_dedup_P21.parquet")
rows=[]
sid2env=dict(zip(G.sid,G.env)); sid2cl=dict(zip(G.sid,G.cluster_idx))
for e in ["CORE","NEAR","MID","FIELD"]:
    g=G[G.env==e]
    sel=pairs[(pairs.env_i==e)&(pairs.env_j==e)]
    rows.append(dict(env=e,Ngal=len(g),z_med=float(g.z_phot.median()),z_q25=float(g.z_phot.quantile(.25)),z_q75=float(g.z_phot.quantile(.75)),z_min=float(g.z_phot.min()),z_max=float(g.z_phot.max()),
        spatial_lt40_pairs=len(sel),spatial_per_gal=len(sel)/len(g),primary_pairs=int(sel.primary.sum()),
        spatial_1p5_20=int(((sel.theta>=1.5)&(sel.theta<=20)).sum())))
for ci in range(3):
    g=G[(G.env=="CORE")&(G.cluster_idx==ci)]
    sids=set(g.sid); sel=pairs[pairs.sid_i.isin(sids)&pairs.sid_j.isin(sids)]
    rows.append(dict(env=f"CORE_cl{ci}",Ngal=len(g),z_med=float(g.z_phot.median()) if len(g) else np.nan,z_q25=np.nan,z_q75=np.nan,z_min=float(g.z_phot.min()) if len(g) else np.nan,z_max=float(g.z_phot.max()) if len(g) else np.nan,
        spatial_lt40_pairs=len(sel),spatial_per_gal=len(sel)/len(g) if len(g) else np.nan,primary_pairs=int(sel.primary.sum()),spatial_1p5_20=int(((sel.theta>=1.5)&(sel.theta<=20)).sum())))
D=pd.DataFrame(rows); D.to_csv("work/muse_clusterpairs/diag_perenv.csv",index=False); print(D.to_string(index=False))
# full S density per env (all 54088)
P=pd.read_parquet("work/muse_photoz/sample_photoz.parquet",columns=["ra","dec"])
CL=pd.read_csv("work/muse_clusterpairs/clusters_used.csv")
dd=3600*np.hypot((P.ra.values[:,None]-CL.ra.values[None,:])*np.cos(np.radians(CL.dec.values[None,:])),P.dec.values[:,None]-CL.dec.values[None,:])
rcl=dd.min(axis=1)
for lab,m in [("CORE",rcl<180),("NEAR",(rcl>=180)&(rcl<600)),("MID",(rcl>=600)&(rcl<1800)),("FIELD",rcl>=1800)]:
    print("S density",lab,int(m.sum()))
# --- Secondary B: 1061 angular-only ---
S=pd.read_parquet("work/muse_clusters/cat/sample2_1061.parquet")
S=S[(S.m158>=19)&(S.m158<=23)].reset_index(drop=True)
ra=S.ra.values; dec=S.dec.values; ra0=float(np.median(ra)); dec0=float(np.median(dec))
X=(ra-ra0)*np.cos(np.radians(dec0))*3600; Y=(dec-dec0)*3600
tree=cKDTree(np.c_[X,Y]); pp=np.array(sorted(tree.query_pairs(45.0)))
th=3600*np.hypot((ra[pp[:,0]]-ra[pp[:,1]])*np.cos(np.radians(dec[pp[:,1]])),dec[pp[:,0]]-dec[pp[:,1]])
m=(th>=1.5)&(th<=20); pp=pp[m]; th=th[m]
def sep_c(raa,decc,cra,cdec): return 3600*np.hypot((raa-cra)*np.cos(np.radians(cdec)),decc-cdec)
rcl=sep_c(ra,dec,52.7347,-52.4720)
core=rcl<600; field=rcl>780
def cnt(mask):
    s=set(np.where(mask)[0].tolist()); c=sum(1 for a in range(len(pp)) if pp[a,0] in s and pp[a,1] in s); return int(mask.sum()),c
out={}
for lab,mask in [("CORE_r600",core),("FIELD_gt780",field)]:
    n,c=cnt(mask); out[lab]=dict(Ngal=n,pairs_1p5_20=c,pairs_per_gal=c/n if n else np.nan,pairs_err=np.sqrt(c)/n if n else np.nan)
    print(lab,out[lab])
for dx,dy in [(3600.,0.),(-3600.,0.),(0.,3600.),(0.,-3600.)]:
    ora=52.7347+dx/(np.cos(np.radians(-52.4720))*3600); odec=-52.4720+dy/3600
    ddc=sep_c(np.array([ora]),np.array([odec]),52.7347,-52.4720)[0]
    dd=sep_c(ra,dec,ora,odec); mask=dd<600; n,c=cnt(mask)
    out[f"off_{dx:.0f}_{dy:.0f}"]=dict(dist_to_centre=float(ddc),Ngal=n,pairs_1p5_20=c,pairs_per_gal=c/n if n else np.nan)
    print(out[f"off_{dx:.0f}_{dy:.0f}"])
json.dump(out,open("work/muse_clusterpairs/secondary1061.json","w"),indent=1)
