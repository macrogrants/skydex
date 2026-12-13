import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import pandas as pd, json
ID="roman-commissioning-hii-galaxy-colour-search-limits"
OUT="skydex/muse_hiigal/"+ID
OUT2=OUT+"/tables.txt"
files=[("funnel.csv","work/muse_hiigal/funnel.csv"),("controls.csv","work/muse_hiigal/controls.csv"),("point_tier_per_mag.csv","work/muse_hiigal/point_tier_per_mag.csv"),("positive_control_pr726.csv","work/muse_hiigal/positive_control_pr726.csv"),("pixel_verdicts.csv","work/muse_hiigal/pixel_verdicts.csv"),("known_matches.csv","work/muse_hiigal/known_matches.csv"),("theory_colours.csv","work/muse_hiigal/theory_colours.csv"),("simbad_emg_control.csv","work/muse_hiigal/simbad_emg_control.csv")]
with open(OUT2,"w") as fh:
    for name,path in files:
        fh.write("### "+name+"\n")
        if os.path.exists(path):
            try:
                d=pd.read_csv(path)
                if len(d)>60: d=d.head(60)
                fh.write(d.to_csv(index=False))
            except Exception as e:
                fh.write("unreadable "+repr(e)+"\n")
        else:
            fh.write("missing\n")
        fh.write("\n")
    fh.write("### known_log.txt\n")
    if os.path.exists("work/muse_hiigal/known_log.txt"): fh.write(open("work/muse_hiigal/known_log.txt").read())
    fh.write("\n### skydex_matches.txt\n")
    if os.path.exists("work/muse_hiigal/skydex_matches.txt"): fh.write(open("work/muse_hiigal/skydex_matches.txt").read())
    fh.write("\n### calib.json\n")
    if os.path.exists("work/muse_hiigal/calib.json"): fh.write(open("work/muse_hiigal/calib.json").read())
    fh.write("\n### candidates_top_by_kinksig (full rows rebuilt by 01_select.py)\n")
    if os.path.exists("work/muse_hiigal/candidates.csv"):
        d=pd.read_csv("work/muse_hiigal/candidates.csv",dtype={"prog":str})
        cols=[c for c in ["prog","ra","dec","m_f158","kink_band","kink_sig","c106_184","bluecompact_overlap_1p5as"] if c in d]
        fh.write(d.sort_values("kink_sig",ascending=False).head(80)[cols].to_csv(index=False))
print("bundle",OUT2,os.path.getsize(OUT2))
