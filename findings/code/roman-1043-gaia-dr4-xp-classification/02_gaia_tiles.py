import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import pathlib, json, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_gaiadr41043xp")
from gate import gate
gate("02_gaia_tiles")
from taplib import tapdf
OUT=pathlib.Path("work/muse_gaiadr41043xp"); TD=OUT/"gaia_tiles"; TD.mkdir(parents=True,exist_ok=True)
COLS="source_id,ra,dec,pmra,pmdec,parallax,parallax_error,ref_epoch,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,ruwe"
ras=[round(293.65+0.35*i,4) for i in range(5)]   # 293.65 .. 295.05 approx, clipped below by loop guard
ras=[r for r in ras if r<=295.01]
decs=[round(45.95+0.35*i,4) for i in range(3)]   # 45.95,46.30,46.65
tiles=[(r,d) for r in ras for d in decs]
print("tiles",len(tiles),tiles,flush=True)
status={}
for i,(r,d) in enumerate(tiles):
    f=TD/f"tile_{i:02d}_ra{r:.2f}_dec{d:.2f}.csv"; fm=TD/f"tile_{i:02d}.failed"
    if f.exists():
        status[str(i)]="cached"; print(f"tile {i} cached",flush=True); continue
    q=f"SELECT {COLS} FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r},{d},0.32))"
    df=tapdf(q,dtype={"source_id":str})
    if df is None:
        fm.write_text(q+"\n"); status[str(i)]="FAILED"; print(f"tile {i} FAILED (marker {fm})",flush=True); continue
    df.to_csv(f,index=False); status[str(i)]=f"ok rows={len(df)}"
    print(f"tile {i} ra={r} dec={d} rows={len(df)}",flush=True)
# union + clip
frames=[]
for i,(r,d) in enumerate(tiles):
    f=TD/f"tile_{i:02d}_ra{r:.2f}_dec{d:.2f}.csv"
    if f.exists(): frames.append(pd.read_csv(f,dtype={"source_id":str}))
u=pd.concat(frames,ignore_index=True).drop_duplicates("source_id")
clip=u[(u.ra>=293.60)&(u.ra<=295.05)&(u.dec>=45.80)&(u.dec<=46.82)].copy()
clip["bp_rp"]=clip.phot_bp_mean_mag-clip.phot_rp_mean_mag
clip.to_csv(OUT/"gaia_union.csv",index=False)
print("union unique all tiles",len(u),"clipped box",len(clip),flush=True)
print("tile status",json.dumps(status),flush=True)
json.dump(dict(tiles=status,union=int(len(u)),clipped=int(len(clip))),open(OUT/"gaia_union_counts.json","w"),indent=1)
print("done")
