import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, pathlib, json
OUT=pathlib.Path("work/muse_bulgegaia4xp")
tiles=pd.read_csv("work/muse_gaiadr4bulgenew/tiles_dr4_final.csv")
ok=tiles[tiles.status=="ok"]
print("final tiles",len(tiles),"ok",len(ok),flush=True)
frames=[]; missing=[]
for tag in ok.tag:
    f=pathlib.Path(f"work/muse_gaiadr4bulgenew/gaia_dr4/{tag}.csv")
    if not f.exists(): missing.append(str(f)); continue
    d=pd.read_csv(f,dtype={"source_id":str})
    frames.append(d)
    if len(frames)%200==0: print(len(frames),"tiles",sum(len(x) for x in frames),flush=True)
G=pd.concat(frames,ignore_index=True); del frames
print("raw rows",len(G),"unique ids preclip",G.source_id.nunique(),"missing tile files",len(missing),flush=True)
G=G.drop_duplicates("source_id")
G=G[(G.ra>=264.2)&(G.ra<=269.6)&(G.dec>=-31.5)&(G.dec<=-26.7)].copy()
G["bp_rp"]=G.phot_bp_mean_mag-G.phot_rp_mean_mag
cols=["source_id","ra","dec","pmra","pmdec","parallax","parallax_error","ref_epoch","phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","bp_rp","ruwe"]
cols=[c for c in cols if c in G.columns]
G[cols].to_csv(OUT/"gaia_union.csv",index=False)
print("saved gaia_union rows",len(G),"cols",cols,flush=True)
print(G[["phot_g_mean_mag","bp_rp","parallax"]].describe().round(2).to_string(),flush=True)
json.dump(dict(tiles_ok=int(len(ok)),missing=len(missing),union=int(len(G))),open(OUT/"gaia_union_counts.json","w"),indent=1)
