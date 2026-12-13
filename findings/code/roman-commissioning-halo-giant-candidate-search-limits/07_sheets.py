import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import pandas as pd
from PIL import Image, ImageDraw
M=pd.read_csv("work/muse_halogiants/adjudicated_pixel.csv",dtype={"prog":str})
os.makedirs("work/muse_halogiants/sheets",exist_ok=True)
for prog in ("1062","1084","1049"):
    sel=M[(M.claimed==True)&(M.prog==prog)].reset_index(drop=True)
    print(prog,"automated claimed",len(sel))
    per=4
    for s in range((len(sel)+per-1)//per):
        chunk=sel.iloc[s*per:(s+1)*per]; ims=[]
        for _,r in chunk.iterrows():
            im=Image.open(r.cutout).convert("RGB"); im.thumbnail((620,300))
            canvas=Image.new("RGB",(620,330),"white"); canvas.paste(im,(0,30))
            d=ImageDraw.Draw(canvas); d.text((4,6),f"{r.prog} {r.cid} m158={r.m_f158:.2f} ra={r.ra:.5f} dec={r.dec:+.5f}",fill="black")
            ims.append(canvas)
        sheet=Image.new("RGB",(620,330*len(ims)),"white")
        for i,im in enumerate(ims): sheet.paste(im,(0,i*330))
        out=f"work/muse_halogiants/sheets/claimed_{prog}_sheet{s}.png"; sheet.save(out); print(out,sheet.size)
print("DONE07")
