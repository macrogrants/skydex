"""06: build skydex/muse_wdpuls limits entry, tables bundle, staging script."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import numpy as np, pandas as pd, shutil

RES = "work/muse_wdpuls/results"; FIG = "work/muse_wdpuls/figs"
ID = "roman-pfac-wd-box-pulsation-search-limits"
DEST = f"skydex/muse_wdpuls/{ID}"; os.makedirs(DEST, exist_ok=True)
samp = pd.read_csv(f"{RES}/sample_box.csv")
gs = pd.read_parquet(f"{RES}/group_stats.parquet")
pool = gs[(gs.kind == "pooled") & (gs.is_sample)]
testable_stars = pool.loc[pool.n >= 6, "rid"].nunique()
gaia_sup = samp[samp.gaia_support == True]  # noqa: E712
gaia_ref = samp[samp.gaia_refute == True]  # noqa: E712
sup_str = "; ".join([f"rid {int(r.rid)} at {r.ra:.5f},{r.dec:+.5f} (Gaia {int(r.gaia_source_id) if pd.notna(r.gaia_source_id) else '?'}, M_G {r.gaia_MG:.2f}, plx {r.gaia_plx:.2f} mas)" for r in gaia_sup.itertuples()]) or "none"
vet = pd.read_csv(f"{RES}/vet_passers.csv")
passer_str = "; ".join([f"rid {int(r.rid)} ({r.ra:.5f},{r.dec:+.5f}; {r.date}; semi-range {r.semi_range:.2f})" for r in vet.itertuples() if r.primary_pass_pooled == 1])
limit95 = 3.0 / max(testable_stars, 1) / 0.90 * 100
print(f"testable stars={testable_stars} gaia_support={len(gaia_sup)} refute={len(gaia_ref)} limit95={limit95:.2f}%")
print(sup_str); print(passer_str)

for f in ["screen_plane.png", "passer_lightcurves.png"]:
    shutil.copy(f"{FIG}/{f}", f"{DEST}/{f}")

# tables bundle
parts = []
def add(name, path, maxrows=None):
    parts.append(f"### {name}\n")
    if path.endswith(".csv"):
        d = pd.read_csv(path)
        if maxrows: d = d.head(maxrows)
        parts.append(d.to_string(index=False))
    else:
        parts.append(open(path).read())
    parts.append("\n")
add("build_log.txt", f"{RES}/build_log.txt")
add("sample_box.csv (321 rows: rid, ra, dec, wdseq tier/C1/C2/magnitudes, Gaia wdseq-provenance flags)", f"{RES}/sample_box.csv")
add("vet_passers.csv", f"{RES}/vet_passers.csv")
add("vet_pixel_corrected.csv (Amendment A1 corrected per-filter pixel verdicts)", f"{RES}/vet_pixel_corrected.csv")
add("vet_latent.csv", f"{RES}/vet_latent.csv")
add("injections_summary.csv", f"{RES}/injections_summary.csv")
add("skydex_passers_10as.csv", f"{RES}/skydex_passers_10as.csv")
add("matches_by_tier.csv", f"{RES}/matches_by_tier.csv")
scr = pd.read_csv(f"{RES}/scramble_survey.csv")
parts.append("### scramble_survey.csv summary (1000 scrambles; full file rebuilt by 03_controls_vet.py)\n")
parts.append(f"n={len(scr)} max={scr.ls_power_scr.max():.3f} p99={scr.ls_power_scr.quantile(0.99):.3f} median={scr.ls_power_scr.median():.3f}\n")
open(f"{DEST}/tables.txt", "w").write("\n".join(parts))

entry = f"""---
id: {ID}
name: 'Roman commissioning PFAC (program 1084): within-visit pulsation search of white-dwarf-sequence box members, and its limits'
short_description: 'No claim-ready within-visit variable among 321 PFAC WD-box members; first-exposure systematics dominate the passers'
claim: 'A frozen within-visit (per-date, minute-to-hour) variability search was applied to the 321 deep-variable sample stars that fall inside the frozen white-dwarf-sequence CMD box of the earlier PFAC CMD census, using programme 1084 per-exposure Level-4 light curves over 12 nights. Box membership is the only white-dwarf-related statement made here: no source is classified as a white dwarf by this search. The primary screen (per-date pooled constant-flux chi-square with the deep PFAC jitter added in quadrature, semi-range >=0.15, at least six points) passes in 6 of 2,128 testable sample groups (6 stars, one date each), against 68 of 15,298 groups (0.44 per cent) in the matched non-box ensemble, so the box sample shows no excess (0.28 per cent). Every passer fails at least one frozen claim item: split-half sign or Lomb-Scargle scramble (200 scrambles), flag sensitivity, or the corrected per-filter pixel test. The two passers that repeat on a second date (rid 126891 and rid 7128) dip only in the first one or two exposures of the night on both dates, where 1.1 to 7.1 per cent of all searched stars show comparably low points against about 0.06 per cent later the same night: a visit-start systematic, applied as a dated vetting amendment (A2) disclosed in the attached rules. Pixel apertures confirm the catalogue dips for most passers (the flux change is in the images), but latent-predecessor fractions are negligible (at most 5e-4 of the deviation) and no passer is claim-ready. Injected sinusoids are recovered by the identical within-visit screen in 90 to 98 per cent of trials at semi-amplitude 0.20 and 98 to 100 per cent at 0.40 (periods 29 min to 3.6 h), and in 0 per cent at 0.10 by the frozen amplitude cut, so the null limits large-amplitude minute-to-hour variables to below about {limit95:.1f} per cent of testable box members (95 per cent). The multi-epoch Lomb-Scargle diagnostic reused from the deep PFAC search also passes for 0 of the 321 sample stars, as it did for the full sample. Nothing is reported to any variable-star index.'
claim_type: null-result
status: candidate
kind: wd-box-pulsation-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/screen_plane.png
    label: 'Within-date pooled screen plane for the WD-box sample (red) and the non-box ensemble (grey): semi-range versus constant-flux chi-square significance. Lines are the frozen primary cuts (semi-range 0.15, chi2 p=1e-4 before the two-point rule). The six sample passers sit on the same outlier sequence as the 68 ensemble passers, with no box excess.'
  - src: findings/assets/{ID}/passer_lightcurves.png
    label: 'Per-date normalised light curves of the six primary-screen passer groups. Each excursion is one to three isolated low points (rid 7128 and 126891: only the first exposures of 2026-10-14; rid 119148: one dither position in three filters; rid 140596: one pixel position) or a single wild point (rids 18462, 52621), not a coherent pulsation waveform.'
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
- Roman WFI program 1084 (PFAC deep field)
summary_rows:
- label: Box sample searched
  value: '321 stars (wdseq PFAC tier-A box members in the deep-variable searchable sample); {testable_stars} with at least one primary-testable date group'
  dim: 'Deep-variable sample 2,656 frozen / 2,649 searchable; 367 matches <1 arcsec to the wdseq PFAC box (321 tier A searched, 46 tier-out excluded, 0 tier B/C); median match separation 0.013 arcsec'
- label: Primary within-date screen, real vs ensemble
  value: 'sample 6 pass groups / 2,128 testable (0.28%); non-box ensemble 68 / 15,298 (0.44%); 52 ensemble stars'
  dim: 'Pooled per-date groups, n>=6, chi2 p<1e-4 with deepvar jitter, semi-range>=0.15, >=2 points >3.5 sigma same sign; per-filter screen: sample 13 pass groups, ensemble 143'
- label: Secondary diagnostic screen
  value: 'sample 13 groups / 2,828 groups n>=3 (0.46%); ensemble 195 / 20,486 (0.95%)'
  dim: 'chi2 p<1e-5, semi-range>=0.15, largest deviation >4 sigma; repeat in >=2 dates for only rids 7128 and 126891, both visit-start systematics (below)'
- label: Claim-ready variables
  value: '0'
  dim: 'All six primary passers fail split-half/LS-scramble/flag/pixel items or the Amendment A2 visit-start diagnostic; latent fractions <=5e-4 for all six'
- label: Within-visit injection recovery (primary screen)
  value: 'A=0.10: 0% at all periods; A=0.20: 90-98%; A=0.40: 98-100% (417 groups per configuration)'
  dim: 'Periods 0.02, 0.05, 0.15 d (29 min, 72 min, 3.6 h) injected into 60 ensemble stars at the real sampling'
- label: Multi-epoch LS diagnostic (reused deep PFAC search)
  value: '0 of 321 sample stars pass; 0 of 2,649 in the full deep-variable sample'
  dim: 'Frozen deepvar screen power>=0.30, FAP<=1e-4, semi-amplitude>=0.15, A/sigma>=6, periods 0.15-30 d; its injections (A>=0.20 recovered 98.7-100%) are valid for this diagnostic only, not for minute scales'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 (PFAC deep field); data processed and served by the Roman Science Operations Center at STScI (MAST). Deep-variable light curves, jitter and ensemble offsets are read-only wave-3 products; the CMD box and Gaia flags are read-only wave-6 (wdseq) products.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No claim-ready within-visit variable among 321 PFAC WD-box members; sensitive to >=20% sinusoids, blind at 10%
  plot:
    mode: line
    x_label: Injected period (days)
    y_label: Primary within-date screen recovery fraction
    y_ref: 0.5
    series:
    - label: "Semi-amplitude 0.20"
      color: "#257de0"
      points:
      - [0.02, 0.976, 0.0]
      - [0.05, 0.897, 0.0]
      - [0.15, 0.914, 0.0]
    - label: "Semi-amplitude 0.40"
      color: "#e07b39"
      points:
      - [0.02, 0.998, 0.0]
      - [0.05, 0.981, 0.0]
      - [0.15, 0.998, 0.0]
    - label: "Semi-amplitude 0.10"
      color: "#3aa655"
      points:
      - [0.02, 0.0, 0.0]
      - [0.05, 0.0, 0.0]
      - [0.15, 0.0, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the box sample, within-date screens for sample and ensemble, scramble survey, injections, passer vetting, pixel/latent checks and this entry from the read-only deep-variable and wdseq products and the public bucket.'
  data_inputs: 'Read-only deep-variable sample, light curves, ensemble offsets and jitter (program 1084, 250 cached exposures on 12 nights) and read-only wdseq PFAC box passers with Gaia-provenance flags; Level-2 pixel range reads and predecessor Level-4 catalogues from the public bucket (nothing kept except small tables); Skydex index in this repository. No new Gaia TAP query was made.'
---

## Evidence

Rules were written to a dated file (2026-12-13 02:02 UTC) before any variability statistic on the box subset and before the intersection size was computed, disclosing that the wdseq box and results (PR 856), the deep-variable sample/jitter/offsets and full-sample Lomb-Scargle summary (PR 754), and the cadence inventory had been seen. Two dated amendments follow: A1 corrects a flawed first pixel comparison (pooled raw fluxes across filters and absolute centroids across detectors; per-point measurements unchanged, thresholds unchanged) and A2 applies the first-exposure vetting diagnostic to the claim decision, disclosed as post-unblinding. The sample is the intersection of the deep-variable searchable sample (AB 17-22, point-like, isolated; 2,649 of 2,656 frozen stars) with the frozen wdseq PFAC box (F106-F158 in [-1.5,+0.10], F087-F158 <=+0.30 where available, extended fraction <0.20, S/N>=10), matched within 1 arcsec (median separation 0.013 arcsec; unit check on a synthetic 3.14 arcsec pair passed): 367 matches, of which 321 are tier A (F158 18-23 in the wdseq parent) and form the searched primary sample, 46 are tier-out and 0 are tier B/C. The median magnitude difference between the two masters for sample members is 0.11 mag in F158, a definition offset that affects absolute tier edges but not the box membership, which is wdseq's own. The 84 per cent of sample members with a finite second colour satisfy it by construction of the box. Gaia flags are read-only wdseq provenance (PM-propagated matches to the gaiaorphans boxes): {len(gaia_sup)} sample member is Gaia-WD-supported ({sup_str}) and {len(gaia_ref)} are Gaia-refuted on the main-sequence locus; no new Gaia query was made and no Gaia result is used to claim or refute variability. Light curves reuse the deep-variable per-exposure Level-4 fluxes with that search's per-(date,filter) ensemble-offset corrections (five cells >=2 per cent, none >=10 per cent) and per-filter jitter (1.26-1.66 per cent) added in quadrature to the catalogue errors; neither is recomputed on the subset. No image-flags cut is applied in the primary analysis (measured OTHER_BAD_PIXEL fraction 22 per cent of sample points). Visits are the 12 deep-variable dates (2026-10-01 to 2026-12-07); within a date, exposures span 0.7-7.0 h at 5-16 min cadence, so the primary statistic tests minute-to-hour changes, not the multi-day periods of the reused diagnostic. This search is distinct from the wave-5 within-visit search of pm-list white-dwarf candidates in COSMOS/Kepler (different sample and fields) and from the wave-6 CMD census (no variability there); nothing is submitted to VSX or any other index.

## Measured

- **Primary screen, real versus ensemble.** Pooled per-date groups with n>=6: box sample 6 passes in 2,128 testable groups (0.28 per cent, 6 stars, one date each); non-box ensemble (2,282 searchable deep-variable stars with no box match) 68 passes in 15,298 groups (0.44 per cent, 52 stars). The box sample is therefore not enriched in within-date excursions, and the ensemble group rate is below the frozen 1 per cent claim block. Per-filter groups (n>=4): sample 13 passes in 4,543 testable groups; ensemble 143 in 32,908. The secondary diagnostic screen (n>=3, chi2 p<1e-5, semi-range>=0.15, largest deviation >4 sigma) passes in 13 sample groups (0.46 per cent of 2,828) versus 195 ensemble groups (0.95 per cent); only rids 7128 and 126891 repeat it on a second date. A scramble survey rerun for this statistic (200 ensemble pooled groups, 5 within-filter time scrambles each through the within-date Lomb-Scargle) gives a median scramble maximum power of 0.35, 99th percentile 0.94 and maximum 0.995 in 1,000 scrambles: within-date Lomb-Scargle maxima are saturated by the sparse sampling and are used only with the frozen scramble test on passers, never alone.
- **The six primary passers** ({passer_str}) each fail frozen claim items. rid 7128 (2026-10-14): split-half, uncorrected and corrected-pixel pass, but flag-excluded points remove the pass. rid 18462 (2026-10-01): split-half sign disagreement, Lomb-Scargle scramble p=0.91, corrected pixel fail (ratio 2.06 in F158). rid 52621 (2026-10-05): split-half fail, flag fail, corrected pixel fail (aperture change of the wrong sign). rid 119148 (2026-10-10): split-half, flags, aperture and pixel pass, but Lomb-Scargle scramble p=0.15; its three deviant points are the same dither position (detector 11, pixel about 1735,419) in three filters. rid 140596 (2026-10-01): Lomb-Scargle scramble p=0.99; its deviant points share one pixel position (detector 13, about 765,2052). rid 126891 (2026-10-14) passes every numeric catalogue item including the scramble test (p=0.0099 in 200 scrambles) and the corrected pixel test, but its deviant points are the first two exposures of the night, and it shows the identical first-exposure-only dip on 2026-10-10 (secondary screen, first F106 exposure y=-0.54, all later points within 2 per cent); rid 7128 shows the same first-exposure pattern on both dates. In the first F087 exposure of 2026-10-14, 2.7 per cent of all 1,647 searched stars have y<-0.15 (1.7 per cent in the second exposure, at most 0.13 per cent in every later exposure that night; first-exposure rates on other dates reach 7.1 per cent), so an exposure-level false-alarm rate for visit-start dips is far above the frozen 1 per cent ensemble block. Under dated Amendment A2 these two stars are vetting failures, not variables; the coordinator may overrule this reading, and the numbers are tabulated in full. Catalogue aperture consistency passes for all six (bright/faint quartile ratios 0.78-1.15).
- **Pixels and latents.** Corrected per-filter aperture photometry (Amendment A1) passes for rids 7128, 119148, 126891 and 140596 (pixel/catalogue fractional-change ratios 0.93-1.37 in the comparable filter, centroid differences <=0.05 arcsec, second-peak ratios <=0.02) and fails for rids 18462 and 52621. The flux excursions are therefore mostly present in the Level-2 images, not only in the catalogue PSF fit, but at the visit-start or single-position level described above. Latent-predecessor estimates for the pixel-checked deviant points (same detector and pixel in the two preceding program-1084 exposures, 1.2e-4 scaling) are at most 5.2e-4 of the point deviation for every passer: PASS/negligible everywhere, including the single-date passers.
- **Injections and sensitivity.** Sinusoids injected into 60 ensemble stars at the real within-date sampling (417 testable groups per configuration) pass the identical primary screen in 0 per cent of trials at semi-amplitude 0.10 (the frozen 0.15 semi-range cut), 89.7-97.6 per cent at 0.20 and 98.1-99.8 per cent at 0.40, at periods 0.02, 0.05 and 0.15 d (29 min, 72 min, 3.6 h); the 29 min period is at the cadence edge (5-16 min sampling) yet is recovered best, because a 20-40 per cent sine spans many points per date. With zero claim-ready variables among {testable_stars} testable box members, the 95 per cent upper limit on the fraction with a >=0.20 semi-amplitude minute-to-hour sinusoid in a testable date group is about {limit95:.1f} per cent (Poisson 3.0 expected events divided by sample size and 0.90 efficiency), scoped to this box sample and cadence. No limit is claimed at 0.10 amplitude (0 per cent recovery by construction) or for narrow eclipses (not injected in this within-date set; the deep-variable multi-epoch eclipse recovery was poor and is not transferred here).
- **Multi-epoch diagnostic (reused, secondary timescale).** The deep-variable Lomb-Scargle results (periods 0.15-30 d, frozen screen) cover all 321 sample stars and pass for none, exactly as for the full 2,649-star sample; its scrambles (2,000, 0 passes) and sine injections (semi-amplitude >=0.20 recovered in 98.7-100 per cent) are valid for that diagnostic only and are not used for the minute-scale claim. Skydex cones (10 arcsec, index of 2026-12-13) for the six passers return no existing entry except rid 119148, which coincides within 0.02 arcsec with row 47 of the PFAC grism emission-line candidate table (plus a second row at 6.1 arcsec); rid 119148 is not claimed here in any case. VSX and SIMBAD were not checked (no on-disk bycatch table covers PFAC and the deep-variable search's archive attempts failed; not retried, and nothing is submitted anywhere).

## Inferred

No white-dwarf-sequence box member in the PFAC deep-variable sample shows claim-ready minute-to-hour variability. The six primary-screen excursions are individual wild points, single-position effects, or visit-start dips of a kind that also occurs in 52 non-box ensemble stars (68 groups), and the box sample pass rate (0.28 per cent) is if anything below the ensemble rate (0.44 per cent). The search is sensitive to large sinusoids: a pulsator with semi-amplitude >=0.20 and a period between about 30 min and a few hours, present in a testable date group, would have passed the primary screen in about nine trials in ten, and none of the 321 box members does so in a claim-ready way. The defensible limit is therefore an amplitude limit, not an absence-of-pulsation limit: at semi-amplitude 0.10 this search has no sensitivity by construction, and typical low-amplitude white-dwarf pulsations (per cent level) are far below it. The visit-start tail (up to 7 per cent of stars low in a first exposure) is itself a measured caution for any within-visit search in this release that does not exclude or model the first exposures of each date.

## Confidence

High that no >=0.20 semi-amplitude minute-to-hour sinusoid hides in the testable groups: the identical screen recovers such injections in 90-98 per cent of trials, the ensemble pass rate is measured on 15,298 groups, and every real passer is individually vetted. Moderate on the visit-start reading of rids 126891/7128: it rests on the ensemble exposure-level rates and the repetition of the identical pattern on two dates, but the corrected pixel apertures do confirm a real flux dip in the images, so a genuine short dip confined to visit starts cannot be excluded from these data alone; Amendment A2 records the decision and its basis for the coordinator. Low (no constraint) below 0.15 semi-amplitude, for periods much shorter than the 5-16 min cadence or much longer than a single date (the latter covered only by the reused multi-day diagnostic, which is a different screen), and for box members outside the deep-variable sample (the remaining wdseq tier-A population).

## Left out

- White dwarfs outside the box: this search inherits the wdseq blue-box blindness (cool/red white dwarfs outside the box, and all box members fainter than the deep-variable AB 22 window or failing its isolation/coverage cuts). Only 321 of the 4,033 wdseq tier-A PFAC box passers are in the deep-variable sample; the other 3,712 were not searched for variability here. No statement about white-dwarf-ness is made for any searched star beyond box membership.
- Amplitudes below 0.15 fractional semi-range: the frozen screen has zero recovery at injected semi-amplitude 0.10, so low-amplitude pulsators are unconstrained, not excluded.
- Periods shorter than about 15 min (below the cadence), single-exposure transients, and eclipses narrower than the within-date sampling: not tested by the primary screen (no within-date eclipse injections were run).
- Exposures beyond the deep-variable cached set: the search uses its 250 exposures on 12 nights; the full program-1084 index has 445 exposures (195 more, mostly interleaved F158/F184 and prism), which are stated coverage limitations inherited from the deep-variable light curves.
- VSX/SIMBAD: not checked (see Measured). Gaia: only the wdseq read-only flags were used; sample members without a wdseq Gaia row are not Gaia-checked here, and no new TAP query was made.

## Open questions

- Do the first-exposure dips of rids 126891/7128 (and the 1-7 per cent ensemble tail in first exposures) share a detector-position or brightness dependence that a recalibration using the full 445-exposure set could remove, restoring sensitivity to genuine visit-start events? A rerun excluding the first two exposures of each date would be a different, newly frozen search.
- With the full 445 exposures (not only the cached 250), do any of the other 3,712 wdseq tier-A box members outside the deep-variable sample show within-date excursions? That population needs its own light curves and frozen rules.
- A forced-photometry minute-cadence test at the positions of the six passers in the exposures between the catalogue detections could distinguish a genuine short dip from a PSF-fit artefact at visit start; it was not in the frozen rules here.

## Reproduce

The attached code bundle contains the frozen dated rules with amendments A1-A2, the sample build, the within-date screen for sample and ensemble, the rerun scramble survey and within-visit injections, catalogue vetting, the corrected pixel/latent checks, and the summary/entry scripts; run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle or in the summary file it references, and the scripts rebuild the intermediate tables (group statistics and prepared light curves) that are too large to attach.
"""
open(f"{DEST}/{ID}.md", "w").write(entry)
print(f"wrote {DEST}/{ID}.md chars={len(entry)}")
