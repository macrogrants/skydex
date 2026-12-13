import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Summary numbers for muse_voiddwarfs final report (reads counts.json, checked.csv)."""
import json, numpy as np, pandas as pd
C=json.load(open("work/muse_voiddwarfs/counts.json"))
L=[f"muse_voiddwarfs summary (RULES frozen 2026-12-13; 2D projected voids only, inherited caveat)"]
for p in ["1049","1062","1084"]:
    c=C["per_field"][p]
    L.append(f"{p}: Tier1 void {c['n_tier1_void']} ctrl {c['n_tier1_ctrl']}; areas deg2 void {c['area_void_deg2']:.3f} ctrl {c['area_ctrl_deg2']:.3f}; "
             f"rates {c['rate_void_per_deg2']:.0f}+-{c['rate_void_err']:.0f} vs {c['rate_ctrl_per_deg2']:.0f}+-{c['rate_ctrl_err']:.0f} per deg2; ratio {c['rate_ratio']:.3f}+-{c['rate_ratio_err']:.3f}; "
             f"Tier1 frac of parent void {c['frac_tier1_of_parent_void']:.3f} ctrl {c['frac_tier1_of_parent_ctrl']:.3f}; photoz: {c.get('photoz_note','')}")
    if "photoz_median_void" in c:
        L.append(f"  1084 photoz descriptive: matched void {c.get('photoz_matched_void')} ctrl {c.get('photoz_matched_ctrl')}; median z void {c.get('photoz_median_void')} ctrl {c.get('photoz_median_ctrl')} (wave-3 NMAD 0.086 valid z<0.5 only, slope 0.24)")
p=C["pooled"]
L.append(f"POOLED: void {p['n_tier1_void']} ctrl {p['n_tier1_ctrl']}; areas {p['area_void_deg2']:.3f}/{p['area_ctrl_deg2']:.3f} deg2; ratio {p['rate_ratio']:.3f}+-{p['rate_ratio_err']:.3f} (Poisson only; cosmic variance/depth steps not folded in)")
try:
    O=pd.read_csv("work/muse_voiddwarfs/checked.csv")
    L.append("")
    L.append(f"Tier-2 pixel: n={len(O)} quant_pass={int((O.pixel_quant_pass==True).sum())} pixel_pass={int((O.pixel_pass==True).sum())}")
    L.append("visual classes: "+", ".join(f"{k}={v}" for k,v in O.visual_class.value_counts().sort_index().items()))
    L.append(O[["tid","prog","region_id","ra","dec","m158","snr_r05","ratio","visual_class","pixel_pass","dedupe_flag","skydex_10as","simbad_10as"]].to_string(index=False))
except Exception as e:
    L.append(f"checked.csv not available yet ({e})")
s="\n".join(L); print(s,flush=True)
open("work/muse_voiddwarfs/summary.txt","w").write(s+"\n")
