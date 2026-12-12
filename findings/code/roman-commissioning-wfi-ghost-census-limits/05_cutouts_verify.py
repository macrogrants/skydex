import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
"""Pixel cutouts for (a) raw bump-candidate stars and (b) one example bright star per prog+filt.
Also cross-filter verification from star_bins.csv: same prog, ra/dec within 2 arcsec, other filter, any bin z>=3.
Outputs cutouts/*.png (<150KB each, checked), crossfilter.csv, dispositions.txt (pixel part)."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0,"code/muse_ghostcensus"); import l3io
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
OUT="work/muse_ghostcensus"; import os as _os; _os.makedirs(OUT+"/cutouts",exist_ok=True)
PIX=0.055; EDGES=[3,5,8,12,18,27,40,60]
sel=pd.read_csv(OUT+"/selected_cells.csv",dtype={"visit":str}); stars=pd.read_csv(OUT+"/bright_stars.csv",dtype={"visit":str})
try: sb=pd.read_csv(OUT+"/star_bins.csv")
except Exception: sb=pd.DataFrame()
try: cand=pd.read_csv(OUT+"/candidates_raw.csv")
except Exception: cand=pd.DataFrame()
# cross-filter
rows=[]
if len(sb) and len(cand):
    for r in cand.itertuples():
        if not np.isfinite(r.ra): continue
        m=sb[(sb.prog==r.prog)&(sb.filt!=r.filt)&(np.hypot((sb.ra-r.ra)*np.cos(np.radians(r.dec)),sb.dec-r.dec)*3600<2)]
        rows.append(dict(cell_id=r.cell_id,idx=r.idx,filt=r.filt,bin=r.bin,other_max_z=float(m.z_vs_ctrl.max()) if len(m) else np.nan,other_n=int(m.idx.nunique()) if len(m) else 0,other_pass=bool(len(m) and (m.z_vs_ctrl>=3).any())))
    if rows: pd.DataFrame(rows).to_csv(OUT+"/crossfilter.csv",index=False)
# targets for cutouts: candidates first, else examples
targets=[]
seen=set()
def add_target(cell_id,idx,label):
    k=(cell_id,int(idx))
    if k in seen: return
    seen.add(k); targets.append((cell_id,int(idx),label))
if len(cand):
    for r in cand.drop_duplicates(subset=["cell_id","idx"]).itertuples(): add_target(r.cell_id,r.idx,"candidate")
for (prog,filt),g in stars.groupby(["prog","filt"]):
    r=g.iloc[0]; add_target(r.cell_id,0,f"example_{prog}_{filt}")
log=[f"cutout targets: {targets}"]
bycell={}
for cell_id,idx,label in targets: bycell.setdefault(cell_id,[]).append((idx,label))
for cell_id,lst in bycell.items():
    srow=sel[sel.cell_id==cell_id]
    if len(srow)==0: log.append(f"{cell_id} no selected cell row"); continue
    key=srow.iloc[0].key
    try: hdr=l3io.header(key); img=l3io.read_array(key,"data",hdr=hdr).astype(float)
    except Exception as e: log.append(f"{cell_id} READ FAILED {e}"); continue
    for idx,label in lst:
        ss=stars[(stars.cell_id==cell_id)]
        if idx>=len(ss): continue
        s=ss.iloc[idx]; cx,cy=float(s.x),float(s.y); H=int(65/PIX)
        x1,x2=max(0,int(cx)-H),min(img.shape[1],int(cx)+H+1); y1,y2=max(0,int(cy)-H),min(img.shape[0],int(cy)+H+1)
        crop=img[y1:y2,x1:x2]
        med=np.nanmedian(crop); lo,hi=np.nanpercentile(crop,[1,99.5])
        fig,ax=plt.subplots(figsize=(5.2,4.6))
        ax.imshow(np.arcsinh((crop-med)/max(hi-med,1e-9)*3),origin="lower",cmap="gray",extent=[(x1-cx)*PIX,(x2-cx)*PIX,(y1-cy)*PIX,(y2-cy)*PIX])
        for e in EDGES: ax.add_patch(plt.Circle((0,0),e,fill=False,color="r",lw=0.8))
        ax.plot(0,0,"r+",ms=10); ax.set_xlabel("arcsec east (approx, pixels x 0.055)"); ax.set_ylabel("arcsec north (approx)")
        ax.set_title(f"{label} {cell_id} star{idx} AB={s.ab_psf:.2f} (red=annuli)")
        fn=f"{OUT}/cutouts/{label}_{cell_id}_star{idx}.png".replace("/","_").replace("work_muse_ghostcensus_cutouts_","")
        # simpler path
        fn=OUT+f"/cutouts/{label}_star{idx}_{cell_id}.png"
        fig.tight_layout(); fig.savefig(fn,dpi=75); plt.close(fig)
        sz=os.path.getsize(fn); log.append(f"{fn} bytes={sz} {'OK<=150KB' if sz<=153600 else 'TOO BIG'}")
    del img
open(OUT+"/cutouts_log.txt","w").write("\n".join(log)+"\n"); print("\n".join(log))
