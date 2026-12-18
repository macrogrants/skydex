import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import json, sys
import numpy as np, pandas as pd
OUT="work/muse_ecliptichalo"; ID="roman-commissioning-ecliptic-1020-1083-psf-halo-wing-profile-measurement"
SKY=f"skydex/muse_ecliptichalo/{ID}"
# Frozen isolation constants (must match RULES.md and 01_select.py; filled by
# the freeze step before this generator is run).
ISO_NN_AS = 6.0
ISO_R_AS = 60.0
ISO_FLUXRATIO = 2.0
ISO_N20_30 = 1
GRP=["prog","texp_class","filt"]
def fmt_mu(v):
    return f"{v:.2f}" if v==v else "n/a (non-positive stack)"
def main():
    os.makedirs(SKY,exist_ok=True)
    S=json.load(open(f"{OUT}/summary.json"))
    S2=json.load(open(f"{OUT}/summary2.json")) if os.path.exists(f"{OUT}/summary2.json") else {}
    pooled=pd.read_csv(f"{OUT}/profile_pooled.csv",dtype={"prog":str,"texp_class":str,"filt":str})
    dsc=pd.read_csv(f"{OUT}/detector_scatter.csv",dtype={"prog":str,"texp_class":str,"filt":str}) if os.path.exists(f"{OUT}/detector_scatter.csv") else pd.DataFrame()
    ex=pd.read_csv(f"{OUT}/stack_excess_over_offset.csv",dtype={"prog":str,"texp_class":str,"filt":str}) if os.path.exists(f"{OUT}/stack_excess_over_offset.csv") else pd.DataFrame()
    def get(prog,tc,filt,bin_):
        g=pooled[(pooled.prog==prog)&(pooled.texp_class==tc)&(pooled.filt==filt)&(pooled.bin==bin_)]
        return float(g.mu.iloc[0]) if len(g) else np.nan
    def exc_txt(prog,tc,filt,bin_):
        if not len(ex): return "n/a"
        g=ex[(ex.prog==prog)&(ex.texp_class==tc)&(ex.filt==filt)&(ex.bin==bin_)]
        if not len(g) or not np.isfinite(g.excess_over_offset.iloc[0]): return "n/a"
        return f"{float(g.excess_over_offset.iloc[0]):+.3f}"
    binsel=[(6,"4.4-6.6 arcsec"),(9,"13.2-17.6 arcsec"),(12,"33-44 arcsec"),(15,"82.5-110 arcsec")]
    groups=[]
    if len(pooled):
        for keys in pooled.groupby(GRP).groups.keys(): groups.append(tuple(keys))
        groups=sorted(groups)
    headline=[]
    for prog,tc,filt in groups:
        sub=pooled[(pooled.prog==prog)&(pooled.texp_class==tc)&(pooled.filt==filt)].sort_values("bin")
        vals="; ".join([f"{lab}: mu={fmt_mu(get(prog,tc,filt,b))} mag/arcsec2" for b,lab in binsel])
        headline.append(f"- **{prog} {tc} {filt}** (median star AB {float(sub.median_star_mag.iloc[0]):.2f}, n={int(sub.n_stars.iloc[0])} stack-eligible bright stars in first bin): {vals}.")
    headline="\n".join(headline) if headline else "- no stack-eligible bright stars in any group (see saturation/masked counts)"
    detlines=[]
    for prog,tc,filt in groups:
        for b,lab in binsel:
            g=dsc[(dsc.prog==prog)&(dsc.texp_class==tc)&(dsc.filt==filt)&(dsc.bin==b)] if len(dsc) else pd.DataFrame()
            if len(g):
                r=g.iloc[0]; detlines.append(f"{prog} {tc} {filt} {lab}: detector mu range {fmt_mu(float(r.mu_min))} to {fmt_mu(float(r.mu_max))} (median {fmt_mu(float(r.mu_med))}, {int(r.n_det)} detectors)")
    detlines="\n".join(f"- {x}" for x in detlines) if detlines else "- not available"
    exc_lines=[]
    for prog,tc,filt in groups:
        exc_lines.append(f"{prog} {tc} {filt}: {exc_txt(prog,tc,filt,9)} / {exc_txt(prog,tc,filt,12)} / {exc_txt(prog,tc,filt,15)} nJy/pix at 13.2-17.6 / 33-44 / 82.5-110 arcsec")
    exc_lines="\n".join(f"- {x}" for x in exc_lines) if exc_lines else "- n/a"
    wl=S2.get("wing_radii_inner",{})
    wllines=[]
    for k,v in wl.items():
        def rr(x):
            return f"{x:.2f}" if isinstance(x,(int,float)) and x==x else "None"
        wllines.append(f"- {k}: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at {rr(v.get('excess_r_mu26'))} / {rr(v.get('excess_r_mu27'))} / {rr(v.get('excess_r_mu28'))} arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).")
    wllines="\n".join(wllines)
    sat=S.get("sat_counts",{}); sat_txt=json.dumps(sat)
    # Viewer series: best-populated group (largest n_stars in first annulus,
    # tie-break sorted group keys). Mechanics choice after measurement; the
    # originally hardcoded T307 F158 group has zero eligible stars.
    best=None
    if len(pooled):
        b0=pooled[pooled.bin==pooled.bin.min()].sort_values(["prog","texp_class","filt"]).sort_values("n_stars",ascending=False,kind="stable")
        r0=b0.iloc[0]; best=(str(r0.prog),str(r0.texp_class),str(r0.filt))
    g=pooled[(pooled.prog==best[0])&(pooled.texp_class==best[1])&(pooled.filt==best[2])].sort_values("r_cen_as") if (len(pooled) and best) else pooled
    best_lab=f"{best[0]} {best[1]} {best[2]}" if best else "none"
    pts="\n".join([f"      - [{float(r.r_cen_as):.3f}, {float(r.mu):.3f}, 0.0]" for r in g.itertuples() if r.mu==r.mu])
    n_b=S.get("n_bright_stars",0); n_f=S.get("n_faint_stars",0); n_o=S.get("n_offset_stars",0); n_e=S.get("n_exposures",0)
    iso_txt=(f"nearest neighbour beyond {ISO_NN_AS:g} arcsec, neighbour psf_flux sum within {ISO_R_AS:g} arcsec "
             f"below {ISO_FLUXRATIO:g} times the star flux, and at most {ISO_N20_30} AB<20 neighbour within 30 arcsec")
    claim=(f"A frozen per-detector measurement of the Roman WFI bright-star PSF halo wing in the ecliptic commissioning fields "
           f"(programs 1020 and 1083; exposure-time classes P1020_T307 at 306.76 s, P1020_T120 at 120.17 s and P1083_T294 at 294.11 s, "
           f"never pooled across classes; {n_e} exposures, all 18 detectors; "
           f"{n_b} stack-eligible unsaturated bright stars AB 16.0-18.5 with mandatory isolation ({iso_txt}) "
           f"and a full 110 arcsec stamp, {n_f} faint-star controls scaled by flux and {n_o} offset-centre controls, identical pipeline). "
           f"The azimuthally averaged wing is reported as surface brightness mu(r) and as a fraction of the star flux per arcsec2 "
           f"in 16 annuli from 0 to 110 arcsec, per exposure-time class, filter and detector, with neighbour-masked, background-subtracted pixels. "
           f"This is the ecliptic counterpart of the sparse-field per-detector wing measurement of programs 1049/1062, with stricter "
           f"isolation and a pixel-level masked-fraction gate because these fields are crowded: outer annuli are reported as "
           f"bright-minus-offset excesses and are not claimed as a detected smooth wing where the offset control matches them. "
           f"No source candidate is claimed; this is a calibration measurement with stated crowding limits.")
    short="Ecliptic 1020/1083 PSF halo wing profiles to 110 arcsec per exposure-time class from L2 images"
    entry=f"""---
id: {ID}
name: 'Roman commissioning ecliptic 1020/1083 WFI PSF halo: bright-star wing radial profiles to 110 arcsec per exposure-time class'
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
  figure_caption: 'Azimuthally averaged bright-star wing surface brightness per exposure-time class and filter in ecliptic programs 1020/1083 (mu_AB top row, fainter is larger; fractional profile bottom row). Classes are never pooled. Open circles are offset-centre controls and crosses are the flux-scaled faint-star control stack. Outer annuli in these crowded fields are common-mode dominated; see the excess table.'
  cutouts:
  - src: findings/assets/{ID}/fig_profile_detector.png
    label: 'Per-detector wing mu for the best-populated group (left) and detector-to-detector scatter over all (program, class, filter, detector) stacks at four annuli (right).'
  - src: findings/assets/{ID}/fig_stamps.png
    label: 'Example bright-star stamps (log stretch, background-subtracted) with annuli at 4.4, 17.6 and 44 arcsec marked; one per (program, class, filter) where available, first kept star.'
  - src: findings/assets/{ID}/fig_controls.png
    label: 'Controls: offset-centre stacks per group (expect zero) and quadrant anisotropy aligned versus rotated.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- ecliptic field program 1020 exposure-time class P1020_T307
- ecliptic field program 1020 exposure-time class P1020_T120
- ecliptic field program 1083 exposure-time class P1083_T294
summary_rows:
- label: Sample
  value: '{n_e} exposures, 2 programs, 3 exposure-time classes (never pooled), {len(groups)} (class,filter) groups with stack-eligible stars x 18 detectors; {n_b} bright stars stack-eligible'
  dim: 'AB 16.0-18.5, S/N>20, mandatory isolation (see claim), 1020 pix margin, unsaturated core, masked-fraction gate; counts in tables'
- label: Wing profile
  value: 'mu(r) and SB(r)/F_star in 16 annuli, 0-110 arcsec'
  dim: 'per (program, class, filter, detector); masked mean per annulus, image background subtracted; bright-minus-offset excess tabulated'
- label: Controls
  value: '{n_f} flux-scaled faint stars, {n_o} offset centres, rotated-quadrant comparison'
  dim: 'offset stacks and quadrant RMS in fig_controls.png and summary tables'
- label: Saturation cost
  value: '{sat_txt}'
  dim: 'stars with a SATURATED DQ pixel within 2 arcsec of centre are excluded, by tested rank; stack-eligible also requires the masked-fraction gate'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1020 and 1083 (ecliptic fields); data processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1020 and 1083
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Ecliptic bright-star wing surface brightness vs radius, {best_lab} pooled over detectors
  plot:
    mode: line
    x_label: Radius (arcsec)
    y_label: Wing mu (AB mag/arcsec2)
    y_ref: 27.0
    series:
    - label: '{best_lab} bright-star wing'
      color: "#257de0"
      points:
{pts}
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the tables from the public bucket L2/L4 products (range-request reads, no large files retained).'
  data_inputs: 'Public Roman bucket L2 _cal.asdf data/dq blocks and L4 _cat.parquet catalogues (anonymous read-only); exposure indexes in the project repository'
---

## Evidence
The measurement uses single-exposure Level-2 detector images (data and DQ blocks read by HTTP range requests), not L3 coadds, so every profile is attributable to one detector, one filter and one exposure-time class. Stars come from the Level-4 catalogues of the same exposures. The dated rules (2026-12-14, attached) were frozen before any L2 pixel profile was measured; a step-zero catalogue inventory (counts and catalogue distances/fluxes only, no pixel values) sized the exposure plan and the isolation cuts. The estimator, annuli, saturation rule, neighbour mask (8 pixels), background estimator, controls and stacking are identical to the sparse-field per-detector wing measurement of programs 1049/1062 (PR1061 method), with two ecliptic adaptations frozen before measurement: mandatory catalogue isolation for primary stars ({iso_txt}; the sparse-field nearest-neighbour rule alone is not sufficient in these fields) and a pixel-level masked-fraction gate (a kept star enters the stacks only if at most 50 percent of pixels are masked in every annulus out to 33 arcsec and at most 75 percent in all annuli). Exposure-time classes are never pooled in any stack: P1020_T307 (306.76 s, four epochs 2026-09-15 to 2026-11-01), P1020_T120 (120.17 s, strip units on 2026-11-29) and P1083_T294 (294.11 s, strip units on 2026-10-08), so the T120 and T294 groups are single-date strip measurements and are stated as such wherever they appear. The 64-exposure plan is the muse_eclipticskyflat sample manifest for these same fields and classes; the 1083 stare segments (segments with more than three exposures, a single repeated pointing) are excluded by that manifest and are not measured here. Primary stars are unsaturated bright stars (AB 16.0-18.5 from psf_flux, S/N>20, not extended, at least 1020 pixels from every detector edge so a full 110 arcsec radius stamp fits), at most 2 kept per exposure-detector in a fixed (x,y) test order with at most 5 tested; a star is excluded if any pixel within 2 arcsec of its centre carries the DQ SATURATED bit. Pixels within 8 pixels of any other catalogue source are masked, as are non-finite and DO_NOT_USE/SATURATED DQ pixels. The per-image background is the median of good, source-unmasked pixels sampled every fourth pixel, subtracted before profiling; the outer annulus is not subtracted. Annuli edges are in pixels [0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000] (0.11 arcsec/pixel). The estimator per annulus is the masked mean (the azimuthal average); the masked median is tabulated as a diagnostic.

## Measured
{headline}
- **Outer annuli are reported as excesses, not detections.** The headline values at 13-110 arcsec are the frozen masked-mean estimator. In these crowded fields the offset-centre control (same pipeline at centres shifted (+350,-350) pixels, at least 60 pixels from any AB<20 source where available) is the control-annulus comparison: bright minus offset at 13.2-17.6 / 33-44 / 82.5-110 arcsec is
{exc_lines}
  nJy/pix (see stack_excess_over_offset.csv for every annulus and group). Where the excess is small compared with the bright and offset levels, the outer mean level is common-mode crowding (uncatalogued and masked-neighbour flux), not a measured smooth wing, and no outer-wing detection is claimed. The stated limits are the tabulated excesses and the offset-stack levels themselves.
- **Detector variation.** Per-detector stacks (median across the stack-eligible stars of that detector) at the same annuli:
{detlines}
  Full per-detector tables are attached; detector groups with few eligible stars are tabulated with n_stars stated.
- **Fractional profile.** SB(r)/F_star (per arcsec2) is tabulated per (program, class, filter) in the attached pooled profile table; it is the quantity that transfers to a star of any brightness under the linearity checks below.
- **Where the wing limits faint detection.** For each group, the radius at which the excess-over-offset wing mu (for the median eligible star of that group) crosses 26, 27 and 28 mag/arcsec2:
{wllines}
  Inside that radius the wing surface brightness of a typical eligible bright star is brighter than the stated mu. The crossing radii scale with star flux through the fractional profile.
- **Controls.** (1) Faint stars (AB 20.5-22.0, nearest neighbour beyond 3 arcsec, same margin rules, 1 per exposure-detector) scaled per star by the group reference flux divided by their own flux: their scaled stacks are plotted in the first figure and tabulated. (2) Offset centres: see above. (3) Quadrant sectors in annuli 2.2-6.6 arcsec (where the wing is detected): the median quadrant RMS deviation is {S2.get("quadrant_rms_inner_aligned")} aligned versus {S2.get("quadrant_rms_inner_rotated")} after a per-star random rotation. (4) Odd/even exposure split halves are tabulated per group. (5) Planted test: see below.
- **Saturation and crowding cost.** {sat_txt} Saturation rises steeply with brightness and with exposure time, and in these fields most bright catalogue rows also fail isolation; the eligible sample is therefore the isolated, unsaturated tail, weighted to its faint end and to the shorter exposure-time class. By class, of the isolation-passing bright candidates tested, T307 saturated 49 of 53 (only F184 with 1 star and F213 with 3 stars survive), T294 saturated 32 of 34 (only F062 and F106, 1 star each), and T120 saturated 30 of 40 (F062 3 stars, F106 1, F184 2, F213 4; F087/F129/F158 keep none). The pixel masked-fraction gate removed no kept star (16 kept, 16 stack-eligible). The fractional profile, not the raw surface brightness, is the transferable quantity. Per-group tested/saturated/kept/masked counts are tabulated in summary2.txt.
- **The two 1083 T294 groups are not wing measurements.** Each rests on a single kept star, and the example stamps show both stars embedded in bright extended emission tens of arcsec across: the T294 F062 single-star profile stays near mu 23.5 mag/arcsec2 out to 110 arcsec with a bright-minus-offset excess of +16.8 / +10.1 / +2.8 nJy/pix at 13.2-17.6 / 33-44 / 82.5-110 arcsec, and the T294 F106 star has no offset control at all. Those two profiles describe that local environment plus the star, are tabulated for completeness, and no wing conclusion in this entry rests on them. Groups with a single eligible star (T307 F184, T120 F106, and the two T294 groups) should likewise be read as single-star profiles, not stacks.
- **Planted test.** A synthetic stamp with a known power-law wing, core and a constant 12-27 arcsec ring, with a masked corner patch, pushed through the identical profile function, is recovered with maximum fractional mean error recorded in planted_proof.csv (frozen tolerance 5 percent); this validates binning, masking and conversion arithmetic, not sensitivity.

## Inferred
The wing falls smoothly with radius through the detected annuli in every (class, filter) group measured; no annulus is claimed as a separate halo component, and no smooth wing is claimed beyond the radii where the bright-minus-offset excess is significant in the attached table. The single-star 1083 T294 groups, whose stamps show bright extended emission around the kept star, are excluded from that wing interpretation entirely (see Measured). The practical headline of this measurement is the saturation cost by exposure-time class: at 294-307 s the AB 16.0-18.5 isolated-star sample is almost entirely saturated in its core, so a wing profile at those exposure times must be built from fainter stars or shorter exposures than this plan. Because the profile is measured per detector in single exposures and per exposure-time class, a search working in detector coordinates in these fields can use the attached per-detector table for its own detector, filter and class instead of a pooled sparse-field profile, subject to the crowding limits stated here. The scaled-faint and offset controls bound how much of the outer profile could be background mis-estimation; the tabulated values, not this paragraph, carry the numbers.

## Confidence
Confidence comes from the planted arithmetic test, the flux-scaled faint stacks, the offset control annuli, the rotated-quadrant comparison and the odd/even exposure splits, all tabulated. Remaining systematics are larger in these fields than in the sparse fields: neighbour masking at 8 pixels (wings of neighbours just outside the mask and uncatalogued faint sources remain in the mean, and are measured by the offset controls rather than removed), the image-median background in fields with few source-free pixels (the good-pixel fraction per image is logged by the measurement script), the saturation- and isolation-weighted bright sample, the single-date nature of the T120 and T294 strip groups, and small per-detector eligible-star counts. Each is stated with its count in the tables.

## Left out
- Radii beyond 110 arcsec, stars brighter than AB 16.0, stars failing the frozen isolation cuts, extended sources, and stars within 1020 pixels of a detector edge.
- Exposure-time classes and exposures outside the frozen 64-exposure plan: the 1083 stare exposures (segments with more than three exposures at one repeated pointing) are excluded, as are all other 1020/1083 exposures not in the eclipticskyflat sample manifest. Filters F087/F129/F184 of program 1083 are not in that manifest and are not measured here.
- Offset (non-centred) ghosts: a centred radial profile dilutes them. No latent-image test applies: no individual source is claimed and no claim rests on a single date or visit as a detection (the T120/T294 groups are single-date strip measurements, stated in the claim). No known-object check applies for the same reason. Not checked: SIMBAD/NED/Gaia checks at individual star positions (not applicable to a calibration measurement).

## Open questions
- Whether per-detector differences at large radius repeat exposure to exposure at the level of the odd/even split, or are dominated by the particular stars in each group, is bounded by the attached split-half table.
- A deeper ecliptic stack with a median estimator and offset-subtracted excess would tighten the outer limits; it would be a dated amendment plus new measurement, not an edit of these numbers.

## Reproduce
The attached code bundle contains the step-zero inventory, selection, planted test, gated L2 measurement, summary and figure scripts, this entry builder, the staging script, run_all.sh and the dated rules. run_all.sh lists the commands in order (each step gated on machine load in the original environment: 1 worker, wait while 1-min load >=40 and never start at >=48, threads=1). Raw L2/L4 files are not bundled; the scripts range-read only the needed blocks/catalogues from the public bucket and retain no large images. Output tables for every number in this entry are concatenated in the attached tables.txt; per-star profiles are rebuilt by the same scripts and kept in the project work folder to stay under the per-file size limit.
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
