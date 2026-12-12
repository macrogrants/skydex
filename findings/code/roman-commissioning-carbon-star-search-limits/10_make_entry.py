import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
from PIL import Image
W="work/muse_carbonstars"
ID="roman-commissioning-carbon-star-search-limits"
OUTDIR="skydex/muse_carbonstars/"+ID
os.makedirs(OUTDIR,exist_ok=True)
F=pd.read_csv(W+"/funnel_carbon.csv",dtype={"prog":str})
def fin(p,c):
    g=F[(F.prog==p)&(F.control==c)]
    return float(g.iloc[-1].n) if len(g) else 0.0
def fsd(p,c):
    g=F[(F.prog==p)&(F.control==c)]
    return float(g.iloc[-1].sd) if len(g) and pd.notna(g.iloc[-1].sd) else 0.0
passed=pd.DataFrame()
if os.path.exists(W+"/pixel_passed_carbon.csv"):
    passed=pd.read_csv(W+"/pixel_passed_carbon.csv",dtype={"prog":str})
print("pixel_passed rows",len(passed))
examples=[]
try:
    V=pd.read_csv(W+"/pixel_verdicts_carbon.csv",dtype={"prog":str})
    picks=[]
    for prog in ["1062","1084","1049"]:
        g=V[(V.prog==prog)&(V.pixel_pass==True)]
        if len(g):
            picks.append(g.iloc[0])
    if not picks and len(V):
        picks=[V.iloc[0]]
    for r in picks:
        src=W+"/cutouts/"+str(r.cid)+".png"
        if not os.path.exists(src):
            continue
        dst=OUTDIR+"/example_"+str(r.cid)+".webp"
        Image.open(src).convert("RGB").save(dst,quality=70)
        examples.append((os.path.basename(dst),"Program "+str(r.prog)+" example cutout "+str(r.cid)+" in the colour filters, cross at catalogue position; verdict in tables"))
        print("example",dst,os.path.getsize(dst))
except Exception as e:
    print("examples failed",repr(e))
for fn in ["funnel_controls.png","colour_colour.png","injection_recovery.png","colours_hist.png"]:
    src=W+"/figs/"+fn
    if os.path.exists(src):
        dst=OUTDIR+"/"+fn.replace(".png",".webp")
        Image.open(src).convert("RGB").save(dst,quality=75)
tpl=open("code/muse_carbonstars/entry_template.txt").read()
cuts=[]
for fn,lab in examples:
    cuts.append("  - src: findings/assets/"+ID+"/"+fn+"\n    label: \""+lab+"\"")
for fn in ["funnel_controls.webp","colour_colour.webp","injection_recovery.webp","colours_hist.webp"]:
    if os.path.exists(OUTDIR+"/"+fn):
        cuts.append("  - src: findings/assets/"+ID+"/"+fn+"\n    label: \"Attached figure "+fn+"\"")
tpl=tpl.replace("__CUTOUTS__","\n".join(cuts) if cuts else "  []")
try:
    V=pd.read_csv(W+"/pixel_verdicts_carbon.csv",dtype={"prog":str})
    ps="; ".join([str(p)+": "+str(int(((V.prog==p)&(V.pixel_pass==True)).sum()))+"/"+str(int((V.prog==p).sum())) for p in ["1062","1084","1049"] if (V.prog==p).any()])
    tpl=tpl.replace("__PIXEL_SUMMARY__",ps)
    tpl=tpl.replace("__PIXEL_DETAIL__","Pixel verdict counts by field: "+ps+". Full per-candidate verdicts, epoch counts, latent outcomes, SIMBAD/NED/Gaia matches and Skydex matches are in the attached tables. No pixel-passed source is claimed as a new carbon star in this entry: the population counts are below shuffled controls in all fields, and any clean red point source in the tables is a tentative colour candidate at most, consistent also with a late-M/L dwarf or a compact galaxy.")
except Exception as e:
    tpl=tpl.replace("__PIXEL_SUMMARY__","see tables")
    tpl=tpl.replace("__PIXEL_DETAIL__","Pixel tables are attached.")
try:
    K=pd.read_csv(W+"/known_matches_carbon.csv")
    tpl=tpl.replace("__KNOWN_SUMMARY__","SIMBAD/NED cones run on pixel passers; see known_matches table (rows="+str(len(K))+")")
except Exception:
    tpl=tpl.replace("__KNOWN_SUMMARY__","see tables")
open(OUTDIR+"/"+ID+".md","w").write(tpl)
print("entry written")
