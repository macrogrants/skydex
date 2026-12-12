---
id: roman-m13-short-brightening-event-null
name: 'M13: no short symmetric brightenings in 34 hours of Roman time series'
batch_count: 344092
short_description: No microlensing-like brightening among 180,221 and 163,871 stars near M13; under 0.01 per star per year for 0.1 to 4 h
claim: 'A search of two Roman F146 time series of the globular cluster M13 (17.5 h on 2026-10-02 and 16.7 h on 2026-11-04/05, one exposure every 82 s) for symmetric brightenings lasting minutes to hours
  found none among 180,221 and 163,871 stars, with cuts frozen before the real survivors were read. The same selection applied to the inverted data finds 9 eclipses; to time-scrambled data, none. Injected
  point-lens events are recovered at 0.44 to 0.80 for Einstein times of 0.1 to 4 h, so events with impact parameter up to 1 occur less often than 0.006 to 0.010 per star per year (95 percent). As a microlensing
  constraint this excludes nothing that is expected: a dark halo made entirely of Earth-mass objects would have given 0.2 events.'
claim_type: null-result
status: candidate
kind: short-timescale-brightening-null-result
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-11'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-m13-short-brightening-event-null/near_miss_wfi14_16873.webp
  figure_caption: 'The strongest near-miss and why it is not an event (detector 14, 2026-11-04/05, star 16873, F146 20.68). Top left: the catalogue flux jumps by 45 percent in isolated exposures. Middle:
    the pixel aperture and the difference image show no change at those times. Bottom: a neighbour 0.44 arcsec away; the catalogue deblending moves flux between the two. Working vetting sheet, not redrawn.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- M13 (NGC 6205) field, stars with F146 of 15.5 to 25 on all 18 detectors
- Roman program 1055, F146 time series of 2026-10-02 and 2026-11-04/05
summary_rows:
- label: events found
  value: '0'
  dim: 180,221 stars on 2026-10-02 and 163,871 on 2026-11-04/05; 5.89 million star-hours
- label: controls
  value: inverted 9, scrambled 0
  dim: the 9 are real eclipses seen as brightenings in the inverted data
- label: efficiency
  value: 0.58 to 0.80 at 0.1 to 2 h
  dim: point-lens injections, impact parameter 0 to 1; 0.44 to 0.47 at 2 to 4 h; 0.17 at 4 to 8 h; 0.11 to 0.17 at 3 to 6 min
- label: exposure
  value: 2.7 to 4.7 million star-hours
  dim: efficiency-weighted, Einstein times of 0.1 to 4 h
- label: rate limit
  value: < 0.006 to 0.010 per star per year
  dim: '95 percent: the rate giving 3.0 expected events; Einstein times of 0.1 to 4 h'
- label: lens masses probed
  value: about 0.1 to 10 Earth masses
  dim: 'inferred: lens half-way to M13 at 200 km/s; point-source assumption fails below 0.2 to 0.5 h'
- label: constraint on lens populations
  value: none
  dim: an all-Earth-mass dark halo predicts 0.2 events; cluster-member lenses give no point-lens event at these durations
- label: cuts frozen
  value: 2026-12-11 22:49:59 UTC
  dim: tuned on controls and injections; two later amendments do not touch the event selection
viewer_data:
  export_pill: No short brightening among 344,092 light curves of M13 stars · efficiency 0.6 to 0.8 at 6 min to 2 h
  plot:
    mode: scatter
    x_label: Einstein time of the injected point-lens event (hours)
    y_label: Fraction recovered by the full selection
    x_log: true
    y_ref: 0
    legend_pos: top-right
    series:
    - label: 2026-10-02, 180,221 stars, 17.5 h (dithered)
      color: '#257de0'
      style: line+points
      points:
      - - 0.0316
        - 0.0
      - - 0.0707
        - 0.114
      - - 0.1414
        - 0.5833
      - - 0.3162
        - 0.7804
      - - 0.7071
        - 0.7977
      - - 1.4142
        - 0.6965
      - - 2.8284
        - 0.4651
      - - 5.6569
        - 0.1692
      - - 11.3137
        - 0.0515
      - - 21.9089
        - 0.0161
    - label: 2026-11-04/05, 163,871 stars, 16.7 h (staring)
      color: '#f47230'
      style: line+points
      points:
      - - 0.0316
        - 0.0013
      - - 0.0707
        - 0.1686
      - - 0.1414
        - 0.6088
      - - 0.3162
        - 0.7862
      - - 0.7071
        - 0.7808
      - - 1.4142
        - 0.6901
      - - 2.8284
        - 0.4351
      - - 5.6569
        - 0.1732
      - - 11.3137
        - 0.0451
      - - 21.9089
        - 0.0117
reproduce:
  command: sh findings/code/roman-m13-short-brightening-event-null/run_all.sh
  files:
  - path: findings/code/roman-m13-short-brightening-event-null/cutflow_E.csv
    label: Real, inverted and scrambled counts at each cut
  - path: findings/code/roman-m13-short-brightening-event-null/cutflow_E_by_date.csv
    label: The same, per date
  - path: findings/code/roman-m13-short-brightening-event-null/efficiency.txt
    label: 'Injection-recovery tables: by width and peak height, by Einstein time and magnitude, efficiency-weighted star-hours and rate limits (and the tables of the other selections of the same search)'
  - path: findings/code/roman-m13-short-brightening-event-null/lens_scale.txt
    label: Conversion of Einstein times to lens masses, finite-source ratios and optical depths, with the assumptions
  - path: findings/code/roman-m13-short-brightening-event-null/lens_scale.csv
    label: The same as a table
  - path: findings/code/roman-m13-short-brightening-event-null/near_misses.csv
    label: The six strongest near-misses with catalogue and pixel-level flux changes and the reason each fails
  - path: findings/code/roman-m13-short-brightening-event-null/pixel_vetting_events.csv
    label: Pixel-level vetting output for the event-list objects
  - path: findings/code/roman-m13-short-brightening-event-null/vetlist_event.csv
    label: Fit parameters of the objects sent to pixel vetting
  - path: findings/code/roman-m13-short-brightening-event-null/survivors_D_inv.csv
    label: The 9 survivors of the inverted control (eclipses)
  - path: findings/code/roman-m13-short-brightening-event-null/leftover_two_date_changes.csv
    label: 'NOT EXAMINED: 420 stars whose flux differs between the dates'
  - path: findings/code/roman-m13-short-brightening-event-null/leftover_one_date_sources.csv
    label: 'NOT EXAMINED: 85 sources catalogued on one date only'
  - path: findings/code/roman-m13-short-brightening-event-null/leftover_unchecked_dips.csv
    label: 'NOT EXAMINED at pixel level: 9 single dips'
  - path: findings/code/roman-m13-short-brightening-event-null/cuts_frozen_20261211T224959Z.json
    label: Cuts as frozen, with the tuning history, the disclosure of what had been seen, and the dated amendments
  - path: findings/code/roman-m13-short-brightening-event-null/LITERATURE.txt
    label: arXiv title and abstract queries made, records used, and what was not read
  - path: findings/code/roman-m13-short-brightening-event-null/datamap.txt
    label: What the release contains for program 1055
  - path: findings/code/roman-m13-short-brightening-event-null/minor_tables.txt
    label: Precision against magnitude, astrometry check, per-detector data map, survivor lists of the real and scrambled samples, loose-dip cut flow, and the control and injection counts printed at each
      tuning step
  - path: findings/code/roman-m13-short-brightening-event-null/plot_series.json
    label: The plotted points
  - path: findings/code/roman-m13-short-brightening-event-null/make_entry.py
    label: Assembles this entry
  - path: findings/code/roman-m13-short-brightening-event-null/run_all.sh
    label: Command sequence
  - path: findings/code/roman-m13-short-brightening-event-null/cuts.json
    label: Cuts file read by the scripts
  - path: findings/code/roman-m13-short-brightening-event-null/common.py
    label: Bucket access and shared constants
  - path: findings/code/roman-m13-short-brightening-event-null/calcut.py
    label: Range-request reader for calibrated images
  - path: findings/code/roman-m13-short-brightening-event-null/vizier.py
    label: Catalogue query helpers
  - path: findings/code/roman-m13-short-brightening-event-null/pixlib.py
    label: Cutouts, aperture and difference photometry
  - path: findings/code/roman-m13-short-brightening-event-null/perlib.py
    label: Light-curve access and sinusoid fits
  - path: findings/code/roman-m13-short-brightening-event-null/lcsearch.py
    label: Detrending, triggers, point-lens and flare fits
  - path: findings/code/roman-m13-short-brightening-event-null/01_build_lc.py
    label: Light-curve matrices from the per-exposure catalogues
  - path: findings/code/roman-m13-short-brightening-event-null/01b_quicklook.py
    label: First look at precision
  - path: findings/code/roman-m13-short-brightening-event-null/03_search.py
    label: Per-set search with inverted, scrambled and reversed controls and injections
  - path: findings/code/roman-m13-short-brightening-event-null/03_run_all.py
    label: Runs the 36 sets
  - path: findings/code/roman-m13-short-brightening-event-null/04_select.py
    label: Applies the frozen cuts; cut flow
  - path: findings/code/roman-m13-short-brightening-event-null/04b_tune.py
    label: Tuning on controls and injections only
  - path: findings/code/roman-m13-short-brightening-event-null/05_startable.py
    label: Star table
  - path: findings/code/roman-m13-short-brightening-event-null/05b_efficiency.py
    label: Injection efficiency, star-hours and rate limits
  - path: findings/code/roman-m13-short-brightening-event-null/07_vet.py
    label: Pixel-level vetting of events, including the moving-object test
  - path: findings/code/roman-m13-short-brightening-event-null/08_datamap.py
    label: Data map
  - path: findings/code/roman-m13-short-brightening-event-null/18_lens_scale.py
    label: Lens masses and optical depths
  - path: findings/code/roman-m13-short-brightening-event-null/20_null_assets.py
    label: Plot series, near-miss table and leftover lists of this entry
  - path: findings/code/roman-m13-short-brightening-event-null/12b_inline_tables.py
    label: 'Table steps first typed inline, collected so they can be re-run: dip by-catch, Gaia short-period check, Skydex columns, leftover lists'
  - path: findings/code/roman-m13-short-brightening-event-null/19_entry_bundle.py
    label: Collects the attached files
  repo: null
  data_inputs: 'Roman WFI commissioning program 1055 (M13), 720 F146 exposures of 2026-10-02 and 728 of 2026-11-04/05: L4 per-exposure catalogues and, for the vetting, L2 calibrated images in the public
    bucket s3://stpubdata/roman/public/1055/ (anonymous HTTPS, range requests). The light-curve matrices (14 GB) are rebuilt by steps 1 to 3 and are not attached.'
credit:
  observed_by: NASA Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055 'CAR-912 Time series of a second crowded field' (PI Thomas Barclay); data processed and served by
    the Roman Science Operations Center at STScI (MAST).
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1055 (M13)
  release: First public commissioning release; bucket contents as of 2026-12-11
  usage_rules: Public, non-proprietary data served from the STScI public bucket.
known_check:
  date: '2026-12-12'
  sources:
  - 'arXiv listing interface, title and abstract queries (22 queries; list in LITERATURE.txt): "M13" or "NGC 6205" with "microlensing": no record. A title-and-abstract search only, not a literature review;
    the papers themselves were not read'
  - 'Abstracts read through that interface: Paczynski 1994 (astro-ph/9407096), Gaudi 2002 (astro-ph/0108301), Sahu, Anderson and King 2002 (astro-ph/0112264), Pietrukowicz et al. 2005 (astro-ph/0509797)
    and 2012 (1112.0562), Kains et al. 2016 (1605.03580) and 2018 (1810.01417), Kiroglu et al. 2022 (2111.14866); all concern M22 or 47 Tucanae or rate predictions'
  - 'Skydex index (commit e307c097 of 2026-12-12 03:22 UTC, 500 findings): four program-1055 entries (roman-m13-v55-period-correction, roman-j164117-363601-transit-like-eclipses, roman-m13-hot-jupiter-occurrence-limit,
    roman-wise-infrared-excess-dimming-null); none is a search for short brightenings'
  - 'The six near-miss positions (2026-12-12): no entry within 1 to 2.5 arcsec, the radius depending on the catalogue, in the Clement catalogue, VSX, GCVS, Gaia DR3 variability, SIMBAD, ZTF (Chen et al.
    2020), ATLAS (Heinze et al. 2018), Kopacki et al. 2003, Pan-STARRS RR Lyrae, Catalina, Chandra CSC2, 4XMM-DR13 or the Skydex index, each path confirmed on a known object; Transient Name Server checked
    through the public copy held by the Fink broker (control AT 2026amvp returned): nothing within 5 arcsec. The Transient Name Server itself refuses scripted requests and was not queried directly'
  - 'NOT CHECKED: Sahu et al. 2001 (Nature; known here only through the abstracts that discuss it); journals without arXiv records; full-text search services; the bulge-survey literature on free-floating
    planets; no query for known minor planets at the near-miss positions and times'
  result: No earlier short-brightening or microlensing search of M13 was found by title and abstract. Short events once reported toward M22 were withdrawn by their authors as cosmic rays; the one confirmed
    cluster lens (M22) lasted 15.9 days. This entry adds a rate limit for a second cluster at durations of minutes to hours; it is not a competitive microlensing constraint.
reported_to: not yet
---

## Evidence

This is a null result with stated sensitivity. Nothing was found; what follows says what would have been found and what the absence does and does not mean.

**What was searched.** Roman program 1055 observed the globular cluster M13 in F146 on two dates: 720 exposures of 66 s over 17.5 h on 2026-10-02 (dithered) and 728 over 16.7 h on 2026-11-04/05 (staring), one exposure every 82 s. From the per-exposure catalogues of the release, 180,221 stars on the first date and 163,871 on the second pass the quality cuts (F146 between 15.5 and 25, not at a detector edge, not dominated by a neighbour, enough valid exposures): 5.89 million star-hours, or 672 star-years, before efficiency. They are cluster and field stars across all 18 detectors.

**What counts as an event.** A brightening that rises and falls symmetrically, fitted by the standard point-lens curve: trigger significance of at least 8, an improvement in chi-square of at least 80 over a constant, a resolved run of points (not one or two exposures, not one dither position), a flat baseline before and after, an acceptable in-event fit, no flare-like asymmetry, the same bump in a second flux measure of the catalogue, and no cluster of simultaneous events on the detector. The cuts are in `cuts_frozen_20261211T224959Z.json`.

**Result.**

| Step | Real | Inverted | Scrambled |
|---|---|---|---|
| Pre-trigger | 6,875 | 6,923 | 5,567 |
| Star quality | 1,119 | 728 | 462 |
| Trigger significance of 8 | 364 | 372 | 35 |
| Point-lens fit, peak height | 112 | 115 | 19 |
| Resolved, not a few points, not one dither phase | 12 | 46 | 0 |
| Baseline before and after | 6 | 30 | 0 |
| Flat baseline | 0 | 11 | 0 |
| In-event fit quality | 0 | 11 | 0 |
| Symmetric, not flare-like | 0 | 11 | 0 |
| Confirmed in second flux measure | 0 | 9 | 0 |
| Localised, unique | 0 | 9 | 0 |
| Not part of a simultaneous cluster | **0** | **9** | **0** |

"Inverted" is the same data with the sign of the flux changes flipped, so its 9 survivors are 9 real, symmetric dimmings: eclipses of binaries (4 on the first date, 5 on the second). They show that the selection passes real symmetric events of this duration when they exist. "Scrambled" is the real data with the time order shuffled: no survivor.

**Efficiency.** Point-lens events were injected into the real light curves (impact parameter uniform between 0 and 1, so a peak brightening of at least 34 percent before blending; all magnitudes) and passed through the whole pipeline:

| Einstein time (h) | Efficiency, first / second date | Efficiency-weighted star-hours | Rate limit, per star per year |
|---|---|---|---|
| 0.02 to 0.05 | 0.000 / 0.001 | 3.6 × 10³ | 7.3 |
| 0.05 to 0.1 | 0.114 / 0.169 | 8.2 × 10⁵ | 0.032 |
| 0.1 to 0.2 | 0.583 / 0.609 | 3.51 × 10⁶ | 0.0075 |
| 0.2 to 0.5 | 0.780 / 0.786 | 4.61 × 10⁶ | 0.0057 |
| 0.5 to 1 | 0.798 / 0.781 | 4.65 × 10⁶ | 0.0057 |
| 1 to 2 | 0.697 / 0.690 | 4.09 × 10⁶ | 0.0064 |
| 2 to 4 | 0.465 / 0.435 | 2.66 × 10⁶ | 0.0099 |
| 4 to 8 | 0.169 / 0.173 | 1.01 × 10⁶ | 0.026 |
| 8 to 16 | 0.052 / 0.045 | 2.9 × 10⁵ | 0.092 |
| 16 to 30 | 0.016 / 0.012 | 8.3 × 10⁴ | 0.32 |

The rate limit is the rate of events with impact parameter up to 1 that would give 3.0 expected detections; with none seen and no background assumed, that is the 95 percent upper limit for a Poisson process. By peak height instead: for brightenings of 3 to 10 percent of the star's flux the efficiency is 0.4 to 0.6 for widths (at half maximum) of 0.17 to 2.7 h, against 0.6 to 0.9 for stronger ones; below 3 percent it is at most 0.12.

## Measured

- Zero events among 180,221 and 163,871 stars; 9 inverted and 0 scrambled.
- Efficiency by duration and by peak height, on each date, from 94,573 injections on searched stars (`efficiency.txt`).
- Efficiency-weighted exposure of 3.5 to 4.7 million star-hours for Einstein times of 0.1 to 2 h, and the rate limits in the table: below 0.006 to 0.010 events per star per year for 0.1 to 4 h.

## Inferred

What lens would give these durations for a source in M13 is an order-of-magnitude conversion, not a measurement. Assumptions: source at 7.1 kpc; point lens and point source.

- **A lens half-way to the cluster moving across the line of sight at 200 km/s** (a halo-like speed): Einstein times of 0.14, 0.7 and 2.8 h correspond to about 3 × 10⁻⁸, 8 × 10⁻⁷ and 1.3 × 10⁻⁵ solar masses, that is, about one lunar mass, 0.3 and 4 Earth masses. Below about 0.2 to 0.5 h the Einstein ring is smaller than the disc of a 0.5 to 1 solar-radius source seen at the lens, so the point-source efficiency above does not apply there; the usable range is roughly 0.1 to 10 Earth masses.
- **Does the limit constrain such a population? No.** The rate limit at 0.5 to 1 h corresponds to an optical depth of 7 × 10⁻⁷. A dark halo made entirely of such lenses would give about 4 × 10⁻⁸ toward M13 (isothermal halo, 0.0079 solar masses per cubic parsec locally), and the stellar disc about 5 × 10⁻⁹. So a halo made wholly of Earth-mass objects would have produced 0.2 events in this search (0.7 at 0.1 to 0.2 h, where the point-source assumption already fails). The search is a factor of 17 or more short of testing even that extreme case where the point-source assumption holds (4 to 7 at shorter durations, where it does not), and far from testing free-floating planets at any expected abundance.
- **A lens inside the cluster** (3 pc in front of the source, relative speed 10 km/s): for Einstein times under 4 h the Einstein ring is 3 to 300 times smaller than the star, so there is no point-lens event to find; the brightening would be a fraction of a percent lasting the 19 h the lens takes to cross the stellar disc. The search says nothing about planets or dark remnants inside M13. Stellar-mass lenses in the cluster give events of weeks, outside two 17-hour windows.
- **What the result does constrain** is phenomenological: any process that makes a star of the M13 field brighten by a third or more, symmetrically, for 0.1 to 4 h happens less often than once per 100 to 180 star-years (95 percent).

## Confidence

The count is exact for the stated cuts. The efficiency is measured on injections through the full pipeline, including the star-quality cut, but the injections are point-lens shapes added to catalogue fluxes: they do not test what the catalogue's deblending does to a real brightening in a crowded core, and the first near-miss below shows that deblending can invent one. The conversion to lens masses rests on assumed distances and speeds and is good to a factor of a few.

**Blinding.** The cuts were frozen at 2026-12-11 22:49:59 UTC, tuned only on the inverted, scrambled and time-reversed controls and on injections. Before the freeze the following had been seen of the real data: the pre-trigger counts per detector in the run logs; the column names and row counts of two real tables of one outer detector; and one strong symmetric event in the time-reversed control, which is the real data read backwards and so necessarily shows any real symmetric event (detector 14, second date, star 16873; it is the first near-miss below). No event threshold was changed after that sighting. Earlier the same day the whole search had been re-run once after injections exposed an error in the event fits (they had used whitened fluxes); no threshold was changed for that. Two amendments were made after unblinding, and neither touches the event selection: A1 (2026-12-11 22:53:29 UTC) added a by-catch list of periodic signals; A2 (2026-12-12 01:55:26 UTC) changed how the pixel-level localisation of periodic variables is scored.

**Near-misses, and why each fails.**

- *Detector 14, second date, star 16873* (F146 20.68, 3.3 arcmin from the centre): the catalogue PSF flux jumps by 45 percent in isolated exposures through the night. The pixels show nothing: −154 ± 160 nJy in an aperture, −141 ± 140 nJy in the difference image, against about 6,300 nJy in the catalogue's aperture flux. A neighbour lies 0.44 arcsec away; the catalogue's deblending swaps flux between the two. It fails the cut on resolved runs of points.
- *Detector 1, second date, star 2904* (F146 24.7) and *detector 9, second date, star 1917* (F146 25.0, step-like): real in the pixels (1,770 ± 33 and 1,023 ± 26 nJy), but 85 to 91 percent of the light is in one pixel, sharper than any star. Unstable pixels of the staring date.
- *Detector 1, first date, star 4627* (F146 22.4): a brightening of 458 ± 40 nJy, real in the pixels, sharper than the PSF and not symmetric; it survives only the time-reversed flare control. A shift-and-stack test gives a signal-to-noise ratio of 11 with a flux ratio of 0.22, below the level set for a moving object. Unresolved.
- *Detector 2, first date, star 41816* (F146 20.6, crowded): a 5 percent bump lasting two to three exposures; too short for the resolved-run cut. The moving-object test did not clear it, but returns the same best velocity as for an unrelated star, which points to an artefact of the test in crowded dithered images. Unresolved.
- *Detector 5, second date, star 59* (F146 19.0): one exposure, with the pipeline's jump flag set. Cosmic-ray-like.

The six brightenings once reported toward the cluster M22 were withdrawn by their authors as pairs of cosmic-ray hits; the single-pixel and one-exposure cases here are the same kind of trap.

## Left out

- **Asymmetric (flare-like) brightenings** are a separate selection of the same search and are not part of this null result.
- **Not examined at all:** 420 stars whose flux differs between the two dates (83 of one sign and 337 of the other; the date-to-date offset of 0.08 to 0.21 mag is uncorrected, so many may be calibration); 85 sources catalogued on one date only (54 and 31); 9 single dips without a pixel check. They are listed in `leftover_two_date_changes.csv`, `leftover_one_date_sources.csv` and `leftover_unchecked_dips.csv`. A slow event lasting longer than a 17-hour window would sit in the first two lists, unrecognised.
- **Stars brighter than about F146 17.5** are saturated. **Stars whose aperture is dominated by a neighbour** are excluded by the quality cut, which removes part of the core: the search keeps 180,221 of 305,780 catalogued stars on the first date and 163,871 of 255,009 on the second.
- **Colour.** One filter; an event could not have been tested for achromaticity.
- **Events shorter than about 6 minutes or longer than 8 h:** efficiency below 0.2.
- **Finite-source and blended light curves** were not injected.
- **Literature.** Only arXiv titles and abstracts were read (list in `LITERATURE.txt`). No earlier short-event or microlensing search of M13 was found that way. Published cluster work found concerns M22 and 47 Tucanae: Paczyński's 1994 proposal; one lensing event in M22 lasting 15.9 days whose lens is a cluster M dwarf (Pietrukowicz et al. 2005, 2012); the withdrawn M22 spikes (Sahu, Anderson and King 2002; Gaudi 2002); a null astrometric search for a black hole in M22 (Kains et al. 2018); and rate predictions (Kıroğlu et al. 2022). The Nature paper of Sahu et al. 2001, journals without arXiv records, and the bulge surveys' free-floating-planet results, which constrain planetary-mass lenses far better than this, were not read.

## Open questions

- Is the brightening on detector 1, star 4627 astrophysical? It is real in the pixels and unexplained.
- Would injections into the images, not the catalogues, change the efficiency in the crowded core?
- The limit scales with star-hours: ten times the exposure would begin to test a halo made of Earth-mass objects, which is not a population anyone expects.

## Reproduce

Code and tables are in `findings/code/roman-m13-short-brightening-event-null/`; `run_all.sh` lists the steps in order. `03_search.py` runs the search, the controls and the injections for each detector and date; `04_select.py` applies the frozen cuts and writes the cut flow; `05b_efficiency.py` makes the efficiency tables; `07_vet.py` is the pixel-level vetting of the near-misses; `18_lens_scale.py` is the conversion to lens masses and optical depths. The light-curve matrices (14 GB) are rebuilt from the public bucket by steps 1 to 3 and are not attached.

## Corrections

None.
