import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd

R=pd.read_parquet("work/muse_kepgaia4new/match_1087.parquet")
ST=pd.read_csv("work/muse_kepgaia4new/match_stats.csv")
new=pd.read_csv("work/muse_kepgaia4new/new_candidates.csv")
pmgain=pd.read_csv("work/muse_kepgaia4new/pmgain_candidates.csv")
pix=pd.read_csv("work/muse_kepgaia4new/pixel_log.csv")
# visual adjudication (agent viewed stamps 2026-12-13): automated PASS but blended pair = FAIL per frozen criterion
visual_fail={24598:"blended pair: faint cross source 1.4 arcsec from bright star",
             12543:"blended pair: cross source 1.0 arcsec below bright star",
             21751:"ambiguous blob: bright companion ~1.2 arcsec below cross source"}
pix["visual_verdict"]=""
for rid,why in visual_fail.items():
    m=pix.rid==rid
    if m.any(): pix.loc[m,"visual_verdict"]=f"FAIL-visual: {why}"
pix["final_verdict"]=np.where((pix.verdict=="PASS")&(pix.visual_verdict==""),"PASS",
                       np.where(pix.visual_verdict!="",pix.visual_verdict,"FAIL"))
pix.to_csv("work/muse_kepgaia4new/pixel_adjudication.csv",index=False)
claimed=pix[pix.final_verdict=="PASS"].rid.values
new["pixel_checked"]=new.rid.isin(pix.rid.values)
new["pixel_final"]=new.rid.map(dict(zip(pix.rid,pix.final_verdict))).fillna("not checked")
new.to_csv("work/muse_kepgaia4new/new_candidates_adjudicated.csv",index=False)

def s(shift,tier,col):
    r=ST[(ST["shift"]==shift)&(ST.tier==tier)]
    return int(r[col].iloc[0]) if len(r) else -1
lines=[]
lines.append("muse_kepgaia4new summary — Kepler tile (program 1087) x Gaia DR4-new")
lines.append(f"sample {len(R)} (T1 {s('real','T1_le19','n')}, T2 {s('real','T2_19_20','n')}); epoch yr {R.field_yr_used.iloc[0] if 'field_yr_used' in R else ''}")
real=ST[ST["shift"]=='real'].iloc[0]
lines.append(f"DR4 matched1 {int(R.dr4_matched1.sum())}, DR3 matched1 {int(R.dr3_matched1.sum())}, both {int((R.dr4_matched1&R.dr3_matched1).sum())}")
lines.append(f"NEW (a-d) {len(new)} = T1 {int((new.tier_mag=='T1_le19').sum())} + T2 {int((new.tier_mag=='T2_19_20').sum())}; parallax tier {int((new.dr4_plx_snr>=3).sum())}")
lines.append(f"new-nosnr {int(R.is_new_nosnr.sum())}; pmgain (DR4-new on pm list) {len(pmgain)}; materially_improved {int(R.materially_improved.sum())}")
for sh in ("E60","W60","N60","S60"):
    lines.append(f"shift {sh}: new {s(sh,'ALL','dr4_supported_new')}, matched {s(sh,'ALL','dr4_matched1')}")
lines.append(f"new G range {new.dr4_gmag.min():.2f}-{new.dr4_gmag.max():.2f} median {new.dr4_gmag.median():.2f}; PM tot range {new.pm_tot_masyr.min():.1f}-{new.pm_tot_masyr.max():.1f} mas/yr")
lines.append(f"pixel subset {len(pix)}: auto PASS {int((pix.verdict=='PASS').sum())}, final PASS {int((pix.final_verdict=='PASS').sum())}, FAIL {int((pix.final_verdict!='PASS').sum())}")
lines.append("parallax tier objects:")
for _,r in new[new.dr4_plx_snr>=3].iterrows():
    lines.append(f" rid{int(r.rid)} ra{r.ra:.6f} dec{r.dec:.6f} F146 {r.mag_f146:.2f} G {r.dr4_gmag:.2f} plx {r.dr4_parallax:.3f}+-{r.dr4_parallax_err:.3f} (SNR {r.dr4_plx_snr:.1f}, dist {r.plx_dist_pc:.0f} pc) PM {r.pm_tot_masyr:.1f} pixel={r.pixel_final}")
lines.append("pmgain object(s):")
for _,r in pmgain.iterrows():
    lines.append(f" rid{int(r.rid)} ra{r.ra:.6f} dec{r.dec:.6f} dedupe={r.dedupe_match} PMtot {r.pm_tot_masyr:.1f} PMsnr {r.dr4_pm_snr:.1f} G {r.dr4_gmag:.2f}")
txt="\n".join(lines)+"\n"
open("work/muse_kepgaia4new/summary.txt","w").write(txt); print(txt)

# tables bundle
out=[]
out.append("### summary.txt\n"+txt)
out.append("### match_stats.csv\n"+ST.to_string(index=False))
cols=["rid","ra","dec","mag_f146","tier_mag","dr4_id","dr4_gmag","dr4_bp_rp","dr4_pmra","dr4_pmdec","pm_tot_masyr","dr4_pm_snr","dr4_parallax","dr4_parallax_err","dr4_plx_snr","plx_dist_pc","dr4_ruwe","dr4_d_prop","dr3_d_prop","dr3_extended1_5","n_det","n_dates","n_detectors","nn_arcsec","pixel_final"]
out.append("### new_candidates_adjudicated.csv (91 DR4-new)\n"+new[cols].to_csv(index=False))
out.append("### pmgain_candidates.csv\n"+pmgain[[c for c in cols if c!="pixel_final"]].to_csv(index=False) if len(pmgain) else "### pmgain_candidates.csv\n(none)")
out.append("### pixel_adjudication.csv\n"+pix.to_csv(index=False))
try: out.append("### skydex_cones.txt\n"+open("work/muse_kepgaia4new/skydex_cones.txt").read())
except Exception: pass
q=open("work/muse_kepgaia4new/dr4_query_log.txt").read().splitlines()
key=[l for l in q if ("CONTROL" in l or "TOTAL" in l or "FAILED" in l or "NOT CHECKED" in l)]
out.append("### dr4_query_log key lines (canary, failures, totals)\n"+"\n".join(key))
open("work/muse_kepgaia4new/tables.txt","w").write("\n".join(out))
print("tables.txt bytes", os.path.getsize("work/muse_kepgaia4new/tables.txt"))
