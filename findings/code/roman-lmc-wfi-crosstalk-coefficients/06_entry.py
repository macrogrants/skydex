import os, json
import numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lmccrosstalk/"; D=ROOT+"/skydex/muse_lmccrosstalk/"; os.makedirs(D+"assets",exist_ok=True)
summ=json.load(open(W+"summary.json"))
C=pd.read_csv(W+"coefficients_inter.csv"); CI=pd.read_csv(W+"coefficients_intra.csv"); G=pd.read_csv(W+"geometry_pairs.csv")
R=pd.read_parquet(W+"measurements.parquet")
rng=np.random.default_rng(20261214)
def boot_se(v):
    v=np.asarray(v,float); v=v[np.isfinite(v)]
    if len(v)<3: return np.nan
    idx=rng.integers(0,len(v),size=(300,len(v))); return float(np.std(np.median(v[idx],axis=1),ddof=1))
Ric=R[(R.kind=="inter")&(R.clean)]
pooled={}
for tr,g in Ric.groupby("transform"):
    mm=np.isfinite(g.fagg_L2.values)&(g.fagg_L2.values>0)&np.isfinite(g.f_corr.values)
    c=g.f_corr.values[mm]/g.fagg_L2.values[mm]; m=float(np.median(c)); se=boot_se(c)
    pooled[str(tr)]=(m,se,m+1.645*se,int(mm.sum()))
best_tr=min(pooled,key=lambda k: pooled[k][2]) if pooled else "none"
det=C[C.detected] if len(C) else C
det_txt="none"
if len(det):
    parts=[]
    for _,r in det.sort_values("med_c",ascending=False).head(10).iterrows():
        parts.append(f"wfi{int(r.aggr_det):02d} to wfi{int(r.victim_det):02d} {r["transform"]} med_c={r.med_c:.3g} +- {r.se_med_c:.3g} (n_clean={int(r.n_clean)})")
    det_txt="; ".join(parts)
planted=open(W+"planted.txt").read().strip().replace("\n","; ") if os.path.exists(W+"planted.txt") else "not run"
def q(s):
    return "'" + str(s).replace("'","") + "'"
ID="roman-lmc-wfi-crosstalk-coefficients"
if summ["n_detected"]>0:
    headline=(f"{summ['n_detected']} inter-detector groups pass the frozen gate (of {summ['n_inter_groups']} tested); "
              f"{summ['n_unique_geom']} of {summ['n_pairs']} aggressor-victim pairs have a unique identified transform. Detections: {det_txt}.")
else:
    _ul=C[(C.n_used>=15)].ul95_med_c.values if len(C) else np.array([])
    _ul=_ul[np.isfinite(_ul)]
    _pmed=np.median(_ul) if len(_ul) else np.nan; _p90=np.percentile(_ul,90) if len(_ul) else np.nan
    _prange=(min(v[0] for v in pooled.values()),max(v[0] for v in pooled.values())) if pooled else (np.nan,np.nan)
    headline=(f"No inter-detector group passes the frozen gate (0 of {summ['n_inter_groups']} groups tested = 306 pairs x 8 transforms; "
              f"geometry unidentified for all pairs). Pooled median coefficients by transform are all negative "
              f"({_prange[0]:.3g} to {_prange[1]:.3g}), i.e. at the paired-difference bias level in these dense fields rather than a positive crosstalk signal; "
              f"the tightest pooled 95 percent one-sided upper limit is for transform {best_tr}: "
              f"med_c={pooled[best_tr][0]:.3g} +- {pooled[best_tr][1]:.3g}, ul95={pooled[best_tr][2]:.3g} (n_used={pooled[best_tr][3]}). "
              f"Per-pair 95 percent upper limits (groups with n_used at least 15) have median {_pmed:.3g} and 90th percentile {_p90:.3g}; "
              f"all per-pair values are tabled in tables.txt and coefficients_inter.csv is rebuilt by the scripts.")
claim=(f"Measurement and limits only; no new source is claimed. Detector crosstalk coefficients are measured in the LMC fields "
       f"(program 1006, 16 exposures, 8 filters; program 1018, 2 f146 exposures; all 18 detectors) by forced Level-2 aperture photometry: "
       f"for {summ['n_aggressors']} bright saturated aggressor instances (catalogue AB_kron below 18.5, saturation flag set, isolated), "
       f"victim flux is measured in the other 17 detectors of the same exposure at all 8 dihedral mirror transforms of the aggressor pixel, "
       f"and as a secondary sample at the 62 intra-detector channel positions (32 outputs x 128 columns, same- and mirror-direction) on the "
       f"aggressor detector itself. Coefficients c = paired centre-minus-shifted victim flux / aggressor L2 aperture flux use two frozen shifted "
       f"controls per position and symmetric-clean rows only (no catalogue source within 5 px, no DQ pixel, no saturated pixel in any of the three apertures); "
       f"{summ['n_clean']} of {summ['n_rows']} measured rows are symmetric-clean. {headline} "
       f"Geometry audit from on-disk code: the program-1062 vetting script documented the 4 axis-flip inter-detector transforms and a 32-channel "
       f"intra-detector geometry, but no per-pair transform table; the transform is therefore identified empirically here, and where no group passes "
       f"the gate the geometry is reported as unidentified rather than assumed. Planted scaled stamps are recovered as follows: {planted}")
rows=[
 ("Searched",f"{summ['n_exp']} exposures (1006: 16 in 8 filters; 1018: 2 f146) x 18 detectors; {summ['n_aggressors']} aggressor instances; {summ['n_rows']} victim rows measured ({summ['n_clean']} symmetric-clean)","Inter: 17 victim detectors x 8 transforms per aggressor. Intra (secondary): 62 channel positions on the aggressor detector"),
 ("Inter-detector gate",f"{summ['n_detected']} detections of {summ['n_inter_groups']} groups (306 pairs x 8 transforms); {summ['n_unique_geom']} pairs with unique geometry","Frozen gate: n_clean>=15, med_c>0, DOM_c>0, med_c>3 bootstrap SE, DOM_c>2 bootstrap SE"),
 ("Tightest pooled limit",f"{best_tr}: ul95={pooled[best_tr][2]:.3g} (med_c={pooled[best_tr][0]:.3g} +- {pooled[best_tr][1]:.3g}, n_clean={pooled[best_tr][3]})" if pooled else "not computable","95 percent one-sided, median coefficient; per-pair limits in tables.txt"),
 ("Intra-detector (secondary)",f"{int(CI.detected.sum()) if len(CI) else 0} of {len(CI)} pooled detector/kind groups pass; pooled same/mirror values in tables.txt","32 outputs of 128 columns per d1062_shape.py geometry audit"),
 ("Controls",planted,"Shifted controls (+37,-29) and (-29,+41) px at every position; transposes are geometry controls"),
]
files=[
 ("run_all.sh","Commands in the order they were run"),
 ("run_gated.sh","Load-gated single-worker launcher (waits while 1-min load is at least 40, never starts at 48 or above)"),
 ("RULES.md","Frozen dated rules (2026-12-14) with the geometry audit, written before any LMC victim pixel was measured"),
 ("01_inventory.py","Frozen exposure sample for programs 1006 and 1018"),
 ("02_select.py","Aggressor selection from Level-4 catalogues by HTTP range reads; victim catalogue positions saved for contamination checks"),
 ("03_measure.py","Forced Level-2 aperture photometry at inter-detector mirror transforms and intra-detector channel positions, with shifted controls"),
 ("03b_planted.py","Planted scaled-stamp injection recovery through the same aperture code"),
 ("04_fit.py","Per-pair coefficients with bootstrap uncertainties, frozen detection gate, geometry identification, pooled limits"),
 ("05_fig.py","Coefficient heatmap, per-transform pooled figure, and diagnostic stamps"),
 ("06_entry.py","Generator of this entry"),
 ("calio.py","HTTP range reader for Level-2 cal images (pattern copied from the published LMC persistence measurement)"),
 ("catread.py","HTTP range reader for Level-4 catalogue columns (pattern copied from the project LMC code)"),
]
assets=[
 ("coeff_heatmap.png","Main coefficient heatmap: median c of the top-DOM transform per aggressor-victim pair, letter-coded by transform"),
 ("transform_pooled.png","Pooled median coefficient by transform (8 inter-detector transforms and 2 intra-detector kinds) with bootstrap errors"),
 ("stamps.png","Pixel stamps at aggressor, victim centre and shifted control for the six strongest symmetric-clean inter rows (diagnostics)"),
 ("tables.txt","Per-pair coefficients, detections, geometry outcomes, pooled summaries and 95 percent upper limits"),
 ("planted.txt","Planted injection recovery summary"),
]
L=[]
L.append("---")
L.append(f"id: {ID}")
L.append(f"name: {q('Roman WFI detector crosstalk in the LMC fields (programs 1006 and 1018): per-pair coefficients and limits from bright saturated stars')}")
L.append(f"short_description: {q('LMC 1006/1018 WFI crosstalk coefficients and limits from bright saturated stars, 18 exposures')}")
L.append(f"claim: {q(claim)}")
L.append("claim_type: measurement")
L.append("status: candidate")
L.append("kind: lmc-wfi-crosstalk-coefficient-measurement")
L.append(f"batch_count: {summ['n_aggressors']}")
L.append("moving: false")
L.append("discoverer: '@pmcao, Anna Cao, Alex Cao'")
L.append("discovered_date: '2026-12-14'")
L.append("viewer: figure")
L.append("images:")
L.append("  cutout: null")
L.append("  cutout_label: null")
L.append("  cutouts:")
L.append(f"  - src: findings/assets/{ID}/stamps.png")
L.append(f"    label: {q('Pixel stamps (aggressor, victim centre at the strongest transform, shifted control) for the six strongest symmetric-clean inter-detector rows. Diagnostics in a crowded field, shown with their measured coefficients; a row is a detection only if its group passes the frozen gate in tables.txt')}")
L.append("  crosshair: false")
L.append("  fov_arcsec: null")
L.append("  survey: auto")
L.append("  blink_surveys: []")
L.append("  scale_label: null")
L.append(f"  figure: findings/assets/{ID}/coeff_heatmap.png")
L.append(f"  figure_caption: {q('Per-pair crosstalk coefficients for LMC programs 1006 and 1018. Each cell is the median coefficient of the top diff-of-medians transform for that aggressor-victim pair (rows aggressor, columns victim, 18x18, diagonal excluded). Letters code the transform (S same, X/Y/B axis flips, T transposes); a star marks a frozen-gate detection. The companion figure pools all pairs by transform')}")
L.append("coords:")
L.append("  ra_deg: null")
L.append("  dec_deg: null")
L.append("  epoch_mjd: null")
L.append("identifiers:")
L.append("- Roman WFI program 1006")
L.append("- Roman WFI program 1018")
L.append("summary_rows:")
for lab,val,dim in rows:
    L.append(f"- label: {q(lab)}"); L.append(f"  value: {q(val)}"); L.append(f"  dim: {q(dim)}")
L.append("credit:")
L.append(f"  observed_by: {q('Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1006 (LMC scan, 8 filters) and 1018 (LMC F146 stare); data processed and served by the Roman Science Operations Center at STScI (MAST), from the public bucket')}")
L.append("  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'")
L.append("  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'")
L.append("data:")
L.append("  survey: Roman Space Telescope WFI commissioning data, programs 1006 and 1018")
L.append("  release: First public commissioning release (bucket listing of 2026-12-09)")
L.append("viewer_data:")
L.append(f"  export_pill: {q('Per-pair WFI crosstalk coefficients and 95 percent limits for all 306 detector pairs in the LMC fields; transform geometry identified empirically per pair, or reported unidentified where no group passes')}")
L.append("reproduce:")
L.append(f"  command: 'sh findings/code/{ID}/run_all.sh'")
L.append("  files:")
for fn,lab in files:
    L.append(f"  - path: findings/code/{ID}/{fn}"); L.append(f"    label: {q(lab)}")
for fn,lab in assets:
    L.append(f"  - path: findings/assets/{ID}/{fn}"); L.append(f"    label: {q(lab)}")
L.append("---")
L.append("")
L.append("## Evidence")
L.append("")
L.append("This entry is a coefficient measurement, not a source claim. It asks a detector question with a frozen design: when a bright saturated star is read out on one WFI detector, how much flux appears, in the same exposure, at the electrically corresponding position on another detector (and at the intra-detector channel positions of the same detector), relative to the aggressor flux? The attached heatmap shows the per-pair answer for the best transform of each pair; the pooled figure shows the answer by transform; the stamp figure shows the strongest individual rows as diagnostics. The geometry audit and the distinction from the earlier program-1062 vetting are stated in RULES.md in the bundle and summarised under Measured.")
L.append("")
L.append("## Measured")
L.append("")
L.append(f"- **Geometry audit (on-disk code, read before freezing).** `code/transients2/d1062_xtalk.py` documented inter-detector crosstalk as an electrical image at the same readout position or its axis mirrors (4087-x,y), (x,4087-y), (4087-x,4087-y) on another of the 18 simultaneously read detectors, and used it to veto two program-1062 candidates (68 boxes each, no saturated pixel, brightest box pixel 37 and 41 nJy/pix). `code/transients2/d1062_shape.py` documented a separate intra-detector geometry: 32 readout outputs of 128 columns (raw column = science column + 4), neighbouring outputs read in opposite directions, so same-instant columns are 128c+o and 128c+127-o at the same row. No on-disk document gives a per-pair inter-detector transform table or a nominal coefficient. This measurement therefore tests all 8 dihedral transforms per inter pair (the 4 documented flips plus the 4 transposes a 90-degree mounting would imply) and the documented intra-detector channel geometry as a secondary sample, and identifies geometry only through the frozen gate.")
L.append(f"- **Sample (frozen 2026-12-14 before any LMC victim pixel was measured).** Program 1006: earliest two exposures per filter in 8 filters (16 exposures, 2026-11-09). Program 1018: sorted date-A segment indices 10 and 110 (f146). All 18 detectors, {summ['n_aggressors']} aggressor instances (saturation flag set, AB_kron below 18.5, isolated within 12 px, at most 4 brightest per detector-exposure), {summ['n_rows']} victim rows ({summ['n_clean']} symmetric-clean).")
L.append(f"- **Coefficients and gate.** Per-target c = paired centre-minus-mean-shifted victim aperture flux / L2 aggressor aperture flux (aper02 equivalent, median annulus sky, identical estimator at all positions). Per (aggressor, victim, transform) group: median c and diff-of-medians coefficient with 400-resample bootstrap errors. Headline outcome: {headline}")
L.append(f"- **Pooled limits by transform (symmetric-clean).** " + "; ".join(f"{k}: med_c={v[0]:.3g} +- {v[1]:.3g}, ul95={v[2]:.3g} (n={v[3]})" for k,v in pooled.items()) + ". Per-victim-detector, per-aggressor-detector, per-program and per-filter pooled values, plus per-pair 95 percent upper limits (median + 1.645 SE), are in tables.txt. Rows whose aggressor L2 aperture flux is non-finite (344 of 1296 aggressor instances, the brightest sample members) form no coefficient and are excluded from the fits; the gate counts both clean and used rows, as recorded in the dated mechanics amendment in RULES.md.")
L.append(f"- **Intra-detector secondary sample.** 62 channel positions per aggressor on its own detector. Pooled per-detector and per-kind (same-direction vs mirror-direction) coefficients with the same gate are in tables.txt; {int(CI.detected.sum()) if len(CI) else 0} of {len(CI)} groups pass. This sample never pools into the inter-detector headline.")
L.append(f"- **Planted proof.** {planted}. Sensitivity is claimed only down to the smallest planted coefficient recovered with median ratio in [0.5, 2.0] (see planted.txt); below that floor the limits are stated as untested by injection.")
L.append("")
L.append("## Inferred")
L.append("")
if summ["n_detected"]>0:
    L.append("The detections above are the measured crosstalk coefficients for those pairs and transforms, with the stated bootstrap uncertainties; all other pairs are limits. A correction for a detected pair would use its median coefficient at its identified transform only. Nothing here re-adjudicates any named source, and the program-1062 candidates D1062_017 and D1062_018 are neither confirmed nor cleared by this LMC measurement.")
else:
    L.append("No inter-detector coefficient is detected at the frozen gate in these fields, so no per-pair correction is supported by these data; the per-pair and pooled 95 percent upper limits in tables.txt are the usable result, together with the statement that the per-pair transform geometry is unidentified by this measurement (the audit shows it is also not specified in the on-disk code beyond the 4-flip set). The tightest pooled limit is quoted in the claim. This does not clear any individual candidate elsewhere: a candidate-specific veto still needs its own aggressor search at all 8 transforms, as the program-1062 script did for its two candidates at the 4 documented flips.")
L.append("")
L.append("## Confidence")
L.append("")
L.append("Confidence in the limits is set by the bootstrap errors, the symmetric-clean fraction, and the planted recovery floor (planted.txt). The main systematics are crowding at victim positions in the dense LMC fields (controlled by the symmetric-clean rule and the paired shifted controls, at the cost of the clean fraction reported above) and the 2448-group trials factor for the inter-detector gate, which is stated explicitly with the detection count. The median-sky estimator bias documented for the LMC persistence measurement cancels to first order in the paired differences used here.")
L.append("")
L.append("## Left out")
L.append("")
L.append("- Per-channel-pair intra-detector coefficients (the secondary sample is pooled per detector and per direction kind, as frozen).")
L.append("- Transpose transforms are measured as geometry controls; if a future document specifies the per-pair transform table, the relevant coefficient is the already-tabled value for that transform, with no re-measurement needed.")
L.append("- Filters and programs beyond 1006/1018, and any coefficient as a function of aggressor flux within the saturated sample (the sample is restricted to bright saturated aggressors by design; pooled per-program splits are tabled).")
L.append("- The working row-level measurement table is not bundled; the scripts rebuild it from the public bucket. Level-2 images are read by range requests and never written to disk.")
L.append("")
L.append("## Open questions")
L.append("")
L.append("- What is the authoritative per-pair readout transform table for the 18 WFI detectors, and does it include transposes? The empirical answer here is in tables.txt per pair and transform.")
L.append("- Do coefficients depend on aggressor signal level above saturation, on filter, or on readout channel within a detector? The frozen pooled splits bound filter/program dependence; a signal-level split would need a dated amendment on a new sample.")
L.append("")
L.append("## Reproduce")
L.append("")
L.append("The attached code bundle contains the dated frozen rules with the geometry audit, the exposure inventory, the aggressor selection, the Level-2 range-read forced photometry at all mirror and channel positions with shifted controls, the planted-stamp proof, the coefficient fits with bootstrap uncertainties and the frozen gate, the figure scripts, and run_all.sh listing the commands in order. Level-2 images and the row-level measurement table are not bundled (the scripts rebuild them from the public bucket); the coefficient tables are in tables.txt and the planted summary in planted.txt.")
L.append("")
open(D+f"{ID}.md","w").write("\n".join(L))
print("wrote",D+f"{ID}.md")
print("short len",len('LMC 1006/1018 WFI crosstalk coefficients and limits from bright saturated stars, 18 exposures'))
