import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import pandas as pd
parts=[]
parts.append("# muse_deepwidebin tables\n")
summ=pd.read_csv("work/muse_deepwidebin/summary_counts.csv")
parts.append("### summary_counts.csv (frozen gates; real vs 20 shifted catalogues, per field and density stratum)\n"+summ.to_csv(index=False))
parts.append("### pool_stats.csv\n"+open("work/muse_deepwidebin/pool_stats.csv").read())
parts.append("### planted_test.txt\n"+open("work/muse_deepwidebin/planted_test.txt").read())
tab=pd.read_csv("work/muse_deepwidebin/headline_table.csv")
parts.append("### headline_table.csv (ranked top-10 per field, Tier A min parallax SNR>=5, unique components; SIMBAD = nearest star-type row in either cone)\n"+tab.to_csv(index=False))
p=pd.read_parquet("work/muse_deepwidebin/pairs_all.parquet")
ta=p[p.tier=="A"].sort_values(["prog","sep"])
parts.append(f"### tierA_all.csv ({len(ta)} Tier A pairs, frozen gates; headline is the ranked subset above)\n"+ta[["prog","ra_mid","dec_mid","sep","dmu","sig_vec","plx1","plx_e1","plx2","plx_e2","pmra1","pmdec1","pmra2","pmdec2","gmag1","gmag2","m158_1","m158_2","dens_stratum"]].round(4).to_csv(index=False))
for fn in ("simbad_headline.csv","simbad_dr4pos_headline.csv","simbad_control.txt","skydex_matches.csv","pixel_log.csv","controls_shifted.csv"):
    parts.append(f"### {fn}\n"+open(f"work/muse_deepwidebin/{fn}").read())
open("work/muse_deepwidebin/tables_bundle.txt","w").write("\n".join(parts))
print("bundle bytes", os.path.getsize("work/muse_deepwidebin/tables_bundle.txt"))
# also patch run_all to include 07b/07c
ra=open("code/muse_deepwidebin/run_all.sh").read()
if "07b_fix" not in ra:
    ra=ra.replace("06_figs.py\n", "06_figs.py\n")
    ra=ra.replace("07_entry.py\n", "07_entry.py\ngate; nice -n 19 ionice -c3 .venv/bin/python code/muse_deepwidebin/07b_fix.py\nnice -n 19 ionice -c3 .venv/bin/python code/muse_deepwidebin/07c_bundle.py\n")
    open("code/muse_deepwidebin/run_all.sh","w").write(ra)
print(open("code/muse_deepwidebin/run_all.sh").read())
