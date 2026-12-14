"""muse_lmcflatpix 02_analyze: frozen-gate recount + sensitivity/band summaries
from groups.csv/bands.csv produced by 01_stack (no new pixel reads)."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
g=pd.read_csv("work/muse_lmcflatpix/groups.csv")
b=pd.read_csv("work/muse_lmcflatpix/bands.csv")
lines=[]
meas=g[g.measurable==True]
lines.append(f"groups total {len(g)} measurable {len(meas)} unmeasurable {int((g.measurable!=True).sum())}")
lines.append(f"verdict counts {g.verdict.value_counts().to_dict()}")
for c in ("gate1_cov","gate2_bands","gate3_r"):
    lines.append(f"{c} pass {int((meas[c]==True).sum())}/{len(meas)}")
lines.append(f"all-gates pass {int(((meas.gate1_cov==True)&(meas.gate2_bands==True)&(meas.gate3_r==True)).sum())}")
for prog,gg in meas.groupby("prog"):
    lines.append(f"prog {prog}: n={len(gg)} pass={int((gg.verdict=='REPRODUCIBLE-PIXEL-GAIN').sum())} "
                 f"median A_pix={gg.A_pix.median():.5f} median A_sh={(gg.A_sh1.median()+gg.A_sh2.median())/2:.5f} "
                 f"median A_repro={gg.A_repro.median():.5f} median floor_amp={gg.floor_amp.median():.5f} "
                 f"median r_split={gg.r_split.median():.5f} max r_split={gg.r_split.max():.5f} "
                 f"median r_perm_p95={gg.r_perm_p95.median():.5f}")
# near passes: gate1+gate3 but fail gate2, etc.
for name,m in [("g1 only fail g2", (meas.gate1_cov==True)&(meas.gate2_bands!=True)),
               ("g1+g3 fail g2", (meas.gate1_cov==True)&(meas.gate3_r==True)&(meas.gate2_bands!=True)),
               ("g2+g3 fail g1", (meas.gate2_bands==True)&(meas.gate3_r==True)&(meas.gate1_cov!=True))]:
    lines.append(f"near {name}: {int(m.sum())}")
    for r in meas[m].itertuples():
        lines.append(f" NEAR {r.prog} {r.filt} {r.det} cov={r.cov_split:.3e} floor_cov={10*max(r.cov_roll_med,r.sigma_cov):.3e} A_repro={r.A_repro:.5f} floor_amp={r.floor_amp:.5f} r={r.r_split:.5f} tiles_pos={r.tiles_cov_pos} A_pix={r.A_pix:.5f}")
# top tables
top=meas.sort_values("A_repro",ascending=False).head(20)
lines.append("TOP20 by A_repro:")
for r in top.itertuples():
    lines.append(f" {r.prog} {r.filt} {r.det} A_repro={r.A_repro:.5f} floor_amp={r.floor_amp:.5f} ratio_var={r.cov_split/max(r.cov_roll_med,r.sigma_cov) if max(r.cov_roll_med,r.sigma_cov)>0 else np.nan:.2f} r={r.r_split:.5f} tiles={r.tiles_cov_pos} verdict={r.verdict}")
lines.append("TOP20 by r_split:")
for r in meas.sort_values("r_split",ascending=False).head(20).itertuples():
    lines.append(f" {r.prog} {r.filt} {r.det} r={r.r_split:.5f} A_repro={r.A_repro:.5f} floor_amp={r.floor_amp:.5f} tiles={r.tiles_cov_pos} verdict={r.verdict}")
# per (prog,filt) pass counts (descriptive, no ensemble gate frozen)
for (prog,filt),gg in meas.groupby(["prog","filt"]):
    lines.append(f"PF {prog} {filt}: n={len(gg)} pass={int((gg.verdict=='REPRODUCIBLE-PIXEL-GAIN').sum())} median_floor_amp={gg.floor_amp.median():.5f} median_A_repro={gg.A_repro.median():.5f} median_A_pix={gg.A_pix.median():.5f}")
# band summaries
for bt in ("tile","row","col"):
    bb=b[b.band_type==bt]
    lines.append(f"BAND {bt}: median r={bb.r.median():.5f} median A_repro={bb.A_repro.median():.5f} frac cov>0 {float((bb['cov']>0).mean()):.3f} n={len(bb)}")
# per-group band medians (tile)
tile=b[b.band_type=="tile"]
tm=tile.groupby(["prog","filt","det"]).agg(median_tile_r=("r","median"),median_tile_A_repro=("A_repro","median"),frac_tile_covpos=("cov",lambda s: float((s>0).mean()))).reset_index()
tm.to_csv("work/muse_lmcflatpix/band_medians.csv",index=False)
meas.to_csv("work/muse_lmcflatpix/measurable_groups.csv",index=False)
txt="\n".join(lines)+"\n"
open("work/muse_lmcflatpix/analyze_summary.txt","w").write(txt)
print(txt)
