import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import glob, numpy as np, pandas as pd
from PIL import Image
ID="roman-commissioning-red-extended-galaxy-search-limits"
S=f"skydex/muse_redextended/{ID}"
os.makedirs(S,exist_ok=True)
W="work/muse_redextended"
# ranked-only 1049 passers for bundle (full 3463-row table stays in work/, scripts rebuild it)
try:
    P=pd.read_csv(f"{W}/results/passers_1049.csv")
    P[P.in_ranked==True].to_csv(f"{W}/results/passers_1049_ranked40.csv",index=False)
except Exception as e:
    print("1049 ranked subset fail",e)
# tables.txt bundle
parts=[]
def add(name,path):
    if os.path.exists(path):
        parts.append(f"### {name}\n"+open(path,errors="ignore").read())
add("selection_summary.json",f"{W}/results/selection_summary.json")
add("counts_by_magbin.csv",f"{W}/results/counts_by_magbin.csv")
add("injections.csv",f"{W}/results/injections.csv")
add("calib.json",f"{W}/calib.json")
for p in ["1062","1084"]:
    add(f"passers_{p}.csv",f"{W}/results/passers_{p}.csv")
add("passers_1049_ranked40.csv",f"{W}/results/passers_1049_ranked40.csv")
for p in ["1062","1084","1049"]:
    add(f"pixel_{p}.csv",f"{W}/results/pixel_{p}.csv")
add("known_matches.csv",f"{W}/results/known_matches.csv")
add("known_log.txt",f"{W}/results/known_log.txt")
add("skydex_matches.csv",f"{W}/results/skydex_matches.csv")
open(f"{S}/tables.txt","w").write("\n".join(parts))
print("tables.txt bytes",os.path.getsize(f"{S}/tables.txt"))
# convert figures + tentative stamps to webp <=150KB
def to_webp(src,dst,maxkb=145):
    if not os.path.exists(src): print("missing",src); return
    im=Image.open(src).convert("RGB")
    for q in [80,65,50,35]:
        im.save(dst,"WEBP",quality=q)
        if os.path.getsize(dst)<=maxkb*1000: break
    print(dst,os.path.getsize(dst))
to_webp(f"{W}/figures/size_mag.png",f"{S}/size_mag.webp")
to_webp(f"{W}/figures/colour_colour.webp".replace(".webp",".png"),f"{S}/colour_colour.webp")
# tentative passers: 1062 x1, 1084 x2 (263.657983 excluded: known DESI z0.384 galaxy)
tent=[("1062",59.031507,-49.199719),("1084",265.586673,73.123791),("1084",264.036508,73.245849)]
for prog,ra,dec in tent:
    P=pd.read_csv(f"{W}/results/pixel_{prog}.csv")
    r=P[(np.abs(P.ra-ra)<1e-4)&(np.abs(P.dec-dec)<1e-4)].iloc[0]
    src=f"{W}/stamps/{prog}/stamp_{prog}_{r.cell}_{ra:.4f}_{dec:.4f}.png"
    fn=f"passer_{ra:.4f}_{dec:+.4f}.webp".replace("-","m").replace("+","p")
    to_webp(src,f"{S}/{fn}")
print("bundle done")
