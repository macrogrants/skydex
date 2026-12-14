import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import json
import numpy as np, pandas as pd
OUT="work/muse_1007halo"; ID="roman-1007-psf-halo-wing-profile-measurement"
SKY=f"skydex/muse_1007halo/{ID}"
SHOWCASE="F158"
def fmt_mu(v):
    return f"{v:.2f}" if v==v else "n/a (non-positive stack)"
def main():
    os.makedirs(SKY,exist_ok=True)
    S=json.load(open(f"{OUT}/summary.json"))
    S2=json.load(open(f"{OUT}/summary2.json")) if os.path.exists(f"{OUT}/summary2.json") else {}
    pooled=pd.read_csv(f"{OUT}/profile_pooled.csv",dtype={"prog":str})
    dsc=pd.read_csv(f"{OUT}/detector_scatter.csv",dtype={"prog":str}) if os.path.exists(f"{OUT}/detector_scatter.csv") else pd.DataFrame()
    exc_df=pd.read_csv(f"{OUT}/stack_excess_over_offset.csv",dtype={"prog":str}) if os.path.exists(f"{OUT}/stack_excess_over_offset.csv") else pd.DataFrame()
    def get(prog,filt,bin_):
        g=pooled[(pooled.prog==prog)&(pooled.filt==filt)&(pooled.bin==bin_)]
        return float(g.mu.iloc[0]) if len(g) else np.nan
    binsel=[(6,"4.4-6.6 arcsec"),(9,"13.2-17.6 arcsec"),(12,"33-44 arcsec"),(15,"82.5-110 arcsec")]
    groups=sorted(pooled.groupby(["prog","filt"]).groups.keys())
    headline=[]
    for prog,filt in groups:
        sub=pooled[(pooled.prog==prog)&(pooled.filt==filt)]
        vals="; ".join([f"{lab}: mu={fmt_mu(get(prog,filt,b))} mag/arcsec2" for b,lab in binsel])
        headline.append(f"- **{prog} {filt}** (median star AB {float(sub.median_star_mag.iloc[0]):.2f}, n={int(sub.n_stars.iloc[0])} bright stars in bin 0): {vals}.")
    headline="\n".join(headline) if headline else "- no pooled groups"
    detlines=[]
    for prog,filt in groups:
        for b,lab in binsel:
            g=dsc[(dsc.prog==prog)&(dsc.filt==filt)&(dsc.bin==b)] if len(dsc) else []
            if len(g):
                r=g.iloc[0]; detlines.append(f"{prog} {filt} {lab}: detector mu range {fmt_mu(float(r.mu_min))} to {fmt_mu(float(r.mu_max))} (median {fmt_mu(float(r.mu_med))}, {int(r.n_det)} detectors)")
    detlines="\n".join(f"- {x}" for x in detlines) if detlines else "- not available"
    # showcase excess numbers (frozen showcase filter F158, program 1007)
    exc_txt="not available"
    if len(exc_df):
        parts=[]
        for b,lab in [(9,"13.2-17.6"),(12,"33-44"),(15,"82.5-110")]:
            g=exc_df[(exc_df.prog=="1007")&(exc_df.filt==SHOWCASE)&(exc_df.bin==b)]
            if len(g):
                r=g.iloc[0]
                parts.append(f"{lab} arcsec: bright {float(r.bright_mean):+.3f}, offset {float(r.offset_mean):+.3f}, bright-minus-offset {float(r.excess_over_offset):+.3f} nJy/pix")
        if parts: exc_txt="; ".join(parts)
    # planted max fractional error, read from the proof table
    pl_txt="not available"
    pp=f"{OUT}/planted_proof.csv"
    if os.path.exists(pp):
        pl=pd.read_csv(pp)
        if "frac_err" in pl: pl_txt=f"{float(np.nanmax(np.abs(pl.frac_err.values))):.3e}"
    wl=S2.get("wing_radii_inner",{})
    wllines=[]
    for k,v in wl.items():
        def rr(x):
            return f"{x:.2f}" if isinstance(x,(int,float)) and x==x else "None"
        wllines.append(f"- {k}: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at {rr(v.get('excess_r_mu26'))} / {rr(v.get('excess_r_mu27'))} / {rr(v.get('excess_r_mu28'))} arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).")
    wllines="\n".join(wllines) if wllines else "- not available"
    gc=S2.get("group_counts",{})
    sat_txt=json.dumps(S.get("sat_counts",{}))
    kept_txt="; ".join([f"{k}: {v.get('n_kept')} kept of {v.get('n_tested')} tested ({v.get('n_saturated')} saturated-excluded)" for k,v in sorted(gc.items())]) if gc else sat_txt
    # viewer series: frozen showcase 1007 F158 pooled; fall back to first group with finite mu
    vprog,vfilt="1007",SHOWCASE
    g=pooled[(pooled.prog==vprog)&(pooled.filt==vfilt)].sort_values("r_cen_as")
    if not (g.mu==g.mu).any():
        for prog,filt in groups:
            gg=pooled[(pooled.prog==prog)&(pooled.filt==filt)]
            if (gg.mu==gg.mu).any(): vprog,vfilt, g = prog,filt, gg.sort_values("r_cen_as"); break
    pts="\n".join([f"      - [{float(r.r_cen_as):.3f}, {float(r.mu):.3f}, 0.0]" for r in g.itertuples() if r.mu==r.mu])
    n_b=S.get("n_bright_stars",0); n_f=S.get("n_faint_stars",0); n_o=S.get("n_offset_stars",0); n_e=S.get("n_exposures",0)
    claim=(f"Frozen per-detector measurement of the Roman WFI bright-star PSF wing in commissioning program 1007 from single-exposure Level-2 detector images "
           f"({n_e} exposures in the frozen subsample: 8 imaging filters F062/F087/F106/F129/F146/F158/F184/F213, visit indices 0/5/11/16 of 17 per filter, repeat 2, all 18 detectors; "
           f"{n_b} unsaturated bright stars AB 16.0-18.5 with nearest neighbour beyond 3 arcsec and a full 110 arcsec stamp, "
           f"{n_f} faint-star controls scaled by flux and {n_o} offset-centre controls, identical pipeline). "
           f"The azimuthally averaged wing is reported as surface brightness mu(r) and as a fraction of the star flux per arcsec2 "
           f"in 16 annuli from 0 to 110 arcsec, per filter and detector, with neighbour-masked, background-subtracted pixels. "
           f"No source candidate is claimed; this is the program-1007 counterpart, by the identical frozen method, to the per-detector L2 wing measurement on programs 1049/1062 (PR1061), and it does not re-measure those programs.")
    short="Per-detector, per-filter PSF wing profiles to 110 arcsec from L2 images in program 1007"
    assert len(short)<=120
    entry=f"""---
id: {ID}
name: 'Roman program 1007 WFI PSF halo: per-detector bright-star wing radial profiles to 110 arcsec'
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
  figure_caption: 'Azimuthally averaged bright-star wing surface brightness per filter (mu_AB at left, fainter is larger; fractional profile at right). Mean solid, median dotted, offset open circles, flux-scaled faint control crosses.'
  cutouts:
  - src: findings/assets/{ID}/fig_profile_detector.png
    label: 'Per-detector wing mu for the frozen showcase filter F158 (left) and detector-to-detector scatter by filter at 4.4-6.6 arcsec (right).'
  - src: findings/assets/{ID}/fig_stamps.png
    label: 'Example bright-star stamps (log stretch, background-subtracted, display-binned) with annuli at 4.4, 17.6 and 44 arcsec marked; one per filter, first kept star.'
  - src: findings/assets/{ID}/fig_controls.png
    label: 'Controls: offset-centre stack per filter (expect zero after image background) and quadrant anisotropy aligned versus rotated in annuli 2.2-6.6 arcsec.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI commissioning program 1007 PSF halo wing profile measurement
summary_rows:
- label: Sample
  value: '{n_e} exposures (frozen subsample), 8 filters x 18 detectors; {n_b} bright stars kept'
  dim: 'AB 16.0-18.5, S/N>20, neighbour >3 arcsec, 1020 pix margin, unsaturated core; per-filter kept counts in Measured'
- label: Wing profile
  value: 'mu(r) and SB(r)/F_star in 16 annuli, 0-110 arcsec'
  dim: 'per filter and detector; masked mean per annulus, image background subtracted'
- label: Controls
  value: '{n_f} flux-scaled faint stars, {n_o} offset centres, rotated-quadrant comparison'
  dim: 'offset stack and quadrant RMS in fig_controls.png and summary tables'
- label: Saturation cost
  value: '{kept_txt}'
  dim: 'stars with a SATURATED DQ pixel within 2 arcsec of centre are excluded, by tested rank'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1007; data processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1007
  release: First public commissioning release (anonymous public bucket)
viewer_data:
  export_pill: Bright-star wing surface brightness vs radius, 1007 {vfilt} pooled over detectors
  plot:
    mode: line
    x_label: Radius (arcsec)
    y_label: Wing mu (AB mag/arcsec2)
    y_ref: 27.0
    series:
    - label: '1007 {vfilt} bright-star wing'
      color: "#257de0"
      points:
{pts}
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the tables from the public bucket L2/L4 products (range-request reads, no large files retained).'
  files:
    - path: findings/code/{ID}/RULES.md
      label: 'Frozen rules dated 2026-12-14 before any program-1007 L2 pixel profile including the frozen subsample, estimator, gates and controls'
    - path: findings/code/{ID}/run_all.sh
      label: 'Pipeline commands in order, each step through the gated launcher'
    - path: findings/code/{ID}/gated_run.py
      label: 'Load-gated launcher, starts only while 1-min load is below 40 and never at 48 or above, 1 worker, nice 19 ionice 3, thread vars 1'
    - path: findings/code/{ID}/00_stepzero.py
      label: 'Step-zero inventory, frozen subsample selection from the read-only persistence inventory and L4 slim fetch with catalogue counts only'
    - path: findings/code/{ID}/01_select.py
      label: 'Frozen bright and faint target selection from slim catalogues, no pixels'
    - path: findings/code/{ID}/02_planted.py
      label: 'Planted synthetic wing and ring stamp through the identical profile function'
    - path: findings/code/{ID}/03_measure.py
      label: 'Gated L2 range-read measurement per star with saturation exclusion, neighbour masks, faint and offset controls'
    - path: findings/code/{ID}/04_summary.py
      label: 'Per-filter and per-detector stacks, fractional profile, detector scatter and odd-even split'
    - path: findings/code/{ID}/04b_excess.py
      label: 'Bright-minus-offset excess, inner-annulus quadrant comparison and inner wing-crossing radii'
    - path: findings/code/{ID}/05_figures.py
      label: 'Figures, first versions of profile, detector, stamp and control panels'
    - path: findings/code/{ID}/05b_figfix.py
      label: 'Regenerated profile and controls figures with mean median offset and scaled-faint overlays'
    - path: findings/code/{ID}/05c_figstamps.py
      label: 'Regenerated example-stamp figure, display-binned and quantized under 150 KB'
    - path: findings/code/{ID}/05d_figdet.py
      label: 'Regenerated per-detector figure for the frozen showcase filter F158'
    - path: findings/code/{ID}/06_make_entry.py
      label: 'This entry generator, all numbers read from pipeline outputs'
    - path: findings/code/{ID}/calio.py
      label: 'HTTP range-read helper for public-bucket L2 cal ASDF blocks, copied read-only from the PR1061 pipeline'
    - path: findings/code/{ID}/profilelib.py
      label: 'Annular profile function, copied read-only from the PR1061 pipeline'
    - path: findings/code/{ID}/tables.txt
      label: 'Concatenated output tables for every number in this entry'
    - path: findings/assets/{ID}/fig_profile_filter.png
      label: 'Bright-star wing surface brightness and fractional profile per filter with controls'
    - path: findings/assets/{ID}/fig_profile_detector.png
      label: 'Per-detector wing mu for F158 and detector scatter by filter'
    - path: findings/assets/{ID}/fig_stamps.png
      label: 'Example bright-star stamps with annuli marked, one per filter'
    - path: findings/assets/{ID}/fig_controls.png
      label: 'Offset-centre control stacks and quadrant anisotropy aligned versus rotated'
  data_inputs: 'Public Roman bucket program 1007 L2 _cal.asdf data/dq blocks and L4 _cat.parquet catalogues (anonymous read-only); the metadata-only exposure inventory work/muse_1007persistence/exposures_1007_full.csv (544 exposures) read read-only for the frozen subsample selection; no pixel values from that inventory are reused'
---

## Evidence
The measurement uses single-exposure Level-2 detector images (data and DQ blocks read by HTTP range requests), not L3 coadds, so every profile is attributable to one detector and one filter. Stars come from the Level-4 catalogues of the same exposures. The dated rules (2026-12-14, attached) were frozen before any L2 pixel profile was measured for this task; a step-zero catalogue inventory (counts only) sized the sample. The frozen subsample is deterministic: from the metadata-only program-1007 exposure inventory (544 exposures, 17 visits per filter, 4 repeats per visit, single night 2026-11-14/15), per filter the visits in chronological order at indices 0, 5, 11, 16, repeat 2 only: 32 exposures (8 filters F062/F087/F106/F129/F146/F158/F184/F213) by 18 detectors = 576 detector images. This is a subset of the exposure selection frozen for the program-1007 sky-flat measurement (same four visit indices, which also used repeat 3); no exposure was dropped after seeing pixel results. Primary stars are unsaturated bright stars (AB 16.0-18.5 from psf_flux, S/N>20, not extended, nearest catalogue neighbour beyond 3 arcsec, at least 1020 pixels from every detector edge so a full 110 arcsec radius stamp fits), at most 2 kept per exposure-detector in a fixed (x,y) test order with at most 5 tested; a star is excluded if any pixel within 2 arcsec of its centre carries the DQ SATURATED bit. Pixels within 8 pixels of any other catalogue source are masked, as are non-finite and DO_NOT_USE/SATURATED DQ pixels. The per-image background is the median of good, source-unmasked pixels sampled every fourth pixel, subtracted before profiling; the outer annulus is not subtracted. Annuli are in pixels [0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000] (0.11 arcsec/pixel). The estimator per annulus is the masked mean (the azimuthal average); the masked median is tabulated as a diagnostic. The estimator, gates and controls are identical to the frozen PR1061 method, with the bright-minus-offset excess and inner-annulus quadrant comparison frozen here as headline reporting before any program-1007 pixel result (the lessons of PR1061, not a post hoc change).

## Measured
{headline}
- **Outer annuli are common-mode unless the excess over offset says otherwise.** The headline values at 13-110 arcsec are the frozen masked-mean estimator. For the frozen showcase filter F158 the bright-minus-offset excess over offset is: {exc_txt} (stack_excess_over_offset.csv, all filters). Where the offset stack matches the bright stack at large radius, the outer mean level is the mean of uncatalogued faint sources and other common-mode residuals in the annuli, not a measured smooth wing; only the excess over offset is quoted as a wing excess, and the bright median profile is tabulated alongside the mean for every annulus. Per-filter kept/tested/saturated counts: {kept_txt}.
- **Detector variation.** Per-detector stacks (median across the kept stars of that detector) at the same annuli:
{detlines}
  Full per-detector tables are attached; detector groups with few kept stars are tabulated with n_stars stated.
- **Fractional profile.** SB(r)/F_star (per arcsec2) is tabulated per filter in the attached pooled profile table; it is the quantity that transfers to a star of any brightness under the linearity checks below.
- **Where the wing limits faint detection.** For each filter, the radius at which the excess-over-offset wing mu (for the median kept star of that group) crosses 26, 27 and 28 mag/arcsec2:
{wllines}
  Inside that radius the wing surface brightness of a typical kept bright star is brighter than the stated mu, so a faint source there must be detected against the wing as background; outside it the wing is fainter than that mu. The crossing radii scale with star flux through the fractional profile.
- **Controls.** (1) Faint stars (AB 20.5-22.0, same isolation/margin rules, 1 per exposure-detector) scaled per star by the group reference flux divided by their own flux: their scaled stack is plotted in the first figure and tabulated. (2) Offset centres shifting (+350,-350) pixels from each kept bright star, at least 60 pixels from any AB<20 source: the offset stack is shown in the controls figure and tabulated per annulus. (3) Quadrant sectors in annuli 2.2-6.6 arcsec (where the wing is detected): the median quadrant RMS deviation is {S2.get("quadrant_rms_inner_aligned")} aligned versus {S2.get("quadrant_rms_inner_rotated")} after a per-star random rotation (seed 20261214), so no detector-frame quadrant concentration is seen beyond the rotated frame; the all-annuli version in summary.json is noise-dominated at large radius and is not used. (4) Odd/even exposure split halves are tabulated.
- **Saturation cost.** {sat_txt} Saturation rises steeply with brightness, so the kept bright sample is weighted to its faint end; the fractional profile, not the raw surface brightness, is the transferable quantity. Per-filter counts are in tables.txt.
- **Planted test.** A synthetic stamp with a known power-law wing, core and a constant 12-27 arcsec ring, with a masked corner patch, pushed through the identical profile function, is recovered with maximum fractional mean error {pl_txt} over the 16 annuli (planted_proof.csv); this validates binning, masking and conversion arithmetic, not sensitivity.

## Inferred
The wing falls smoothly with radius through the detected inner annuli in every filter group measured; no annulus is claimed as a separate halo component, and no outer annulus is claimed as a smooth wing where the offset control matches it. Because the profile is measured per detector in single exposures, a search working in detector coordinates can use the attached per-detector table for its own detector and filter instead of a pooled profile. The scaled-faint and offset controls bound how much of the outer profile could be background mis-estimation; the tabulated values, not this paragraph, carry the numbers. Program 1007 is a single night (2026-11-14/15) with a small roll range, so this is a within-night measurement for this program only; no cross-epoch stability claim is made.

## Confidence
Confidence comes from the planted arithmetic test, the flux-scaled faint stack, the offset stack, the rotated-quadrant comparison and the odd/even exposure split, all tabulated. Remaining systematics are neighbour masking at 8 pixels (faint uncatalogued sources remain in the mean), the image-median background (a very extended wing component common to the whole detector would be partly absorbed), and the saturation-weighted bright sample.

## Left out
- Radii beyond 110 arcsec, stars brighter than AB 16.0 (mostly saturated and excluded by the frozen rule), stars with a neighbour within 3 arcsec, extended sources, and stars within 1020 pixels of a detector edge.
- The remaining program-1007 exposures outside the frozen subsample (visit indices other than 0/5/11/16 and repeats other than 2), and all other programs; the 1049/1062 wing profiles of PR1061 are quoted as the method source, not re-measured.
- Offset (non-centred) ghosts: a centred radial profile dilutes them; the L3-coadd ghost census addresses ring-like bumps and is a pooled sanity reference only. No latent-image test applies: no individual source is claimed and no claim rests on a single date or visit. No known-object check applies for the same reason. Not checked: SIMBAD/NED/Gaia checks at individual star positions (not applicable to a calibration measurement; star identities are catalogue rows of the stated exposures).

## Open questions
- Whether per-detector differences at large radius repeat exposure to exposure at the level of the odd/even split, or are dominated by the particular stars in each group, is bounded by the attached split-half table.
- A fitted-model decomposition of the fractional profile per detector could compress the tables for pipeline use; the measured annuli are given here without a fitted model, by design.

## Reproduce
The attached code bundle contains the step-zero inventory, selection, planted test, gated L2 measurement, summary, excess, figure and entry scripts, calio/profilelib libraries, the staging script (run_all.sh lists the pipeline steps in order; the stage script is skydex stage_muse_1007halo.sh in the project folder and is not bundled), and the dated rules. Each pipeline step runs under the gated launcher (1 worker, start only while the 1-min load is below 40 and never at 48 or above, threads=1). Raw L2/L4 files are not bundled; the scripts range-read only the needed blocks/catalogues from the public bucket and retain no large images. Output tables for every number in this entry are concatenated in the attached tables.txt; per-star profiles are rebuilt by the same scripts and kept in the project work folder to stay under the per-file size limit.
"""
    open(f"{SKY}/{ID}.md","w").write(entry)
    parts=[]
    for name in ["profile_pooled.csv","stack_pooled.csv","stack_pooled_median.csv","stack_excess_over_offset.csv","stack_det.csv","detector_scatter.csv","stack_offset.csv","stack_faint_scaled.csv","split_half.csv","planted_proof.csv","summary.txt","summary2.txt"]:
        p=f"{OUT}/{name}"
        if os.path.exists(p):
            parts.append(f"### {name}\n"+open(p).read())
    open(f"{SKY}/tables.txt","w").write("\n".join(parts))
    print("entry bytes",len(entry),"tables bytes",sum(len(x) for x in parts))
if __name__=="__main__": main()
