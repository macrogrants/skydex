import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Build draft Skydex entry + bundled tables.txt for muse_kephalo. No git/PR.
import json
import numpy as np, pandas as pd
W="work/muse_kephalo"; ID="roman-commissioning-kepler-tile-1087-psf-halo-wing-profile-measurement"
SD=f"skydex/muse_kephalo/{ID}"; os.makedirs(SD,exist_ok=True)
def q(s):
    return "'" + str(s).replace("\n"," ").replace("'","''") + "'"
def fmt_mu(v):
    return f"{v:.2f}" if v is not None and np.isfinite(v) else "n/a (non-positive stack)"
def main():
    P=pd.read_csv(f"{W}/profiles_long.csv"); S=pd.read_csv(f"{W}/stars_measured.csv")
    ex=pd.read_csv(f"{W}/stack_excess_over_offset.csv"); pooled=pd.read_csv(f"{W}/stack_pooled.csv")
    frac=pd.read_csv(f"{W}/profile_pooled.csv"); dsc=pd.read_csv(f"{W}/detector_scatter.csv")
    planted=pd.read_csv(f"{W}/planted_proof.csv"); summ=json.load(open(f"{W}/summary.json"))
    esplit=pd.read_csv(f"{W}/epoch_split.csv"); split=pd.read_csv(f"{W}/split_half.csv")
    paired=pd.read_csv(f"{W}/paired_excess.csv") if os.path.exists(f"{W}/paired_excess.csv") else pd.DataFrame()
    def paired_med(b):
        r=paired[paired.bin==b] if len(paired) else pd.DataFrame()
        return float(r.paired_median_njy_pix.iloc[0]) if len(r) else np.nan
    exps=pd.read_csv(f"{W}/exposures_candidate.csv",dtype={"exp":str})
    sat=summ["sat_counts"]; wl=summ["wing_radii_inner"]["F146"]
    medmag=float(frac.median_star_mag.iloc[0]) if len(frac) else np.nan
    def mu_at(df,bin_,col):
        r=df[df.bin==bin_]
        return float(r[col].iloc[0]) if len(r) else np.nan
    headline={}
    for b,lab in ((6,"4.4-6.6"),(9,"13.2-17.6"),(12,"33-44"),(15,"82.5-110")):
        headline[lab]=(mu_at(ex,b,"mu_bright"),mu_at(ex,b,"mu_excess"),mu_at(ex,b,"bright_mean"),mu_at(ex,b,"offset_mean"),mu_at(ex,b,"excess_over_offset"))
    detstack=pd.read_csv(f"{W}/stack_det.csv")
    det_lines=[]
    for b,lab in ((6,"4.4-6.6"),(9,"13.2-17.6"),(12,"33-44"),(15,"82.5-110")):
        r=dsc[dsc.bin==b]
        if len(r):
            r=r.iloc[0]
            nfin=int((detstack[(detstack.bin==b)].mean_njy_pix_med>0).sum())
            det_lines.append(f"  - F146 {lab} arcsec: detector mu range {fmt_mu(r.mu_min)} to {fmt_mu(r.mu_max)} (median {fmt_mu(r.mu_med)} over the {nfin} of {int(r.n_det)} detectors whose stack is positive there; {int(r.n_det_with_nstars_ge2)} detectors have at least 2 kept stars)")
    wr_lines=[]
    for lab2,key in (("excess","excess"),("bright","bright")):
        vals=[]
        for thr in (26,27,28):
            v=wl.get(f"{key}_r_mu{thr}")
            vals.append(f"{thr}: {v:.2f} arcsec" if v is not None else f"{thr}: not crossed within 6.6 arcsec")
        wr_lines.append(f"- 1087_F146 {lab2}: wing mu reaches 26/27/28 mag/arcsec2 at {'; '.join(vals)} (searched in annuli up to 6.6 arcsec; interpolated in log radius between bin centres).")
    pa=planted[planted.test=="a_synthetic"]; pb=planted[(planted.test=="b_realframe")&(planted.bin>=4)&(planted.bin<=15)]
    mxa=float(np.nanmax(np.abs(pa.frac_err.values))) if len(pa) else np.nan
    mxb=float(np.nanmax(np.abs(pb.frac_err.values))) if len(pb) else np.nan
    pbrow=planted[planted.test=="b_realframe"].iloc[0] if (planted.test=="b_realframe").any() else None
    qa=summ.get("quadrant_inner_aligned"); qr=summ.get("quadrant_inner_rotated")
    nB=summ["n_bright_stars"]; nF=summ["n_faint_stars"]; nO=summ["n_offset_stars"]
    ep_outer=float(esplit[esplit.bin>=12].absdiff_njy_pix.median()) if len(esplit) and (esplit.bin>=12).any() else np.nan
    oe_outer=float(split[split.bin>=12].absdiff_njy_pix.median()) if len(split) and (split.bin>=12).any() else np.nan
    exp_list=", ".join(exps.exp.tolist())
    head_txt=(f"Kepler tile 1087 F146 PSF halo wing profile: {summ['n_exposures']} exposures x 18 detectors = 252 L2 detector images sampled ({summ['n_images']} containing a frozen-rule candidate and measured), {nB} unsaturated bright stars kept, wing mu and fractional profile in 16 annuli to 110 arcsec per detector and epoch, with offset control annuli and planted-wing recovery; no source claimed.")
    sd="1087 F146 per-detector PSF wing profiles to 110 arcsec from 252 L2 images of bright isolated stars"[:120]
    claim=(f"A frozen per-detector measurement of the Roman WFI bright-star PSF wing in Kepler-tile program 1087 (F146 only, the only filter in the tile; 14 exposures sampled evenly, 7 per epoch, from the 988-exposure tile inventory, all 18 detectors, 252 Level-2 detector images sampled of which {summ['n_images']} contained a frozen-rule candidate and were measured; {nB} unsaturated bright stars AB 16.0-18.5 with nearest neighbour beyond 3 arcsec and a full 110 arcsec stamp, {nF} faint-star controls scaled by flux and {nO} offset-centre controls, identical pipeline). The azimuthally averaged wing is reported as surface brightness mu(r) and as a fraction of the star flux per arcsec2 in 16 annuli from 0 to 110 arcsec, per detector and per epoch, with neighbour-masked, background-subtracted pixels and bright-minus-offset excess annuli. No source candidate is claimed; this is the Kepler-tile detector-level wing calibration, distinct from the deep-field per-detector wing profile of program 1049/1062 and from the 1087 core FWHM/ellipticity spatial maps.")
    # viewer_data points: pooled bright mu finite
    pts=[]
    for r in pooled.itertuples():
        if np.isfinite(r.mu_mean): pts.append(f"    - [{float(r.r_cen_as):.3f}, {float(r.mu_mean):.3f}]")
    pts_txt="\n".join(pts) if pts else "    - [1.0, 27.0]"
    files=[
        ("RULES.md","Frozen rules dated 2026-12-14 before any 1087 pixel profile; exposure subsample, selection, controls, planted tests and reporting fixed here"),
        ("run_all.sh","Commands in order (each step load-gated)"),
        ("gated_run.py","Load-gated single-worker launcher (wait while load>=40, never start at >=48, nice 19 ionice c3, thread vars 1)"),
        ("calio.py","HTTP range-read helper for public-bucket L2 cal arrays (copied read-only from muse_psfhalo)"),
        ("profilelib.py","Radial annulus/profile function on 2001x2001 stamps (copied read-only from muse_psfhalo)"),
        ("measlib.py","Neighbour-mask and stamp helpers shared by planted test and measurement"),
        ("00_stepzero.py","Frozen exposure subsample from the 1087 inventory plus L4 catalogue counts (no pixels)"),
        ("01_select.py","Frozen bright/faint star selection from own L4 slim catalogues"),
        ("02_planted.py","Planted tests: synthetic wing stamp and planted PSF wing on a real wfi01 frame"),
        ("03_measure.py","Gated L2 measurement of bright, faint and offset profiles"),
        ("04_summary.py","Stacks per detector/epoch, excess over offset, fractional profile, splits, wing radii"),
        ("05_figures.py","The four attached figures"),
        ("06_make_entry.py","This entry and tables.txt builder"),
        ("tables.txt","Bundled result tables (each section headed by its source file name)"),
    ]
    files_txt="\n".join([f"    - path: findings/code/{ID}/{fn}\n      label: {q(lab)}" for fn,lab in files])
    imgs=[
        ("fig_profile_detector.png","Per-detector F146 wing mu(r) for all 18 detectors (pooled stack in black) and the detector mu range at the four headline annuli."),
        ("fig_stamps.png","Example bright-star stamps (log stretch, background-subtracted, 1001-pixel crops block-averaged for display) with annuli at 4.4, 17.6 and 44 arcsec marked; first kept star of each epoch."),
        ("fig_controls.png","Controls in outer annuli (bins from 2.2 arcsec): offset-centre stack, bright-minus-offset excess and epoch A/B bright stacks in nJy/pix, and inner-annulus quadrant anisotropy aligned versus rotated."),
    ]
    cut_txt="\n".join([f"  - src: findings/assets/{ID}/{fn}\n    label: {q(lab)}" for fn,lab in imgs])
    hdr=f"""---
id: {ID}
name: {q('Roman commissioning Kepler tile 1087: per-detector PSF halo wing profile to 110 arcsec (F146)')}
short_description: {q(sd)}
claim: {q(claim)}
claim_type: measurement
status: candidate
kind: kepler-tile-psf-halo-wing-profile-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-14'
viewer: figure
images:
  figure: findings/assets/{ID}/fig_profile_pooled.png
  figure_caption: {q('Azimuthally averaged bright-star wing surface brightness for Kepler tile 1087 F146 pooled over detectors and epochs (mu_AB at left, fainter is larger; fractional profile at right). Crosses in the left panel are the flux-scaled faint-star control stack in inner annuli only (bins to 8.8 arcsec; beyond that the scaled stack amplifies common-mode residuals and is tabulated only); red triangles are the bright-minus-offset excess.')}
  cutouts:
{cut_txt}
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1087
- Roman WFI program 1087 F146
summary_rows:
- label: Sample
  value: {q(f"14 exposures (7 per epoch) x 18 detectors = 252 L2 images sampled, {summ['n_images']} measured; {nB} bright stars kept, {nF} faint controls, {nO} offset centres")}
  dim: {q('AB 16.0-18.5, S/N>20, neighbour >3 arcsec, 1020 pix margin, unsaturated core; saturation counts in tables')}
- label: Wing profile
  value: {q('mu(r) and SB(r)/F_star in 16 annuli, 0-110 arcsec, per detector and epoch')}
  dim: {q('masked mean per annulus, image background subtracted; median profile tabulated as diagnostic')}
- label: Controls
  value: {q(f"{nF} flux-scaled faint stars, {nO} offset centres (control annuli), rotated-quadrant comparison, epoch and odd/even splits")}
  dim: {q('offset stack and quadrant RMS in fig_controls.png and summary tables')}
- label: Saturation cost
  value: {q(f"bright tested {sat.get('bright',{}).get('n_tested',0)}, saturated-excluded {sat.get('bright',{}).get('n_saturated',0)}, kept {sat.get('bright',{}).get('n_kept',0)}; faint tested {sat.get('faint',{}).get('n_tested',0)}, kept {sat.get('faint',{}).get('n_kept',0)}")}
  dim: {q('stars with a SATURATED DQ pixel within 2 arcsec of centre are excluded, by tested rank')}
credit:
  observed_by: {q('Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1087 (Kepler tile, F146); data processed and served by the Roman Science Operations Center at STScI (MAST).')}
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1087
  release: First public commissioning release (bucket listing of 2026-12-09)
  usage_rules: {q('Public, non-proprietary data served from the STScI public bucket; profiles measured from single-exposure L2 images by HTTP range reads, nothing retained')}
viewer_data:
  export_pill: Bright-star wing surface brightness vs radius, 1087 F146 pooled over detectors
  plot:
    mode: line
    x_label: Radius (arcsec)
    y_label: Wing mu (AB mag/arcsec2)
    y_ref: 27.0
    series:
    - label: '1087 F146 bright-star wing'
      color: "#257de0"
      points:
{pts_txt}
reproduce:
  command: {q(f'sh findings/code/{ID}/run_all.sh')}
  files:
{files_txt}
  data_inputs: {q('Public Roman bucket program 1087 L2 _cal.asdf data/dq blocks and L4 _cat.parquet catalogues (anonymous read-only); 1087 exposure inventory read-only from muse_kepskyflat work folder; exposure subsample fixed in RULES.md')}
---
"""
    det_txt="\n".join(det_lines) if det_lines else "  - (no per-detector headline rows)"
    wr_txt="\n".join(wr_lines)
    body=f"""
## Evidence
The measurement uses single-exposure Level-2 detector images (data and DQ blocks read by HTTP range requests), not L3 coadds, so every profile is attributable to one detector and one epoch. Stars come from the Level-4 catalogues of the same exposures. The dated rules (2026-12-14, attached) were frozen before any 1087 L2 pixel profile was measured; a step-zero catalogue inventory (counts only) sized and recorded the frozen subsample: 14 exposures ({exp_list}), 7 per epoch from the 988-exposure F146 tile inventory (epoch A 2026-10-09/10, epoch B 2026-11-03; 28.46223 s each), evenly spaced in start order within each epoch, x 18 detectors = 252 detector images sampled, of which {summ['n_images']} contained a bright or faint frozen-rule candidate and were measured (the remaining detector-exposures had no candidate passing the margin/isolation rules and contribute no star row). Primary stars are unsaturated bright stars (AB 16.0-18.5 from psf_flux, S/N>20, not extended, nearest catalogue neighbour beyond 3 arcsec, at least 1020 pixels from every detector edge so a full 110 arcsec radius stamp fits), at most 2 kept per exposure-detector in a fixed (x,y) test order with at most 5 tested; a star is excluded if any pixel within 2 arcsec of its centre carries the DQ SATURATED bit. Pixels within 8 pixels of any other catalogue source are masked, as are non-finite and DO_NOT_USE/SATURATED DQ pixels. The per-image background is the median of good, source-unmasked pixels sampled every fourth pixel (more than 8 pixels from any catalogue source), subtracted before profiling. Annuli are in pixels [0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000] (0.11 arcsec/pixel). The estimator per annulus is the masked mean (the azimuthal average); the masked median is tabulated as a diagnostic. Offset centres shifted by (+350,-350) pixels, at least 60 pixels from any AB<20 source, give control annuli at identical radii on the same images.

## Measured
{head_txt}
- **1087 F146 pooled** (median kept star AB {medmag:.2f}, n={nB} bright stars): 4.4-6.6 arcsec mu={fmt_mu(headline['4.4-6.6'][0])}, excess mu={fmt_mu(headline['4.4-6.6'][1])} mag/arcsec2; 13.2-17.6 arcsec mu={fmt_mu(headline['13.2-17.6'][0])}, excess mu={fmt_mu(headline['13.2-17.6'][1])}; 33-44 arcsec mu={fmt_mu(headline['33-44'][0])}, excess mu={fmt_mu(headline['33-44'][1])}; 82.5-110 arcsec mu={fmt_mu(headline['82.5-110'][0])}, excess mu={fmt_mu(headline['82.5-110'][1])} mag/arcsec2.
- **Outer annuli with their control.** Bright-minus-offset excess (nJy/pix, median of stars) at the headline annuli: 4.4-6.6 arcsec {headline['4.4-6.6'][4]:.4f} (bright {headline['4.4-6.6'][2]:.4f}, offset {headline['4.4-6.6'][3]:.4f}); 13.2-17.6 arcsec {headline['13.2-17.6'][4]:.4f} (bright {headline['13.2-17.6'][2]:.4f}, offset {headline['13.2-17.6'][3]:.4f}); 33-44 arcsec {headline['33-44'][4]:.4f} (bright {headline['33-44'][2]:.4f}, offset {headline['33-44'][3]:.4f}); 82.5-110 arcsec {headline['82.5-110'][4]:.4f} (bright {headline['82.5-110'][2]:.4f}, offset {headline['82.5-110'][3]:.4f}). The bright mean, bright median, offset and excess profiles are tabulated per annulus pooled and per detector; outer mean levels are quoted only together with the offset control annuli and the median profile, and no smooth-wing detection is claimed beyond the tabulated excess values. The paired per-star bright-minus-offset median excess (same star, same image; paired_excess.csv, reporting amendment 2026-12-14) is {paired_med(4):.3f} nJy/pix at 2.2-3.3 arcsec, {paired_med(5):.3f} at 3.3-4.4, {paired_med(6):.3f} at 4.4-6.6, {paired_med(7):.3f} at 6.6-8.8, {paired_med(9):.3f} at 13.2-17.6, {paired_med(12):.3f} at 33-44 and {paired_med(15):.3f} at 82.5-110 arcsec, i.e. a paired excess through about 6.6 arcsec and consistent with zero beyond about 9 arcsec at the few-tenths nJy/pix level; the frozen pooled bright median stack itself is non-positive at 4.4-6.6 and 13.2-17.6 arcsec (mu not applicable there in the headline list), because the per-star annulus scatter in this dense field is about 2 nJy/pix. Full per-annulus values are in the attached tables.
- **Detector variation.** Per-detector stacks (median across the kept stars of that detector) at the same annuli:
{det_txt}
  Full per-detector tables are attached; detector groups with few kept stars are tabulated with n_stars stated.
- **Epoch split.** Epoch A (2026-10-09/10 sampled exposures) against epoch B (2026-11-03 sampled exposures), pooled bright stacks per annulus in epoch_split.csv; the median absolute A-minus-B difference in annuli at 33 arcsec and beyond is {ep_outer:.4f} nJy/pix. The odd/even exposure split of the pooled stack gives a median absolute difference of {oe_outer:.4f} nJy/pix in the same outer annuli (split_half.csv). Catalogue-flag caveat (diagnosed before any pixel profile, frozen rule unchanged; see dated RULES amendment 2026-12-14): epoch B yielded only 73 bright test candidates against 543 in epoch A, on 9 of 18 detectors, because in the epoch-B L4 catalogues the frozen is_extended cut removes almost all bright rows on several detectors (for example 0 of 1934 bright rows on wfi01 and 0 of 1859 on wfi13 have is_extended False, against about 95 percent False in epoch A); the epoch split is therefore defined only where epoch-B candidates exist and the pooled stack is epoch-A dominated.
- **Fractional profile.** SB(r)/F_star (per arcsec2) for the bright stack and for the excess-over-offset profile is tabulated per annulus in profile_pooled.csv and per detector in profile_det.csv; it is the quantity that transfers to a star of any brightness under the linearity checks below.
- **Where the wing limits faint detection.** For the pooled 1087 F146 stack (median kept star), the radius at which the wing mu reaches 26, 27 and 28 mag/arcsec2:
{wr_txt}
  Inside that radius the wing surface brightness of a typical kept bright star is brighter than the stated mu, so a faint source there must be detected against the wing as background; outside it the wing is fainter than that mu. The crossing radii scale with star flux through the fractional profile.
- **Controls.** (1) Faint stars (AB 20.5-22.0, same isolation/margin rules, 1 per exposure-detector) scaled per star by the same-detector reference flux divided by their own flux: their scaled stack is plotted in the first figure and tabulated. (2) Offset centres shifting (+350,-350) pixels from each kept bright star, at least 60 pixels from any AB<20 source: the offset stack (control annuli) is shown in the controls figure and tabulated per annulus pooled and per detector, with the bright-minus-offset excess as a headline table. (3) Quadrant sectors in annuli 2.2-6.6 arcsec (where the wing is detected): the median quadrant RMS deviation is {qa} aligned versus {qr} after a per-star random rotation, so no detector-frame quadrant concentration is seen beyond the rotated frame. (4) Epoch A/B and odd/even exposure splits are tabulated above.
- **Saturation cost.** Bright: tested {sat.get('bright',{}).get('n_tested',0)}, saturated-excluded {sat.get('bright',{}).get('n_saturated',0)}, kept {sat.get('bright',{}).get('n_kept',0)}. Faint: tested {sat.get('faint',{}).get('n_tested',0)}, kept {sat.get('faint',{}).get('n_kept',0)}. Saturation rises steeply with brightness in these exposures, so the kept bright sample is weighted to its faint end; the fractional profile, not the raw surface brightness, is the transferable quantity.
- **Planted tests.** (a) A synthetic stamp with a known power-law wing, core and a constant 12-27 arcsec ring, with a masked corner patch, pushed through the identical profile function, is recovered with maximum fractional mean error {mxa:.3e} over the 16 annuli (planted_proof.csv; frozen tolerance 0.05). (b) A synthetic PSF wing scaled to a real bright star flux of the first sampled exposure (wfi01, star {pbrow.star_id if pbrow is not None else 'n/a'}, offset centre {pbrow.offset_x if pbrow is not None else 'n/a'},{pbrow.offset_y if pbrow is not None else 'n/a'}) added in-memory to that real frame and recovered through the identical masks, DQ and background with the identical profile function: maximum fractional mean error {mxb:.3e} in annuli 4-15 (2.2-110 arcsec; frozen tolerance 0.10). These validate binning, masking, background and unit-conversion arithmetic on synthetic and real-mask data; they are not sensitivity claims.

## Inferred
The wing falls smoothly with radius through the detected annuli in this tile; no annulus is claimed as a separate halo component. Because the profile is measured per detector and per epoch in single exposures, a search working in detector coordinates can use the attached per-detector table for its own detector instead of a pooled profile, and the epoch split bounds how much of the per-detector shape repeats across the 25-day gap. The scaled-faint and offset controls bound how much of the outer profile could be background mis-estimation; the tabulated values, not this paragraph, carry the numbers.

## Confidence
Confidence comes from the two planted arithmetic tests (synthetic stamp and real-frame wing recovery), the flux-scaled faint stack, the offset control annuli, the rotated-quadrant comparison and the epoch and odd/even splits, all tabulated. Remaining systematics are neighbour masking at 8 pixels (faint uncatalogued sources remain in the mean), the image-median background (a very extended wing component common to the whole detector would be partly absorbed), crowding in the dense Kepler field beyond the 3 arcsec neighbour rule, and the saturation-weighted bright sample.

## Left out
- Radii beyond 110 arcsec, stars brighter than AB 16.0 (mostly saturated and excluded by the frozen rule), stars with a neighbour within 3 arcsec, extended sources, and stars within 1020 pixels of a detector edge.
- Filters other than F146 (program 1087 has no other imaging filter in this release) and programs other than 1087; the deep-field wing profile already published for 1049/1062 is quoted only as the distinct-scope predecessor, not re-measured or pooled here.
- The remaining 974 of 988 tile exposures: the frozen 14-exposure subsample (7 per epoch, evenly spaced) is the measured set; per-star profiles for the full tile are not claimed.
- Offset (non-centred) ghosts: a centred radial profile dilutes them. No latent-image test applies: no individual source is claimed and no claim rests on a single date or visit. No known-object check applies for the same reason. Not checked: SIMBAD/NED/Gaia checks at individual star positions (not applicable to a calibration measurement; star identities are catalogue rows of the stated exposures).

## Open questions
- Whether per-detector differences at large radius repeat exposure to exposure at the level of the epoch split, or are dominated by the particular stars in each group, is bounded by the attached split tables.
- A fitted-model decomposition of the fractional profile per detector could compress the tables for pipeline use; the measured annuli are given here without a fitted model, by design.

## Reproduce
Run the attached run_all.sh from the project root; it lists every step in order (step-zero subsample and catalogue counts, frozen selection, planted tests, gated L2 measurement, summary, figures, this entry), each step single-worker and load-gated. Raw L2/L4 files are not bundled; the scripts range-read only the needed data/DQ blocks and catalogues from the public bucket and retain no large images. Output tables for every number in this entry are concatenated in the attached tables.txt; per-star profiles are rebuilt by the same scripts and kept in the project work folder to stay under the per-file size limit.
"""
    open(f"{SD}/{ID}.md","w").write(hdr+body)
    # tables.txt
    parts=[]
    for name in ["exposures_candidate.csv","stepzero_counts.json","summary.txt","planted_proof.csv","profile_pooled.csv","stack_pooled.csv","stack_pooled_median.csv","stack_offset.csv","stack_excess_over_offset.csv","stack_excess_det.csv","paired_excess.csv","detector_scatter.csv","stack_det.csv","stack_epoch_pooled.csv","epoch_split.csv","split_half.csv","stack_faint_scaled.csv","stars_measured.csv"]:
        p=f"{W}/{name}"
        if os.path.exists(p):
            parts.append(f"### {name}\n"+open(p).read().rstrip()+"\n")
    open(f"{SD}/tables.txt","w").write("\n".join(parts))
    print("entry written", f"{SD}/{ID}.md", "tables bytes", os.path.getsize(f"{SD}/tables.txt"))
    print("short_description len", len(sd))
if __name__=="__main__": main()
