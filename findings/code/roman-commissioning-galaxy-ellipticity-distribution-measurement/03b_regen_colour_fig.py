import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Targeted regeneration of fig_field_colour.png ONLY (2026-12-12 send-back fix).
# Reads existing bins_perfield.csv; no measurement rerun. Left panel code is
# identical to 03_figures.py; right panel axes corrected (x=tercile, y=rms).
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT="work/muse_galellip"
pf=pd.read_csv(f"{OUT}/bins_perfield.csv")
col=pf[pf.dim=="colour"].copy()
assert len(col)==9, f"expected 9 colour-tercile rows, got {len(col)}"
for prog,g in col.groupby("prog"):
    labs=sorted(g["bin"].astype(str))
    assert labs[0].startswith("T1") and labs[1].startswith("T2") and labs[2].startswith("T3"), (prog,labs)
fig,axes=plt.subplots(1,2,figsize=(11,4.2))
ax=axes[0]
for prog,g in pf[pf.dim=="mag"].groupby("prog"):
    ax.errorbar(g.e_rms_int.values,g["bin"].values,marker="o",capsize=3,label=str(prog))
ax.set_xlabel("intrinsic rms e"); ax.set_ylabel("F158 mag bin"); ax.set_title("Per field, F158"); ax.legend(fontsize=8); ax.grid(alpha=0.3)
ax=axes[1]
OFF={"1049":-0.09,"1062":0.0,"1084":0.09}
for prog,g in col.groupby("prog"):
    g=g.sort_values("bin")
    xx=np.arange(len(g))+OFF[str(prog)]
    ax.errorbar(xx,g.e_rms_int.values,yerr=[g.e_rms_int.values-g.e_rms_int_lo.values,g.e_rms_int_hi.values-g.e_rms_int.values],marker="o",capsize=3,label=str(prog))
ax.set_xticks([0,1,2],["colour T1 (blue)","T2","T3 (red)"]); ax.set_xlabel("colour tercile (per-field baseline)"); ax.set_ylabel("intrinsic rms e"); ax.set_title("By colour tercile, per field"); ax.set_ylim(0.32,0.41); ax.set_xlim(-0.5,2.5); ax.grid(alpha=0.3); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(f"{OUT}/fig_field_colour.png",dpi=150); plt.close(fig)
print("wrote",f"{OUT}/fig_field_colour.png")
print(col.sort_values(["prog","bin"])[["prog","bin","e_rms_int"]].to_string(index=False))
