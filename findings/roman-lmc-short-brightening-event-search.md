---
id: roman-lmc-short-brightening-event-search
name: 'LMC: one known hour-long brightening recovered and no new short event in 28 hours of Roman time series'
batch_count: 2792042
short_description: 'Roman LMC time series: the one known hour-long brightening recovered, no new short event among 2.79 million light curves'
claim: 'A search of the two Roman F146 time series of the Large Magellanic Cloud (6.9 h on 2026-11-17 and 21.2 h on 2026-11-29/30, one exposure every 2 minutes) for symmetric brightenings lasting minutes
  to hours, with the selection frozen for the M13 search applied unchanged, leaves 14 of 2,792,042 light curves, against 2,389 symmetric dimmings in the inverted data and 0 in time-scrambled data. One is
  the published hour-long brightening Roman J052226.92-692032.8, named as the positive control beforehand; 7 are bumps wider than 4 h, a tail of ordinary variability by the inverted control; no new short
  event is claimed. Injected point-lens events of 0.1 to 2 h are recovered at 0.46 to 0.78 on the longer date. A Milky Way halo made entirely of objects of 1 × 10^−7 solar masses would have given about
  8.8 events, so such objects make up less than 34 to 54 percent of that halo (95 percent; the range is whether the published event is counted as lensing). The limit is real but not competitive: the OGLE
  high-cadence survey, with about 9,100 times the star-years, puts such objects below 1 percent.'
claim_type: null-result
status: candidate
kind: short-timescale-brightening-search
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- LMC field of Roman program 1018, stars with F146 of 15.5 to 25 on all 18 detectors
- Roman program 1018, F146 time series of 2026-11-17 and 2026-11-29/30
summary_rows:
- label: new short events
  value: '0'
  dim: '14 survivors: the published event, 7 bumps wider than 4 h, 6 shorter ones rejected in the pixels'
- label: searched
  value: 2,792,042 light curves
  dim: 1,332,262 stars over 6.9 h and 1,459,780 over 21.2 h; 40.2 million star-hours
- label: controls
  value: inverted 2,389, scrambled 0
  dim: symmetric dimmings in the same light curves; of a sample of 6 checked in the pixels, 5 are confirmed
- label: positive control
  value: recovered
  dim: the published hour-long brightening, trigger S/N 31.2; named before unblinding
- label: efficiency, catalogue level
  value: 0.46 to 0.78 at 0.1 to 2 h
  dim: second date, impact parameter 0 to 1; 0.54 at 2 to 4 h; first date 0.23 to 0.55
- label: image level / catalogue level
  value: '0.74'
  dim: same events injected in the pixels, selection and pixel tests; the difference is mostly saturation at high magnification
- label: exposure
  value: 17 to 28 million star-hours
  dim: efficiency-weighted, Einstein times of 0.1 to 4 h
- label: rate limit
  value: < 9.3 × 10^−4 to 0.0015 per star per year
  dim: 95 percent, catalogue-level efficiency, if no survivor is lensing; 1.6 times higher if the published event is counted
- label: expected, all-compact-object halo
  value: 8.8 events at 1 × 10^−7 solar masses
  dim: 'inferred: model S of Alcock et al. 2000, finite-source cut; halo fraction below 34 to 54 percent there'
- label: expected, stellar lenses
  value: 3 × 10^−4 events
  dim: OGLE event rate toward the LMC times the star-years, at perfect efficiency
- label: cuts frozen
  value: 2026-12-12 04:01:52 UTC
  dim: the M13 selection, unchanged; three later amendments, none to a selection threshold
viewer_data:
  export_pill: No new short brightening among 2,792,042 light curves of LMC stars · efficiency 0.5 to 0.8 at 6 min to 2 h
  plot:
    mode: scatter
    x_label: Einstein time of the injected point-lens event (hours)
    y_label: Fraction recovered by the full selection
    x_log: true
    y_ref: 0
    legend_pos: top-right
    series:
    - label: '2026-11-17, 1,332,262 stars, 6.9 h: injected in the catalogue fluxes'
      color: '#257de0'
      style: line+points
      points:
      - - 0.0316
        - 0.0
      - - 0.0707
        - 0.0258
      - - 0.1414
        - 0.3217
      - - 0.3162
        - 0.5471
      - - 0.7071
        - 0.4487
      - - 1.4142
        - 0.2251
      - - 2.8284
        - 0.07
      - - 5.6569
        - 0.024
      - - 11.3137
        - 0.0077
      - - 21.9089
        - 0.0017
    - label: '2026-11-29/30, 1,459,780 stars, 21.2 h: injected in the catalogue fluxes'
      color: '#f47230'
      style: line+points
      points:
      - - 0.0316
        - 0.0
      - - 0.0707
        - 0.0245
      - - 0.1414
        - 0.4563
      - - 0.3162
        - 0.7287
      - - 0.7071
        - 0.7762
      - - 1.4142
        - 0.7126
      - - 2.8284
        - 0.5404
      - - 5.6569
        - 0.2175
      - - 11.3137
        - 0.0635
      - - 21.9089
        - 0.0232
    - label: '2026-11-17: same events injected in the images (two detector strips, 4,223 events)'
      color: '#257de0'
      style: points
      points:
      - - 0.0316
        - 0.0
      - - 0.0707
        - 0.0
      - - 0.1414
        - 0.336
      - - 0.3162
        - 0.4692
      - - 0.7071
        - 0.3936
      - - 1.4142
        - 0.2213
      - - 2.8284
        - 0.0468
      - - 5.6569
        - 0.0132
      - - 11.3137
        - 0.0016
      - - 21.9089
        - 0.0002
    - label: '2026-11-29/30: same events injected in the images (two detector strips, 4,546 events)'
      color: '#f47230'
      style: points
      points:
      - - 0.0316
        - 0.0
      - - 0.0707
        - 0.0311
      - - 0.1414
        - 0.3983
      - - 0.3162
        - 0.6636
      - - 0.7071
        - 0.6632
      - - 1.4142
        - 0.5895
      - - 2.8284
        - 0.5177
      - - 5.6569
        - 0.1712
      - - 11.3137
        - 0.0366
      - - 21.9089
        - 0.0053
reproduce:
  command: sh findings/code/roman-lmc-short-brightening-event-search/run_all.sh
  files:
  - path: findings/code/roman-lmc-short-brightening-event-search/run_all.sh
    label: All steps in order
  - path: findings/code/roman-lmc-short-brightening-event-search/cuts.json
    label: Selection, detrending, vetting and image-level rules, with the dated history of amendments
  - path: findings/code/roman-lmc-short-brightening-event-search/cuts_frozen_20261212T040152Z.json
    label: The rules as frozen, before the real sample was evaluated
  - path: findings/code/roman-lmc-short-brightening-event-search/03_search.py
    label: 'Search of one detector and date: detrending, triggers, fits, controls, injections'
  - path: findings/code/roman-lmc-short-brightening-event-search/04_select.py
    label: The frozen selection and the cut flow
  - path: findings/code/roman-lmc-short-brightening-event-search/05_efficiency.py
    label: Star counts, star-hours and the catalogue-level efficiency
  - path: findings/code/roman-lmc-short-brightening-event-search/strip.py
    label: Download of one strip of detector rows for every exposure
  - path: findings/code/roman-lmc-short-brightening-event-search/imginj.py
    label: 'Image-level injections: empirical PSF, responses, pixel vetting of injected events'
  - path: findings/code/roman-lmc-short-brightening-event-search/06_imgeff.py
    label: Paired comparison of image-level and catalogue-level injections
  - path: findings/code/roman-lmc-short-brightening-event-search/run_imginj.sh
    label: The image-level steps for one strip
  - path: findings/code/roman-lmc-short-brightening-event-search/run_imgvet.sh
    label: Selection and pixel vetting of the injected events of one strip
  - path: findings/code/roman-lmc-short-brightening-event-search/07_vet.py
    label: Pixel-level vetting of survivors (range-request cutouts)
  - path: findings/code/roman-lmc-short-brightening-event-search/07b_halfshift_diag.py
    label: Diagnostic behind the amendment of the moving-object test
  - path: findings/code/roman-lmc-short-brightening-event-search/07c_v6_check.py
    label: 'Moving-object test as amended: catalogue-centroid check'
  - path: findings/code/roman-lmc-short-brightening-event-search/latent.py
    label: Test for latent images of saturated stars
  - path: findings/code/roman-lmc-short-brightening-event-search/08_crossmatch.py
    label: Catalogue checks with a control for each catalogue
  - path: findings/code/roman-lmc-short-brightening-event-search/08b_event_lists.py
    label: Published microlensing-event lists toward the LMC
  - path: findings/code/roman-lmc-short-brightening-event-search/09_lens_expect.py
    label: Expected events for a halo of compact objects and for stellar lenses
  - path: findings/code/roman-lmc-short-brightening-event-search/10_candidates.py
    label: Vetting lists and the verdict for every survivor
  - path: findings/code/roman-lmc-short-brightening-event-search/11_entry_assets.py
    label: Numbers and plot series of this entry
  - path: findings/code/roman-lmc-short-brightening-event-search/13_entry_facts.py
    label: Counts quoted in the text that are in no other table
  - path: findings/code/roman-lmc-short-brightening-event-search/12_entry_bundle.py
    label: Collects the attached files
  - path: findings/code/roman-lmc-short-brightening-event-search/final_chain.sh
    label: The steps after the search, as they were run
  - path: findings/code/roman-lmc-short-brightening-event-search/common.py
    label: Paths, constants, point-lens curve
  - path: findings/code/roman-lmc-short-brightening-event-search/lcsearch.py
    label: Light-curve access, detrending, triggers, fits
  - path: findings/code/roman-lmc-short-brightening-event-search/pixlib.py
    label: Range-request cutouts and aperture tools
  - path: findings/code/roman-lmc-short-brightening-event-search/calcut.py
    label: Reader of the compressed image files by byte range
  - path: findings/code/roman-lmc-short-brightening-event-search/vizier.py
    label: Catalogue queries
  - path: findings/code/roman-lmc-short-brightening-event-search/gated_queue.py
    label: Load-gated job launcher used on the shared machine
  - path: findings/code/roman-lmc-short-brightening-event-search/cutflow_E.csv
    label: 'Cut flow: real, inverted, scrambled'
  - path: findings/code/roman-lmc-short-brightening-event-search/cutflow_E_by_date.csv
    label: Cut flow by date
  - path: findings/code/roman-lmc-short-brightening-event-search/star_counts.csv
    label: Searched stars, exposures and star-hours per detector and date
  - path: findings/code/roman-lmc-short-brightening-event-search/efficiency.txt
    label: Efficiency against Einstein time, magnitude, width and signal-to-noise
  - path: findings/code/roman-lmc-short-brightening-event-search/eff_E_star_hours.csv
    label: Efficiency-weighted star-hours and rate limits
  - path: findings/code/roman-lmc-short-brightening-event-search/imginj_efficiency.txt
    label: Image-level against catalogue-level efficiency, and the vetting of injected events
  - path: findings/code/roman-lmc-short-brightening-event-search/survivors.csv
    label: Every real survivor with each vetting test and the verdict, by the rules as frozen and as amended
  - path: findings/code/roman-lmc-short-brightening-event-search/candidates.txt
    label: The same as text
  - path: findings/code/roman-lmc-short-brightening-event-search/pixel_vetting_survivors.csv
    label: Pixel-level measurements of the survivors
  - path: findings/code/roman-lmc-short-brightening-event-search/latent_image_test.csv
    label: Latent-image test of the survivors
  - path: findings/code/roman-lmc-short-brightening-event-search/v6_catalogue_centroid_check.csv
    label: Catalogue-centroid check of the moving-object test
  - path: findings/code/roman-lmc-short-brightening-event-search/survivors_D_inv.csv
    label: Survivors of the inverted control (real dimmings)
  - path: findings/code/roman-lmc-short-brightening-event-search/lens_expect.csv
    label: Expected events against lens mass
  - path: findings/code/roman-lmc-short-brightening-event-search/lens_expect.txt
    label: Assumptions and checks of the expected-event calculation
  - path: findings/code/roman-lmc-short-brightening-event-search/minor_tables.txt
    label: 'Minor tables and logs, concatenated: scrambled survivors, efficiency grids, image-level tables, catalogue checks and their controls, positive control, search sets, diagnostic of the moving-object
      test'
  - path: findings/code/roman-lmc-short-brightening-event-search/entry_facts.json
    label: Counts quoted in the text
  - path: findings/code/roman-lmc-short-brightening-event-search/numbers.json
    label: Numbers quoted in this entry
  - path: findings/code/roman-lmc-short-brightening-event-search/plot_series.json
    label: Series of the plot
  - path: findings/code/roman-lmc-short-brightening-event-search/text_blocks.py
    label: Wording of this entry
  - path: findings/code/roman-lmc-short-brightening-event-search/text.json
    label: The same, as read by make_entry.py
  - path: findings/code/roman-lmc-short-brightening-event-search/make_entry.py
    label: Assembles this entry
  - path: findings/code/roman-lmc-short-brightening-event-search/body.md
    label: Template of the entry text
  - path: findings/code/roman-lmc-short-brightening-event-search/LITERATURE.txt
    label: Papers opened and what was taken from each
  - path: findings/code/roman-lmc-short-brightening-event-search/asymmetric_list.csv
    label: 'Brightenings failing only the symmetry cut: listed, not vetted, not candidates'
  - path: findings/code/roman-lmc-short-brightening-event-search/pixel_vetting_inverted_sample.csv
    label: Pixel-level measurements of a sample of the inverted control
  repo: null
  data_inputs: 'Roman WFI commissioning program 1018 (CAR 166: Crowded Field Time Series), 216 F146 exposures of 2026-11-17 and 648 of 2026-11-29/30: L4 per-exposure catalogues (through the light-curve
    matrices built by the first search of this field) and, for the vetting and the image-level injections, L2 calibrated images in the public bucket s3://stpubdata/roman/public/1018/ (anonymous HTTPS, range
    requests). The light-curve matrices (38 GB) and the image strips (3 to 4 GB each) are not attached.'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1018 ''CAR 166: Crowded Field Time Series'' (PI Thomas Barclay); data processed and served by the Roman Science
    Operations Center at STScI (MAST).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1018 (LMC crowded-field time series)
  release: First public commissioning release; bucket contents as of 2026-12-12
  usage_rules: Public, non-proprietary data served from the STScI public bucket.
known_check:
  date: '2026-12-12'
  sources:
  - 'Skydex index, rebuilt 2026-12-12 (match.py --program 1018): the entries that use program 1018 are `roman-j052226-692032-hour-long-brightening` (the event recovered here), `roman-lmc-short-period-variable-candidates`,
    roman-lmc-15min-ir-variable, roman-j052051-691151-pulsating-white-dwarf-candidate, roman-commissioning-stellar-flare-candidates, roman-m13-hot-jupiter-occurrence-limit, roman-white-dwarf-infrared-excess-search
    and roman-wise-infrared-excess-dimming-null; none gives a rate limit or an efficiency for short brightenings in the LMC. Survivor positions matched against the index: see the table and `minor_tables.txt`'
  - 'Published microlensing events toward the LMC: SIMBAD objects of lensing type within 4 degrees and objects with MACHO, EROS, OGLE or MOA event identifiers (control: known events returned), and the local
    OGLE table of the field; no survivor within 5 arcsec of any'
  - 'Variable-star and source catalogues at the survivor positions, each query path confirmed on a known object first: EROS2_periodic, Gaia, GaiaDR3_varisum, GaiaDR3_vclass, MACHO_var, OGLE_ulens_local,
    SIMBAD, SIMBAD_microlensing_objects, Skydex_index, VSX'
  - 'Transient Name Server, checked through the public copy held by the Fink broker (control AT 2026amvp returned): no survivor within 5 arcsec of any entry. The Transient Name Server itself refuses scripted
    requests and was not queried directly'
  - 'Literature opened (list and what was taken from each in LITERATURE.txt): Alcock et al. 1998 and 2000, Tisserand et al. 2007, Mróz et al. 2024 (three papers), Niikura et al. 2019, Udalski and Mróz 2026,
    Key et al. 2026'
  - 'NOT CHECKED: EROS2_ulens, MACHO_LMC_ulens, OGLE2_LMC_ulens, OGLE3_LMC_ulens, OGLE4_LMC_ulens (VizieR tables of the survey event lists: the control query failed on 2026-12-12); Cautun et al. 2020, Griest
    1991 and Blaineau et al. 2022 were not opened; journals without arXiv records; full-text search services'
  result: No earlier search of these Roman data gives a limit on short brightenings; the first search of the field published one event, which this search recovers. Ground-based high-cadence surveys of the
    LMC (OGLE, and DECam searches) are far more sensitive; this entry does not improve on them.
reported_to: not yet
---

## Evidence

The search finds 14 symmetric brightenings among 2,792,042 light curves, against 2,389 symmetric dimmings in the inverted data and 0 in time-scrambled data. One is the hour-long brightening already published from this field (`roman-j052226-692032-hour-long-brightening`), which was named as the positive control before the real sample was looked at. Of the other 13, 7 are bumps 4 to 7 h wide (4 not rejected by any test, 3 rejected) and the 6 shorter ones all fail the pixel tests. No new short event is claimed. What the search could have found, and what its emptiness says about lenses in front of the LMC, follows.

**What was searched.** Roman program 1018 observed one field of the Large Magellanic Cloud in F146 on two dates: 216 exposures over 6.9 h on 2026-11-17 and 648 over 21.2 h on 2026-11-29/30, one exposure every 2 minutes, with the pointing stepped by 1 to 4 pixels between exposures. From the per-exposure catalogues of the release, 1,332,262 stars on the first date and 1,459,780 on the second pass the quality cuts (F146 between 15.5 and 25, not at a detector edge, not saturated, not dominated by a neighbour, enough valid exposures) on all 18 detectors: 40.2 million star-hours, or 4,588 star-years, before efficiency. The median searched star has F146 21.8 and a single-exposure scatter of 1.1 percent. The light-curve tables were built by the first short-event search of this field (entry `roman-j052226-692032-hour-long-brightening`) and are reused unchanged; the search, the controls and the efficiency are new.

**What counts as an event.** The selection is the one frozen for the M13 search (entry `roman-m13-short-brightening-event-null`), with no threshold changed: a brightening that rises and falls symmetrically and is fitted by a point-lens curve, trigger significance of at least 8, an improvement in chi-square of at least 80 over a constant, a resolved run of points, a flat baseline before and after, an acceptable in-event fit, no flare-like asymmetry, the same bump in a second flux measure of the catalogue, and no cluster of simultaneous events on the detector. Only the detrending was chosen for this field, on one detector with the real sample switched off. The rules were frozen at 2026-12-12 04:01:52 UTC, together with the vetting tests applied to whatever survived and with one positive control named in advance: the published hour-long brightening of the entry above.

**Result.**

| Step | Real | Inverted | Scrambled |
|---|---|---|---|
| pre-trigger | 57,503 | 66,016 | 8,516 |
| E1 star quality | 41,987 | 45,061 | 882 |
| E2 trigger S>=8 | 31,217 | 34,884 | 107 |
| E3 PSPL fit delta-chi2, peak height | 9,699 | 14,598 | 79 |
| E4 resolved: run of bins, not few points, not one dither phase | 3,414 | 9,168 | 12 |
| E5 baseline before and after | 260 | 4,331 | 8 |
| E6 flat baseline (scaled residual trigger) | 84 | 2,841 | 0 |
| E7 in-event fit quality (scaled) | 41 | 2,660 | 0 |
| E8 symmetric, not flare-like (scaled) | 37 | 2,643 | 0 |
| E9 confirmed in second flux type | 29 | 2,607 | 0 |
| E10 localised bump, unique | 14 | 2,457 | 0 |
| E11 simultaneous-cluster veto | **14** | **2,389** | **0** |
| fails only E8 (asymmetric list) | 1 | 4 | 0 |

"Inverted" is the same data with the sign of the flux changes flipped, so its survivors are symmetric dimmings in the real light curves. Eclipses are the obvious source; that is an inference, and the dimmings were not classified one by one. "Scrambled" is the real data with the time order shuffled.

11 of the 14 survivors are on the second date and 3 on the first, and 2,168 of the 2,389 inverted ones are on the second date: it is three times longer, and an event must show a flat baseline on both sides. **The positive control is recovered**: detector 4 star 46793 passes with a trigger signal-to-noise ratio of 31.2, a width at half maximum of 0.88 h and a peak of 11.7 percent. 8 of the 14 survivors are in the list of 10 that the first search of this field attached to its entry; 2 of that list do not pass here, and 6 here are not in it. The widths divide the survivors: 7 are wider than 4 h and 7 narrower. In the inverted data 104 dimmings are wider than 4 h and 2,285 narrower. Slow symmetric changes of a few percent are therefore common in this field in the other direction, and a handful of slow brightenings is what variable stars give; 3 of the survivors are in fact among the 4,788 slow variables that the Roman variable search (`roman-lmc-short-period-variable-candidates`) lists from the same light curves.

| Star | RA, Dec (deg) | F146 | Peak (%) | Width at half maximum (h) | Trigger S/N | Pixel flux / catalogue flux | Verdict by the rules as frozen | Verdict with the amended moving-object test | Note |
|---|---|---|---|---|---|---|---|---|---|
| wfi04 star 46793, 2026-11-29/30 | 80.61218, -69.34243 | 22.15 | 11.7 | 0.88 | 31.2 | 1.14 | rejected: V6 mover | candidate | the published event `roman-j052226-692032-hour-long-brightening`; positive control named before unblinding; moving-object test fails as frozen, passes as amended; quiet on the other date |
| wfi02 star 89779, 2026-11-29/30 | 80.19865, -69.48966 | 22.21 | 9.5 | 4.42 | 27.6 | 1.08 | rejected: V3 flags | rejected: V3 flags | in the list of the first search of this field; listed as a slow variable by the Roman variable search of the same light curves; bump wider than 4 h; quiet on the other date |
| wfi14 star 78706, 2026-11-29/30 | 79.91984, -69.70188 | 22.48 | 10.1 | 5.27 | 27.4 | 1.09 | candidate | candidate | in the list of the first search of this field; bump wider than 4 h |
| wfi03 star 17201, 2026-11-29/30 | 79.67861, -69.47591 | 20.41 | 3.2 | 4.62 | 27.0 | 1.00 | rejected: V8 other date | rejected: V8 other date | in the list of the first search of this field; bump wider than 4 h |
| wfi16 star 70277, 2026-11-29/30 | 80.30764, -69.91693 | 22.06 | 7.7 | 5.42 | 25.7 | 1.05 | candidate | candidate | bump wider than 4 h; quiet on the other date |
| wfi13 star 87661, 2026-11-29/30 | 80.44380, -69.72507 | 22.11 | 9.1 | 5.36 | 23.8 | 0.98 | rejected: V2 neighbour | rejected: V2 neighbour | bump wider than 4 h; quiet on the other date |
| wfi12 star 57478, 2026-11-29/30 | 79.67264, -69.53396 | 21.95 | 9.8 | 7.45 | 23.7 | 1.03 | candidate | candidate | in the list of the first search of this field; bump wider than 4 h; quiet on the other date |
| wfi06 star 23364, 2026-11-29/30 | 79.86070, -69.31944 | 21.16 | 3.9 | 4.89 | 21.9 | 1.02 | candidate | candidate | in the list of the first search of this field; bump wider than 4 h; quiet on the other date |
| wfi08 star 58548, 2026-11-29/30 | 80.48554, -69.25255 | 22.08 | 8.1 | 2.41 | 18.5 | 0.95 | rejected: V8 other date | rejected: V8 other date | listed as a slow variable by the Roman variable search of the same light curves |
| wfi18 star 11128, 2026-11-29/30 | 79.61747, -69.88103 | 20.43 | 2.3 | 1.07 | 17.7 | 0.97 | rejected: V4b on star; V6 mover | rejected: V4b on star | in the list of the first search of this field; listed as a slow variable by the Roman variable search of the same light curves; moving-object test fails as frozen, passes as amended |
| wfi04 star 72396, 2026-11-17 | 80.55276, -69.35793 | 22.35 | 5.6 | 1.27 | 10.4 | -0.39 | rejected: V1 centroid; V3 flags; V4 pixels; V6 mover | rejected: V1 centroid; V3 flags; V4 pixels; V6 mover |  |
| wfi09 star 8186, 2026-11-29/30 | 80.38931, -69.15782 | 19.88 | 1.6 | 0.30 | 10.3 | 0.82 | rejected: V4 pixels; V4b on star | rejected: V4 pixels; V4b on star | in the list of the first search of this field |
| wfi07 star 4414, 2026-11-17 | 80.80961, -69.27133 | 18.52 | 2.6 | 0.42 | 8.9 | 1.28 | rejected: V6 mover | rejected: V6 mover | quiet on the other date |
| wfi04 star 546, 2026-11-17 | 80.68633, -69.36775 | 17.54 | 1.0 | 0.56 | 8.5 | not measured | rejected: V4 pixels; V4b on star (undetermined: V6 mover) | rejected: V4 pixels; V4b on star (undetermined: V6 mover) | quiet on the other date |

**Vetting.** Every survivor was put through the tests frozen with the selection: catalogue centroid (V1), neighbours (V2), data-quality flags (V3), difference images from the calibrated pixels (V4, V4b), moving object (V6), fixed detector pixel (V7), the other date (V8), catalogued variables (V9); and a test for latent images of saturated stars (V10) added afterwards. By the rules as frozen: 10 rejected, 4 candidate. The positive control was among the rejected, on the moving-object test (half shift 0.78 pixel, above every value of the test's null distribution). The failure is attributed to image registration, not to moving light: the difference images use reference frames that agree in sub-pixel position only within 0.15 pixel, the residual displacement leaves a dipole of the star itself, and for an event that adds a tenth to the star's flux a displacement of 0.12 pixel moves the centroid of the difference by most of a pixel. A neighbour 8 pixels away with no event is displaced by the same 0.12 pixel, and the star's catalogue centroid, which needs no reference frame, does not move (+0.005 ± 0.006 and +0.009 ± 0.008 pixel between the two halves of the event, against 0.075 expected for real motion). Two things are not explained: in y the target and the neighbour differ by 0.039 ± 0.006 pixel, which the catalogue centroid does not show, and the event window has a larger frame offset than any of nine control windows (largest half shift 0.47 pixel). The amendment was written after this failure had been seen, so the pass is not a pre-registered result. The test was amended to ask the catalogue centroid whenever only that part fails (dated in `cuts.json`); with the amendment: 9 rejected, 5 candidate. Both verdicts are in the table. Latent images are excluded for all 14 survivors: no saturated or bright star within reach, or a latent flux bound below 27 percent of a tenth of the event amplitude; none of the events starts at the beginning of a date. "Candidate" in the table means only that no test rejects the brightening as an artefact; it does not mean lensing. Achromaticity cannot be tested: the time series has one filter.

**Efficiency, at catalogue level.** Point-lens events were added to the catalogue fluxes of real light curves (impact parameter uniform between 0 and 1, all magnitudes) and passed through the whole pipeline:

| Einstein time (h) | Efficiency, first / second date | Efficiency-weighted star-hours | Rate limit if none is lensing, per star per year |
|---|---|---|---|
| 0.02 to 0.05 | 0.000 / 0.000 | 0 | none |
| 0.05 to 0.1 | 0.026 / 0.024 | 9.96 × 10^5 | 0.026 |
| 0.1 to 0.2 | 0.322 / 0.456 | 1.71 × 10^7 | 0.0015 |
| 0.2 to 0.5 | 0.547 / 0.729 | 2.76 × 10^7 | 9.5 × 10^−4 |
| 0.5 to 1 | 0.449 / 0.776 | 2.82 × 10^7 | 9.3 × 10^−4 |
| 1 to 2 | 0.225 / 0.713 | 2.42 × 10^7 | 0.0011 |
| 2 to 4 | 0.070 / 0.540 | 1.74 × 10^7 | 0.0015 |
| 4 to 8 | 0.024 / 0.218 | 6.96 × 10^6 | 0.0038 |
| 8 to 16 | 0.008 / 0.063 | 2.04 × 10^6 | 0.013 |
| 16 to 30 | 0.002 / 0.023 | 7.35 × 10^5 | 0.036 |

**Efficiency, at image level.** Crowding is the main worry in this field: the catalogue splits blended light between neighbours, so a brightening put into catalogue fluxes may not behave like one that happens on the sky. For 8,769 events on stars inside strips of two detectors the same event was therefore also added to the calibrated pixels with an empirical point-spread function, measured with aperture and PSF-weighted estimators at the catalogue's own centroids, and run through the same selection; those that passed were then put through the pixel tests used on real survivors.

*first date*

| Einstein time (h) | Events | Catalogue level | Image level | Image level and pixel vetting |
|---|---|---|---|---|
| 0.02 to 0.05 | 529 | 0.000 | 0.000 | not vetted |
| 0.05 to 0.1 | 439 | 0.000 | 0.000 | not vetted |
| 0.1 to 0.2 | 393 | 0.370 | 0.336 | 0.302 |
| 0.2 to 0.5 | 535 | 0.511 | 0.469 | 0.384 |
| 0.5 to 1 | 379 | 0.419 | 0.394 | 0.321 |
| 1 to 2 | 408 | 0.260 | 0.221 | 0.189 |
| 2 to 4 | 378 | 0.070 | 0.047 | 0.041 |
| 4 to 8 | 424 | 0.028 | 0.013 | 0.013 |
| 8 to 16 | 410 | 0.010 | 0.002 | 0.001 |
| 16 to 30 | 328 | 0.002 | 0.000 | not vetted |

*second date*

| Einstein time (h) | Events | Catalogue level | Image level | Image level and pixel vetting |
|---|---|---|---|---|
| 0.02 to 0.05 | 569 | 0.000 | 0.000 | not vetted |
| 0.05 to 0.1 | 445 | 0.042 | 0.031 | not vetted |
| 0.1 to 0.2 | 397 | 0.439 | 0.398 | 0.348 |
| 0.2 to 0.5 | 572 | 0.737 | 0.664 | 0.557 |
| 0.5 to 1 | 432 | 0.759 | 0.663 | 0.529 |
| 1 to 2 | 463 | 0.672 | 0.590 | 0.501 |
| 2 to 4 | 407 | 0.579 | 0.518 | 0.434 |
| 4 to 8 | 404 | 0.200 | 0.171 | 0.145 |
| 8 to 16 | 434 | 0.057 | 0.037 | 0.035 |
| 16 to 30 | 423 | 0.019 | 0.005 | 0.005 |

Summed over the Einstein-time bins, the image-level efficiency is 0.88 of the catalogue-level one after the selection and 0.74 after the pixel tests as well (1,402 events vetted: difference flux confirmed 98 percent, centred on the star 83 percent, no neighbour with the signal 99 percent, not a fixed pixel 100 percent). The two levels disagree on 7.0 percent of events with impact parameter below 1. Where they differ it is mostly saturation: 3,419 of the 12,000 injected events (impact parameters down to 0.01) would push the star's brightest pixel past the level where the detector saturates, and those exposures are lost at image level but not in the catalogue-level injections. For an unsaturated event the measured flux change at the star's own position is the same at both levels to a percent, which is a property of the method and not a finding: the event is added with the same PSF that the estimators assume. What the image level adds is the response of the neighbours and the pixel tests. The moving-object test as frozen was also run on 1,375 of these injected events, which do not move: 95 percent pass (half-shift part 99 percent, shift-and-stack part 96 percent). For the 162 whose peak adds less than 0.15 of the star's flux, as the published event does (0.11), the half-shift part fails for 8 (4.9 percent; table in `imginj_efficiency.txt`). The injected events are placed with the same position model that centres the difference images, so registration errors of the kind seen on the real event may be under-represented. The factor 0.74 multiplies the exposure used for the expected numbers of events below.

## Measured

- Stars searched: 1,332,262 on 2026-11-17 (216 exposures, 6.9 h) and 1,459,780 on 2026-11-29/30 (648 exposures, 21.2 h); 40.2 million star-hours (4,588 star-years).
- Survivors of the frozen selection: real 14, inverted 2,389, scrambled 0. Pre-triggers: 57,503, 66,016, 8,516.
- Efficiency for point-lens events with impact parameter 0 to 1, second date: 0.46 to 0.78 for Einstein times of 0.1 to 2 h, 0.54 at 2 to 4 h, 0.22 at 4 to 8 h; first date: 0.23 to 0.55 at 0.1 to 2 h.
- Efficiency-weighted exposure: 17.1 to 28.2 million star-hours for Einstein times of 0.1 to 4 h.
- Rate limit if none of the survivors is a lensing event: fewer than 9.3 × 10^−4 to 0.0015 events per star per year (95 percent, the rate that gives 3.0 expected events) for Einstein times of 0.1 to 4 h, with the catalogue-level efficiency; the image-level factor 0.74 would raise these limits by 1.35 times. If the published event, the only short survivor not rejected, is counted as a possible event, the 95 percent limit is 1.6 times higher. For events wider than about 4 h the 7 slow bumps cannot be told from lensing and no limit is given.
- Positive control: recovered at trigger signal-to-noise 31.2; pixel flux change 663 ± 24 nJy against 584 nJy in the catalogue.
- Brightenings that fail only the symmetry cut: 1 (listed in `asymmetric_list.csv`, not vetted here; flares are the subject of another search).

## Inferred

What the search says about lenses is a model calculation, not a measurement. Assumptions are stated with their sources; the papers are listed in `LITERATURE.txt` and only those opened are cited.

- **A Milky Way dark halo made of compact objects of one mass.** Model S of Alcock et al. 2000 (local density 0.0079 solar masses per cubic parsec, core radius 5 kpc, isothermal velocities) gives an optical depth of 4.7 × 10⁻⁷ toward the LMC; the same integral computed here gives 4.72 × 10⁻⁷, and a mean Einstein-diameter crossing time of 139 days × √(M / solar mass) against about 130 in Alcock et al. 1998. Folding the event rate of that halo with the efficiency and exposure above:

| Lens mass (solar) | Earth masses | Mean Einstein time (h) | Share of events with source smaller than the Einstein ring | Expected events, point source | Expected events, finite-source cut | Halo fraction giving 3 events |
|---|---|---|---|---|---|---|
| 1.0 × 10^−10 | 3.3 × 10^−5 | 0.017 | 0.00 | 1.2 | 2.5 × 10^−8 | above 1 |
| 3.2 × 10^−10 | 1.1 × 10^−4 | 0.030 | 0.00 | 3.4 | 3.9 × 10^−6 | above 1 |
| 1.0 × 10^−9 | 3.3 × 10^−4 | 0.053 | 0.00 | 8.3 | 3.2 × 10^−4 | above 1 |
| 3.2 × 10^−9 | 0.0011 | 0.094 | 0.03 | 16 | 0.027 | above 1 |
| 1.0 × 10^−8 | 0.0033 | 0.17 | 0.14 | 20 | 1.0 | above 1 |
| 3.2 × 10^−8 | 0.011 | 0.30 | 0.46 | 17 | 6.8 | 0.44 |
| 1.0 × 10^−7 | 0.033 | 0.53 | 0.81 | 11 | 8.8 | 0.34 |
| 3.2 × 10^−7 | 0.11 | 0.94 | 0.95 | 6.2 | 5.9 | 0.51 |
| 1.0 × 10^−6 | 0.33 | 1.7 | 0.99 | 3.1 | 3.0 | 0.99 |
| 3.2 × 10^−6 | 1.1 | 3.0 | 1.00 | 1.3 | 1.3 | above 1 |
| 1.0 × 10^−5 | 3.3 | 5.3 | 1.00 | 0.49 | 0.48 | above 1 |
| 3.2 × 10^−5 | 11 | 9.4 | 1.00 | 0.14 | 0.14 | above 1 |
| 1.0 × 10^−4 | 33 | 17 | 1.00 | 0.034 | 0.034 | above 1 |
| 3.2 × 10^−4 | 105 | 30 | 1.00 | 0.0072 | 0.0072 | above 1 |
| 0.0010 | 333 | 53 | 1.00 | 0.0011 | 0.0011 | above 1 |

  "Finite-source cut" sets the efficiency to zero whenever the source star (1.5 solar radii assumed) is larger than the Einstein ring projected on it, which is the cautious choice: the OGLE high-cadence analysis finds that efficiency holds up to a source of about one Einstein radius and falls beyond two to three (Mróz et al. 2024, ApJL 976, L19).
  The largest expected number is 8.8 events, for objects of 1 × 10^−7 solar masses (about 3 lunar masses), whose events last 0.5 h on average. More than 3 events are expected between 2 × 10^−8 and 1 × 10^−6 solar masses. If none of the survivors is a lensing event, such objects make up less than 34 percent of a model-S halo at the best mass (95 percent); if the published event, the only short survivor not rejected, is allowed to be lensing, less than 54 percent. This is not competitive: the OGLE high-cadence survey limits objects of 1.4 × 10⁻⁸ to 0.013 solar masses to 1 percent of the dark matter from 35 million stars over 435 days (Mróz et al. 2024, ApJL 976, L19). That survey has about 9,100 times the star-years of this search (4,588). What 28 hours of Roman add is an independent check at two-minute cadence with space-based photometry on fainter stars. Below about 3 × 10^−8 solar masses most events would have a source larger than the Einstein ring, and the numbers in the point-source column should not be used. The published limits themselves move by a factor of a few with the halo model (the abstract of arXiv:2610.30510 gives up to 6).
- **Known stellar lenses** (stars of the Milky Way disc and of the LMC itself). OGLE measures an event rate of (0.74 ± 0.25) × 10⁻⁷ per star per year toward the LMC from 20 years of data (Mróz et al. 2024, ApJS 273, 4). Over 4,588 star-years that is 3 × 10^−4 events even at perfect efficiency, and those events last tens to hundreds of days, not hours. Self-lensing by LMC stars and lensing by disc stars are therefore not expected to contribute a single event to this search.
- **A warning from the LMC.** An hour-long symmetric brightening of an LMC star found in high-cadence ground-based data and published as a lunar-mass lens candidate was later shown to have brightened at least three times: an ordinary variable star (Udalski and Mróz 2026). A single symmetric brightening of an LMC star in one filter is not by itself evidence of lensing, and nothing in this entry is claimed as a lens.

## Confidence

The counts are exact for the stated cuts and reproducible from the attached code. The efficiency rests on injected point-lens curves; at image level it was checked on 4 strips of 2 detectors only. The selection finds the one event that was known to be there. The expected numbers of events are model results and scale with the assumed halo; the motion of the observer and of the LMC is neglected, which changes event durations by tens of percent. That the slow bumps are variable stars is an inference from the inverted control (104 slow dimmings against 7 slow brightenings), not something shown star by star.

**Blinding and what was known beforehand.** The cuts were frozen at 2026-12-12 04:01:52 UTC (`cuts_frozen_20261212T040152Z.json`). They are the M13 cuts, tuned on the M13 controls and injections; for this field only the detrending was chosen, on one detector with the real sample neither evaluated nor written. This field was not unseen, however: the first short-event search of the project had already published one event here and attached the list of the other light curves that passed its cuts, and that was known when these rules were written. The published event was named as the positive control before unblinding. Three things were changed after the freeze, none of them a selection threshold: the number of injections per set was reduced for 28 of the 36 sets to fit the shared machine; a test against latent images of saturated stars (V10) was added on a project-wide instruction after 8 sets had been unblinded and before anything was vetted; and the moving-object test was amended after the positive control failed it, as described above. All are dated in the history of `cuts.json`.

## Left out

- **The first date** contributes little: 6.9 h leave no room for a baseline on both sides of events longer than about an hour (efficiency 0.23 at 1 to 2 h against 0.71 on the second date).
- **Stars not searched:** those absent from the release's reference catalogue, saturated stars (brighter than about F146 17.5 to 18), stars within a few pixels of a detector edge, stars dominated by a neighbour, and stars with too few valid exposures; about a fifth of the catalogued stars in all.
- **Events shorter than about 6 minutes or longer than about 8 hours**, events with impact parameter above 1 (included in the injections but not in the quoted efficiency), binary-lens and strongly finite-source shapes.
- **Asymmetric brightenings** (1 fail only the symmetry cut) are listed and left to the flare search of this field.
- **Colour.** One filter: no test of achromaticity for any survivor.
- **Image level:** injections on strips of 300 detector rows of two detectors per date; the event is added with an empirical PSF at the position predicted for the star, so errors of that position and of the PSF model are not tested.
- **Catalogue checks not made:** EROS2_ulens, MACHO_LMC_ulens, OGLE2_LMC_ulens, OGLE3_LMC_ulens, OGLE4_LMC_ulens (the control query failed, so these catalogues count as not checked; the SIMBAD object types and the local OGLE tables stand in for the published event lists); the Transient Name Server itself refuses scripted requests and was checked through the Fink mirror instead.
- **The moving-object test** was amended after unblinding. By the rules as frozen the positive control is rejected; the entry shows both verdicts.
- The light-curve tables are those of the first search; any error in them is shared.

## Open questions

- Are the 7 slow bumps periodic? A third date, or the 2026-11-17 light curves of the same stars where they exist, would show it; on the other date 5 are quiet, 1 has no data and 1 has a symmetric pre-trigger (rejected on V8).
- The frame-to-reference displacement that broke the moving-object test affects any difference-image centroid of a faint event on a bright star; a version of the test that fits the displacement from the neighbours would be worth having before the next field.
- With the full Roman time-domain survey the same selection would reach the OGLE limits in a few weeks of data; the efficiency loss from saturation at high magnification, measured here at image level, then matters.

## Reproduce

Code and tables are in `findings/code/roman-lmc-short-brightening-event-search/`; `run_all.sh` lists the steps in order. `03_search.py` runs the search, the controls and the injections for each detector and date; `04_select.py` applies the frozen cuts; `05_efficiency.py` makes the efficiency tables; `strip.py`, `imginj.py` and `06_imgeff.py` are the image-level injections; `07_vet.py` and `latent.py` are the pixel-level vetting; `08_crossmatch.py` and `08b_event_lists.py` the catalogue checks; `09_lens_expect.py` the expected events; `10_candidates.py` applies the vetting rules. The light-curve matrices (38 GB) are rebuilt from the public bucket by the scripts attached to the entry `roman-j052226-692032-hour-long-brightening` and are not attached here.

## Corrections

None.
