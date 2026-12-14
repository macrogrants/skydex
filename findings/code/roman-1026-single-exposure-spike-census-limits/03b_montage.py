import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# Stamp montages for visual second check (RULES amendment A2). No measurements changed here.
import numpy as np, pandas as pd
from PIL import Image, ImageDraw
W="work/muse_1026flare"
pix=pd.read_csv(f"{W}/results/pixel_verdicts.csv")
def stamp_img(rid,tier):
    z=np.load(f"{W}/stamps/rid{int(rid)}_{tier}.npz"); d=z["data"].astype(float)
    z0=d-np.nanmedian(d)
    s=np.nanpercentile(np.abs(z0),99.0)
    im=np.clip(np.arcsinh(z0/(0.03*s+1e-9))/3.2,0,1)
    return (255*im).astype(np.uint8)
def montage(df,title,fn,ncol=8,cell=150):
    df=df.reset_index(drop=True)
    nrow=int(np.ceil(len(df)/ncol)) if len(df) else 1
    M=Image.new("RGB",(ncol*cell,nrow*(cell+22)),(255,255,255)); dr=ImageDraw.Draw(M)
    for i,r in df.iterrows():
        im=Image.fromarray(stamp_img(r.rid,r.tier)).convert("RGB").resize((cell,cell))
        x=(i%ncol)*cell; y=(i//ncol)*(cell+22)
        M.paste(im,(x,y)); dr.text((x+3,y+cell+3),f"rid{int(r.rid)} {r.verdict} m{r.mag:.1f} r15={r.F15_5:.2f} s={r.sigma_mom:.2f}",fill=(0,0,0))
    M.save(fn); print(fn,M.size,os.path.getsize(fn),flush=True)
ps=pix[(pix.tier=="SPIKE")&(pix.verdict=="PASS_PSF")].reset_index(drop=True)
montage(ps.iloc[:22],"pass",f"{W}/results/montage_spike_pass1.png",ncol=4,cell=260)
montage(ps.iloc[22:],"pass",f"{W}/results/montage_spike_pass2.png",ncol=4,cell=260)
montage(pix[(pix.tier=="SPIKE")&(pix.verdict!="PASS_PSF")],"other",f"{W}/results/montage_spike_other.png",ncol=4,cell=260)
montage(pix[(pix.tier=="CONTROL")].head(16),"ctrl",f"{W}/results/montage_control.png",ncol=4,cell=260)
print("DONE")
