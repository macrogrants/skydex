import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import pandas as pd
outs=["work/muse_weakpeak/results/tables.txt"]
lines=[]
for name in ["audit.csv","exposure_selection_1049.csv","fetch_log_1049.csv","source_counts_1049.csv","psf_vectors_1049.csv","match_log_1049.csv","source_counts.csv","peak_counts.csv","peaks_ge4.csv","disposition.csv","pixel_disposition.csv","planted.csv"]:
    p=f"work/muse_weakpeak/results/{name}"
    lines.append(f"### {name}")
    if os.path.exists(p):
        try: lines.append(pd.read_csv(p).to_csv(index=False))
        except Exception: lines.append(open(p).read())
    else: lines.append("(missing)\n")
lines.append("### RULES.md"); lines.append(open("work/muse_weakpeak/RULES.md").read())
open(outs[0],"w").write("\n".join(lines))
print("tables bytes",os.path.getsize(outs[0]))
