import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Step-zero aggregates ONLY (RULES.md frozen 2026-12-13T23:32Z before this ran;
# no Gaia matching, no orphan list): 1007 F146 catalogue inventory, sibling
# detection cache status, Gaia cache sizes/ranges, DR4 cone-centre coverage
# of the mosaic footprint box, dedupe-source existence.
import json, numpy as np, pandas as pd
import pyarrow.parquet as pq
OUT="work/muse_1007orphan"; os.makedirs(OUT, exist_ok=True)
res={}
keys=[]
for line in open("data/index/keys.tsv"):
    k=line.split("\t")[0]; p=k.split("/")
    if len(p)>=5 and p[2]=="1007" and p[3]=="L4" and "_wfi" in p[4] and p[4].endswith("_f146_cat.parquet"):
        keys.append(k)
res["n_f146_det_cats"]=len(keys)
res["n_f146_exposures"]=len(set(k.split("/")[-1].split("_wfi")[0] for k in keys))
res["det1007_sibling_done"]=os.path.exists("work/muse_1007pmroman/det_1007.done")
if res["det1007_sibling_done"]:
    pf=pq.ParquetFile("work/muse_1007pmroman/det_1007.parquet")
    res["det1007_sibling_rows"]=int(pf.metadata.num_rows)
res["own_det1007_exists"]=os.path.exists(f"{OUT}/det_1007.parquet")
for name,path in [("dr4","work/muse_kepgaia4new/gaia/gaia4_1087.csv"),("dr3","work/pm/kepler1087/gaia_all.parquet")]:
    try:
        if path.endswith(".csv"):
            pf_rows=sum(1 for _ in open(path))-1; res[name+"_rows_raw"]=int(pf_rows)
            d=pd.read_csv(path,usecols=["ra","dec"])
        else:
            pf=pq.ParquetFile(path); res[name+"_rows_raw"]=int(pf.metadata.num_rows)
            d=pq.read_table(path,columns=["ra","dec"]).to_pandas()
        box=d[(d.ra>=293.5)&(d.ra<=295.3)&(d.dec>=45.8)&(d.dec<=47.0)]
        res[name+"_in_box_293.5-295.3_45.8-47.0"]=int(len(box))
        res[name+"_ra_range"]=[float(d.ra.min()),float(d.ra.max())]
        res[name+"_dec_range"]=[float(d.dec.min()),float(d.dec.max())]
        del d,box
    except Exception as e:
        res[name+"_error"]=repr(e)[:200]
# DR4 cone-centre coverage of the 1007 mosaic footprint box (grid, aggregates only)
try:
    C=pd.read_csv("work/pm/kepler1087/cones.csv")
    res["n_dr4_cones"]=int(len(C)); res["cone_radius_deg"]=float(C.radius.max())
    gx,gy=np.meshgrid(np.linspace(293.90,294.80,37),np.linspace(46.20,46.60,17))
    dra=(gx.ravel()-C.ra.values[:,None])*np.cos(np.radians(46.4)); ddec=gy.ravel()[None,:]-C.dec.values[:,None]
    dmin=np.sqrt((dra**2+ddec**2).min(axis=0))
    res["footprint_grid_max_dist_to_cone_centre_deg"]=float(dmin.max())
    res["footprint_grid_frac_within_0.49deg"]=float((dmin<=0.49).mean())
except Exception as e:
    res["cones_error"]=repr(e)[:200]
for p in ["work/pm/kepler1087/products/kepler_candidates.csv","work/muse_keppmroman/passers_gaia.csv",
          "work/muse_keporphanx/unknown_objects.csv","work/muse_1007pmroman/passers_gaia.csv",
          "work/muse_1007varnative/points_parts","code/skydex/match.py"]:
    res["exists::"+p]=bool(os.path.exists(p))
json.dump(res,open(f"{OUT}/stepzero.json","w"),indent=2)
print(json.dumps(res,indent=2))
