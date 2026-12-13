import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Aggregate census + controls + planted + inventory into summary.txt.
usage: 06_summary.py"""
import json, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
L=[]
L.append("muse_superclusters summary (RULES frozen 2026-12-12 before density maps computed)")
L.append("2D projected overdensities ONLY (R=20 arcmin, >=1.40x median): most sources have no")
L.append("redshift; NOT 3D superclusters. No new supercluster claimed from projected density.")
for prog in ["1049","1062","1084"]:
    s=json.load(open(f"work/muse_superclusters/census_{prog}.json"))
    c=json.load(open(f"work/muse_superclusters/controls_{prog}.json"))
    f=s["full"]; b=s["brightlim"]
    L.append("")
    L.append("== %s: parent %d eligible centres %d/%d R=20 arcmin thr=1.40xmedian"%(prog,s["n_parent"],s["eligible"],s["total_centres"]))
    L.append("full m<=24: Nmed=%.1f (+/-%.1f boot) super centres=%d frac=%.4f area=%.0f arcmin2 regions>=5cells=%d excess galaxies union=%d median m=%s"%(
        f["Nmed"],f["Nmed_boot_sd"],f["n_super"],f["super_frac"],f["n_super"],len(f["regions"]),f["mag"]["n"],f["mag"].get("median_m")))
    L.append("bright m<=22: nsub=%d Nmed=%.1f super centres=%d frac=%.4f regions=%d excess galaxies=%d"%(
        b["n_sub"],b["Nmed"],b["n_super"],b["super_frac"],len(b["regions"]),b["mag"]["n"]))
    L.append("controls: real superfrac=%.4f (n=%d, area=%.0f) uniform=%.4f+/-%.4f (n=%.1f+/-%.1f, regions>=5 %.2f) stratified=%.4f+/-%.4f (n=%.1f+/-%.1f, regions>=5 %.2f)"%(
        c["real"]["super_frac"],c["real"]["n_super"],c["real"]["area_arcmin2"],
        c["uniform"]["super_frac_mean"],c["uniform"]["super_frac_sd"],c["uniform"]["n_super_mean"],c["uniform"]["n_super_sd"],c["uniform"]["n_regions_ge5_mean"],
        c["stratified"]["super_frac_mean"],c["stratified"]["super_frac_sd"],c["stratified"]["n_super_mean"],c["stratified"]["n_super_sd"],c["stratified"]["n_regions_ge5_mean"]))
    ra=c["random_apertures"]
    L.append("random apertures: mean count per aperture %.1f+/-%.1f vs super apertures mean %s eligible median %.1f"%(
        ra["mean_count_mean"],ra["mean_count_sd"],ra["super_mean_count"],ra["eligible_median"]))
    ms=c["mag_shuffle"]
    if ms.get("n_excess_gal",0):
        L.append("magnitude shuffle: excess median m %.3f vs shuffled %.3f+/-%.3f"%(ms["median_m_excess"],ms["shuffled_median_mean"],ms["shuffled_median_sd"]))
    for rgn in f["regions"]:
        L.append(" region %s cells=%d area=%.0f centre=(%.5f,%.5f) meanratio=%.3f maxratio=%.3f uniongal=%d"%(
            rgn["region_id"],rgn["n_cells"],rgn["area_arcmin2"],rgn["centre_ra"],rgn["centre_dec"],rgn["mean_ratio"],rgn["max_ratio"],rgn["n_gal_union"]))
try:
    L.append("")
    L.append("Planted (catalogue-level, uniform base + disc excess):")
    L.append(open("work/muse_superclusters/planted_summary.csv").read())
except Exception as e:
    L.append("planted unavailable: %s"%(e,))
try:
    L.append("Cluster inventory (read-only muse_clusters centres):")
    L.append(open("work/muse_superclusters/inventory_summary.txt").read())
except Exception as e:
    L.append("inventory unavailable: %s"%(e,))
try:
    import os as _os
    if _os.path.exists("work/muse_superclusters/census_1049_R10.json"):
        L.append("")
        L.append("Sensitivity R=10 arcmin (Amendment A1, threshold 1.40x own median, identical controls):")
        _rows=[]; _regs=[]
        for prog in ["1049","1062","1084"]:
            s=json.load(open(f"work/muse_superclusters/census_{prog}_R10.json"))
            c=json.load(open(f"work/muse_superclusters/controls_{prog}_R10.json"))
            f=s["full"]; b=s["brightlim"]
            _rows.append(dict(prog=prog,n_parent=s["n_parent"],eligible=s["eligible"],total_centres=s["total_centres"],Nmed_full=f["Nmed"],Nmed_boot_sd=f["Nmed_boot_sd"],n_super_full=f["n_super"],super_frac_full=f["super_frac"],n_regions_full=len(f["regions"]),n_excessgal_full=f["mag"]["n"],Nmed_bright=b["Nmed"],n_super_bright=b["n_super"],super_frac_bright=b["super_frac"],n_regions_bright=len(b["regions"]),n_excessgal_bright=b["mag"]["n"],uniform_frac_mean=c["uniform"]["super_frac_mean"],uniform_frac_sd=c["uniform"]["super_frac_sd"],uniform_n_mean=c["uniform"]["n_super_mean"],uniform_n_sd=c["uniform"]["n_super_sd"],stratified_frac_mean=c["stratified"]["super_frac_mean"],stratified_frac_sd=c["stratified"]["super_frac_sd"],stratified_n_mean=c["stratified"]["n_super_mean"],stratified_n_sd=c["stratified"]["n_super_sd"],median_m_excess=f["mag"].get("median_m"),median_m_field=f["mag"].get("field_median_m")))
            for r in f["regions"]: _regs.append(dict(prog=prog,limit="full",**r))
            for r in b["regions"]: _regs.append(dict(prog=prog,limit="bright_mle22",**r))
            L.append("%s R10: eligible %d/%d Nmed=%.1f super=%d frac=%.4f regions>=5=%d uniongal=%d brightfrac=%.4f | uniform %.4f+/-%.4f stratified %.4f+/-%.4f"%(
                prog,s["eligible"],s["total_centres"],f["Nmed"],f["n_super"],f["super_frac"],len(f["regions"]),f["mag"]["n"],b["super_frac"],
                c["uniform"]["super_frac_mean"],c["uniform"]["super_frac_sd"],c["stratified"]["super_frac_mean"],c["stratified"]["super_frac_sd"]))
            for rgn in f["regions"]:
                L.append(" R10 region %s cells=%d area=%.0f centre=(%.5f,%.5f) meanratio=%.3f maxratio=%.3f uniongal=%d"%(rgn["region_id"],rgn["n_cells"],rgn["area_arcmin2"],rgn["centre_ra"],rgn["centre_dec"],rgn["mean_ratio"],rgn["max_ratio"],rgn["n_gal_union"]))
        pd.DataFrame(_rows).to_csv("work/muse_superclusters/centres_summary_R10.csv",index=False)
        pd.DataFrame(_regs).to_csv("work/muse_superclusters/regions_all_R10.csv",index=False)
        try: L.append(open("work/muse_superclusters/planted_summary_R10.csv").read())
        except Exception: pass
        try: L.append("R10 inventory: "+open("work/muse_superclusters/inventory_summary_R10.txt").read())
        except Exception: pass
except Exception as e:
    L.append("R10 sensitivity summary unavailable: %s"%(e,))
txt="\n".join(L)+"\n"
open("work/muse_superclusters/summary.txt","w").write(txt)
print(txt)
