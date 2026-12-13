import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Read-only member-cluster inventory (RULES frozen): verified centres
(muse_clusters nearest_clg_all within 180 arcsec) and unverified pixel-
classified centres (pixel_classifications) inside reported excess regions.
No new supercluster claimed. usage: 05_inventory.py"""
import sys, json
sys.path.insert(0,"code/muse_superclusters")
import numpy as np, pandas as pd
from sclib import load_field, R_ARCMIN, SUFFIX
from scipy.spatial import cKDTree
verified=pd.read_csv("work/muse_clusters/results/nearest_clg_all.csv")
verified=verified[verified.nearest_ClG_arcsec<=180.0].copy()
verified["source"]="verified_matched_le180as"; verified["status"]=verified.nearest_name
unver=pd.read_csv("work/muse_clusters/results/pixel_classifications.csv")
unver=unver.rename(columns={"class_":"status"})[["ra","dec","prog","status"]]
unver["source"]="unverified_pixel_classified"; unver["nearest_ClG_arcsec"]=np.nan; unver["nearest_name"]=""
clusters=pd.concat([verified[["ra","dec","prog","source","status","nearest_ClG_arcsec","nearest_name"]],
                      unver[["ra","dec","prog","source","status","nearest_ClG_arcsec","nearest_name"]]],ignore_index=True)
rows=[]
for prog in ["1049","1062","1084"]:
    F=load_field(str(prog))
    cent=pd.read_csv(f"work/muse_superclusters/centres_{prog}{SUFFIX}.csv")
    summ=json.load(open(f"work/muse_superclusters/census_{prog}{SUFFIX}.json"))
    reg_ids={r["region_id"]:r for r in summ["full"]["regions"]}
    sub=cent[cent.region_full.isin(list(reg_ids.keys()))] if reg_ids else cent.iloc[:0]
    if len(sub):
        tree=cKDTree(sub[["x","y"]].values); regarr=sub.region_full.values
    else:
        tree=None; regarr=np.array([])
    cl=clusters[clusters.prog.astype(str)==str(prog)]
    for r in cl.itertuples(index=False):
        cxy=F["xy"](np.array([r[0]]),np.array([r[1]])) if False else None
        # F xy expects arrays; compute directly
        x=(r.ra-F["ra0"])*F["cosd"]*60.0; y=(r.dec-F["dec0"])*60.0
        if tree is not None:
            d,j=tree.query([x,y],k=1); inside=bool(d<=R_ARCMIN); rid=int(regarr[j]) if inside else 0
        else:
            d=np.nan; inside=False; rid=0
        rows.append(dict(prog=str(prog),ra=float(r.ra),dec=float(r.dec),source=r.source,status=r.status,
            nearest_ClG_arcsec=(None if pd.isna(r.nearest_ClG_arcsec) else float(r.nearest_ClG_arcsec)),
            nearest_name=r.nearest_name,inside_reported_region=inside,region_id=rid,
            dist_to_nearest_region_cell_arcmin=(None if tree is None else float(d))))
inv=pd.DataFrame(rows); inv.to_csv(f"work/muse_superclusters/cluster_inventory{SUFFIX}.csv",index=False)
regrows=[]
for prog in ["1049","1062","1084"]:
    summ=json.load(open(f"work/muse_superclusters/census_{prog}{SUFFIX}.json"))
    for r in summ["full"]["regions"]:
        s=inv[(inv.prog==str(prog))&(inv.region_id==r["region_id"])]
        ver=s[s.source=="verified_matched_le180as"]; unv=s[s.source=="unverified_pixel_classified"]
        regrows.append(dict(prog=str(prog),region_id=r["region_id"],centre_ra=r["centre_ra"],centre_dec=r["centre_dec"],
            n_cells=r["n_cells"],mean_ratio=r["mean_ratio"],max_ratio=r["max_ratio"],n_gal_union=r["n_gal_union"],
            n_verified_inside=int(len(ver)),verified_names="; ".join(ver.nearest_name.astype(str)),
            n_unverified_inside=int(len(unv)),unverified_classes="; ".join(unv.status.astype(str))))
rdf=pd.DataFrame(regrows); rdf.to_csv(f"work/muse_superclusters/region_inventory{SUFFIX}.csv",index=False)
with open(f"work/muse_superclusters/inventory_summary{SUFFIX}.txt","w") as f:
    f.write("verified centres total %d, unverified %d\n"%(len(verified),len(unver)))
    f.write(inv.groupby(["prog","source","inside_reported_region"]).size().to_string()+"\n")
    if len(rdf): f.write(rdf.to_string(index=False)+"\n")
    for r in inv[inv.inside_reported_region].itertuples(index=False):
        f.write("INSIDE %s %s ra=%.5f dec=%.5f status=%s dist=%.1f region=%s\n"%(r.prog,r.source,r.ra,r.dec,r.status,r.dist_to_nearest_region_cell_arcmin,r.region_id))
print(inv.groupby(["prog","source","inside_reported_region"]).size())
print(rdf.to_string(index=False) if len(rdf) else "no reported regions")
