import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
"""Catalogue-only sample selection per RULES_2026-12-12.md. No pixel profiles are measured here.
Reads cached cell inventories (read-only), fetches L4 coadd catalogues for candidate cells in frozen order,
accepts cells with >=1 bright star in the central region, until 2 cells per program+filter or 40 scanned.
Outputs selected_cells.csv, bright_stars.csv, controls.csv, selection_log.txt in work/muse_ghostcensus/."""
import io, sys, json
import numpy as np, pandas as pd, requests, pyarrow.parquet as pq
OUT="work/muse_ghostcensus"; B="https://stpubdata.s3.amazonaws.com/"; UA={"User-Agent":"python-requests"}
PIX=0.055
PROGS=[(1049,["f062","f158"],"work/dwarfgal/cells/cells_new_1049.csv"),(1062,["f062","f158"],"work/dwarfgal/cells/cells_new_1062.csv"),(1084,["f087","f158"],"work/lens/cells_1084.csv")]
S=requests.Session(); S.headers.update(UA)
def fetch_cat(key):
    ck=key.replace("/L3/","/L4/").replace("_coadd.asdf","_cat.parquet")
    for t in range(5):
        try:
            r=S.get(B+ck,timeout=120)
            if r.status_code==200: return pq.read_table(io.BytesIO(r.content)).to_pandas(), ck
            if r.status_code==404: return None, ck
        except Exception: pass
    return None, ck
def ab(flux): return 31.4-2.5*np.log10(np.maximum(np.asarray(flux,dtype=float),1e-30))
rng=np.random.default_rng(20261212)
sel_rows=[]; star_rows=[]; ctrl_rows=[]; log=[]
for prog,filters,inv in PROGS:
    C=pd.read_csv(inv,dtype={"visit":str})
    C["visit"]=C["visit"].astype(str)
    for filt in filters:
        c=C[C.filt==filt].sort_values(["visit","cell"]).reset_index(drop=True)
        accepted=0; scanned=0
        for _,r in c.iterrows():
            if accepted>=2 or scanned>=40: break
            scanned+=1
            d,ck=fetch_cat(r.key)
            if d is None or len(d)==0:
                log.append(f"{prog} {filt} {r.cell} visit={r.visit} cat=MISSING scanned={scanned}"); continue
            d=d.copy()
            for col in ("x_centroid","y_centroid","psf_flux"):
                if col not in d: d[col]=np.nan
            d["ab"]=ab(d.psf_flux.values)
            bright=d[(d.ab<17.0)&(d.x_centroid>=1100)&(d.x_centroid<=3900)&(d.y_centroid>=1100)&(d.y_centroid<=3900)].copy()
            if "det_significance" in d: bright=bright[bright.det_significance>=20]
            if "is_extended" in d: bright=bright[bright.is_extended==False]
            if "nn_distance" in d: bright=bright[bright.nn_distance>=3]
            log.append(f"{prog} {filt} {r.cell} visit={r.visit} scanned={scanned} rows={len(d)} bright_in_box={len(bright)} minAB={np.nanmin(d.ab) if len(d) else np.nan:.2f}")
            if len(bright)==0: continue
            accepted+=1
            cell_id=f"{prog}_{filt}_{r.cell}_{r.visit}"
            sel_rows.append(dict(prog=prog,filt=filt,visit=r.visit,cell=r.cell,key=r.key,catkey=ck,members=r.get("members",""),nmem=r.get("nmem",np.nan),size=r.get("size",np.nan),cell_id=cell_id))
            xy=d[["x_centroid","y_centroid"]].dropna().values
            abv=d.ab.values
            for _,s in bright.iterrows():
                star_rows.append(dict(cell_id=cell_id,prog=prog,filt=filt,visit=r.visit,cell=r.cell,x=float(s.x_centroid),y=float(s.y_centroid),ab_psf=float(s.ab),ra=float(s.ra_centroid) if "ra_centroid" in s and np.isfinite(s.ra_centroid) else np.nan,dec=float(s.dec_centroid) if "dec_centroid" in s and np.isfinite(s.dec_centroid) else np.nan))
            # controls: >=150 arcsec (2727 px) from AB<18.5 sources, >=65 arcsec (1182 px) from target stars, in box
            bright_src=xy[np.isfinite(abv)&(abv<18.5)]
            targets=bright[["x_centroid","y_centroid"]].values.astype(float)
            got=0; tries=0
            while got<20 and tries<20000:
                tries+=1
                x,y=rng.uniform(1100,3900),rng.uniform(1100,3900)
                if len(bright_src) and np.min(np.hypot(bright_src[:,0]-x,bright_src[:,1]-y))<25/PIX: continue
                if len(targets) and np.min(np.hypot(targets[:,0]-x,targets[:,1]-y))<70/PIX: continue
                got+=1; ctrl_rows.append(dict(cell_id=cell_id,prog=prog,filt=filt,visit=r.visit,cell=r.cell,ctrl_idx=got,x=float(x),y=float(y)))
            log.append(f"  ACCEPT cell_id={cell_id} bright={len(bright)} controls={got} tries={tries} members={str(r.get('members',''))[:120]}")
pd.DataFrame(sel_rows).to_csv(OUT+"/selected_cells.csv",index=False)
pd.DataFrame(star_rows).to_csv(OUT+"/bright_stars.csv",index=False)
pd.DataFrame(ctrl_rows).to_csv(OUT+"/controls.csv",index=False)
open(OUT+"/selection_log.txt","w").write("\n".join(log)+"\n")
print("cells",len(sel_rows),"stars",len(star_rows),"controls",len(ctrl_rows),flush=True)
for r in sel_rows: print(r)
