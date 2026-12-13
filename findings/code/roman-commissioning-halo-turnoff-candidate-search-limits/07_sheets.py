import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import pandas as pd
from PIL import Image, ImageDraw
M=pd.read_csv("work/muse_metalpoorstars/adjudicated_pixel.csv",dtype={"prog":str})
sel=M[(M.claimed==True)&(M.pixel_group=="inconclusive_top15")].reset_index(drop=True)
print("inconclusive claimed",len(sel))
os.makedirs("work/muse_metalpoorstars/sheets",exist_ok=True)
per=4
for s in range((len(sel)+per-1)//per):
    chunk=sel.iloc[s*per:(s+1)*per]
    ims=[]
    for _,r in chunk.iterrows():
        im=Image.open(r.cutout).convert("RGB"); im.thumbnail((620,300))
        canvas=Image.new("RGB",(620,330),"white"); canvas.paste(im,(0,30))
        d=ImageDraw.Draw(canvas); d.text((4,6),f"{r.prog} {r.cid} m158={r.m_f158:.2f} ra={r.ra:.5f} dec={r.dec:+.5f}",fill="black")
        ims.append(canvas)
    W=620; H=330*len(ims); sheet=Image.new("RGB",(W,H),"white")
    for i,im in enumerate(ims): sheet.paste(im,(0,i*330))
    out=f"work/muse_metalpoorstars/sheets/inconclusive_sheet{s}.png"; sheet.save(out); print(out,sheet.size)
# supported sample sheet (first 6)
sel2=M[(M.claimed==True)&(M.pixel_group=="supported_top60")].head(6).reset_index(drop=True)
ims=[]
for _,r in sel2.iterrows():
    im=Image.open(r.cutout).convert("RGB"); im.thumbnail((620,300)); canvas=Image.new("RGB",(620,330),"white"); canvas.paste(im,(0,30))
    d=ImageDraw.Draw(canvas); d.text((4,6),f"{r.prog} {r.cid} m158={r.m_f158:.2f} G={r.gaia_G:.2f} BPRP={r.gaia_bp_rp:.2f}",fill="black"); ims.append(canvas)
sheet=Image.new("RGB",(620,330*len(ims)),"white")
for i,im in enumerate(ims): sheet.paste(im,(0,i*330))
sheet.save("work/muse_metalpoorstars/sheets/supported_sheet.png"); print("supported_sheet",sheet.size)
