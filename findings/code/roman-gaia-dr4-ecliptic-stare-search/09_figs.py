import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import pandas as pd, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

W="work/muse_gaiadr4ecliptic"; OUT=f"{W}/figs"; os.makedirs(OUT,exist_ok=True)
fp=pd.read_csv(f"{W}/footprint_audit.csv")

# Fig1: footprint sky map (two panels: all fields overview with RA wrap split at 180 handled by plotting ra as-is, gaps)
fig,axes=plt.subplots(1,2,figsize=(10,4.2))
ax=axes[0]
for _,r in fp.iterrows():
    ax.add_patch(Rectangle((r.ra_min,r.dec_min), r.ra_max-r.ra_min, r.dec_max-r.dec_min, fill=False, edgecolor="#444444", lw=0.7))
    ax.text(r.ra_min, r.dec_max+0.15, r.field.replace("s1020_","p").replace("1083_",""), fontsize=5, rotation=0)
ax.set_xlabel("RA (deg)"); ax.set_ylabel("Dec (deg)"); ax.set_title("Roman footprints: 1020 (19 fields) + 1083 Orion/303", fontsize=9)
ax.set_xlim(75,345); ax.grid(alpha=0.3)
# shortlist positions
try:
    D=pd.read_csv(f"{W}/dispositioned_shortlist.csv")
    cols={"A_dr4only":"crimson","B_vari":"darkorange","C_highpm":"royalblue"}
    for cat,g in D.groupby("category"):
        ax.scatter(g.roman_ra,g.roman_dec,s=14,c=cols.get(cat,"k"),label=cat,alpha=0.85,edgecolors="none")
    ax.legend(fontsize=7,loc="lower left")
except Exception as e:
    ax.text(80,70,f"shortlist overlay failed: {e!r}",fontsize=8)
ax=axes[1]
try:
    ms=pd.read_csv(f"{W}/match_stats.csv")
    ms=ms[ms.table=="dr4"]
    x=np.arange(len(ms))
    ax.bar(x-0.2, ms.n_match1, width=0.4, label="real 1as")
    ax.bar(x+0.2, ms.ctrl_max, width=0.4, label="max shifted 60as control")
    ax.set_xticks(x); ax.set_xticklabels(ms.field.str.replace("s1020_","p").str.replace("1083_",""), rotation=60, fontsize=6)
    ax.set_yscale("log"); ax.set_ylabel("DR4 sources matched to Roman sample")
    ax.set_title("DR4 primary matches vs shifted controls", fontsize=9); ax.legend(fontsize=8); ax.grid(alpha=0.3,which="both")
except Exception as e:
    ax.text(0.1,0.5,f"match_stats failed {e!r}",fontsize=9)
fig.tight_layout()
fig.savefig(f"{OUT}/fig_footprints_counts.png", dpi=130)
print("saved fig_footprints_counts", os.path.getsize(f"{OUT}/fig_footprints_counts.png"), flush=True)
plt.close(fig)

# Fig2: A rank vs G, C pm, B verdict summary as text-free scatter
fig,axes=plt.subplots(1,2,figsize=(10,4.2))
try:
    A=pd.read_csv(f"{W}/candidates_A.csv")
    ax=axes[0]
    if len(A):
        ax.scatter(A.phot_g, A.rank_score, s=8, c="crimson", alpha=0.7)
        ax.axhline(3,color="k",lw=0.8,ls="--")
        ax.set_yscale("log")
    ax.set_xlabel("Gaia DR4 G mag"); ax.set_ylabel("max(plx S/N, PM S/N)")
    ax.set_title(f"A: DR4-only Roman matches (n={len(A)})",fontsize=9); ax.grid(alpha=0.3,which="both")
except Exception as e:
    axes[0].text(0.1,0.5,f"A failed {e!r}",fontsize=9)
try:
    C=pd.read_csv(f"{W}/candidates_C.csv")
    ax=axes[1]
    if len(C):
        ax.scatter(C.phot_g, C.pm_tot, s=10, c="royalblue", alpha=0.8)
        ax.axhline(100,color="k",lw=0.8,ls="--")
    ax.set_xlabel("Gaia G mag"); ax.set_ylabel("PM total (mas/yr)")
    ax.set_title(f"C: high-PM DR4 (PM>100, S/N>=5) n={len(C)}",fontsize=9); ax.grid(alpha=0.3,which="both")
except Exception as e:
    axes[1].text(0.1,0.5,f"C failed {e!r}",fontsize=9)
fig.tight_layout()
fig.savefig(f"{OUT}/fig_A_C_scatter.png", dpi=130)
print("saved fig_A_C_scatter", os.path.getsize(f"{OUT}/fig_A_C_scatter.png"), flush=True)
plt.close(fig)
print("FIGS DONE")
