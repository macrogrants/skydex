import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
from PIL import Image
import glob
for p in ["work/muse_crowdbulge/fig_density.png","work/muse_crowdbulge/fig_recovery.png"]:
    im=Image.open(p).convert("RGB"); out=p.replace(".png",".webp"); im.save(out,quality=82,method=4)
    print(out, os.path.getsize(out))
