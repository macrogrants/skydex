import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import json
import numpy as np, pandas as pd
OUT="work/muse_m13halo"; ID="roman-m13-1055-stare-psf-halo-wing-profile-measurement"
SKY=f"skydex/muse_m13halo/{ID}"
CODEDIR=f"findings/code/{ID}"
def fmt_mu(v):
    try: v=float(v)
    except Exception: return "n/a (non-positive stack)"
    return f"{v:.2f}" if v==v else "n/a (non-positive stack)"
def rr(x):
    return f"{x:.2f}" if isinstance(x,(int,float)) and x==x else "None"
def main():
    os.makedirs(SKY,exist_ok=True)
    S=json.load(open(f"{OUT}/summary.json")); S2=json.load(open(f"{OUT}/summary2.json")) if os.path.exists(f"{OUT}/summary2.json") else {}
    pooled=pd.read_csv(f"{OUT}/profile_pooled.csv")
    dsc=pd.read_csv(f"{OUT}/detector_scatter.csv") if os.path.exists(f"{OUT}/detector_scatter.csv") else pd.DataFrame()
    rex=pd.read_csv(f"{OUT}/stack_f146_radial_excess.csv") if os.path.exists(f"{OUT}/stack_f146_radial_excess.csv") else pd.DataFrame()
    def get(filt,visit,bin_):
        g=pooled[(pooled.filt==filt)&(pooled.visit==visit)&(pooled.bin==bin_)]
        return float(g.mu.iloc[0]) if len(g) else np.nan
    binsel=[(6,"4.4-6.6 arcsec"),(9,"13.2-17.6 arcsec"),(12,"33-44 arcsec"),(15,"82.5-110 arcsec")]
    groups=sorted(pooled.groupby(["filt","visit"]).groups.keys())
    headline=[]
    for filt,visit in groups:
        sub=pooled[(pooled.filt==filt)&(pooled.visit==visit)]
        vals="; ".join([f"{lab}: mu={fmt_mu(get(filt,visit,b))} mag/arcsec2" for b,lab in binsel])
        headline.append(f"- **{filt} {visit}** (median star AB {float(sub.median_star_mag.iloc[0]):.2f}, n={int(sub.n_stars.iloc[0])} bright stars in first bin): {vals}.")
    headline="\n".join(headline)
    detlines=[]
    for filt,visit in [("F146","visit01"),("F146","visit02"),("F158","visit02"),("F062","visit02")]:
        for b,lab in binsel:
            g=dsc[(dsc.filt==filt)&(dsc.visit==visit)&(dsc.bin==b)] if len(dsc) else pd.DataFrame()
            if len(g):
                r=g.iloc[0]; detlines.append(f"{filt} {visit} {lab}: detector mu range {fmt_mu(r.mu_min)} to {fmt_mu(r.mu_max)} (median {fmt_mu(r.mu_med)}, {int(r.n_det)} detectors)")
    detlines="\n".join(f"- {x}" for x in detlines) if detlines else "- not available"
    radlines=[]
    if len(rex):
        for s,g in rex.groupby("radial_stratum"):
            for b,lab in binsel:
                r=g[g.bin==b]
                if len(r):
                    r=r.iloc[0]; radlines.append(f"F146 stratum {s}: bin {lab}: bright mu={fmt_mu(r.mu_bright)}, excess over offset={float(r.excess_over_offset):.3f} nJy/pix (bright {float(r.bright_mean):.3f}, offset {float(r.offset_mean):.3f}; n_bright={int(r.n_bright)}, n_offset={int(r.n_offset)})")
    radlines="\n".join(f"- {x}" for x in radlines) if radlines else "- not available"
    tierlines=[]
    for fn,lab in (("stack_brightB_excess.csv","Tier B (is_extended complement, Amendment A1)"),("stack_brightC_excess.csv","Tier C core diagnostic (nn 2-3 arcsec, r<5 arcmin, Amendment A1)")):
        p=f"{OUT}/{fn}"
        if os.path.exists(p):
            df=pd.read_csv(p)
            for (filt,visit),g in df.groupby(["filt","visit"]):
                for b,bl in [(6,"4.4-6.6 arcsec"),(12,"33-44 arcsec")]:
                    r=g[g.bin==b]
                    if len(r):
                        r=r.iloc[0]; tierlines.append(f"{lab} {filt} {visit} bin {bl}: bright mu={fmt_mu(r.mu_bright)}, excess over offset={float(r.excess_over_offset):.3f} nJy/pix (n_bright={int(r.n_bright)}, n_offset={int(r.n_offset)})")
    tierlines="\n".join(f"- {x}" for x in tierlines) if tierlines else "- Tier B/C tables attached; see summary2 tierB/tierCcore wing radii."
    wl=S2.get("wing_radii_inner",{}); wllines=[]
    for k,v in sorted(wl.items()):
        wllines.append(f"- {k}: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at {rr(v.get('excess_r_mu26'))} / {rr(v.get('excess_r_mu27'))} / {rr(v.get('excess_r_mu28'))} arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).")
    wllines="\n".join(wllines)
    wlrad=S2.get("wing_radii_inner_f146_radial",{}); wlradlines=[]
    for k,v in sorted(wlrad.items()):
        wlradlines.append(f"- F146 radial stratum {k}: excess-over-offset wing mu reaches 26/27/28 at {rr(v.get('excess_r_mu26'))} / {rr(v.get('excess_r_mu27'))} / {rr(v.get('excess_r_mu28'))} arcsec (annuli up to 6.6 arcsec only).")
    wlradlines="\n".join(wlradlines) if wlradlines else "- not available"
    sat=S.get("sat_counts",{}); sat_txt=json.dumps(sat)
    g=pooled[(pooled.filt=="F146")&(pooled.visit=="visit01")].sort_values("r_cen_as")
    if not len(g) and len(pooled): g=pooled.sort_values("r_cen_as")
    pts="\n".join([f"      - [{float(r.r_cen_as):.3f}, {float(r.mu):.3f}, 0.0]" for r in g.itertuples() if r.mu==r.mu])
    n_b=S.get("n_bright_stars",0); n_f=S.get("n_faint_stars",0); n_o=S.get("n_offset_stars",0); n_e=S.get("n_exposures",0)
    claim=(f"A frozen measurement of the Roman WFI bright-star PSF wing (halo) profile in the M13 staring field (program 1055) from "
           f"single-exposure Level-2 detector images ({n_e} exposures: F146 stare, dither NONE, every 180th exposure in each of the two visits, plus the first visit-02 exposure in each of F062, F087, F106, F129, F158, F184 and F213; all 18 detectors). "
           f"{n_b} unsaturated bright stars (AB 16.0-18.5, nearest neighbour beyond 3 arcsec, full 110 arcsec stamp), {n_f} faint-star controls scaled by flux and {n_o} offset-centre controls are processed identically to the deep-field per-detector halo measurement (muse_psfhalo, programs 1049/1062) and are not a repeat of it: this field is the crowded M13 globular-cluster stare, so every F146 stack is also split by cluster-centric radial stratum (core r<5 arcmin, mid 5-10 arcmin, outer >=10 arcmin from 250.4234, +36.4615) as a mandatory crowding control, with the neighbour-masked fraction and the isolated-star yield per stratum tabulated. "
           f"The azimuthally averaged wing is reported as surface brightness mu(r) and as a fraction of the star flux per arcsec2 in 16 annuli from 0 to 110 arcsec, per filter, visit and detector and per radial stratum. No source candidate is claimed; this is the wing calibration for faint-source work in the crowded stare.")
    short="M13 (program 1055) staring-field bright-star PSF wing profiles to 110 arcsec, split by cluster radius"
    codefiles=[("run_all.sh","attached code bundle run_all.sh"),("RULES.md","attached dated frozen rules muse_m13halo"),("gated_run.py","attached file gated_run.py"),("calio.py","attached file calio.py"),("profilelib.py","attached file profilelib.py"),
               ("00_stepzero.py","attached file 00_stepzero.py"),("00b_diag.py","attached file 00b_diag.py"),("01_select.py","attached file 01_select.py"),("02_planted.py","attached file 02_planted.py"),("03_measure.py","attached file 03_measure.py"),
               ("04_summary.py","attached file 04_summary.py"),("04b_excess.py","attached file 04b_excess.py"),("05_figures.py","attached file 05_figures.py"),("05b_figfix.py","attached file 05b_figfix.py"),("05c_figfix2.py","attached file 05c_figfix2.py"),("06_make_entry.py","attached file 06_make_entry.py"),("tables.txt","attached file tables.txt")]
    files_yaml="\n".join([f"  - path: {CODEDIR}/{fn}\n    label: '{lab}'" for fn,lab in codefiles])
    entry=f"""---
id: {ID}
name: 'Roman M13 (1055) stare PSF halo: bright-star wing radial profiles split by cluster radius'
short_description: '{short}'
claim: '{claim}'
claim_type: measurement
status: candidate
kind: psf-halo-wing-profile-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-14'
viewer: figure
images:
  figure: findings/assets/{ID}/fig_profile_filter.png
  figure_caption: 'Azimuthally averaged bright-star wing surface brightness for M13 program 1055 (mu_AB at left, fainter is larger; fractional profile at right). Crosses in the left panel are the flux-scaled faint-star control stack. F146 stare lines are the two visits; single-exposure secondary filters are visit 02.'
  cutouts:
  - src: findings/assets/{ID}/fig_radial.png
    label: 'Mandatory crowding split: F146 wing mu (left) and bright-minus-offset excess (right) per cluster-radial stratum (core r<5, mid 5-10, outer >=10 arcmin).'
  - src: findings/assets/{ID}/fig_profile_detector.png
    label: 'Per-detector F146 wing mu at four annuli: visit 01 primary (left); visit 02 Tier B (right, primary yield is zero in visit 02 - see Amendment A1).'
  - src: findings/assets/{ID}/fig_stamps.png
    label: 'Example bright-star stamps (log stretch, background-subtracted) with annuli at 4.4, 17.6 and 44 arcsec marked; first kept star per filter and visit.'
  - src: findings/assets/{ID}/fig_controls.png
    label: 'Controls: offset-centre stack (expect zero) and quadrant anisotropy aligned versus rotated.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1055 M13 stare F146 halo wing profile
- M13 globular cluster staring field 1055 PSF wing radial strata
summary_rows:
- label: Sample
  value: '{n_e} exposures, program 1055 only, {len(groups)} filter-visit groups x 18 detectors; {n_b} bright stars kept'
  dim: 'AB 16.0-18.5, S/N>20, neighbour >3 arcsec, 1020 pix margin, unsaturated core; saturation counts in tables'
- label: Wing profile
  value: 'mu(r) and SB(r)/F_star in 16 annuli, 0-110 arcsec'
  dim: 'per filter, visit and detector, and per cluster-radial stratum; masked mean per annulus, image background subtracted'
- label: Radial crowding splits
  value: 'core r<5, mid 5-10, outer >=10 arcmin from M13 centre'
  dim: 'F146 stacks per stratum with bright-minus-offset excess and masked-fraction/yield tables'
- label: Controls
  value: '{n_f} flux-scaled faint stars, {n_o} offset centres, rotated-quadrant comparison'
  dim: 'offset stack and quadrant RMS in fig_controls.png and summary tables'
- label: Saturation cost
  value: '{sat_txt}'
  dim: 'stars with a SATURATED DQ pixel within 2 arcsec of centre are excluded, by tested rank'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055 (M13 stare); data processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1055 M13 stare
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Bright-star wing surface brightness vs radius, 1055 F146 visit 01 pooled over detectors
  plot:
    mode: line
    x_label: Radius (arcsec)
    y_label: Wing mu (AB mag/arcsec2)
    y_ref: 27.0
    series:
    - label: '1055 F146 visit01 bright-star wing'
      color: "#257de0"
      points:
{pts}
reproduce:
  command: 'bash findings/code/{ID}/run_all.sh (run from the project root on kurn; each step load-gated: start only while 1-min load <40, never >=48, 1 worker, nice -n 19 ionice -c3, single-threaded; rebuilds the tables from the public bucket L2/L4 products by range-request reads, no large images retained)'
  data_inputs: 'Public Roman bucket roman/public/1055: L2 _cal.asdf data/dq blocks and L4 _cat.parquet catalogues (anonymous read-only range requests); exposure index data/index/exposures_1055.csv in the project repository; M13 centre (250.4234, +36.4615) from the visit-01 exposure target. Frozen dated rules are attached (RULES.md); the step-zero catalogue inventory (counts only, by filter, visit, magnitude, isolation and cluster-radial stratum) preceded the freeze and no L2 pixel profile was measured before it.'
  files:
{files_yaml}
---

## Evidence
The measurement uses single-exposure Level-2 detector images (data and DQ blocks read by HTTP range requests), not L3 coadds or the aggregated stare catalogues, so every profile is attributable to one detector, filter and visit. Stars come from the Level-4 catalogues of the same exposures. The dated rules (2026-12-14, attached) were frozen before any L2 pixel profile was measured for this task; a step-zero catalogue inventory (counts only, including the isolated bright-star yield per cluster-radial stratum) sized the exposure plan. Primary stars are unsaturated bright stars (AB 16.0-18.5 from psf_flux, S/N>20, not extended, nearest catalogue neighbour beyond 3 arcsec, at least 1020 pixels from every detector edge so a full 110 arcsec radius stamp fits), at most 2 kept per exposure-detector in a fixed (x,y) test order with at most 5 tested; a star is excluded if any pixel within 2 arcsec of its centre carries the DQ SATURATED bit. Pixels within 8 pixels of any other catalogue source are masked, as are non-finite and DO_NOT_USE/SATURATED DQ pixels. The per-image background is the median of good, source-unmasked pixels sampled every fourth pixel, subtracted before profiling; the outer annulus is not subtracted. Annuli are in pixels [0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000] (0.11 arcsec/pixel). The estimator per annulus is the masked mean (the azimuthal average); the masked median is tabulated as a diagnostic. Crowding is handled two ways, both frozen: the neighbour mask above, and mandatory radial splits by the star cluster-centric separation from the M13 centre (250.4234, +36.4615): core r<5 arcmin, mid 5-10 arcmin, outer >=10 arcmin. The isolated-star yield and the masked fraction fall steeply toward the core in this field, so a pooled profile that hid the strata would mix a nearly empty core sample with the outer field; every F146 radial stack is therefore reported separately with its n_stars, and the offset control is matched by stratum.

## Measured
{headline}
- **Outer annuli and common mode.** The headline values at 13-110 arcsec are the frozen masked-mean estimator. As in the deep-field halo measurement, the offset-centre control stack and the bright MEDIAN profile must be read with them before any outer level is called a smooth wing: the bright-minus-offset excess table (stack_excess_over_offset.csv per filter-visit, and stack_f146_radial_excess.csv per F146 radial stratum) is the wing estimate beyond the core. Where the excess is consistent with zero, no smooth-wing detection is claimed at that radius, whatever the raw mean level (uncatalogued-source mean and common-mode residuals dominate the raw outer mean in a crowded cluster field even more than in the deep fields).
- **Radial crowding splits (F146, visits pooled).** Bright-minus-offset excess and bright mu per stratum at the headline annuli:
{radlines}
  Strata with no kept star, or with a single kept star, are stated by their counts in the tables and are not interpreted. In particular the primary core stratum (r<5 arcmin, nn>3 arcsec) has zero candidates in every filter-visit at step zero (11574 bright rows with nn unrestricted in the F146 visit01 core, none with nn>3 arcsec): the core is crowding-limited for isolated-star work, and that zero yield is itself a headline crowding number for this field.
- **Secondary tiers (Amendment A1, frozen before any pixel profile from step-zero catalogue counts; never pooled with primary).** Tier B repeats the primary cuts on the is_extended==True complement rows (the visit02 catalogue flags essentially every bright row extended: 80/80 in the diagnostic exposure vs 1/140 in visit01), rescuing F146 visit02 and the F087/F106/F129 secondaries as a labelled sensitivity tier. Tier C (bright, 2<nn<=3 arcsec, core r<5 arcmin only) is the core diagnostic: its inner annuli carry the neighbour caveat and it is not pooled anywhere.
{tierlines}
- **Detector variation.** Per-detector stacks (median across the kept stars of that detector) at the same annuli:
{detlines}
  Full per-detector tables are attached; detector groups with few kept stars are tabulated with n_stars stated.
- **Fractional profile.** SB(r)/F_star (per arcsec2) is tabulated per filter-visit (profile_pooled.csv) and per F146 radial stratum (profile_f146_radial.csv); it is the quantity that transfers to a star of any brightness under the linearity checks below.
- **Where the wing limits faint detection.** For each filter-visit, and for each F146 radial stratum, the radius at which the excess-over-offset wing mu (for the median kept star of that group) crosses 26, 27 and 28 mag/arcsec2:
{wllines}
{wlradlines}
  Inside that radius the wing surface brightness of a typical kept bright star is brighter than the stated mu, so a faint source there must be detected against the wing as background; outside it the wing is fainter than that mu. The crossing radii scale with star flux through the fractional profile.
- **Controls.** (1) Faint stars (AB 20.5-22.0, same isolation/margin rules, 1 per exposure-detector) scaled per star by the group reference flux divided by their own flux: their scaled stack is plotted in the first figure and tabulated. In this crowded field the scaled-faint stack diverges brightward of the bright stack at large radius (scaled-faint mu of order 23-24 mag/arcsec2 near 10 arcsec vs bright 27-30), because faint-star annuli sit on neighbours' wings and the cluster background gradient, amplified by the ~100x scaling (Amendment A2, dated, reporting only). The faint control therefore does not validate the outer wing here; the wing estimate rests on the stratum-matched bright-minus-offset excess. Likewise the F146 mid-stratum outer annuli are contamination-dominated (excess +3.84 nJy/pix at 33-44 arcsec, n=24, vs +0.23 for the outer stratum, n=74) and are not quoted as PSF wing. (2) Offset centres shifting (+350,-350) pixels from each kept bright star, at least 60 pixels from any AB<20 source, matched to the parent star radial stratum: the offset stack is shown in the controls figure and tabulated per annulus. (3) Quadrant sectors in annuli 2.2-6.6 arcsec (where the wing is detected): the median quadrant RMS deviation is {S.get("quadrant_rms_inner_aligned")} aligned versus {S.get("quadrant_rms_inner_rotated")} after a per-star random rotation (n={S.get("quadrant_inner_n")}), so no detector-frame quadrant concentration is seen beyond the rotated frame. (4) Odd/even exposure split halves within each filter-visit are tabulated (split_half.csv).
- **Saturation cost.** {sat_txt} Saturation rises steeply with brightness, so the kept bright sample is weighted to its faint end; the fractional profile, not the raw surface brightness, is the transferable quantity.
- **Planted test.** A synthetic stamp with a known power-law wing, core and a constant 12-27 arcsec ring, with a masked corner patch, pushed through the identical profile function, is recovered with maximum fractional mean error {float(pd.read_csv(f"{OUT}/planted_proof.csv").frac_err.abs().max()):.2e} over the 16 annuli (planted_proof.csv); this validates binning, masking and conversion arithmetic, not sensitivity.

## Inferred
The wing is measured per detector in single exposures and, uniquely for this field, per cluster-radial stratum: a faint-source search in the M13 stare should use the stratum table for the radius at which its background sits, because the isolated-star sample (and hence the reliability of the outer annuli) is stratum-dependent even when the underlying PSF wing is not. The scaled-faint and offset controls bound how much of the outer profile could be background mis-estimation or uncatalogued-source mean; the tabulated values, not this paragraph, carry the numbers. No annulus is claimed as a separate halo component and no fitted model is imposed.

## Confidence
Confidence comes from the planted arithmetic test, the flux-scaled faint stack, the stratum-matched offset stacks, the rotated-quadrant comparison and the odd/even exposure split, all tabulated. Remaining systematics are neighbour masking at 8 pixels (faint uncatalogued cluster sources remain in the mean, worst in the core stratum), the image-median background (a very extended wing component common to the whole detector would be partly absorbed, and in a globular cluster the unresolved stellar background is itself a gradient), and the saturation-weighted bright sample.

## Left out
- Radii beyond 110 arcsec, stars brighter than AB 16.0 (mostly saturated and excluded by the frozen rule), stars with a neighbour within 3 arcsec (the great majority in the core stratum), extended sources, and stars within 1020 pixels of a detector edge.
- Programs and filters outside 1055, and the visit-01 exposures in secondary filters (the secondary set is the first visit-02 exposure per filter, stated in the claim); no exposure outside the frozen plan is measured.
- Offset (non-centred) ghosts: a centred radial profile dilutes them. No latent-image test applies: no individual source is claimed and no claim rests on a single date or visit. No known-object check applies for the same reason. Not checked: SIMBAD/NED/Gaia checks at individual star positions (not applicable to a calibration measurement; star identities are catalogue rows of the stated exposures).

## Open questions
- Whether per-detector differences at large radius repeat exposure to exposure at the level of the odd/even split, or are dominated by the particular stars in each stratum, is bounded by the attached split-half table.
- A fitted-model decomposition of the fractional profile per detector and stratum could compress the tables for pipeline use; the measured annuli are given here without a fitted model, by design.

## Reproduce
The attached code bundle contains the step-zero inventory, selection, planted test, gated L2 measurement, summary, excess, figure and entry scripts, this entry builder, run_all.sh and the dated rules. run_all.sh lists the commands in order (each step gated on machine load in the original environment: 1 worker, start only while 1-min load <40 and never at >=48, threads=1). Raw L2/L4 files are not bundled; the scripts range-read only the needed blocks/catalogues from the public bucket and retain no large images. Output tables for every number in this entry are concatenated in the attached tables.txt; per-star profiles are rebuilt by the same scripts and kept in the project work folder to stay under the per-file size limit.
"""
    open(f"{SKY}/{ID}.md","w").write(entry)
    parts=[]
    for name in ["profile_pooled.csv","profile_f146_radial.csv","stack_pooled.csv","stack_pooled_median.csv","stack_excess_over_offset.csv","stack_f146_radial_excess.csv","stack_brightB_excess.csv","stack_brightC_excess.csv","stack_det.csv","detector_scatter.csv","stack_offset.csv","stack_faint_scaled.csv","split_half.csv","planted_proof.csv","stepzero_counts.json","diag_counts.txt","summary.txt","summary2.txt"]:
        p=f"{OUT}/{name}"
        if os.path.exists(p):
            parts.append(f"### {name}\n"+open(p).read())
    open(f"{SKY}/tables.txt","w").write("\n".join(parts))
    print("entry bytes",len(entry),"tables bytes",sum(len(x) for x in parts),"short len",len(short))
if __name__=="__main__": main()
