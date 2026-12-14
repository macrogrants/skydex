import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import json, sys
import numpy as np, pandas as pd
OUT="work/muse_bulgehalo"; ID="roman-commissioning-bulge-1054-psf-halo-wing-profile-measurement"
SKY=f"skydex/muse_bulgehalo/{ID}"
# Frozen isolation constants (must match RULES.md and 01_select.py; filled by
# the freeze step before this generator is run).
ISO_NN_AS = 3.0
def fmt_mu(v):
    return f"{v:.2f}" if v==v else "n/a (non-positive stack)"
def main():
    os.makedirs(SKY,exist_ok=True)
    S=json.load(open(f"{OUT}/summary.json"))
    S2=json.load(open(f"{OUT}/summary2.json")) if os.path.exists(f"{OUT}/summary2.json") else {}
    pooled=pd.read_csv(f"{OUT}/profile_pooled.csv")
    dsc=pd.read_csv(f"{OUT}/detector_scatter.csv") if os.path.exists(f"{OUT}/detector_scatter.csv") else pd.DataFrame()
    ex=pd.read_csv(f"{OUT}/stack_excess_over_offset.csv") if os.path.exists(f"{OUT}/stack_excess_over_offset.csv") else pd.DataFrame()
    def get(filt,bin_):
        g=pooled[(pooled.filt==filt)&(pooled.bin==bin_)]
        return float(g.mu.iloc[0]) if len(g) else np.nan
    def exc_txt(filt,bin_):
        if not len(ex): return "not measured"
        g=ex[(ex.filt==filt)&(ex.bin==bin_)]
        if not len(g) or not np.isfinite(g.excess_over_offset.iloc[0]): return "not measured (no offset control)"
        if int(g.n_offset.iloc[0])<5: return "not measurable (n_offset<5)"
        return f"{float(g.excess_over_offset.iloc[0]):+.3f}"
    med=pd.read_csv(f"{OUT}/stack_pooled_median.csv") if os.path.exists(f"{OUT}/stack_pooled_median.csv") else pd.DataFrame()
    def getmed(filt,bin_):
        if not len(med): return np.nan
        g=med[(med.filt==filt)&(med.bin==bin_)]
        if not len(g): return np.nan
        v=float(g.mean_njy_pix_med.iloc[0])/0.0121
        return float(31.4-2.5*np.log10(v)) if v>0 else np.nan
    def noff(filt):
        if not len(ex): return 0
        g=ex[ex.filt==filt]
        return int(g.n_offset.max()) if len(g) else 0
    binsel=[(6,"4.4-6.6 arcsec"),(9,"13.2-17.6 arcsec"),(12,"33-44 arcsec"),(15,"82.5-110 arcsec")]
    groups=sorted(pooled.filt.unique().tolist()) if len(pooled) else []
    headline=[]
    for filt in groups:
        sub=pooled[pooled.filt==filt].sort_values("bin")
        vals="; ".join([f"{lab}: mean mu={fmt_mu(get(filt,b))}, median-stack mu={fmt_mu(getmed(filt,b))} mag/arcsec2" for b,lab in binsel])
        headline.append(f"- **1054 {filt}** (median star AB {float(sub.median_star_mag.iloc[0]):.2f}, n={int(sub.n_stars.iloc[0])} stack-eligible bright stars in first bin): {vals}.")
    headline="\n".join(headline) if headline else "- no stack-eligible bright stars in any filter (see saturation/masked counts)"
    detlines=[]
    for filt in ("F158","F146","F062","F213"):
        for b,lab in binsel:
            g=dsc[(dsc.filt==filt)&(dsc.bin==b)] if len(dsc) else pd.DataFrame()
            if len(g):
                r=g.iloc[0]; detlines.append(f"1054 {filt} {lab}: detector mu range {fmt_mu(float(r.mu_min))} to {fmt_mu(float(r.mu_max))} (median {fmt_mu(float(r.mu_med))}, {int(r.n_det)} detectors)")
    detlines="\n".join(f"- {x}" for x in detlines) if detlines else "- not available"
    wl=S2.get("wing_radii_inner",{})
    wllines=[]
    for k,v in wl.items():
        def rr(x):
            return f"{x:.2f}" if isinstance(x,(int,float)) and x==x else "None"
        filt=k.split("_")[-1]
        if noff(filt)<5:
            wllines.append(f"- {k}: excess-over-offset wing radii not measured (n_offset={noff(filt)} <5; the offset control is unavailable in this filter — see limits). Bright-mean crossings are in the attached tables and are crowding-dominated where the mean sits on the floor.")
        else:
            wllines.append(f"- {k}: excess-over-offset wing mu reaches 26/27/28 mag/arcsec2 at {rr(v.get('excess_r_mu26'))} / {rr(v.get('excess_r_mu27'))} / {rr(v.get('excess_r_mu28'))} arcsec (searched in annuli up to 6.6 arcsec; None = not crossed there; interpolated in log radius between bin centres).")
    wllines="\n".join(wllines)
    sat=S.get("sat_counts",{}); sat_txt=json.dumps(sat)
    g=pooled[pooled.filt=="F158"].sort_values("r_cen_as") if len(pooled) else pooled
    pts="\n".join([f"      - [{float(r.r_cen_as):.3f}, {float(r.mu):.3f}, 0.0]" for r in g.itertuples() if r.mu==r.mu])
    n_b=S.get("n_bright_stars",0); n_f=S.get("n_faint_stars",0); n_o=S.get("n_offset_stars",0); n_e=S.get("n_exposures",0)
    iso_txt=("nearest catalogue neighbour beyond 3 arcsec (the strictest catalogue isolation with a non-empty bulge pool: "
             "in the 288 detector-exposures of the frozen plan the nn>6 arcsec bright pool is 3 stars, nn>10 arcsec is 0, "
             "and a neighbour-flux sum below twice the star flux within 30 arcsec has pool 0 of 2966 nn>3 arcsec bright rows; "
             "step-zero counts in the attached rules), a pixel masked-fraction gate (at most 50 percent masked to 33 arcsec "
             "and 75 percent in all annuli), and per-star crowding metrics recorded in the tables")
    claim=(f"A frozen per-detector measurement of the Roman WFI bright-star PSF halo wing in the crowded Galactic bulge "
           f"(program 1054; filters F062/F146/F158/F213; {n_e} exposures, all 18 detectors; "
           f"{n_b} stack-eligible unsaturated bright stars AB 16.0-18.5 with mandatory isolation ({iso_txt}) "
           f"and a full 110 arcsec stamp, {n_f} faint-star controls scaled by flux and {n_o} offset-centre controls, identical pipeline). "
           f"The azimuthally averaged wing is reported as surface brightness mu(r) and as a fraction of the star flux per arcsec2 "
           f"in 16 annuli from 0 to 110 arcsec, per filter and detector, with neighbour-masked, background-subtracted pixels. "
           f"This is the bulge counterpart of the sparse-field per-detector wing measurement of programs 1049/1062, with stricter "
           f"isolation and a pixel-level masked-fraction gate because the field is crowded: outer annuli are reported as "
           f"crowding floors/limits (bright-minus-offset excesses where an offset control exists, in F062 only) and are not claimed as a detected smooth wing beyond the core. "
           f"No source candidate is claimed; this is a calibration measurement with stated crowding limits.")
    short="Bulge 1054 PSF halo wing profiles to 110 arcsec from L2 images of isolated bright stars in a crowded field"
    entry=f"""---
id: {ID}
name: 'Roman commissioning bulge 1054 WFI PSF halo: bright-star wing radial profiles to 110 arcsec in a crowded field'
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
  figure_caption: 'Azimuthally averaged bright-star wing surface brightness per filter in bulge program 1054 (mu_AB at left, fainter is larger; fractional profile at right). Open circles are offset-centre controls and crosses are the flux-scaled faint-star control stack. Outer annuli in this crowded field are common-mode dominated; see the excess table.'
  cutouts:
  - src: findings/assets/{ID}/fig_profile_detector.png
    label: 'Per-detector wing mu for 1054 F158 (left) and detector-to-detector scatter at four annuli (right).'
  - src: findings/assets/{ID}/fig_stamps.png
    label: 'Example bright-star stamps (log stretch, background-subtracted) with annuli at 4.4, 17.6 and 44 arcsec marked; one per filter, first kept star.'
  - src: findings/assets/{ID}/fig_controls.png
    label: 'Controls: offset-centre stack (expect zero) and quadrant anisotropy aligned versus rotated.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054
summary_rows:
- label: Sample
  value: '{n_e} exposures, 1 program, {len(groups)} filters with stack-eligible stars x 18 detectors; {n_b} bright stars stack-eligible'
  dim: 'AB 16.0-18.5, S/N>20, mandatory isolation (see claim), 1020 pix margin, unsaturated core, masked-fraction gate; counts in tables'
- label: Wing profile
  value: 'mu(r) and SB(r)/F_star in 16 annuli, 0-110 arcsec'
  dim: 'per filter and detector; masked mean per annulus, image background subtracted; bright-minus-offset excess tabulated'
- label: Controls
  value: '{n_f} flux-scaled faint stars, {n_o} offset centres, rotated-quadrant comparison'
  dim: 'offset stack and quadrant RMS in fig_controls.png and summary tables'
- label: Saturation cost
  value: '{sat_txt}'
  dim: 'stars with a SATURATED DQ pixel within 2 arcsec of centre are excluded, by tested rank; stack-eligible also requires the masked-fraction gate'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1054 (Galactic bulge time-series field); data processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Bulge bright-star wing surface brightness vs radius, 1054 F158 pooled over detectors
  plot:
    mode: line
    x_label: Radius (arcsec)
    y_label: Wing mu (AB mag/arcsec2)
    y_ref: 27.0
    series:
    - label: '1054 F158 bright-star wing'
      color: "#257de0"
      points:
{pts}
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the tables from the public bucket L2/L4 products (range-request reads, no large files retained).'
  data_inputs: 'Public Roman bucket L2 _cal.asdf data/dq blocks and L4 _cat.parquet catalogues (anonymous read-only); exposure indexes in the project repository'
---

## Evidence
The measurement uses single-exposure Level-2 detector images (data and DQ blocks read by HTTP range requests), not L3 coadds, so every profile is attributable to one detector and one filter. Stars come from the Level-4 catalogues of the same exposures. The dated rules (2026-12-14, attached) were frozen before any L2 pixel profile was measured; a step-zero catalogue inventory (counts and catalogue distances/fluxes only, no pixel values) sized the exposure plan and the isolation cuts. The estimator, annuli, saturation rule, background estimator definition, controls and stacking are identical to the sparse-field per-detector wing measurement of programs 1049/1062 (PR1061 method), with bulge adaptations frozen before measurement (rules Amendment A1, from step-zero catalogue counts only: neighbour-mask radius 3 pixels for neighbours fainter than the target and 8 pixels for brighter neighbours, because an 8-pixel mask around every one of the 30k-190k catalogue sources per bulge detector would mask of order 90 percent of pixels; background sampled every 8th pixel): mandatory isolation for primary stars ({iso_txt}) — a stricter catalogue isolation cut was tested against the counts and rejected before freezing because its pool is empty in this field (see the rules) — and a pixel-level masked-fraction gate (a kept star enters the stacks only if at most 50 percent of pixels are masked in every annulus out to 33 arcsec and at most 75 percent in all annuli). Residual neighbour-wing contamination outside the neighbour masks is not removed; it is bounded by the offset-centre control annuli tabulated here, which in this field are the stated outer-radius limits. Primary stars are unsaturated bright stars (AB 16.0-18.5 from psf_flux, S/N>20, not extended, at least 1020 pixels from every detector edge so a full 110 arcsec radius stamp fits), at most 2 kept per exposure-detector in a fixed (x,y) test order with at most 5 tested; a star is excluded if any pixel within 2 arcsec of its centre carries the DQ SATURATED bit. Exposures from 2026-09-15/16 are excluded from the plan because first exposures of some 1054 visits are trailed. Pixels within 3 pixels of any other catalogue source fainter than the target, and within 8 pixels of any other source brighter than the target, are masked (Amendment A1), as are non-finite and DO_NOT_USE/SATURATED DQ pixels. The per-image background is the median of good, source-unmasked pixels sampled every eighth pixel, subtracted before profiling; the outer annulus is not subtracted. Annuli edges are in pixels [0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000] (0.11 arcsec/pixel). The estimator per annulus is the masked mean (the azimuthal average); the masked median is tabulated as a diagnostic.

## Measured
{headline}
- **Outer annuli are crowding floors/limits, not wing detections (except where stated for F062).** The headline values at 13-110 arcsec are the frozen masked-mean estimator. In F146/F158/F213 the pooled mean profile sits on a 500-600 nJy/pix floor (mu about 19.7-20.4 mag/arcsec2) at radii beyond about 5 arcsec, while the median profile is near zero to +70 nJy/pix there and negative at 1-3 arcsec; the mean level is therefore unmasked neighbour flux (wings outside the 3/8-pixel masks plus uncatalogued sources), not a smooth wing of the target stars, and no wing detection is claimed from the mean profile in those filters beyond the core. The offset-centre control (centres shifted (+350,-350) pixels, at least 60 pixels from any AB<20 source) is unavailable in F158/F213 (n_offset=0) and single-valued in F146 (n_offset=1), because no such centre exists in those fields; bright-minus-offset excesses are therefore quoted only for F062 (n_offset=10): at 13.2-17.6 / 33-44 / 82.5-110 arcsec, {exc_txt('F062',9)} / {exc_txt('F062',12)} / {exc_txt('F062',15)} nJy/pix, i.e. consistent with zero at the few-nJy/pix level — the F062 outer mean (2-4 nJy/pix) is likewise common-mode, and the F062 wing is detected only through about 3-4 arcsec (see Measured radii below). For F146/F158/F213 the stated outer limits are the tabulated mean floors and median profiles themselves (stack_excess_over_offset.csv records n_offset per filter).
- **Detector variation.** Per-detector stacks (median across the stack-eligible stars of that detector) at the same annuli:
{detlines}
  Full per-detector tables are attached; detector groups with few eligible stars are tabulated with n_stars stated.
- **Fractional profile.** SB(r)/F_star (per arcsec2) is tabulated per filter in the attached pooled profile table; it is the quantity that transfers to a star of any brightness under the linearity checks below.
- **Where the wing limits faint detection.** For each filter, the radius at which the excess-over-offset wing mu (for the median eligible star of that group) crosses 26, 27 and 28 mag/arcsec2:
{wllines}
  Inside that radius the wing surface brightness of a typical eligible bright star is brighter than the stated mu. The crossing radii scale with star flux through the fractional profile.
- **Controls.** (1) Faint stars (AB 20.5-22.0, nearest neighbour beyond 3 arcsec, same margin rules, 1 per exposure-detector) scaled per star by the group reference flux divided by their own flux: their scaled stack is plotted in the first figure and tabulated. (2) Offset centres: see above. (3) Quadrant sectors in annuli 2.2-6.6 arcsec (where the wing is detected): the median quadrant RMS deviation is {S2.get("quadrant_rms_inner_aligned")} aligned versus {S2.get("quadrant_rms_inner_rotated")} after a per-star random rotation. (4) Odd/even exposure split halves are tabulated. (5) Planted test: see below.
- **Saturation and crowding cost.** {sat_txt} Saturation rises steeply with brightness, and in the bulge most bright catalogue rows also fail isolation; the eligible sample is therefore the isolated, unsaturated tail, weighted to its faint end. The fractional profile, not the raw surface brightness, is the transferable quantity.
- **Planted test.** A synthetic stamp with a known power-law wing, core and a constant 12-27 arcsec ring, with a masked corner patch, pushed through the identical profile function, is recovered with maximum fractional mean error recorded in planted_proof.csv (frozen tolerance 5 percent); this validates binning, masking and conversion arithmetic, not sensitivity.

## Inferred
In F062 the wing falls smoothly with radius through the detected annuli (to about 3-4 arcsec for the median eligible star) as in the sparse fields. In F146/F158/F213 no smooth target-star wing is claimed beyond the core: the frozen mean estimator measures the crowding floor of the field around the selected stars, and the median profile (near zero or negative at 1-3 arcsec) shows that a mean-based wing at the sparse-field level (mu 26-28) is far below the crowding systematics there. No annulus is claimed as a separate halo component in any filter. The per-detector tables are therefore, for F146/F158/F213, measurements of the crowding floor per detector/filter (with the odd/even split as its reproducibility scale), and for F062 a wing profile comparable to the sparse-field measurement; a search in detector coordinates in this field should use them accordingly, not as a transferable sparse-field wing. The tabulated values, not this paragraph, carry the numbers.

## Confidence
Confidence comes from the planted arithmetic test, the flux-scaled faint stack, the offset control annuli, the rotated-quadrant comparison and the odd/even exposure split, all tabulated. Remaining systematics are larger in this field than in the sparse fields: neighbour masking at 3/8 pixels by relative brightness (Amendment A1; wings of neighbours just outside the mask and uncatalogued faint sources remain in the mean — in F146/F158/F213 they dominate it beyond about 5 arcsec, and the offset control that bounds them in sparse fields is unavailable there, n_offset=0-1); median profiles negative at 1-3 arcsec in F146/F158/F213, a diagnostic that the image-median background (good-pixel fractions 0.16-0.73 per image, logged) and crowding systematics exceed the wing signal at those radii in those filters; the saturation- and isolation-weighted bright sample (282 of 830 tested bright stars saturated; per-filter counts tabulated); and small per-detector eligible-star counts. Each is stated with its count in the tables. The odd/even split-half outer-annulus difference (median about 51 nJy/pix in the pooled summary) is the reproducibility scale of the crowding floor, not of a detected wing.

## Left out
- Radii beyond 110 arcsec, stars brighter than AB 16.0, stars failing the frozen isolation cuts, extended sources, and stars within 1020 pixels of a detector edge. Filters F087/F106/F129/F184 of program 1054 are not measured here.
- Exposures before 2026-09-20 (including the trailed 2026-09-15/16 visits) are excluded by the frozen plan.
- Offset (non-centred) ghosts: a centred radial profile dilutes them. No latent-image test applies: no individual source is claimed and no claim rests on a single date or visit. No known-object check applies for the same reason. Not checked: SIMBAD/NED/Gaia checks at individual star positions (not applicable to a calibration measurement).

## Open questions
- Whether per-detector differences at large radius repeat exposure to exposure at the level of the odd/even split, or are dominated by the particular stars in each group, is bounded by the attached split-half table.
- A deeper bulge stack with a median estimator and offset-subtracted excess would tighten the outer limits; it would be a dated amendment plus new measurement, not an edit of these numbers.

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
