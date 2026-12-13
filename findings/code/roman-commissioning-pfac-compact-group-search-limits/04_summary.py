import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, json
res=json.load(open("work/muse_compactgroups/group_summary.json"))
sec=json.load(open("work/muse_compactgroups/secondary_summary.json"))
rows=[]; labels=[]
for nb in range(3):
    for db in range(2):
        for ib in range(2):
            for zb in range(3):
                labels.append((["4","5","6-9"][nb],["<20","20-40"][db],bool(ib),["0.06-0.20","0.20-0.35","0.35-0.49"][zb]))
for tier in ["P21","P22"]:
    G=pd.read_csv("work/muse_compactgroups/grid_real_"+tier+".csv")
    C=np.load("work/muse_compactgroups/C1_"+tier+".npz"); grid=C["grid"]
    assert len(G)==36
    for k,lab in enumerate(labels):
        arr=grid[:,k]; sd=float(arr.std(ddof=1)); mean=float(arr.mean()); real=int(G["count"].iloc[k])
        rows.append(dict(tier=tier,Nbin=lab[0],Dmaxbin=lab[1],isolated=lab[2],zbin=lab[3],real=real,C1_mean=mean,C1_sd=sd,sigma_C1=((real-mean)/sd if sd>0 else 0.0)))
R=pd.DataFrame(rows); R.to_csv("work/muse_compactgroups/grid_vs_C1.csv",index=False)
print(R.sort_values("sigma_C1",ascending=False).head(12).to_string(index=False))
lines=[]
for tier in ["P21","P22"]:
    d=res[tier]; excess=d["primary"]-d["C1_mean"]; sig=(excess/d["C1_sd"] if d["C1_sd"] else 0.0)
    ul95=max(0.0,excess)+1.645*np.sqrt(max(d["primary"],1)+d["C1_sd"]**2)
    lines.append("%s rawN=%s dedupN=%s dupgroups=%s spatialpairs_lt40=%s comps_ge4=%s Nge10excl=%s Dmaxgt40excl=%s Dminlt15excl=%s maggt3=%s sigtalt20=%s primary_real=%s isolated_real=%s" % (tier,d["Nraw"],d["Ndedup"],d["dup_groups_gt1"],d["spatial_pairs_lt40"],d["comps_ge4"],d["N_ge10"],d["Dmax_gt40"],d["Dmin_lt1.5"],d["mag_gt3"],d["sigma_lt20"],d["primary"],d["primary_iso"]))
    lines.append("%s C1_randomised_z_x200 mean=%.2f sd=%.2f max=%s excess=%.2f sigma=%.2f iso_C1mean=%.2f sd=%.2f approx95ULexcess=%.2f" % (tier,d["C1_mean"],d["C1_sd"],d["C1_max"],excess,sig,d["C1_iso_mean"],d["C1_iso_sd"],ul95))
    lines.append("%s C2a_displaced300as_x20 mean=%.2f sd=%.2f max=%s values=%s" % (tier,d["C2a_mean"],d["C2a_sd"],d["C2a_max"],d["C2a_values"]))
    if tier=="P21":
        lines.append("P21 C3_sigma0.086 mean=%.2f sd=%.2f; sigma0.093 mean=%.2f sd=%.2f" % (d["C3_sigma0.086_mean"],d["C3_sigma0.086_sd"],d["C3_sigma0.093_mean"],d["C3_sigma0.093_sd"]))
for prog in ["1049","1062"]:
    s=sec[prog]
    lines.append("SEC%s Nmle21=%s dedup=%s comps_ge4=%s Nge10=%s Dmaxgt40=%s maggt3=%s sigtalt20=%s primary_angular_real=%s D2magshuffle_mean=%.2f sd=%.2f max=%s D1displaced_mean=%.2f sd=%.2f max=%s values=%s" % (prog,s["N_mle21"],s["Ndedup"],s["comps_ge4"],s["N_ge10"],s["Dmax_gt40"],s["mag_gt3"],s["sigma_lt20"],s["primary"],s["D2_magshuffle_mean"],s["D2_magshuffle_sd"],s["D2_max"],s["D1_displaced_mean"],s["D1_displaced_sd"],s["D1_max"],s["D1_values"]))
lines.append("Interpretation: C1/D2 preserve positions/clustering and destroy only z (PFAC) or magnitude (secondary) correlation; C2a/D1 also destroy clustering. Real approx C1/D2 means no detectable excess beyond chance assembly from clustered pairs given NMAD=0.086 and concentrated z_phot/magnitudes.")
open("work/muse_compactgroups/summary.txt","w").write("\n".join(lines)+"\n")
print(open("work/muse_compactgroups/summary.txt").read())
