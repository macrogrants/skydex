import os, json
import numpy as np, pandas as pd
OUT="./work/muse_orionvars"; D="./skydex/muse_orionvars/roman-orion-within-night-variability-search-limits"
os.makedirs(D,exist_ok=True)
sel=json.load(open(os.path.join(OUT,"selection_summary.json")))
boot=json.load(open(os.path.join(OUT,"bootstrap_summary.json")))
inv=json.load(open(os.path.join(OUT,"inventory_aggs.json")))
p=pd.read_csv(os.path.join(OUT,"pixel_top50.csv")); lat=pd.read_csv(os.path.join(OUT,"latent_top50.csv"))
cat=pd.read_csv(os.path.join(OUT,"catalogue_top50_local.csv"))
nhits=int((cat.hits.fillna("")!="").sum())
lines=[]
def add(fn,title):
    lines.append(f"### {title} ({fn})")
    lines.append(open(os.path.join(OUT,fn)).read() if fn.endswith(".json") else open(os.path.join(OUT,fn)).read())
    lines.append("")
add("selection_summary.json","selection summary")
add("bootstrap_summary.json","ensemble bootstrap control (Amendment A1)")
add("inventory_aggs.json","inventory aggregates incl ensemble sigma_pair bins")
for fn,title in [("pixel_top50.csv","pixel verification of top 50 catalogue passers"),
 ("latent_top50.csv","latent predecessor check, top 50"),
 ("catalogue_top50_local.csv","local catalogue matches within 3 arcsec, top 50 (Skydex index within 10 arcsec: none)")]:
    lines.append(f"### {title} ({fn})"); lines.append(open(os.path.join(OUT,fn)).read()); lines.append("")
open(os.path.join(D,"tables.txt"),"w").write("\n".join(lines))
import shutil
for f in ["pass_rate_by_filter.png","pixel_check_top50.png"]: shutil.copy(os.path.join(OUT,f),os.path.join(D,f))
md = """---
id: roman-orion-within-night-variability-search-limits
name: 'Roman commissioning images: within-night variability search in the Orion mosaic (program 1083) and its limits'
short_description: 'No pixel-verified within-night variable in the Roman Orion mosaic; catalogue passers are repeat-scatter artefacts'
claim: 'A frozen within-night variability search was applied to same-filter repeat detections in the Roman Orion mosaic of 2026-10-08 (program 1083: 8 pointings, 5 filters, 3 subexposures each, 18 detectors) plus the same-night program 1028 F146 imaging epoch at the Trapezium (2 exposures, 2026-10-08T20:24 and 20:32 UTC). Of 304153 quality source-filter groups, 6687 pass the frozen catalogue rule (range at least 0.50 mag and at least 6 times the ensemble pair scatter). An ensemble bootstrap exchanging repeat deviations within filter and magnitude bin expects 4691 passers, and a displaced-position control gives 13, so the catalogue passers are overwhelmingly real sources whose repeat fluxes scatter in the tail of the ensemble distribution, concentrated at faint magnitudes and in the crowded Orion Nebula Cluster core, with the largest excess in groups that include the cross-programme 1028 epoch (1980 passers against about 511 expected; pass rate 10.4 per cent against 2.1 per cent without a 1028 detection). Forced pixel aperture photometry on the calibrated L2 images reproduces none of the top 50 catalogue passers (0 of 50 within the frozen 0.3 mag tolerance; median pixel range 0.25 mag against catalogue ranges of 1.5 to 3.7 mag), and the latent-image predecessor test is clear for all 50. No within-night variable is claimed. Catalogue-level injections recover a 1.0 mag single-detection change in about 100 per cent of trials and a 0.5 mag change in about 62 per cent, but the pixel check shows that catalogue sensitivity in this crowded field does not translate into claimable variability. This search is distinct from the published archival-versus-Roman Orion search (PR 840), which found one confirmed deep dimmer; the two known controls here, 2MASS J05345802-0537587 and V2455 Ori, are constant within the night (ranges 0.04 to 0.15 and 0.04 to 0.20 mag). The Trapezium components A to E have no usable Roman flux in any filter (nearest master entries are single saturated detections 0.6 to 1.1 arcsec away).'
claim_type: null-result
status: candidate
kind: orion-within-night-variability-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-orion-within-night-variability-search-limits/pixel_check_top50.png
    label: 'Top-50 catalogue passers by dm_range/sigma: pixel aperture range (forced photometry on L2 cutouts, 0.44 arcsec radius) against the catalogue range. Dashed line is 1:1, dotted lines the frozen plus or minus 0.3 mag tolerance. 0 of 50 pass; red points include a program-1028 detection.'
  - src: findings/assets/roman-orion-within-night-variability-search-limits/pass_rate_by_filter.png
    label: 'Frozen-rule pass rate by filter for quality source-filter groups (real, blue) against the ensemble bootstrap control (Amendment A1, mean of 3). F146 includes the 1028-epoch groups, where the excess over the bootstrap is concentrated.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1083
- Roman WFI program 1028
summary_rows:
- label: Quality source-filter groups tested
  value: 304153
  dim: 'F062 15387, F106 45536, F146 104825, F158 76639, F213 61766; n>=3 same-filter detections (F146: n>=2 with a 1028 detection), median S/N>=20, saturated in <50% of detections'
- label: Frozen catalogue passers
  value: '6687 (2.20%)'
  dim: 'range>=0.50 mag and >=6x ensemble pair scatter; red subset (F106-F213>=1) pass rate 1.4% vs 3.3% for the rest'
- label: Controls
  value: 'bootstrap 4691 expected; displaced (+10 arcsec) 13'
  dim: 'excess over bootstrap is 74% from has-1028 F146 groups (1980 vs ~511); pass rate rises from 0.5% at AB17 to 3.2% at AB24'
- label: Pixel verification (top 50)
  value: '0 of 50 pass'
  dim: 'forced L2 aperture ranges median 0.25 mag vs catalogue 1.5-3.7 mag; latent predecessor test clear 50/50'
- label: Injection recovery (catalogue level)
  value: '1.0 mag ~100%, 0.5 mag ~62%, 0.3 mag ~3%'
  dim: 'one detection scaled, 5958 non-passing groups per amplitude; pixel check limits claimable sensitivity in the crowded field'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1083 and 1028; data processed and served by the Roman Science Operations Center at STScI (MAST). Per-exposure L4 catalogues, master source list and detection table reused read-only from the earlier irvar Orion search in the project repository.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1083 and 1028
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No pixel-verified within-night variable; top-50 pixel check 0/50
  plot:
    mode: line
    x_label: Injected single-detection change (mag)
    y_label: Fraction recovered by the frozen catalogue rule
    y_ref: 0.5
    series:
    - label: "Catalogue-level injections (mean of +/-)"
      color: "#257de0"
      points:
      - [0.3, 0.034, 0.0]
      - [0.5, 0.625, 0.0]
      - [1.0, 1.0, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the inventory, selection, controls, pixel and latent checks from the read-only irvar L4 products and the public bucket.'
  data_inputs: 'Read-only work/irvar L4 catalogues, master and detection tables for program 1083 Orion; 36 program-1028 F146 L4 catalogues fetched from the public bucket; L2 pixel cutouts by HTTP range reads from the public bucket (nothing kept); Skydex index and irvar local catalogue tables read-only'
---

## Evidence

Novelty first. The Orion field already has two published in-project results that this search does not repeat: the archival-versus-Roman large-amplitude search (irvar, PR 840: Roman 2026 against 2MASS, VISION, VHS and UKIDSS from 1998-2020, threshold 1.5 mag, one confirmed deep dimmer, 2MASS J05345802-0537587) and the Trapezium geometry work (PR 584 and the figure series: Gaia parallaxes and motions of theta1 Orionis A-E, Roman used for illustration, all five saturated). The distinct question here is variability within the Roman night itself: same-filter repeats from the 3-subexposure dither triplets (about 11 minutes first-to-last per pointing), mosaic overlaps across the roughly 2-hour block per filter, and the program-1028 F146 imaging epoch about 1.4 to 3.6 hours after the program-1083 F146 block. Rules, metric, controls and verification steps were frozen in a dated file before any per-source repeat-flux ratio was computed; one dated amendment (A1) replaces a flawed scrambled control with an ensemble bootstrap, with the reason recorded. The earlier irvar search carried an unselected max/min "shortvar" label; it never selected on within-night scatter, ran no controls on it, and did not use the 1028 epoch, which is not in its master list.

Data inventory. Program 1083 Orion mosaic, 2026-10-08 07:40-18:58 UTC: 8 pointings x F062/F106/F146/F158/F213 x 3 subexposures x 18 detectors = 2160 per-detector L4 catalogues (432 per filter), reused read-only from the irvar on-disk copy with its 0.08 arcsec master linking (3762493 master sources, 8600115 detections). Program 1028 contributes exactly 2 F146 WFI_IMAGE exposures pointed at the Trapezium (83.81875, -5.387224) at 20:24:06 and 20:32:52 UTC (36 L4 catalogues fetched from the bucket; 114200 rows, 93084 usable, 86349 matched to master sources within 0.3 arcsec, the rest mostly outside the 1083 footprint or below the link). No other program visits the Orion box in the release visit index. The other 1083 target (RA 303.19) is out of scope. A first-exposure trailing check on aggregate subexposure pairs gives median offsets of -0.003 (_0001 to _0002), -0.003 (_0002 to _0003) and +0.001 mag (_0001 to _0003), with similar sharpness and goodness-of-fit medians, so no subexposure is excluded and no amendment was needed.

## Measured

- **Ensemble repeat scatter.** Per filter and 1-mag bin, the robust pair scatter sigma_pair is 0.02-0.10 mag, smallest near AB 19-21 and rising faintward. The pooled fraction of repeat pairs differing by at least 0.5 mag is 0.1-2.5 per cent, rising towards faint magnitudes and in F062. This tail, not the Gaussian core, sets the catalogue pass rate.
- **Frozen selection.** Quality groups (n>=3, or F146 n>=2 including a 1028 detection; median S/N>=20; saturated in under half the detections): 304153. Pass (range>=0.50 mag and >=6 sigma_pair): 6687 groups on 5762 sources (F062 298/15387, F106 516/45536, F146 3745/104825, F158 1115/76639, F213 1013/61766). Pass rate by median magnitude rises from 0.5 per cent at AB 17 to 3.2 per cent at AB 24. The frozen red YSO-interest subset (median F106-F213>=1.0) passes at 1.4 per cent against 3.3 per cent for the rest, consistent with red sources being brighter (higher S/N) in the red filters; there is no red-subset excess. 766 passing sources pass in at least 2 filters and 152 in at least 3, a rate consistent with source-specific systematics (blending varies coherently across filters when the pointing dithers) rather than with the per-filter pass rate squared.
- **Controls.** Ensemble bootstrap (Amendment A1: deviations resampled within filter and magnitude bin, same n and cuts): 4679, 4700 and 4693 passers in 3 trials (mean 4691), against 6687 real. The excess is concentrated where the bootstrap is weakest as a null: groups including a 1028 detection pass at 10.4 per cent (1980/19068) against about 2.7 per cent in the bootstrap, while F146 groups without one pass at 2.06 per cent, in line with the bootstrap F146 rate. Cross-programme catalogue matching in the crowded centre (0.3 arcsec radius) and any 1083-to-1028 photometric offset therefore dominate the F146 excess. A displaced-position control (+10 arcsec in Dec, identical cuts) gives 13 passers, showing the passers sit on real sources, not on random alignments. The originally frozen scrambled control (magnitudes permuted across sources within 1-mag bins) is invalid by construction for a range statistic (138k passers) and is recorded as a flaw in Amendment A1, not used.
- **Injections (catalogue level).** Scaling one detection of a random 2 per cent sample of quality groups (5958 non-passing groups per amplitude): recovery by the frozen rule is about 100 per cent at 1.0 mag, 62-63 per cent at 0.5 mag and about 3 per cent at 0.3 mag (the last is below the 0.5 mag threshold by construction; the nonzero value comes from groups whose pre-existing range plus the injection crosses it). These efficiencies describe catalogue fluxes only.
- **Pixel verification (frozen top 50).** The 50 passers ranked by dm_range/sigma_pair (ratios 64-146) were re-measured by forced aperture photometry (0.44 arcsec radius, local annulus) on range-read L2 cutouts in every catalogue detection exposure. 0 of 50 reproduce the catalogue range within the frozen 0.3 mag tolerance. Pixel ranges have median 0.25 mag against catalogue ranges of 1.5-3.7 mag; the largest catalogue passer (cid 2044371, F213, catalogue range 3.26 mag) has a pixel range of 0.22 mag. Four cases have pixel ranges larger than the catalogue range, also outside tolerance, consistent with neighbour contamination of a fixed aperture in the ONC core. Most top-50 passers lie within about 1 arcmin of the Trapezium, in the most crowded, nebular part of the field. Truncation is stated: 6637 catalogue passers below the top 50 were not pixel-checked, and no claim rests on them.
- **Latent images.** For all 50 top passers, the same detector pixel in the two preceding exposures on that detector (program 1083 and 1028 timelines) contains no catalogue source brighter than AB 17 within 2 pixels (49 of 50 have no catalogue source within 2 pixels at all). The latent test therefore does not explain the catalogue passers; the pixel check does (catalogue linking and PSF-fit artefacts in crowded detections). No claim in this entry rests on a single visit, so the latent outcome is supporting evidence only.
- **Positive controls and Trapezium.** 2MASS J05345802-0537587 (the PR 840 dimmer) is constant within the night: ranges 0.04-0.15 mag across filters, no pass; its F146/F158/F213 groups are excluded by the saturated-fraction quality cut, as for most bright stars. V2455 Ori (HOPS 66, the second irvar consensus object) has only 2 master detections per filter and saturated fractions of 1.0 in F106/F158, so it is excluded by the frozen quality cuts; its catalogue ranges where present are 0.04-0.20 mag. Theta1 Orionis A-E: the nearest master sources are 0.6-1.1 arcsec from the Gaia positions with a single saturated detection each in one filter (A, B, C, D in F213; E in F062), i.e. split saturated fragments with no usable flux, consistent with the figure README saturation caveat. No Trapezium flux variability can be measured from these catalogues.
- **Catalogue disposition of the top 50.** All 50 are pixel-failed catalogue artefacts, so none is dispositioned as a variable candidate. As real stars, most have archival counterparts within 3 arcsec in the irvar local tables (2MASS, VISTA, UKIDSS, Gaia, VSX/GCVS and the Orion YSO lists of Carpenter, Robberto, Megeath, Rice, Kounkel, Furlan/HOPS and the Orion YSO variability table, compiled 2026-12-12); per-source separations are in the attached tables. No Skydex index entry lies within 10 arcsec of any top-50 passer. Live SIMBAD/VSX queries were not run for this entry (no survivor needs them); TNS was not queried (no transient-like survivor; mirror-only rule noted). Gaia alerts: not checked.

## Inferred

The defensible limit is narrow. For isolated, brighter sources (AB 17-20, pass rate 0.5-0.8 per cent), the frozen screen plus pixel check excludes claimable within-night changes at the 0.5 mag level over the triplet-to-2-hour baselines probed, at the catalogue-injection efficiency quoted (about 62 per cent at 0.5 mag for a single-detection excursion, about 100 per cent at 1.0 mag). In the crowded ONC core and at faint magnitudes (AB 23-25, pass rate about 3 per cent, pixel ranges dominated by neighbours), the L4 catalogue fluxes do not support a variability limit: master linking at 0.08 arcsec chains blended detections, and PSF fluxes of split or saturated sources are unstable at the magnitude level between dithers, as the top-50 pixel failures show directly. The cross-programme 1028 epoch should not be merged with 1083 catalogue fluxes at better than the resulting 10 per cent spurious-pass level without a dedicated cross-calibration. Nothing here constrains variability on day-to-year timescales, which is the irvar (PR 840) domain, already searched.

## Confidence

High confidence in the negative verdict for the top 50 and in the control accounting: the pixel failures are direct measurements, the bootstrap and displaced controls bracket the catalogue pass rate, and the two known variables behave as expected (constant within the night). Confidence in the injection fractions as detection efficiencies is limited: they inject into catalogue fluxes, so they measure screen sensitivity, not pixel-level recoverability in blends. The 6637 unvetted catalogue passers below the top 50 are explicitly not cleared; a claim among them would need the same pixel treatment.

## Left out

- Catalogue passers ranked below the top 50 (6637 groups): not pixel-checked (frozen truncation). No statement is made about individual objects there.
- Sources with n=2 in a filter (outside the F146/1028 rule), saturated-in-majority groups including most bright ONC stars and the Trapezium itself: untestable for flux variability with these cuts.
- Live catalogue queries (SIMBAD, VSX, Gaia alerts): not checked, for the reason given above. TNS: not checked (no transient-like survivor).
- Variability between the 1083 blocks in different filters (colour variability): not tested; each filter is a single roughly 2-hour block, so colour terms and time are degenerate.
- The program-1028 epoch outside the 1083 footprint (27851 unmatched catalogue rows): no master source to attach a light curve to; not searched as an 1028-only sample (only 2 exposures exist).

## Open questions

- How much of the faint-end (AB 23-25) 3 per cent pass rate is master-linking of blended neighbours? A pixel-level forced-photometry light-curve builder over the mosaic (rather than catalogue linking) is the obvious next step and would reopen the crowded core.
- What is the 1083-to-1028 F146 catalogue flux offset and scatter per detector? The 10.4 per cent has-1028 pass rate suggests a dedicated cross-match calibration is needed before the 1028 epoch can be used for photometry.
- Do any of the 766 multi-filter catalogue passers survive pixel verification? They are the most promising unvetted subset if the coordinator wants a follow-up tier, but on the top-50 evidence most are expected to fail.

## Reproduce

Scripts in the attached code bundle, run in the order given in run_all.sh: inventory aggregates from the read-only irvar detection table, the 1028 catalogue fetch from the public bucket, the frozen selection with displaced, scrambled (superseded, see Amendment A1) and injection controls, the ensemble bootstrap, pixel verification by range-read L2 cutouts (copied reader in the bundle), the latent predecessor check, the local catalogue disposition, figures and this entry builder. The dated rules file with Amendment A1 is in the bundle. Every number in the entry is in the attached tables bundle.

## Corrections
None.
"""
open(os.path.join(D,"roman-orion-within-night-variability-search-limits.md"),"w").write(md)
print("wrote entry, tables, figs;", nhits, "of 50 top passers have a local-table match within 3 arcsec")
