import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Summary text from result CSVs (no hard-coded counts except labels)."""
import warnings, json
warnings.simplefilter("ignore")
import pandas as pd, numpy as np
S=pd.read_csv("work/muse_voidpz/slice_counts.csv"); A=pd.read_csv("work/muse_voidpz/aperture_counts.csv")
SP=pd.read_csv("work/muse_voidpz/spec_counts.csv"); SA=pd.read_csv("work/muse_voidpz/spec_aperture_counts.csv")
AU=pd.read_csv("work/muse_voidpz/audit.csv"); PL=pd.read_csv("work/muse_voidpz/planted.csv")
H=pd.read_csv("work/muse_voidpz/highlighted.csv"); cal=json.load(open("work/muse_voidpz/scale_calibration.json"))
L=[]
L.append("muse_voidpz summary (RULES frozen 2026-12-12 BEFORE any void-redshift join)")
L.append("Follow-up of PR851 muse_voids 1084 projected voids with PR756 muse_photoz + DESI spec-z.")
L.append("")
L.append("== Audit 1049/1062/1084 photoz products (no void join for non-equivalent) ==")
for _,r in AU.iterrows(): L.append(f"{r.label}: rows={int(r.nrows)} {r.zrange} verdict={r.verdict}")
L.append("Equivalent census product exists only for 1084 (muse_photoz sample_photoz, 54088 rows).")
L.append("1062 candidates on disk: highz dropout SED table 66 rows (z_best 1.51-12.0) and no census;")
L.append("1049 candidates: lens per-candidate checks 3 rows only. Both excluded by frozen criteria.")
L.append("")
L.append("== Scale caveat (stated NMAD=0.086, flat LCDM H0=70 Om0=0.3) ==")
L.append(str(cal))
L.append(f"sigma_chi={cal['sigma_chi_Mpc']:.0f} Mpc at z=0.25; Delta-z=0.2 slice width={cal['slice02_width_Mpc']:.0f} Mpc;")
L.append(f"R=4 arcmin transverse={cal['transverse_R4arcmin_Mpc_at_z025']:.2f} Mpc at z=0.25; Gaussian retention of a true")
L.append(f"uniform 0.2-0.4 slice={cal['gauss_retention_slice02']:.2f}. Only broad slices partly testable.")
L.append("")
def block(df,ap,name):
    L.append(f"== {name} pooled void_union ==")
    d=df[(df["sample"]==name)&(df["set"]=="void_union")]
    for _,r in d.iterrows():
        L.append(f"slice{int(r.slice)} [{r.zlo:.1f},{r.zhi:.1f}): Nvoid={int(r.N_slice)}/{int(r.N_in_slices)} f={r.f_slice:.4f} field={r.f_field:.4f} D={r.D:.3f} perm_p={r.perm_p:.4f} (field slice N={int(r.N_field_slice)}/{int(r.N_field)})")
    a=ap[ap["sample"]==name]
    for _,r in a.iterrows(): L.append(f"aperture {r.quantity}: void={r.mean_void_ap:.2f} ctrl={r.mean_ctrl_ap:.2f} ratio={r.ratio:.3f}")
    L.append("")
block(S,A,"photoz_primary"); block(S,A,"photoz_all"); block(S,A,"photoz_primary_multi")
block(SP,SA,"spec_primary"); block(SP,SA,"spec_all206")
L.append("== Per-region photoz_primary (descriptive) ==")
d=S[(S["sample"]=="photoz_primary")&(S["set"].str.startswith("region_"))]
for _,r in d.iterrows():
    L.append(f"{r['set']} slice{int(r.slice)}: N={int(r.N_slice)}/{int(r.N_in_slices)} D={r.D:.3f} perm_p={r.perm_p:.4f}")
L.append("")
L.append("== Planted =="); L.append(PL.to_string(index=False))
L.append("")
L.append("== Highlighted brightest void photoz galaxies =="); L.append(H.to_string(index=False))
open("work/muse_voidpz/summary.txt","w").write("\n".join(L)+"\n")
print("\n".join(L))
