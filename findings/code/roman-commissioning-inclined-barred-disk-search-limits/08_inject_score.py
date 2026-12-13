"""Score blind injection sheets against truth (run only AFTER inject classifications recorded).
usage: 08_inject_score.py <cls.csv> [truth.csv] [out_prefix]  (defaults: v1 paths)"""
import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import pandas as pd
truth_path=sys.argv[2] if len(sys.argv)>2 else "work/muse_barredgalaxies/inject_truth.csv"
prefix=sys.argv[3] if len(sys.argv)>3 else "inject"
truth=pd.read_csv(truth_path)
cls=pd.read_csv(sys.argv[1])
m=truth.merge(cls,on="code",how="left")
lines=["Injection scoring (blind classifications vs truth):"]
for r in m.itertuples():
    lines.append("%s truth_barred=%d called=%s pa_disk=%.0f pa_bar=%s len=%s"%(r.code,int(r.barred),r.visual_class,r.pa_disk,("%.0f"%r.pa_bar) if pd.notna(r.pa_bar) else "-",("%.2f"%r.bar_len) if pd.notna(r.bar_len) else "-"))
b=m[m.barred==1]; u=m[m.barred==0]
lines.append("barred recovered bar_clear: %d/%d"%((b.visual_class=="bar_clear").sum(),len(b)))
lines.append("unbarred false bar_clear: %d/%d"%((u.visual_class=="bar_clear").sum(),len(u)))
txt="\n".join(lines); print(txt)
open(f"work/muse_barredgalaxies/{prefix}_scored.txt","w").write(txt+"\n")
m.to_csv(f"work/muse_barredgalaxies/{prefix}_scored.csv",index=False)
