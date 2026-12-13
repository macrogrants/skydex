import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import pandas as pd
from PIL import Image
ROOT="the project root"; W=f"{ROOT}/work/muse_m13213excess"; ID="roman-m13-f213-excess-unknown-objects"
OUT=f"{ROOT}/skydex/muse_m13213excess/{ID}"; os.makedirs(OUT,exist_ok=True)
parts=[]
for name in ["stepzero_audit.txt","funnel_strata.csv","control_counts.csv","shuffle_controls.csv","injection_counts.csv","excess_verdict.csv","recovery_counts.csv","locus_used.csv","disposition.csv","unknown_objects.csv","pixel_checks.csv","pixel_checks_v2.csv"]:
    parts.append(f"### {name}\n"+open(f"{W}/{name}").read())
open(f"{W}/tables_bundle.txt","w").write("\n".join(parts))
for src,dst in [("fig_locus_controls.png","fig_locus_controls.webp"),("fig_radial_rate.png","fig_radial_rate.webp"),("pixel_montage_v2.png","pixel_montage_v2.webp")]:
    im=Image.open(f"{W}/{src}").convert("RGB"); im.save(f"{OUT}/{dst}","WEBP",quality=82)
    print(dst,os.path.getsize(f"{OUT}/{dst}"),flush=True)
print("BUNDLE_DONE",os.path.getsize(f"{W}/tables_bundle.txt"),flush=True)
