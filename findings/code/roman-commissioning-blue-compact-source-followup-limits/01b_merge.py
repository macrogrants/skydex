"""Merge per-program point-pixel and forced outputs into the bundled _all tables + controls summary."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import pandas as pd
W="work/muse_blueforced"
def cat(names,out):
    frames=[pd.read_csv(W+"/"+n) for n in names if os.path.exists(W+"/"+n)]
    df=pd.concat(frames,ignore_index=True); df.to_csv(W+"/"+out,index=False); print(out,len(df)); return df
cat(["point_pixel_verdicts_1062.csv","point_pixel_verdicts_1084.csv","point_pixel_verdicts_1049.csv"],"point_pixel_verdicts_all.csv")
cat(["point_pixel_perfilter_1062.csv","point_pixel_perfilter_1084.csv","point_pixel_perfilter_1049.csv"],"point_pixel_perfilter_all.csv")
cat(["forced_percombo_1062.csv","forced_percombo_1084.csv","forced_percombo_1049.csv"],"forced_percombo_all.csv")
C=cat(["forced_controls_1062.csv","forced_controls_1084.csv","forced_controls_1049.csv"],"forced_controls_all.csv")
rnd=C[C.kind=="random"]; off=C[C.kind.str.startswith("offset")]
lines=["Forced controls summary (full 2112-row table rebuilt by 02_forced.py)",
"random n=%d SN>=5 %d SN>=3 %d"%(len(rnd),int((rnd.sn02>=5).sum()),int((rnd.sn02>=3).sum())),
"offset n=%d SN>=5 %d contaminated %d"%(len(off),int((off.sn02>=5).sum()),int(off.contaminated.sum())),"by prog:"]
for p,g in C.groupby("prog"):
    r=g[g.kind=="random"]; lines.append("%s random n=%d SN>=5 %d"%(p,len(r),int((r.sn02>=5).sum())))
open(W+"/forced_controls_summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
