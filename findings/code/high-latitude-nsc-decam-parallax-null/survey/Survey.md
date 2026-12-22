# Distant-object survey through Phase 6

**22 December 2026 · No confirmed new moving object.** The search tested particular fields, dates, brightnesses and motion hypotheses. A moving object could pass through a catalog field without producing usable detections. No single detection probability applies to the area below.

## Where we looked

The map shows field centers in equatorial coordinates. Each catalog center is at least 40° from the ecliptic. The catalog footprint sums the spherical areas of non-overlapping circles at the radii actually retained. A cap of angular radius *r* radians covers 2π(1 − cos *r*) steradians. The search of individual DECam detectors has its own footprint. Adding these columns would double count sky.

| New coverage | Catalog fields | Catalog deg² | Image grids | Image deg² |
|---|---:|---:|---:|---:|
| Phase 1 | 635 | 1,439.624157 | 11 | 0.415061 |
| Phase 2 | 250 | 447.902221 | 17 | 0.653767 |
| Phase 3 | 346 | 603.422892 | 59 | 2.268956 |
| Phase 4 | 337 | 165.092859 | 46 | 0.141521 |
| Phase 5 | 3,991 | 1,392.982053 | 398 | 1.224467 |
| Phase 6 and follow-up | 0 | 0 | 0 | 0 |
| **Total** | **5,559** | **4,049.024182** | **531** | **4.703774** |

Across all phases, 3,734.33 deg² met the recorded bound-search criteria, 1,709.64 deg² had dedicated wide-speed trials and 1,481.72 deg² had both. These subsets overlap. The cumulative grid area tested with artificial images by any method was 1.72260 deg². The audited blind trials in Phases 4 and 5 covered 0.19690 deg². Masks, gaps between detectors, depth and observing dates further restrict sensitivity.

## How the search evolved

- **Phases 1–3.** We searched 49,954,177 NSC DR2 rows and retained 14,659,281 after selection. Five physical and eleven reversed sets reached five positions. Neither sign reached six in the constrained search. The image search used 2,487 distinct exposure–detector pairs. In four successive distance intervals (100–500, 500–1,000, 1,000–6,000 and 6,000–100,000 AU), numerical cuts recovered 833/2,400, 1,000/2,400, 1,104/3,000 and 1,016/3,360 injections. These tests shared backgrounds and used different cuts and brightness distributions from later runs. S011, D539, S649 and S674 showed persistent sources, streaks or narrow artifacts. Only two primary images were available for S1024 and 15 further frames gave no consistent repeat.
- **Phases 4 and 4.5.** The extended search included high speeds and revisited 151 catalog fields. Blind imaging recovered 49/800 assignments. Among 63 inconclusive catalog records, P00129 seed 631 failed on a streak, a single-pixel feature and 31 additional exposures. The other 62 stayed below the threshold for further action. Their individual identities remain open.
- **Phase 5.** We searched both hemispheres in the catalog and added image grids in the south. In the bound and wide image searches, 1,383 physical and 3,791 reversed peaks reached review. Blind imaging recovered 167/5,600 (2.98%), including 0/560 at 60–100 km/s. The wide route recovered just 1/2,352 below 6,000 AU. The catalog linker recovered 1,438/1,920 fast trials **given five positions**. That test bypassed extraction and catalog association. P200124 seed 34 traced streaks, P100564 seed 1504 matched persistent light and P101644 seed 384 failed all 14 same-filter checks.
- **Phase 6.** We processed all 4,389 assigned fields and grids again. Of those catalog fields, 3,345 qualified for the bound search, 3,817 for the wide search and 3,343 for both (1,079.99 deg²). The single-detection catalog input could already have lost slow movers. The image run reused 5,104 science and 2,416 reference or alternate frames, adding 12 frames for seven grids short of independent dates. We retained the 1,311 withheld science frames. Of 398 central grids, 335 lie within Phase 5 catalog caps.

## What the revised method could detect

![Paired baseline and revised recovery in the second validation sample](../../../assets/high-latitude-nsc-decam-parallax-null/recovery.svg)

We widened each working image to 1,600 pixels around the original 512-pixel region (0.39 arcseconds per pixel). We grouped observing times within 0.8 day, kept repeated detections and used triples of training dates to predict motion. We tested fixed sky light at other epochs, combined brightness along paths and compared linear solutions with curved trajectories including light time and observer motion. The curved fits sampled 17 radial speeds from −120 to +120 km/s. We also tested a seven-night route and prediction stability. A fitted transverse speed alone cannot establish interstellar origin.

Two samples each assigned 100 synthetic sources to each of 20 grids, with no shared exposures between the samples. We stratified by depth, night count and comparison catalog size. A five-sample trail with photon noise entered each retained exposure before sky estimation, masking and extraction. Calibration and the stellar profile were fixed. Earlier survey processing and upstream catalog association remain untested.

A blind match required a unique identity within three pixels at the reference position, agreement on at least four original training exposures covering at least 70% of that set, two original held exposures and measured support on two independent held nights. A corresponding unplanted match vetoed the identity. We counted every assignment, including one grid of 100 with too few dates.

| Blind comparison | All / 2,000 | Bound groups / 800 | Fast / 200 | Unmatched outputs |
|---|---:|---:|---:|---:|
| A, paired baseline | 177 | 89 | 8 | 1 |
| A, first frozen method | 452 | 256 | 19 | 9 |
| B, paired baseline | 186 | 95 | 7 | 0 |
| B, first frozen method | 420 | 233 | 14 | 9 |
| B, final method | 450 | 250 | 17 | 8 |

The baselines used original science dates and retained repeats. They differ from the original Phase 5 blind experiment. Sample B gained 13.2 percentage points overall (95% paired field bootstrap 10.0–16.2) and 5.0 points fast (2.0–8.5) over its paired baseline, retaining all its bound matches. Bound recovery was 31.25% (23.75–38.25%). The final method gained three fast matches net over the first frozen method on B, with a gain interval spanning zero. The two methods used different stability rules. The full Phase 6 search ran on real inputs without a new recovery test.

Only 42/200 fast assignments in B covered three training and two held dates, 37 had usable pixels and 26 passed a flux check along the true path. The blind search recovered 17, all at 10,000 AU or farther. These diagnostic checks used known positions only to study losses. The four magnitude groups at 21, 22.5, 23.5 and 24.5 yielded 200, 166, 82 and 2 matches per 500. Two of the 450 matches failed a stricter held-light audit.

The final method missed the targets of 60% overall and 50% fast recovery. Eight unmatched outputs across 19 processed fields (0.42 per field) exceeded the 0.25 limit. The unplanted physical and reversed controls each yielded zero tracks in B. Unmatched tracks in planted frames can involve real injected light with inaccurate predictions. No limiting-magnitude gain from stacking was established at a common recovery and false-positive threshold.

## Which tracks survived review?

The physical parallax sign describes the displacement expected from Earth's motion. Reversing the sign helps expose coincidences. The controls have correlated backgrounds and different selection effects, so their counts cannot directly calibrate the false discovery rate.

Of 667 physical and 773 reversed catalog links, grouping within each field and sign by chains of at least three common detections left 595 and 622 families. Two physical families reached two additional dates through the ordinary bound search, versus five reversed. Neither sign had a family supported by two independently reserved extra nights. Three physical and four reversed links fit 60–100 km/s. All three physical links spanned more than two magnitudes and missed at least one omitted night by over 1.25 arcseconds in the wide fit.

Ten physical image tracks on nine grids and one reversed control survived the final numerical selection. All ten showed some fixed-position recurrence. Seven passed a secondary orbit check that reused selected observations. P100634 B fell beyond the tested distance range. None of the nine with catalog coverage matched a retained singleton within 1.25 arcseconds during the image interval. The catalog cuts could have removed real sources.

### Tests on additional dates

We reviewed 420 distinct DECam exposures across the three targets, including 374 beyond their original records. Some exposure numbers also appeared elsewhere in the survey. Tests use candidate-specific predictions and brightnesses. A flux fraction of 1 represents the assumed steady source. The ± values measure scatter among displaced comparison paths. Negative values can result from subtraction. Rows can share observations.

| Target and test | Exposures | Flux fraction ± scatter | With artificial mover |
|---|---:|---:|---:|
| P100994, November 2019 stack after subtracting fixed sky | 49 | 0.469 ± 0.152 | 1.466 |
| Same stack omitting one streak | 48 | −0.243 ± 0.152 | 0.754 |
| P100994, combined stacks with streak | 73 | 0.436 ± 0.140 | |
| P100994, combined stacks without streak | 72 | −0.118 ± 0.128 | |
| P100896, separate from both sites | 17 | −0.007 ± 0.081 | 1.000 |
| P101644 seed 4477, same-filter repeats | 52 | 0.008 ± 0.029 | 1.004 |
| P101644 seed 4477, separate nights | 151 | −0.004 ± 0.021 | 0.996 |

- **P100994.** Ten peaks across 1,474 days implied 73,057 AU, 82.1 km/s transverse and r-equivalent magnitude 23.796 if they belonged to one object. All 17 radial trials fit. A biased background near a detector edge produced two peaks, so the track failed its original support rule. Six more matched three stationary sources. Of 75 additional exposures, two lacked adequate stack coverage. Omitting the streak in exposure 911827 was a diagnostic choice after seeing the data. A positive December 2018 subset failed to show motion and a native-resolution check gave 0.087 ± 0.172. A separate fit accounting for neighboring light in all 49 November 2019 frames gave 0.086 ± 0.076, rising to 1.094 with an injected source.
- **P100896.** Eight peaks matched two persistent sources 81 arcseconds apart. The observing dates let them mimic a track at 31.3 km/s. We examined 16 original and 31 additional images. On seven nights the predicted source at magnitude 23.621 would have been over five arcseconds from both sites. In addition to the photometry above, 12 usable sky-subtracted frames stacked along the path gave −0.042 ± 0.155.
- **P101644 seed 4477.** This six-position solution at 1,325 AU and magnitude 22.361 belongs to family 1858. It differs from seed 384. The closest same-filter repeats were about six to seven minutes away. Each original profile fit worse than the comparison stars in its exposure. Older processing flagged two as cosmic rays. The origin of the other features remains uncertain. Stacking 149 usable separate-night images after removing fixed light gave −0.023 ± 0.012.

We reject all three proposed associations. A different path, a fainter source or strong variability could evade these checks. Targeted injections measure signal recovery on a supplied trajectory. They cannot establish blind detection efficiency. No exhaustive moving-object identification or population exclusion follows. A stronger test would follow paths across adjacent detectors and dates, measure losses from initial catalog association and repeat blind injections with matched negative controls on fresh fields.

## Check the published counts

From the repository root, run the following using standard Python 3.9 or later.

```sh
python3 findings/code/high-latitude-nsc-decam-parallax-null/survey/recount.py
```

The script checks the released measurements and cap arithmetic. It assumes the recorded footprint separation. A full pixel or catalog replay would also require the original images, calibration products, selection and search software. The [original package](../README.md) documents Phase 1. The new release provides derived results through Phase 6.

| Files | Contents |
|---|---|
| [fields](fields.csv) · [grids](grids.csv) · [areas](areas.csv) | Right ascension, declination and radii in degrees. Bound5 and wide5 mark qualifying Phase 5 trials. Earlier fields leave those flags blank. Grid origin and program record geometry. Blank historical per-bin entries indicate unavailable detail. Use the separate area ledger for audits of revisits and tested pixels. |
| [injections](injections.csv) · [intervals](intervals.csv) | One row per assigned source in A and B. Binary flags give the designated bound and fast groups, date coverage, pixel usability, true-path flux diagnostic, paired baseline and sample-specific blind result. The interval table reports sample B fractions and paired differences from field resampling. |
| [routes](routes.csv) · [links](links.csv) · [families](families.csv) | Counts include scrambled controls where available. Individual links and families use physical and reversed signs. The route name “classic” denotes the bound search. Distances are in AU, velocities in km/s and angular residuals in arcseconds. Family labels need not name the best seed. Prior rejection flags refer to Phase 5. |
| [images](images.csv) | All eleven surviving proposals with fitted distances, speeds, omitted-block errors in pixels and recurrence counts. Track names identify the search route and row. Fitted parameters describe hypotheses. |
| [exposures](exposures.csv) · [repeats](repeats.csv) | Exposure numbers, times, filters, detectors and input checksums for the three detailed reviews. Extra series in P101644 supply supplementary checks. The repeat table lists the nearest exposures and elapsed seconds. |
| [photometry](photometry.csv) · [stacks](stacks.csv) | Native measurements and selected shift-and-stack comparisons. Raw retains the background sky, diff subtracts fixed light. A blank injection value indicates no measurement for that combination. |

## Observations and credit

We used the [NOIRLab Source Catalog DR2](https://datalab.noirlab.edu/), archival Dark Energy Camera observations from the Víctor M. Blanco 4 m telescope at Cerro Tololo through the [NOIRLab Astro Data Archive](https://astroarchive.noirlab.edu/), and public products from the [DES](https://www.darkenergysurvey.org/the-des-project/publication-policies/) and [Legacy Surveys](https://www.legacysurvey.org/acknowledgment/). We acknowledge the observing teams, NOIRLab, the survey processing teams and the Gaia and SkyMapper projects for reference data. Analysis by @sloan111 with OpenAI Codex. Only derived measurements and summary code accompany this release.
