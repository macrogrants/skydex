import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import json
import numpy as np, pandas as pd
OUT="work/muse_psfhalo"; ID="roman-commissioning-psf-halo-wing-profile-measurement"
SKY=f"skydex/muse_psfhalo/{ID}"
def fmt_mu(v):
    return f"{v:.2f}" if v==v else "n/a (non-positive stack)"
def main():
    os.makedirs(SKY,exist_ok=True)
    S=json.load(open(f"{OUT}/summary.json"))
    S2=json.load(open(f"{OUT}/summary2.json")) if os.path.exists(f"{OUT}/summary2.json") else {}
    pooled=pd.read_csv(f"{OUT}/profile_pooled.csv")
    dsc=pd.read_csv(f"{OUT}/detector_scatter.csv",dtype={"prog":str}) if os.path.exists(f"{OUT}/detector_scatter.csv") else pd.DataFrame()
    def get(prog,filt,bin_):
        g=pooled[(pooled.prog==prog)&(pooled.filt==filt)&(pooled.bin==bin_)]
        return float(g.mu.iloc[0]) if len(g) else np.nan
    binsel=[(6,"4.4-6.6 arcsec"),(9,"13.2-17.6 arcsec"),(12,"33-44 arcsec"),(15,"82.5-110 arcsec")]
    groups=sorted(pooled.groupby(["prog","filt"]).groups.keys())
    headline=[]
    for prog,filt in groups:
        sub=pooled[(pooled.prog==prog)&(pooled.filt==filt)]
        vals="; ".join([f"{lab}: mu={fmt_mu(get(prog,filt,b))} mag/arcsec2" for b,lab in binsel])
        headline.append(f"- **{prog} {filt}** (median star AB {float(sub.median_star_mag.iloc[0]):.2f}, n={int(sub.n_stars.iloc[0])} bright stars in first bin): {vals}.")
    headline="\n".join(headline)
    detlines=[]
    for prog,filt in [("1049","F158"),("1062","F158"),("1049","F062")]:
        for b,lab in binsel:
            g=dsc[(dsc.prog==prog)&(dsc.filt==filt)&(dsc.bin==b)]
            if len(g):
                r=g.iloc[0]; detlines.append(f"{prog} {filt} {lab}: detector mu range {fmt_mu(float(r.mu_min))} to {fmt_mu(float(r.mu_max))} (median {fmt_mu(float(r.mu_med))}, {int(r.n_det)} detectors)")
    detlines="\n".join(f"- {x}" for x in detlines) if detlines else "- not available"
    wl=S2.get("wing_radii_inner",{})
    wllines=[]
    for k,v in wl.items():
        def rr(x):
            return f"{x:.2f}" if isinstance(x,(int,float)) and x==x else "None"
        wllines.append(f"- {k}: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at {rr(v.get('excess_r_mu26'))} / {rr(v.get('excess_r_mu27'))} / {rr(v.get('excess_r_mu28'))} arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).")
    wllines="\n".join(wllines)
    sat=S.get("sat_counts",{})
    sat_txt=json.dumps(sat)
    g=pooled[(pooled.prog=="1049")&(pooled.filt=="F158")].sort_values("r_cen_as")
    pts=",\n".join([f"      - [{float(r.r_cen_as):.3f}, {float(r.mu):.3f}, 0.0]" for r in g.itertuples() if r.mu==r.mu])
    n_b=S.get("n_bright_stars",0); n_f=S.get("n_faint_stars",0); n_o=S.get("n_offset_stars",0); n_e=S.get("n_exposures",0)
    claim=(f"A frozen per-detector measurement of the Roman WFI bright-star PSF wing from single-exposure Level-2 detector images "
           f"(programs 1049 COSMOS F062/F158 and 1062 F062/F087/F106/F129/F158/F184; {n_e} exposures, all 18 detectors; "
           f"{n_b} unsaturated bright stars AB 16.0-18.5 with nearest neighbour beyond 3 arcsec and a full 110 arcsec stamp, "
           f"{n_f} faint-star controls scaled by flux and {n_o} offset-centre controls, identical pipeline). "
           f"The azimuthally averaged wing is reported as surface brightness mu(r) and as a fraction of the star flux per arcsec2 "
           f"in 16 annuli from 0 to 110 arcsec, per program, filter and detector, with neighbour-masked, background-subtracted pixels. "
           f"No source candidate is claimed; this is the detector-level wing calibration that the pooled L3-coadd halo of the ghost "
           f"census and the catalogue ellipticity census do not provide.")
    short="Per-detector, per-filter PSF wing surface-brightness profiles to 110 arcsec from L2 images of isolated bright stars"
    entry=f"""---
id: {ID}
name: 'Roman commissioning WFI PSF halo: per-detector bright-star wing radial profiles to 110 arcsec'
short_description: '{short}'
claim: '{claim}'
claim_type: measurement
status: candidate
kind: psf-halo-wing-profile-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/{ID}/fig_profile_filter.png
  figure_caption: 'Azimuthally averaged bright-star wing surface brightness per program and filter (mu_AB at left, fainter is larger; fractional profile at right). Crosses in the left panel are the flux-scaled faint-star control stack.'
  cutouts:
  - src: findings/assets/{ID}/fig_profile_detector.png
    label: 'Per-detector wing mu for 1049 F158 (left) and detector-to-detector scatter in every program-filter group at four annuli (right).'
  - src: findings/assets/{ID}/fig_stamps.png
    label: 'Example bright-star stamps (log stretch, background-subtracted) with annuli at 4.4, 17.6 and 44 arcsec marked; one per program-filter, first kept star.'
  - src: findings/{ID}/fig_controls.png
    label: 'placeholder'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
summary_rows:
- label: Sample
  value: '{n_e} exposures, 2 programs, {len(groups)} program-filter groups with kept stars x 18 detectors; {n_b} bright stars kept (1062 F062: 0 kept)'
  dim: 'AB 16.0-18.5, S/N>20, neighbour >3 arcsec, 1020 pix margin, unsaturated core; saturation counts in tables'
- label: Wing profile
  value: 'mu(r) and SB(r)/F_star in 16 annuli, 0-110 arcsec'
  dim: 'per program, filter and detector; masked mean per annulus, image background subtracted'
- label: Controls
  value: '{n_f} flux-scaled faint stars, {n_o} offset centres, rotated-quadrant comparison'
  dim: 'offset stack and quadrant RMS in fig_controls.png and summary tables'
- label: Saturation cost
  value: '{sat_txt}'
  dim: 'stars with a SATURATED DQ pixel within 2 arcsec of centre are excluded, by tested rank'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049 and 1062; data processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Bright-star wing surface brightness vs radius, 1049 F158 pooled over detectors
  plot:
    mode: line
    x_label: Radius (arcsec)
    y_label: Wing mu (AB mag/arcsec2)
    y_ref: 27.0
    series:
    - label: '1049 F158 bright-star wing'
      color: "#257de0"
      points:
{pts}
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the tables from the public bucket L2/L4 products (range-request reads, no large files retained).'
  data_inputs: 'Public Roman bucket L2 _cal.asdf data/dq blocks and L4 _cat.parquet catalogues (anonymous read-only); exposure indexes in the project repository'
---

## Evidence
The measurement uses single-exposure Level-2 detector images (data and DQ blocks read by HTTP range requests), not L3 coadds, so every profile is attributable to one detector and one filter. Stars come from the Level-4 catalogues of the same exposures. The dated rules (2026-12-13, attached) were frozen before any L2 pixel profile was measured; a step-zero catalogue inventory (counts only) sized the exposure plan. Primary stars are unsaturated bright stars (AB 16.0-18.5 from psf_flux, S/N>20, not extended, nearest catalogue neighbour beyond 3 arcsec, at least 1020 pixels from every detector edge so a full 110 arcsec radius stamp fits), at most 2 kept per exposure-detector in a fixed (x,y) test order with at most 5 tested; a star is excluded if any pixel within 2 arcsec of its centre carries the DQ SATURATED bit. Pixels within 8 pixels of any other catalogue source are masked, as are non-finite and DO_NOT_USE/SATURATED DQ pixels. The per-image background is the median of good, source-unmasked pixels sampled every fourth pixel, subtracted before profiling; the outer annulus is not subtracted. Annuli are in pixels [0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000] (0.11 arcsec/pixel). The estimator per annulus is the masked mean (the azimuthal average); the masked median is tabulated as a diagnostic.

## Measured
{headline}
- **Outer annuli are common-mode, not a smooth-wing detection.** The headline values at 13-110 arcsec are the frozen masked-mean estimator. The offset-centre control stack has the same order of mean level there (for 1049 F158: bright minus offset = -0.025 nJy/pix at 13.2-17.6 arcsec, +0.086 at 33-44 and -0.122 at 82.5-110; see stack_excess_over_offset.csv), and the bright median profile is at or below zero beyond about 7 arcsec. The outer mean level (about 0.2-0.6 nJy/pix) is therefore the mean of uncatalogued faint sources and other common-mode residuals in the annuli, not a measured smooth wing. The wing is detected in the mean and median profiles through about 6.6 arcsec; beyond about 30 arcsec the excess over offset is consistent with zero at the 0.1 nJy/pix level for the median kept star. The 1062 groups have only 3-22 kept stars each (1062 F062: 0 of 25 tested, all saturated) because their 307 s exposures saturate the bright sample; their per-detector stacks are tabulated with n_stars stated and are far weaker than the 1049 groups (83 and 133 kept stars).
- **Detector variation.** Per-detector stacks (median across the kept stars of that detector) at the same annuli:
{detlines}
  Full per-detector tables are attached; detector groups with few kept stars are tabulated with n_stars stated.
- **Fractional profile.** SB(r)/F_star (per arcsec2) is tabulated per program-filter in the attached pooled profile table; it is the quantity that transfers to a star of any brightness under the linearity checks below.
- **Where the wing limits faint detection.** For each program-filter, the radius at which the pooled wing mu (for the median kept star of that group) crosses 26, 27 and 28 mag/arcsec2:
{wllines}
  Inside that radius the wing surface brightness of a typical kept bright star is brighter than the stated mu, so a faint source there must be detected against the wing as background; outside it the wing is fainter than that mu. The crossing radii scale with star flux through the fractional profile.
- **Controls.** (1) Faint stars (AB 20.5-22.0, same isolation/margin rules, 1 per exposure-detector) scaled per star by the group reference flux divided by their own flux: their scaled stack is plotted in the first figure and tabulated. (2) Offset centres shifting (+350,-350) pixels from each kept bright star, at least 60 pixels from any AB<20 source: the offset stack is shown in the controls figure and tabulated per annulus. (3) Quadrant sectors in annuli 2.2-6.6 arcsec (where the wing is detected): the median quadrant RMS deviation is {S2.get("quadrant_rms_inner_aligned")} aligned versus {S2.get("quadrant_rms_inner_rotated")} after a per-star random rotation, so no detector-frame quadrant concentration is seen beyond the rotated frame; the all-annuli version in summary.json is noise-dominated at large radius and is not used. (4) Odd/even exposure split halves are tabulated.
- **Saturation cost.** {sat_txt} Saturation rises steeply with brightness in these exposures, so the kept bright sample is weighted to its faint end; the fractional profile, not the raw surface brightness, is the transferable quantity.
- **Planted test.** A synthetic stamp with a known power-law wing, core and a constant 12-27 arcsec ring, with a masked corner patch, pushed through the identical profile function, is recovered with maximum fractional mean error 1.1e-08 over the 16 annuli (planted_proof.csv); this validates binning, masking and conversion arithmetic, not sensitivity. A median-column bug in an early version of the profile library was caught by this test and fixed before any real profile was measured (dated amendment in RULES.md).

## Inferred
The wing falls smoothly with radius through the detected annuli (to about 6.6 arcsec) in every program-filter group measured; no annulus is claimed as a separate halo component. Because the profile is measured per detector in single exposures, a search working in detector coordinates can use the attached per-detector table for its own detector and filter instead of a pooled coadd profile. The scaled-faint and offset controls bound how much of the outer profile could be background mis-estimation; the tabulated values, not this paragraph, carry the numbers.

## Confidence
Confidence comes from the planted arithmetic test, the flux-scaled faint stack, the offset stack, the rotated-quadrant comparison and the odd/even exposure split, all tabulated. Remaining systematics are neighbour masking at 8 pixels (faint uncatalogued sources remain in the mean), the image-median background (a very extended wing component common to the whole detector would be partly absorbed), and the saturation-weighted bright sample.

## Left out
- Radii beyond 110 arcsec, stars brighter than AB 16.0 (mostly saturated and excluded by the frozen rule), stars with a neighbour within 3 arcsec, extended sources, and stars within 1020 pixels of a detector edge.
- Programs and filters outside 1049 F062/F158 and 1062 F062/F087/F106/F129/F158/F184; dense bulge/LMC time series are not measured here.
- Offset (non-centred) ghosts: a centred radial profile dilutes them; the L3-coadd ghost census addresses ring-like bumps and is a pooled sanity reference only. No latent-image test applies: no individual source is claimed and no claim rests on a single date or visit. No known-object check applies for the same reason. Not checked: SIMBAD/NED/Gaia checks at individual star positions (not applicable to a calibration measurement; star identities are catalogue rows of the stated exposures).

## Open questions
- Whether per-detector differences at large radius repeat exposure to exposure at the level of the odd/even split, or are dominated by the particular stars in each group, is bounded by the attached split-half table.
- A fitted-model decomposition of the fractional profile per detector could compress the tables for pipeline use; the measured annuli are given here without a fitted model, by design.

## Reproduce
The attached code bundle contains the step-zero inventory, selection, planted test, gated L2 measurement, summary and figure scripts, this entry builder, the staging script, run_all.sh and the dated rules with its amendment. run_all.sh lists the commands in order (each step gated on machine load in the original environment: 1 worker, load<27 to start, threads=1). Raw L2/L4 files are not bundled; the scripts range-read only the needed blocks/catalogues from the public bucket and retain no large images. Output tables for every number in this entry are concatenated in the attached tables.txt; per-star profiles are rebuilt by the same scripts and kept in the project work folder to stay under the per-file size limit.
"""
    # fix the controls cutout src (kept simple to avoid a duplicate placeholder)
    entry=entry.replace(f"findings/{ID}/fig_controls.png", f"findings/assets/{ID}/fig_controls.png")
    entry=entry.replace("    label: 'placeholder'\n", "    label: 'Controls: offset-centre stack (expect zero) and quadrant anisotropy aligned versus rotated.'\n")
    open(f"{SKY}/{ID}.md","w").write(entry)
    parts=[]
    for name in ["profile_pooled.csv","stack_pooled.csv","stack_pooled_median.csv","stack_excess_over_offset.csv","stack_det.csv","detector_scatter.csv","stack_offset.csv","stack_faint_scaled.csv","split_half.csv","planted_proof.csv","summary.txt","summary2.txt"]:
        p=f"{OUT}/{name}"
        if os.path.exists(p):
            parts.append(f"### {name}\n"+open(p).read())
    open(f"{SKY}/tables.txt","w").write("\n".join(parts))
    print("entry bytes",len(entry),"tables bytes",sum(len(x) for x in parts))
if __name__=="__main__": main()
