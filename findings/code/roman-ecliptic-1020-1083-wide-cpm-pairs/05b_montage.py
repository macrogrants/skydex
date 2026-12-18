import os, sys
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
from PIL import Image
W="work/muse_eclipticwidebin"
os.makedirs(f"{W}/figs",exist_ok=True)
files=[]
for r in range(1,7):
    for who in ("comp1","comp2"):
        f=f"{W}/pixel/rank{r}_{who}.png"
        if os.path.exists(f): files.append(f)
if files:
    ims=[Image.open(f).convert("RGB") for f in files]
    w,h=ims[0].size; cols=4; rows=(len(ims)+cols-1)//cols
    M=Image.new("RGB",(cols*w,rows*h),"white")
    for k,im in enumerate(ims): M.paste(im,((k%cols)*w,(k//cols)*h))
    M.save(f"{W}/figs/pixel_montage.jpg",quality=80)
    print("montage",len(files),"stamps",os.path.getsize(f"{W}/figs/pixel_montage.jpg"))
else:
    print("no pixel stamps (not triggered or none rendered)")
print("DONE05b")
