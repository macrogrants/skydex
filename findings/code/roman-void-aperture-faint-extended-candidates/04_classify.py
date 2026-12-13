import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Visual classification of Tier-2 stamps (single reviewer = this agent, 2026-12-13)
from work/muse_voiddwarfs/pixel_montage_<prog>.png. Classes frozen in RULES:
S smooth extended / G compact-galaxy-like extended / A artefact (spike, edge,
hole, single pixel, streak, halo wing) / B blend (multiple peaks in circle) /
U unclear. Pixel PASS (in 03_checks) = quantitative pass AND class in {S,G}."""
import pandas as pd
CLS={
 # 1049 (all quant pass)
 "VD-1049-R01-1":"G","VD-1049-R01-2":"B","VD-1049-R01-3":"G",
 "VD-1049-R02-1":"G","VD-1049-R02-2":"S","VD-1049-R02-3":"G",
 "VD-1049-R07-1":"G","VD-1049-R07-2":"B","VD-1049-R07-3":"G",
 "VD-1049-R09-1":"G","VD-1049-R09-2":"G","VD-1049-R09-3":"G",
 "VD-1049-R11-1":"G","VD-1049-R11-2":"G","VD-1049-R11-3":"G",
 "VD-1049-R13-1":"S","VD-1049-R13-2":"S","VD-1049-R13-3":"S",
 "VD-1049-R17-1":"G","VD-1049-R17-2":"G","VD-1049-R17-3":"G",
 # 1062
 "VD-1062-R01-1":"G","VD-1062-R01-2":"G","VD-1062-R01-3":"A",
 "VD-1062-R02-1":"A","VD-1062-R02-2":"G","VD-1062-R02-3":"G",
 "VD-1062-R06-1":"G","VD-1062-R06-2":"G","VD-1062-R06-3":"G",
 "VD-1062-R07-1":"U","VD-1062-R07-2":"A","VD-1062-R07-3":"A",
 "VD-1062-R08-1":"G","VD-1062-R08-2":"B","VD-1062-R08-3":"B",
 "VD-1062-R09-1":"G","VD-1062-R09-2":"G","VD-1062-R09-3":"A",
 "VD-1062-R15-1":"A","VD-1062-R15-2":"G","VD-1062-R15-3":"G",
 # 1084
 "VD-1084-R03-1":"A","VD-1084-R03-2":"A","VD-1084-R03-3":"U",
 "VD-1084-R05-1":"B","VD-1084-R05-2":"A","VD-1084-R05-3":"G",
 "VD-1084-R08-1":"A","VD-1084-R08-2":"G","VD-1084-R08-3":"G",
 "VD-1084-R11-1":"A","VD-1084-R11-2":"G","VD-1084-R11-3":"A",
 "VD-1084-R12-1":"A","VD-1084-R12-2":"A","VD-1084-R12-3":"S",
 "VD-1084-R15-1":"S","VD-1084-R15-2":"G","VD-1084-R15-3":"A",
}
NOTE={
 "VD-1049-R01-2":"two knots inside circle (blend)",
 "VD-1049-R07-2":"second knot at circle edge (blend)",
 "VD-1062-R02-1":"faint blob on halo wing of bright galaxy below",
 "VD-1062-R07-3":"elongated target on diagonal streak lines",
 "VD-1062-R08-2":"irregular double knot",
 "VD-1062-R08-3":"clumpy/double knot with extensions",
 "VD-1084-R03-1":"target on halo gradient of bright galaxy top-left",
 "VD-1084-R03-2":"target on diagonal streak; spiky star below",
 "VD-1084-R05-1":"two specks inside circle (blend)",
 "VD-1084-R15-3":"elongated target on horizontal streak line",
 "VD-1084-R12-1":"on diffraction spike of bright star (duplicate of R12-2)",
 "VD-1084-R12-2":"on diffraction spike of bright star (duplicate of R12-1)",
}
T=pd.read_csv("work/muse_voiddwarfs/tier2_targets.csv")
assert set(T.tid)==set(CLS), (set(T.tid)^set(CLS))
out=pd.DataFrame([dict(tid=k,visual_class=v,note=NOTE.get(k,"")) for k,v in CLS.items()])
out.to_csv("work/muse_voiddwarfs/pixel_classifications.csv",index=False)
print(out.visual_class.value_counts().to_string())
print(out.to_string(index=False))
