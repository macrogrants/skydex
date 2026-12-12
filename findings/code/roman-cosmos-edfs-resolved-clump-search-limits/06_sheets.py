import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import glob, numpy as np, pandas as pd
from PIL import Image
os.makedirs("work/muse_satclumps/pixel/sheets",exist_ok=True)
for prog in ("1049","1062"):
    files=sorted(glob.glob(f"work/muse_satclumps/pixel/figs/{prog}_k*.png"),key=lambda f:int(f.split("_k")[-1][:-4]))
    per=6
    for si in range(0,len(files),per):
        chunk=files[si:si+per]
        imgs=[Image.open(f) for f in chunk]
        w=max(i.width for i in imgs); h=max(i.height for i in imgs)
        sheet=Image.new("RGB",(w*2,h*3),"white")
        for j,im in enumerate(imgs):
            sheet.paste(im,((j%2)*w,(j//2)*h))
        out=f"work/muse_satclumps/pixel/sheets/{prog}_sheet{si//per}.png"
        sheet.save(out)
        print(out,[f.split("/")[-1] for f in chunk],flush=True)
