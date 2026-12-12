import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Concatenate minor tables into one bundle text file (staging limit <=95 files).
import pandas as pd
W="work/muse_lmcbe"; out=[]
for name in ["stepzero_audit.txt","bandpass_audit.csv","halpha_dilution.csv","model_colours.csv",
             "locus_percentiles.csv","locus_blue_percentiles.csv","control_counts.csv","recovery_counts.csv",
             "passers.csv","pixel_checks.csv","known_checks.csv","skydex_matches.txt",
             "simbad_matched.csv","chosen_pointing.txt","p1006_pointing_choice.csv"]:
    p=f"{W}/{name}"
    out.append(f"### {name}\n")
    if os.path.exists(p):
        t=open(p,errors="ignore").read()
        if name.endswith(".csv") and len(t)>60000:
            df=pd.read_csv(p); out.append(f"[truncated to first 200 rows of {len(df)} for the bundle; full table rebuilt by the scripts]\n"); t=df.head(200).to_csv(index=False)
        out.append(t+"\n")
    else:
        out.append("[missing]\n\n")
open(f"{W}/tables_bundle.txt","w").write("".join(out))
print("bundle bytes",os.path.getsize(f"{W}/tables_bundle.txt"))
