import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import json
import numpy as np, pandas as pd
OUT="work/muse_1043halo"; ID="roman-1043-psf-halo-wing-profile-measurement"
SKY=f"skydex/muse_1043halo/{ID}"
CODE_FILES=["00_stepzero.py","01_select.py","02_planted.py","03_measure.py","04_summary.py","04b_excess.py","05_figures.py","05b_figfix.py","05c_figfix2.py","06_make_entry.py","calio.py","profilelib.py","gated_run.py","run_all.sh","RULES.md","tables.txt"]
def fmt_mu(v):
    return f"{v:.2f}" if v==v else "n/a (non-positive stack)"
def main():
    os.makedirs(SKY,exist_ok=True)
    S=json.load(open(f"{OUT}/summary.json")); S2=json.load(open(f"{OUT}/summary2.json"))
    ef=pd.read_csv(f"{OUT}/profile_epoch_filt.csv"); ff=pd.read_csv(f"{OUT}/profile_filt.csv")
    excf=pd.read_csv(f"{OUT}/stack_excess_filt.csv"); exef=pd.read_csv(f"{OUT}/stack_excess_epoch.csv")
    dsc=pd.read_csv(f"{OUT}/detector_scatter.csv")
    def get(df, filt, b, epoch=None):
        g=df[(df.filt==filt)&(df.bin==b)]
        if epoch is not None: g=g[g.epoch==epoch]
        return float(g.mu.iloc[0]) if len(g) else np.nan
    binsel=[(6,"4.4-6.6 arcsec"),(9,"13.2-17.6 arcsec"),(12,"33-44 arcsec"),(15,"82.5-110 arcsec")]
    headline=[]
    for epoch in (0,1,2):
        for filt in ["F062","F087","F106","F129","F146","F158","F184","F213"]:
            sub=ef[(ef.epoch==epoch)&(ef.filt==filt)]
            if not len(sub): continue
            vals="; ".join([f"{lab}: mu={fmt_mu(get(ef,filt,b,epoch))}" for b,lab in binsel])
            headline.append(f"- **E{epoch} {filt}** (median star AB {float(sub.median_star_mag.iloc[0]):.2f}, n={int(sub.n_stars.iloc[0])} bright stars in first bin): {vals} mag/arcsec2.")
    headline="\n".join(headline)
    pooled_lines=[]
    for filt in ["F062","F087","F106","F129","F146","F158","F184","F213"]:
        sub=ff[ff.filt==filt]
        if not len(sub): continue
        vals="; ".join([f"{lab}: mu={fmt_mu(get(ff,filt,b))}" for b,lab in binsel])
        pooled_lines.append(f"- **{filt} pooled epochs** (median star AB {float(sub.median_star_mag.iloc[0]):.2f}, n={int(sub.n_stars.iloc[0])}): {vals} mag/arcsec2.")
    pooled_lines="\n".join(pooled_lines)
    excess_lines=[]
    for r in excf[excf.bin.isin([6,9,12,15])].itertuples():
        excess_lines.append(f"{r.filt} bin {int(r.bin)} ({float(r.r_cen_as):.1f} arcsec centre): bright {float(r.bright_mean):.3f}, offset {float(r.offset_mean):.3f}, excess {float(r.excess_over_offset):.3f} nJy/pix (n_bright={int(r.n_bright)}, n_offset={int(r.n_offset)})")
    excess_lines="\n".join([f"  - {x}" for x in excess_lines])
    detlines=[]
    for filt in ["F062","F158","F213"]:
        for b,lab in binsel:
            g=dsc[(dsc.filt==filt)&(dsc.bin==b)]
            if len(g):
                r=g.iloc[0]; detlines.append(f"{filt} {lab}: detector mu range {fmt_mu(float(r.mu_min))} to {fmt_mu(float(r.mu_max))} (median {fmt_mu(float(r.mu_med))}, {int(r.n_det)} detectors with stacks)")
    detlines="\n".join(f"- {x}" for x in detlines) if detlines else "- not available"
    wllines=[]
    for k in sorted(S2.keys()):
        v=S2[k]
        def rr(x): return f"{x:.2f}" if isinstance(x,(int,float)) and x==x else "None"
        wllines.append(f"- {k}: excess-over-offset wing reaches 26/27/28 mag/arcsec2 at {rr(v['excess']['r_mu26'])} / {rr(v['excess']['r_mu27'])} / {rr(v['excess']['r_mu28'])} arcsec; bright-mean profile crosses at {rr(v['bright']['r_mu26'])} / {rr(v['bright']['r_mu27'])} / {rr(v['bright']['r_mu28'])} arcsec (searched only in annuli up to 6.6 arcsec; None means not crossed there).")
    wllines="\n".join(wllines)
    sat=S.get("sat_counts",{}); sat_txt=json.dumps(sat)
    qi=S.get("quadrant_rms_inner",{})
    planted=pd.read_csv(f"{OUT}/planted_proof.csv"); pmax=float(np.nanmax(np.abs(planted.frac_err.values)))
    g=ff[(ff.filt=="F158")].sort_values("r_cen_as")
    pts="\n".join([f"      - [{float(r.r_cen_as):.3f}, {float(r.mu):.3f}, 0.0]" for r in g.itertuples() if r.mu==r.mu])
    n_b=S.get("n_bright_stars",0); n_f=S.get("n_faint_stars",0); n_o=S.get("n_offset_stars",0); n_e=S.get("n_exposures",0)
    claim=(f"A frozen per-epoch, per-filter, per-detector measurement of the Roman WFI bright-star PSF wing from single-exposure Level-2 detector images "
           f"of program 1043 at three epochs (2026-09-20, 2026-10-23 and 2026-11-15; {n_e} exposures, eight filters F062 to F213, all 18 detectors; "
           f"{n_b} unsaturated bright stars AB 16.0-18.5 with nearest neighbour beyond 3 arcsec and a full 110 arcsec stamp, "
           f"{n_f} faint-star controls scaled by flux and {n_o} offset-centre controls, identical pipeline). "
           f"The azimuthally averaged wing is reported as surface brightness mu(r) and as a fraction of the star flux per arcsec2 "
           f"in 16 annuli from 0 to 110 arcsec, per epoch, filter and detector, with neighbour-masked, background-subtracted pixels. "
           f"Outer annuli are reported with the offset stack and the bright-minus-offset excess and are not claimed as a smooth wing where those controls agree. "
           f"No source candidate is claimed; this is the program-1043 wing calibration corresponding to the PR1061 measurement of programs 1049 and 1062, which is quoted only for comparison and is not re-measured here.")
    short="Program 1043 PSF wing profiles per epoch and filter to 110 arcsec from L2 images of isolated bright stars"
    repro_files="\n".join([f"  - findings/code/{ID}/{fn}" for fn in CODE_FILES])
    entry=f"""---
id: {ID}
name: 'Roman program 1043 WFI PSF halo: per-epoch and per-filter bright-star wing profiles to 110 arcsec'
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
  figure: findings/assets/{ID}/fig_profile_epoch_filter.png
  figure_caption: 'Azimuthally averaged bright-star wing surface brightness for program 1043, one panel per filter, three epoch lines plus the pooled-epoch profile in black. Fainter is larger mu.'
  cutouts:
  - src: findings/assets/{ID}/fig_profile_detector.png
    label: 'Per-detector wing mu scatter at key annuli (left, pooled epochs) and F158 per-detector lines (right).'
  - src: findings/assets/{ID}/fig_stamps.png
    label: 'Example bright-star stamps (log stretch, background-subtracted, 20x20 pixel block-averaged for display) with annuli at 4.4, 17.6 and 44 arcsec marked; first kept star per epoch and filter.'
  - src: findings/assets/{ID}/fig_controls.png
    label: 'Controls: offset-centre stack per filter (expect zero), bright-minus-offset excess, quadrant anisotropy aligned versus rotated in the inner annuli, and bright versus flux-scaled faint for three filters.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1043
summary_rows:
- label: Sample
  value: '{n_e} exposures, 3 epochs, 8 filters x 18 detectors; {n_b} bright stars kept'
  dim: 'AB 16.0-18.5, S/N>20, neighbour >3 arcsec, 1020 pix margin, unsaturated core; saturation counts in tables'
- label: Wing profile
  value: 'mu(r) and SB(r)/F_star in 16 annuli, 0-110 arcsec'
  dim: 'per epoch, filter and detector; masked mean per annulus, image background subtracted'
- label: Controls
  value: '{n_f} flux-scaled faint stars, {n_o} offset centres, epoch split, rotated quadrants'
  dim: 'offset stack, excess and quadrant RMS in fig_controls.png and summary tables'
- label: Saturation cost
  value: '{sat_txt}'
  dim: 'stars with a SATURATED DQ pixel within 2 arcsec of centre are excluded, by tested rank'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1043; data processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1043
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Bright-star wing surface brightness vs radius, 1043 F158 pooled over epochs and detectors
  plot:
    mode: line
    x_label: Radius (arcsec)
    y_label: Wing mu (AB mag/arcsec2)
    y_ref: 27.0
    series:
    - label: '1043 F158 bright-star wing, pooled epochs'
      color: "#257de0"
      points:
{pts}
reproduce:
  command: 'See run_all.sh in the attached code bundle; it runs, in order, the step-zero inventory, selection, planted test, gated L2 measurement, summary, excess tables, figures and this entry builder. Every step runs on the public bucket products with range-request reads and no large files retained.'
  data_inputs: 'Public Roman bucket L2 _cal.asdf data and dq blocks and L4 _cat.parquet catalogues for program 1043 (anonymous read-only); the sibling exposure inventory exposures_1043.json in the project repository'
  files:
{repro_files}
---

## Evidence
The measurement uses single-exposure Level-2 detector images (data and DQ blocks read by HTTP range requests), not L3 coadds, so every profile is attributable to one epoch, one detector and one filter. Stars come from the Level-4 catalogues of the same exposures. The dated rules (2026-12-14, attached) were frozen before any 1043 L2 pixel profile was measured and before the candidate selection was run; a step-zero catalogue inventory (counts only) sized the sample. The method, selection, annuli, controls and planted test are identical in substance to the frozen PR1061 census of programs 1049 and 1062 (roman-commissioning-psf-halo-wing-profile-measurement); PR1061 numbers quoted below are that entry's, measured elsewhere, and are not re-measured here. For scale, PR1061 reported pooled-detector wing mu at 4.4-6.6 arcsec of 28.04 (1049 F062) and 27.74 mag/arcsec2 (1049 F158) for its median kept stars. Primary stars are unsaturated bright stars (AB 16.0-18.5 from psf_flux, S/N greater than 20, not extended, nearest catalogue neighbour beyond 3 arcsec, at least 1020 pixels from every detector edge so a full 110 arcsec radius stamp fits), at most 2 kept per exposure-detector in a fixed (x,y) test order with at most 5 tested; a star is excluded if any pixel within 2 arcsec of its centre carries the DQ SATURATED bit. Pixels within 8 pixels of any other catalogue source are masked, as are non-finite and DO_NOT_USE/SATURATED DQ pixels. The per-image background is the median of good, source-unmasked pixels sampled every fourth pixel, subtracted before profiling; the outer annulus is not subtracted. Annuli are in pixels [0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000] (0.11 arcsec/pixel). The estimator per annulus is the masked mean (the azimuthal average); the masked median is tabulated as a diagnostic.

## Measured
Program 1043 wing mu per epoch and filter (pooled detectors, masked-mean estimator):
{headline}
Pooled over the three epochs, per filter:
{pooled_lines}
- **Outer annuli are common-mode unless the excess says otherwise.** The frozen rule, adopted here before any 1043 profile was seen from the PR1061 result, is that raw outer mean levels are reported beside the offset stack and the bright-minus-offset excess, and a smooth wing is claimed only where mean, median and excess agree. Per filter pooled over epochs, at the key annuli:
{excess_lines}
  Per-epoch excess tables are attached (stack_excess_epoch.csv); the same caution applies bin by bin. Where the excess is consistent with zero at the tabulated level, the outer mean is the common-mode mean of uncatalogued faint sources and residuals in the annuli, not a measured smooth wing.
- **Epoch replication.** The three epochs have rolls 277.03, 251.06 and 228.08 degrees, so the same sky field lands on different detector pixels in each epoch. The per-epoch tables above and the epoch split-half table (split_epoch.csv) are the replication evidence; no epoch is singled out after seeing the profiles.
- **Detector variation.** Per-detector stacks (median across kept stars, pooled epochs) at the same annuli:
{detlines}
  The detector-scatter table is attached with the number of detectors stated; the full per-detector stacks are rebuilt by the same scripts and kept in the project work folder. Detector groups are thin (at most 2 kept bright stars per exposure-detector by the frozen rule) and are tabulated with n_stars in the work tables, not hidden.
- **Fractional profile.** SB(r)/F_star (per arcsec2) is tabulated per epoch-filter and per filter pooled in the attached profile tables; it is the quantity that transfers to a star of any brightness.
- **Where the wing limits faint detection.** Radius at which the wing mu crosses 26, 27 and 28 mag/arcsec2, searched only in annuli up to 6.6 arcsec (the frozen inner-annulus rule):
{wllines}
  Inside that radius the wing surface brightness of a typical kept bright star is brighter than the stated mu; outside it, within the searched range, the wing is fainter than that mu. The crossing radii scale with star flux through the fractional profile.
- **Controls.** (1) Faint stars (AB 20.5-22.0, same isolation/margin rules, 1 per exposure-detector) scaled per star by the group reference flux divided by their own flux: plotted for three filters in the controls figure and tabulated for every epoch-filter group. (2) Offset centres shifting (+350,-350) pixels from each kept bright star, at least 60 pixels from any AB<20 source: offset stack and excess tabulated per annulus. (3) Quadrant sectors in annuli 2.2-6.6 arcsec: median quadrant RMS deviation {qi.get("quad")} aligned versus {qi.get("quadrot")} after a per-star random rotation (n={qi.get("quad_n")}). (4) Epoch split as above.
- **Saturation cost.** {sat_txt} Saturation rises steeply with brightness, so the kept bright sample is weighted to its faint end; the fractional profile, not the raw surface brightness, is the transferable quantity.
- **Planted test.** A synthetic stamp with a known power-law wing, core and a constant 12-27 arcsec ring, with a masked corner patch, pushed through the identical profile function, is recovered with maximum fractional mean error {pmax:.2e} over the 16 annuli (planted_proof.csv); this validates binning, masking and conversion arithmetic, not sensitivity. It was run before the L2 measurement in run_all.sh order.

## Inferred
The wing falls smoothly with radius through the detected annuli in the epoch-filter groups measured; no annulus is claimed as a separate halo component, and no outer annulus is claimed as a smooth wing unless its bright-minus-offset excess and median profile support it in the attached tables. Because the profile is measured per epoch and per detector in single exposures, a search working in detector coordinates can use the attached per-detector table for its own epoch, detector and filter instead of a pooled coadd profile. The scaled-faint, offset and rotated-quadrant controls bound how much of the outer profile could be background mis-estimation; the tabulated values, not this paragraph, carry the numbers.

## Confidence
Confidence comes from the planted arithmetic test, the flux-scaled faint stack, the offset stack and excess, the rotated-quadrant comparison and the three-epoch replication, all tabulated. Remaining systematics are neighbour masking at 8 pixels (faint uncatalogued sources remain in the mean), the image-median background (a very extended wing component common to the whole detector would be partly absorbed), and the saturation-weighted bright sample.

## Left out
- Radii beyond 110 arcsec, stars brighter than AB 16.0 (mostly saturated and excluded by the frozen rule), stars with a neighbour within 3 arcsec, extended sources, and stars within 1020 pixels of a detector edge.
- Program 1043 exposures other than the frozen rep-2 exposure per epoch-filter (the other undithered repeats and the other dates and pointings of the program), and all other programs; programs 1049 and 1062 are the PR1061 measurement, quoted for comparison only.
- Offset (non-centred) ghosts: a centred radial profile dilutes them. No latent-image test applies: no individual source is claimed and no claim rests on a single date or visit. No known-object check applies for the same reason. Not checked: SIMBAD/NED/Gaia checks at individual star positions (not applicable to a calibration measurement; star identities are catalogue rows of the stated exposures).

## Open questions
- Whether per-detector and per-epoch differences at large radius repeat at the level of the epoch split table, or are dominated by the particular stars in each group, is bounded by the attached split_epoch table.
- A fitted-model decomposition of the fractional profile per detector could compress the tables for pipeline use; the measured annuli are given here without a fitted model, by design.

## Reproduce
The attached code bundle contains the step-zero inventory, selection, planted test, gated L2 measurement, summary and excess scripts, the figure script, this entry builder, the staging script in the project folder, run_all.sh and the dated rules. run_all.sh lists the commands in order (each step gated in the original environment: 1 worker, wait while load is at least 40, never start at 48 or above, threads=1). Raw L2/L4 files are not bundled; the scripts range-read only the needed blocks and catalogues from the public bucket and retain no large images. Output tables for every number in this entry are concatenated in the attached tables.txt; per-star profiles are rebuilt by the same scripts and kept in the project work folder to stay under the per-file size limit.
"""
    open(f"{SKY}/{ID}.md","w").write(entry)
    parts=[]
    for name in ["profile_epoch_filt.csv","profile_filt.csv","stack_excess_epoch.csv","stack_excess_filt.csv","detector_scatter.csv","stack_offset_epoch.csv","stack_offset_filt.csv","stack_faint_scaled_epoch.csv","stack_faint_scaled_filt.csv","split_epoch.csv","planted_proof.csv","summary.txt","summary2.txt","exposures_candidate.csv"]:
        p=f"{OUT}/{name}"
        if os.path.exists(p):
            parts.append(f"### {name}\n"+open(p).read())
    open(f"{SKY}/tables.txt","w").write("\n".join(parts))
    print("entry bytes",len(entry),"tables bytes",sum(len(x) for x in parts))
if __name__=="__main__": main()
