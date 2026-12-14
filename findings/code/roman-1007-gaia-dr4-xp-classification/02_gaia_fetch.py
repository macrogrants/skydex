import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import pandas as pd, pathlib, json
sys.path.insert(0,"code/muse_gaiadr41007xp")
import taplib
OUT=pathlib.Path("work/muse_gaiadr41007xp"); OUT.mkdir(parents=True,exist_ok=True)
COLS="source_id,ra,dec,ref_epoch,pmra,pmdec,parallax,parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,ruwe,phot_variable_flag"
BOX=(293.55,295.30,45.80,46.90); RAMID=294.425; DECMID=46.35
subs=[(BOX[0],RAMID,BOX[2],DECMID),(RAMID,BOX[1],BOX[2],DECMID),(BOX[0],RAMID,DECMID,BOX[3]),(RAMID,BOX[1],DECMID,BOX[3])]
CACHE="work/muse_kepgaia4new/gaia/gaia4_1087.csv"
cache_df=None
provenance=[]
frames=[]
for i,(x0,x1,y0,y1) in enumerate(subs):
    f=OUT/f"gaia_box_chunk{i}.csv"
    if f.exists():
        d=pd.read_csv(f,dtype={"source_id":str}); print(f"chunk{i} cached {len(d)}",flush=True); provenance.append(f"chunk{i}:preexisting"); frames.append(d); continue
    adql=(f"SELECT {COLS} FROM gaiadr4.gaia_source WHERE ra BETWEEN {x0} AND {x1} "
          f"AND dec BETWEEN {y0} AND {y1}")
    (OUT/f"gaia_box_chunk{i}.adql.txt").write_text(adql+"\n")
    txt=taplib.tap(adql,tries=2)
    if txt is not None:
        import io
        try: d=pd.read_csv(io.StringIO(txt),dtype={"source_id":str})
        except Exception as e: d=None; print(f"chunk{i} parse err {e}",flush=True)
    else: d=None
    if d is None:
        # Amendment A2 fallback: read-only cached DR4 cone survey (same TAP family), filtered to this sub-box
        if cache_df is None:
            cache_df=pd.read_csv(CACHE,dtype={"source_id":str})
            print(f"A2 cache loaded {len(cache_df)} rows from {CACHE}",flush=True)
        d=cache_df[(cache_df.ra>=x0)&(cache_df.ra<=x1)&(cache_df.dec>=y0)&(cache_df.dec<=y1)].copy()
        for c in ["bp_rp","phot_variable_flag"]:
            if c not in d: d[c]=pd.NA
        d=d[["source_id","ra","dec","ref_epoch","pmra","pmdec","parallax","parallax_error","phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","bp_rp","ruwe","phot_variable_flag"]]
        provenance.append(f"chunk{i}:A2cache_kepgaia4new")
        print(f"chunk{i} A2-cache fallback {len(d)} rows",flush=True)
    else:
        provenance.append(f"chunk{i}:ESA_TAP")
    d.to_csv(f,index=False); print(f"chunk{i} done {len(d)}",flush=True); frames.append(d)
g=pd.concat(frames,ignore_index=True).drop_duplicates("source_id")
g=g[(g.ra>=BOX[0])&(g.ra<=BOX[1])&(g.dec>=BOX[2])&(g.dec<=BOX[3])]
if "bp_rp" not in g or g.bp_rp.isna().all():
    g["bp_rp"]=g.phot_bp_mean_mag-g.phot_rp_mean_mag
else:
    bad=~g.bp_rp.notna(); g.loc[bad,"bp_rp"]=(g.phot_bp_mean_mag-g.phot_rp_mean_mag)[bad]
g.to_csv(OUT/"gaia_union.csv",index=False)
json.dump(dict(box=list(BOX),union=int(len(g)),provenance=provenance),open(OUT/"gaia_union_counts.json","w"),indent=1)
print("union",len(g),provenance,flush=True); print("done")
