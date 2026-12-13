import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import pandas as pd
from PIL import Image, ImageDraw
M=pd.read_csv("work/muse_metalpoorstars/adjudicated_pixel.csv",dtype={"prog":str})
sel=M[(M.claimed==True)&(M.pixel_group=="supported_top60")].iloc[6:].reset_index(drop=True)
print("supported claimed not yet viewed",len(sel))
per=4
for s in range((len(sel)+per-1)//per):
    chunk=sel.iloc[s*per:(s+1)*per]; ims=[]
    for _,r in chunk.iterrows():
        im=Image.open(r.cutout).convert("RGB"); im.thumbnail((620,300)); canvas=Image.new("RGB",(620,330),"white"); canvas.paste(im,(0,30))
        d=ImageDraw.Draw(canvas); d.text((4,6),f"{r.cid} m158={r.m_f158:.2f} G={r.gaia_G:.2f}",fill="black"); ims.append(canvas)
    sheet=Image.new("RGB",(620,330*len(ims)),"white")
    for i,im in enumerate(ims): sheet.paste(im,(0,i*330))
    out=f"work/muse_metalpoorstars/sheets/supported_sheet{s+1}.png"; sheet.save(out); print(out)
