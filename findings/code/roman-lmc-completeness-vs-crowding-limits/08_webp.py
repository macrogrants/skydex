import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
from PIL import Image
import numpy as np
S="skydex/muse_crowding/roman-lmc-completeness-vs-crowding-limits"
for name in ["fig_summary","fig_flux_nn"]:
    im=Image.open("work/muse_crowding/"+name+".png").convert("RGB")
    a=np.asarray(im); print(name,im.size,"std",float(a.std()),"unique-ish",len(np.unique(a.reshape(-1,3)[::997],axis=0)))
    if im.width>1400: im=im.resize((1400,int(im.height*1400/im.width)))
    im.save(S+"/"+name+".webp",quality=82,method=6)
    print(" ->",S+"/"+name+".webp",os.path.getsize(S+"/"+name+".webp"))
