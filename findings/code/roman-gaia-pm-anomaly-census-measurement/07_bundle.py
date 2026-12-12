import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import shutil
from PIL import Image
ROOT="the project root"; W=ROOT+"/work/muse_astrompm"; ID="roman-gaia-pm-anomaly-census-measurement"
D=ROOT+"/skydex/muse_astrompm/"+ID; os.makedirs(D+"/code",exist_ok=True)
for src,dst in [("fig_anomaly.png","fig_anomaly.webp"),("fig_rate_by_G.png","fig_rate_by_G.webp")]:
    im=Image.open(W+"/"+src).convert("RGB"); im.thumbnail((1200,1200)); im.save(D+"/"+dst,"WEBP",quality=82)
if os.path.isdir(W+"/pixel"):
    for f in os.listdir(W+"/pixel"):
        if f.endswith(".webp"): shutil.copy(W+"/pixel/"+f,D+"/"+f)
parts=[]
for name in ["audit_fields.csv","rates.csv","methodB_rates.csv","splits.csv","shifted.csv","injection.csv","agreement_tail.csv","tail_inspect.csv","pixel_verdicts.csv"]:
    parts.append("### "+name+"\n"+open(W+"/"+name).read())
for name in ["canary.txt","controls_summary.txt","RULES.md","RULES_AMENDMENT_canary_2026-12-12.txt"]:
    parts.append("### "+name+"\n"+open(W+"/"+name).read())
open(D+"/tables_bundle.txt","w").write("\n".join(parts)+"\n")
for f in ["01_audit.py","02_canary.py","03_main.py","04_inspect.py","05_pixel.py","06_figs.py","07_bundle.py","09_fill_pixel.py","run_all.sh"]:
    src=ROOT+"/code/muse_astrompm/"+f
    if os.path.exists(src): shutil.copy(src,D+"/code/"+f)
print("bundle done; staged dir files:")
for root,dirs,files in os.walk(D):
    for f in files: print(os.path.join(root,f))
