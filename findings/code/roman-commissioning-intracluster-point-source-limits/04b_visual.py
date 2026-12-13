import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
# Visual classes from agent inspection of figs/pixel_montage.png on 2026-12-13,
# in pixel_quant.csv row order (montage panels are in the same order).
labels=[
 ("ambiguous","tile-edge cutout (no-data corner); faint source at cross"),
 ("star-like","small point source at cross"),
 ("star-like","small point source at cross amid masked bright galaxies"),
 ("star-like","small point source at cross"),
 ("shred-or-artefact","no visible source at cross (quant FAIL, negative aperture S/N)"),
 ("ambiguous","faint source offset from cross (quant peak offset 7.1 px)"),
 ("star-like","small point source at cross"),
 ("star-like","small point source at cross"),
 ("star-like","clear small point source at cross"),
 ("star-like","small point source at cross"),
 ("galaxy-like","cross on/near extended galaxy light"),
 ("shred-or-artefact","no visible source at cross (quant FAIL, negative aperture S/N)"),
]
P=pd.read_csv("work/muse_intrastars/results/pixel_quant.csv")
assert len(P)==len(labels), (len(P),len(labels))
P["visual_class"]=[l[0] for l in labels]; P["visual_note"]=[l[1] for l in labels]
P.to_csv("work/muse_intrastars/results/pixel_visual.csv",index=False)
print(P.visual_class.value_counts().to_dict(),flush=True)
print("quant PASS",int((P.verdict_quant=="PASS").sum()),"of",len(P),flush=True)
