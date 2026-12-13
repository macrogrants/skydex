import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, re, json
sys.path.insert(0,"code")
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from s3util import get
OUT="work/muse_radiocounter"; os.makedirs(f"{OUT}/pix",exist_ok=True)
log=open(f"{OUT}/06_log.txt","w")
def say(*a):
    s=" ".join(str(x) for x in a); print(s,flush=True); log.write(s+"\n"); log.flush()
# highlighted: uncatalogued bright + 3 brightest bright per prog/cat (cap 8)
try: C=pd.read_csv(f"{OUT}/bright_classification.csv")
except Exception as e: say("no classification",e); raise SystemExit(1)
hl=[]
for (prog,cat),g in C.groupby(["prog","cat"]):
    hl.append(g.sort_values("flux_mJy",ascending=False).head(3))
    hl.append(g[g.class_frozen=="uncatalogued"])
H=pd.concat(hl).drop_duplicates(["prog","radio_id"]).sort_values("flux_mJy",ascending=False).head(8).copy()
H.to_csv(f"{OUT}/highlighted.csv",index=False); say("highlighted",len(H)); say(H[["prog","cat","radio_id","flux_mJy","class_frozen"]].to_string())
metas={}
for prog in H.prog.unique():
    m=pd.read_csv(f"work/highz/cat/{prog}/meta_0.csv",dtype=str)
    metas[str(prog)]=m[m.filt.str.lower()=="f158"].copy()
def find_cell(prog,ra,dec):
    m=metas[prog]; d=((m.ra_c.astype(float)-ra)*np.cos(np.radians(dec)))**2+(m.dec_c.astype(float)-dec)**2
    return m.iloc[int(np.argmin(d.values))]
rows=[]
for _,r in H.iterrows():
    prog=str(r.prog); ra,dec=float(r.roman_ra),float(r.roman_dec)
    cell=find_cell(prog,ra,dec); cellname=str(cell.cell); visit=str(cell.visit)
    pat=re.compile(rf"^roman/public/{prog}/L3/r\d+_p_v{visit}_{re.escape(cellname)}_f158_coadd\.asdf\t")
    key=None
    for line in open("data/index/keys.tsv"):
        if pat.search(line): key=line.split("\t")[0]; break
    if not key: say("NOKEY",prog,cellname,visit,r.radio_id); rows.append(dict(radio_id=r.radio_id,status="NOKEY")); continue
    dest=f"{OUT}/l3tmp.asdf"; get(key,dest)
    import asdf
    status="OK"; stats=""
    try:
        with asdf.open(dest) as af:
            img=np.array(af.tree["roman"].data); wcs=af.tree["roman"].meta.wcs
            cx,cy=[float(v[0]) for v in wcs.world_to_pixel_values([ra],[dec])]
            rra,rdec=float(r.ra),float(r.dec); rx,ry=[float(v[0]) for v in wcs.world_to_pixel_values([rra],[rdec])]
            half=int(15/0.055); x0,x1=int(cx-half),int(cx+half); y0,y1=int(cy-half),int(cy+half)
            ya,yb,xa,xb=max(y0,0),min(y1,img.shape[0]),max(x0,0),min(x1,img.shape[1]); cut=img[ya:yb,xa:xb]
            med=float(np.nanmedian(cut)); mad=float(np.nanmedian(np.abs(cut-med))*1.4826); p99=float(np.nanpercentile(cut,99))
            scale=max(3*mad,(p99-med)/3.0,1e-30); disp=np.arcsinh(np.clip((cut-med)/scale,-2,10))
            # central 1 arcsec aperture mean vs median
            yy,xx=np.mgrid[ya:yb,xa:xb]; rr=np.hypot((xx-cx)*0.055,(yy-cy)*0.055)
            cen=float(np.nanmean(cut[rr<=1.0])) if (rr<=1.0).sum() else np.nan
            stats=f"cell {cellname} visit {visit} med={med:.4g} mad={mad:.4g} p99={p99:.4g} cen1as_mean={cen:.4g}"
            fig,ax=plt.subplots(figsize=(5,5)); ax.imshow(disp,origin="lower",cmap="gray_r",vmin=-1,vmax=3)
            ax.plot(cx-xa,cy-ya,marker="+",color="red",ms=18,mew=2,label="Roman")
            ax.plot(rx-xa,ry-ya,marker="x",color="cyan",ms=14,mew=2,label="radio")
            ax.set_title(f"{r.radio_id} {prog} {float(r.flux_mJy):.1f}mJy {r.class_frozen}\n15as half, F158 L3",fontsize=9); ax.set_xticks([]); ax.set_yticks([]); ax.legend(loc="lower left",fontsize=8)
            safe=''.join(c if c.isalnum() else '_' for c in str(r["radio_id"]))[:40]; out=f"{OUT}/pix/{prog}_{safe}.png"; fig.tight_layout(); fig.savefig(out,dpi=110); plt.close(fig)
            say("rendered",out,stats)
    except Exception as e:
        status=f"FAILED {e!r}"; say("FAIL",r.radio_id,status)
    finally:
        try: os.remove(dest)
        except Exception: pass
    rows.append(dict(prog=prog,cat=r["cat"],radio_id=r.radio_id,flux_mJy=float(r.flux_mJy),class_frozen=r.class_frozen,cell=cellname,visit=visit,key=key,status=status,stats=stats))
pd.DataFrame(rows).to_csv(f"{OUT}/pixel_checks.csv",index=False)
say("DONE",len(rows))
