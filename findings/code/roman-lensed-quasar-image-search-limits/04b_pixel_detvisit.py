import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_lensedqso"); import l3io
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
meta=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in glob.glob("work/highz/cat/1062/meta_*.csv")],ignore_index=True).drop_duplicates(["cell","visit","filt"])
meta["mjd"]=pd.to_datetime(meta.t_mean).map(lambda t:t.to_julian_date()-2400000.5)
keys=[]
with open("data/index/keys.tsv") as fh:
    for line in fh:
        k=line.split("\t")[0]
        if "_coadd.asdf" in k and "/1062/L3/" in k: keys.append(k)
def key_for(cell,filt,mjd):
    m=meta[(meta.cell==cell)&(meta.filt==filt)]
    if not len(m): return None
    i=(m.mjd-mjd).abs().idxmin(); visit=str(m.loc[i,"visit"])
    cand=[k for k in keys if cell in k and f"_{filt}_coadd" in k and visit in k]
    return cand[0] if cand else None, visit, float(m.loc[i,"mjd"])
targets=[
 ("sys0_img2","057m50x36y56",3353.511053,4081.008722,61324.7979),
 ("sys1_img1","057m50x37y51",3102.635704,1848.298801,61312.3014),
 ("sys1_img2","057m50x37y51",3062.970174,1783.968233,61324.7900),
]
for name,cell,x,y,mjd in targets:
    fig,axes=plt.subplots(1,2,figsize=(9,4.5))
    for ax,filt in zip(axes,["f062","f158"]):
        kk=key_for(cell,filt,mjd); print(name,filt,kk,flush=True)
        if not kk or not kk[0]: continue
        a=l3io.read_array(kk[0],"data")
        xi,yi=int(round(x)),int(round(y)); H=45
        cut=a[yi-H:yi+H+1,xi-H:xi+H+1].astype(float)
        v=np.nanpercentile(cut,[1,99.5])
        ax.imshow(np.arcsinh(np.nan_to_num(cut)),vmin=np.arcsinh(v[0]),vmax=np.arcsinh(v[1]),cmap="viridis",origin="lower")
        ax.plot(H,H,marker="+",ms=16,mew=2,color="red"); ax.set_title(f"{name} {filt} det-visit {kk[1]}"); ax.set_xlim(0,2*H); ax.set_ylim(0,2*H)
        # small stats: peak in central 5x5 vs context
        cen=a[yi-2:yi+3,xi-2:xi+3]; print("  central5x5 max/med",np.nanmax(cen),np.nanmedian(a[yi-40:yi+40,xi-40:xi+40]),flush=True)
        del a
    fig.tight_layout(); fig.savefig(f"work/muse_lensedqso/pixel/{name}_detvisit.png",dpi=110); plt.close(fig)
print("done")
