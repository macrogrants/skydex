import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import shutil
from PIL import Image
ROOT="the project root"; W=ROOT+"/work/muse_astromdistort"; ID="roman-astrometric-distortion-residuals-measurement"
D=ROOT+"/skydex/muse_astromdistort/"+ID; os.makedirs(D+"/code",exist_ok=True)
for src,dst in [("fig_amplitude.png","fig_amplitude.webp"),("fig_vectors.png","fig_vectors.webp")]:
    p=W+"/"+src
    if os.path.exists(p):
        im=Image.open(p).convert("RGB"); im.thumbnail((1200,1200)); im.save(D+"/"+dst,"WEBP",quality=82)
parts=[]
for name in ["audit_fields.csv","audit.txt","canary.txt","per_detector.csv","per_detector_filter.csv","split_half.csv","variogram.csv","shifted.csv","planted.csv","summary_numbers.txt","controls_summary.txt","diag.txt","diag_signal.csv","RULES_AMENDMENT_splithalf_2026-12-13.txt"]:
    p=W+"/"+name
    if os.path.exists(p): parts.append("### "+name+"\n"+open(p).read())
parts.append("### RULES.md\n"+open(W+"/RULES.md").read())
open(D+"/tables_bundle.txt","w").write("\n".join(parts)+"\n")
for f in ["01_audit.py","02_canary.py","03_main.py","04_figs_summary.py","05_diag.py","07_bundle.py","run_all.sh"]:
    src=ROOT+"/code/muse_astromdistort/"+f
    if os.path.exists(src): shutil.copy(src,D+"/code/"+f)
print("bundle done")
for root,dirs,files in os.walk(D):
    for f in files: print(os.path.join(root,f))
