import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
# Visual verdicts entered after viewing stamps (see HANDOFF). Keys: sysidx -> (verdict,note)
VISUAL = {
0: ("PASS-DISTINCT", "two distinct extended galaxies at crosses in F158 and F106; same closest pair as PR819 sys2 (not reclaimed)"),
1: ("PASS-DISTINCT", "four distinct galaxies at crosses; member zooms centred; wide panel truncation handled by own-cell zooms"),
2: ("PASS-DISTINCT", "two distinct extended galaxies at crosses; zooms centred"),
3: ("PASS-DISTINCT", "two distinct extended galaxies at crosses; zooms centred"),
4: ("PASS-DISTINCT", "four distinct galaxies; bright member 1546658 centred with extended halo in zoom; other members clean"),
5: ("PASS-DISTINCT", "three distinct galaxies at crosses; member 686934 sits in diffuse light but own zoom is centred; artefacts only at stamp edges"),
6: ("PASS-DISTINCT", "two distinct extended galaxies at crosses"),
7: ("PASS-DISTINCT", "three distinct galaxies; central member 3063851 is a large tilted galaxy; outer members off-panel but zooms centred"),
8: ("PASS-DISTINCT", "three distinct galaxies at crosses; zooms centred"),
9: ("PASS-DISTINCT", "two distinct extended galaxies at crosses"),
10: ("PASS-DISTINCT", "three distinct compact galaxies at crosses; zooms centred"),
11: ("PASS-DISTINCT", "three distinct galaxies at crosses; white artefacts in corners of zoom for 1916048 are away from centre"),
12: ("PASS-DISTINCT", "three distinct galaxies at crosses; wide panel truncation handled by zooms"),
13: ("PASS-DISTINCT", "two distinct extended galaxies at crosses"),
14: ("PASS-DISTINCT", "two distinct extended galaxies at crosses"),
15: ("PASS-DISTINCT", "two distinct extended galaxies at crosses"),
}
Q=pd.read_csv("work/muse_clusterpairs/pixel_quant.csv")
S=pd.read_csv("work/muse_clusterpairs/systems_core.csv")
P=pd.read_parquet("work/muse_photoz/sample_photoz.parquet").set_index("sid")
rows=[]
for s in S.itertuples():
    mem=[int(x) for x in str(s.members).split(";")]
    verdict,note=VISUAL.get(int(s.root) if False else None,("AMBIGUOUS","not entered"))
    rows.append((s,mem))
# VISUAL keyed by sysidx in ranking order (03_pixel SEL order = systems_core.csv order)
out=[]
for si,s in enumerate(S.itertuples()):
    mem=[int(x) for x in str(s.members).split(";")]
    verdict,note=VISUAL.get(si,("AMBIGUOUS","visual verdict not entered"))
    q=Q[Q.sysidx==si]
    # colour dissimilarity
    cols=[]
    flag=""
    if all(int(m) in P.index for m in mem):
        sub=P.loc[mem]
        d1=float(sub.m_f129.max()-sub.m_f129.min()) if False else 0.0
        # use colour columns if present
        try:
            dc1=abs(float(sub.c129_158.iloc[0]-sub.c129_158.iloc[1])) if len(mem)>=2 else np.nan
            dc2=abs(float(sub.c106_129.iloc[0]-sub.c106_129.iloc[1])) if len(mem)>=2 else np.nan
        except Exception:
            dc1=dc2=np.nan
    else:
        dc1=dc2=np.nan
    if np.isfinite(dc1) and np.isfinite(dc2) and (abs(dc1)>0.5 or abs(dc2)>0.5): flag="PROJECTION-SUSPECT-COLOUR"
    out.append(dict(sysidx=si,members=";".join(map(str,mem)),n_members=len(mem),minpair=f"{mem[0]}-{mem[1]}" if len(mem)>=2 else "",theta=float(s.min_theta),n_edges=int(s.n_edges),cluster=int(s.cluster),verdict=verdict,note=note,colour_flag=flag,dcol_129_158_firstpair=dc1 if "dc1" in dir() else np.nan,dcol_106_129_firstpair=dc2 if "dc2" in dir() else np.nan,
        max_peak_offset_px=float(q.peak_offset_px.max()) if len(q) else np.nan,min_aperture_snr=float(q.aperture_snr_r5.min()) if len(q) else np.nan))
O=pd.DataFrame(out); O.to_csv("work/muse_clusterpairs/system_verdicts.csv",index=False)
# per-member verdict table (input to checks)
M=Q.copy(); M["verdict_system"]=[VISUAL.get(int(i),("AMBIGUOUS",""))[0] for i in M.sysidx]
M["latent_test"]=["NOT_APPLICABLE" if (np.isfinite(r.ncov_f158) and r.ncov_f158>=2) else "NOT_CHECKED" for r in M.itertuples()]
M.to_csv("work/muse_clusterpairs/pixel_verdicts.csv",index=False)
print(O.to_string(index=False)); print(M[["sysidx","sid","peak_offset_px","aperture_snr_r5","verdict_system","latent_test"]].to_string(index=False))
