import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
RES="work/muse_bcglens/results"
txt=open(f"{RES}/verdict.txt").read()
i=txt.find("FA3128-1 VERDICT")
body=txt[i:]
ctrl=open(f"{RES}/controls_ridgewindow.txt").read().strip()
pre=("CONTROLS (script 13, same ridge-window machinery at frozen control centres, Amendment A3;\n"
     "the first control metric printed by script 12 (max PA span of any peaks in a radial window) was\n"
     "flawed - peaks from ordinary galaxies occur at almost all PAs - and is superseded by this run):\n"+ctrl+"\n"
     "Interpretation: control centres give longest contiguous >5sigma ridge-window runs of 15-70 deg\n"
     "(CTRL4 70 deg, the most galaxy-rich control), vs the BCG strand clean PA span 178-292 deg (114 deg;\n"
     "135-160 deg including <=1-bin gaps in the window machinery). The strand run exceeds every control.\n\n")
open(f"{RES}/verdict.txt","w").write(pre+body)
print("fixed")
