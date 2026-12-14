import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, pathlib, json
from scipy.spatial import cKDTree
OUT=pathlib.Path("work/muse_gaiadr4eclipticxp")
SRC=pathlib.Path("work/muse_gaiadr4ecliptic/gaia")
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
def match(roman,gaia,epoch_year,shift_ra_as=0.0,shift_dec_as=0.0):
    dmed=epoch_year-gaia.ref_epoch.values.astype(float)
    ra_p=gaia.ra.values+(np.nan_to_num(gaia.pmra.values)*dmed/3.6e6)/np.cos(np.radians(gaia.dec.values))
    dec_p=gaia.dec.values+np.nan_to_num(gaia.pmdec.values)*dmed/3.6e6
    tree=cKDTree(sph(ra_p,dec_p))
    qra=roman.ra.values+shift_ra_as/3600.0/np.cos(np.radians(roman.dec.values))
    qdec=roman.dec.values+shift_dec_as/3600.0
    dist,idx=tree.query(sph(qra,qdec),k=1,workers=1); sep0=dist*206265.0
    gg=gaia.iloc[idx].reset_index(drop=True)
    dt_s=epoch_year-gg.ref_epoch.values.astype(float)
    gra=gg.ra.values+(np.nan_to_num(gg.pmra.values)*dt_s/3.6e6)/np.cos(np.radians(gg.dec.values))
    gdec=gg.dec.values+np.nan_to_num(gg.pmdec.values)*dt_s/3.6e6
    sep=np.hypot((gra-qra)*np.cos(np.radians(qdec)),gdec-qdec)*3600.0
    sep=np.where(np.isfinite(sep),sep,sep0)
    hit=(sep0<5.0)&(sep<2.0)
    return hit,sep,gg
GCOLS=["phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","parallax","parallax_error","pmra","pmdec","ref_epoch","ruwe"]
if __name__=="__main__":
    roman_all=pd.read_parquet(OUT/"roman_bright_ecliptic.parquet")
    meta=pd.read_csv("work/muse_gaiadr4ecliptic/roman_sample_meta.csv")
    fmap=json.load(open(OUT/"gaia_union_counts.json"))["filemap"]
    print("roman sample",len(roman_all),"fields",roman_all.field.nunique(),flush=True)
    # --- planted test on first field (s1020_p00), before trusted counts
    first=str(meta.field.iloc[0]); ep0=float(roman_all[roman_all.field==first].epoch_year.iloc[0])
    r_first=roman_all[roman_all.field==first].head(20).reset_index(drop=True)
    g_first=pd.read_csv(SRC/fmap[first],dtype={"source_id":str})
    tmpl=g_first.iloc[0].copy()
    syn=[]
    for i,r in enumerate(r_first.itertuples()):
        row=tmpl.copy(); dt=ep0-2017.5
        row["source_id"]=str(9000000000000000001+i)
        row["ra"]=r.ra-(10.0*dt/3.6e6)/np.cos(np.radians(r.dec)); row["dec"]=r.dec-(-5.0*dt/3.6e6)
        row["pmra"]=10.0; row["pmdec"]=-5.0; row["ref_epoch"]=2017.5
        syn.append(row)
    g_syn=pd.concat([g_first,pd.DataFrame(syn)],ignore_index=True)
    hit,sep,gg=match(r_first,g_syn,ep0)
    rec_ids=gg.loc[hit,"source_id"].astype(str).tolist()
    planted=pd.DataFrame(dict(roman_rid=r_first.rid.values,expected=[str(9000000000000000001+i) for i in range(20)],
        recovered=hit,sep_arcsec=np.where(hit,sep,np.nan),matched_id=np.where(hit,gg.source_id.astype(str).values,"")))
    planted.to_csv(OUT/"planted_test.csv",index=False)
    nrec=int(((planted.matched_id==planted.expected)).sum())
    print(f"PLANTED {first}: recovered {nrec}/20",flush=True)
    if nrec<20:
        print("PLANTED FAIL - stopping before candidate counts",flush=True); raise SystemExit(2)
    # --- main matching per field
    real_frames=[]; ctrl_ids={"shift_ra60":set(),"shift_dec_60":set()}; real_ids=set()
    for field in meta.field.astype(str):
        roman=roman_all[roman_all.field==field].reset_index(drop=True)
        if len(roman)==0: print(field,"empty sample skip",flush=True); continue
        gaia=pd.read_csv(SRC/fmap[field],dtype={"source_id":str})
        ep=float(roman.epoch_year.iloc[0])
        hit,sep,gg=match(roman,gaia,ep)
        r=roman.copy()
        r["gaia_sep"]=np.where(hit,sep,np.nan)
        r["gaia_source_id"]=np.where(hit,gg.source_id.values,"")
        r["gaia_ra_prop"]=np.where(hit,gg.ra.values+(np.nan_to_num(gg.pmra.values)*(ep-gg.ref_epoch.values.astype(float))/3.6e6)/np.cos(np.radians(gg.dec.values)),np.nan)
        r["gaia_dec_prop"]=np.where(hit,gg.dec.values+np.nan_to_num(gg.pmdec.values)*(ep-gg.ref_epoch.values.astype(float))/3.6e6,np.nan)
        for c in GCOLS: r[f"gaia_{c}"]=np.where(hit,gg[c].values,np.nan)
        real_frames.append(r)
        ids=set(gg.loc[hit,"source_id"].astype(str)); real_ids|=ids
        print(f"{field} ep {ep:.3f} roman {len(roman)} gaia {len(gaia)} matched {int(hit.sum())} unique {len(ids)}",flush=True)
        for label,(dra,ddec) in [("shift_ra60",(60,0)),("shift_dec_60",(0,-60))]:
            h2,_,g2=match(roman,gaia,ep,dra,ddec)
            ctrl_ids[label]|=set(g2.loc[h2,"source_id"].astype(str))
            print(f"  {label}: matched {int(h2.sum())}",flush=True)
    M=pd.concat(real_frames,ignore_index=True)
    M.to_parquet(OUT/"matched_real_ecliptic.parquet",index=False)
    (OUT/"matched_ids_ecliptic_real.txt").write_text("\n".join(sorted(real_ids)))
    for lab,s in ctrl_ids.items():
        (OUT/f"matched_ids_ecliptic_{lab}.txt").write_text("\n".join(sorted(s)))
    print("pooled matched rows",int((M.gaia_source_id.astype(str)!="").sum()),"unique real ids",len(real_ids),
          "ctrl ids",{k:len(v) for k,v in ctrl_ids.items()},flush=True)
    print("done")
