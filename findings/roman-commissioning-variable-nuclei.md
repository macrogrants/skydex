---
id: roman-commissioning-variable-nuclei
name: 'Roman commissioning fields: 15 variable galaxy nuclei with no catalogued active nucleus'
batch_count: 15
short_description: 15 galaxy nuclei that changed brightness between Roman visits and have no catalogued active nucleus
claim: 'In 2 Roman WFI commissioning fields observed on three or more dates, 15 galaxies with no catalogued active nucleus
  change brightness at the nucleus at 5 sigma or more in one comparison of two dates and at 3 sigma or more in an independent
  one (another filter, or a third date). The same rules applied to scrambled dates and to same-night halves give 0 and 0.
  0 vary in both directions; the others changed in one direction only, so a supernova or another transient at the nucleus
  is not excluded for them, and 3 of those have the mid-infrared colour of an active nucleus. Because none varies in both
  directions, none is called a candidate active nucleus here: each is a varying nucleus whose nature (an active nucleus seen
  on one slope, or a transient within the aperture) is open, and none is a tidal disruption event claim.'
claim_type: candidate list
status: candidate
kind: varying galaxy nuclei (active nucleus or nuclear transient, not separated)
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
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers: []
summary_rows:
- label: Galaxies measured
  value: 108,111 in 2 fields
  dim: cosmos1049 59,145; pfac1084 48,966
- label: Listed
  value: 15 nuclei
  dim: 0 vary in both directions; 3 one-directional with the WISE colour of an active nucleus; 2 larger than the low-state
    flux (probable transients)
- label: Same rules on controls
  value: scrambled dates 0; same-night halves 0
  dim: against 47 in the real comparisons (16 with and 31 without a catalogue flag)
- label: Catalogued active nuclei recovered
  value: 16 of 4,310 (0.37%)
  dim: 'positive control; galaxies without a flag: 31 of 103,801 (0.030%)'
- label: Low-mass hosts
  value: 0 flagged
  dim: stellar mass below 10^9.5 solar masses, or M_AB fainter than -19.0 where only a photometric redshift exists (a luminosity
    proxy, not a mass)
- label: Detector tests
  value: 0 artefacts among the listed
  dim: brightest-pixel and detector-position test and latent-image test of every listed object; outcome per object in variable_nuclei.csv
viewer_data:
  export_pill: 15 variable galaxy nuclei without a catalogued active nucleus
  plot:
    mode: timeseries
    x_label: Days since 2026-10-01
    y_label: Nuclear flux relative to the object's mean (per cent)
    series:
    - label: pfac1084_5022 F087
      color: '#1d4ed8'
      style: line
      points:
      - - 13
        - 9.45
      - - 66
        - -9.45
    - label: pfac1084_481 F129
      color: '#0891b2'
      style: line
      points:
      - - 2
        - 3.64
      - - 6
        - 4.62
      - - 36
        - -5.37
      - - 61
        - -2.89
    - label: pfac1084_46902 F129
      color: '#16a34a'
      style: line
      points:
      - - 2
        - -4.29
      - - 6
        - -3.77
      - - 36
        - 4.21
      - - 61
        - 3.85
    - label: pfac1084_40899 F129
      color: '#d97706'
      style: line
      points:
      - - 2
        - -4.47
      - - 6
        - -4.66
      - - 36
        - 5.35
      - - 61
        - 3.79
    - label: pfac1084_38818 F129
      color: '#b91c1c'
      style: line
      points:
      - - 2
        - 128.06
      - - 6
        - 105.7
      - - 36
        - -94.67
      - - 61
        - -139.09
    - label: pfac1084_3911 F129
      color: '#7c3aed'
      style: line
      points:
      - - 2
        - 1.04
      - - 6
        - 3.23
      - - 36
        - 5.34
      - - 61
        - -9.61
    - label: pfac1084_1776 F129
      color: '#db2777'
      style: line
      points:
      - - 2
        - -7.34
      - - 6
        - -7.39
      - - 36
        - -1.39
      - - 61
        - 16.12
    - label: pfac1084_4417 F129
      color: '#475569'
      style: line
      points:
      - - 2
        - 2.21
      - - 6
        - 5.88
      - - 36
        - 10.15
      - - 61
        - -18.24
    - label: pfac1084_47643 F129
      color: '#65a30d'
      style: line
      points:
      - - 2
        - 10.55
      - - 6
        - 7.94
      - - 61
        - -18.5
    - label: pfac1084_13481 F129
      color: '#0d9488'
      style: line
      points:
      - - 2
        - -3.28
      - - 6
        - -3.07
      - - 61
        - 6.35
    - label: cosmos1049_93553 F158
      color: '#ea580c'
      style: line
      points:
      - - 23
        - -223.84
      - - 42
        - -133.12
      - - 68
        - 356.95
    - label: pfac1084_521 F129
      color: '#4f46e5'
      style: line
      points:
      - - 2
        - 2.67
      - - 6
        - 2.1
      - - 36
        - -1.39
      - - 61
        - -3.39
    legend_pos: bottom-left
reproduce:
  command: null
  files:
  - path: findings/code/roman-commissioning-variable-nuclei/variable_nuclei.csv
    label: 'The list: position, change, behaviour, host redshift and luminosity, catalogue checks, detector tests'
  - path: findings/code/roman-commissioning-variable-nuclei/light_curves.csv
    label: Calibrated 0.3-arcsec nuclear flux of every listed object on every date
  - path: findings/code/roman-commissioning-variable-nuclei/cutflow_and_controls.csv
    label: Counts at every rule for the real comparisons, the scrambled dates and the same-night halves
  - path: findings/code/roman-commissioning-variable-nuclei/known_active_nuclei_recovered.csv
    label: Catalogued active nuclei that pass the same rules (positive control)
  - path: findings/code/roman-commissioning-variable-nuclei/removed_by_rules_V5_V6.csv
    label: Objects removed because the transient search had classed them as transients or artefacts
  - path: findings/code/roman-commissioning-variable-nuclei/RULES_variable_nuclei_2026-12-12.txt
    label: Rules as written before any list existed, with dated changes
  - path: findings/code/roman-commissioning-variable-nuclei/04_diff.py
    label: code
  - path: findings/code/roman-commissioning-variable-nuclei/05_select.py
    label: code
  - path: findings/code/roman-commissioning-variable-nuclei/23_pixtest.py
    label: code
  - path: findings/code/roman-commissioning-variable-nuclei/25_latent.py
    label: code
  - path: findings/code/roman-commissioning-variable-nuclei/30_var_select.py
    label: code
  - path: findings/code/roman-commissioning-variable-nuclei/31_var_list.py
    label: code
  - path: findings/code/roman-commissioning-variable-nuclei/32_var_entry.py
    label: code
  - path: findings/code/roman-commissioning-variable-nuclei/pixshare.py
    label: code
  - path: findings/code/roman-commissioning-variable-nuclei/run_all.sh
    label: code
  - path: findings/code/roman-commissioning-variable-nuclei/tdelib.py
    label: code
  - path: findings/code/roman-commissioning-variable-nuclei/x01_external.py
    label: code
  - path: findings/code/roman-commissioning-variable-nuclei/x02_brokers.py
    label: code
  repo: null
  data_inputs: Roman WFI commissioning release, public bucket (L2 images by HTTP range, L4 catalogues); photometry of the
    entry roman-commissioning-tde-search-null
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049 ''RAPID CAR-198 Implementation''
    (Jencson, Jacob); 1084 ''CAR-917: PFAC Deep Field'' (Barclay, Thomas), titles and investigators as given in the file metadata;
    data processed and served by the Roman Science Operations Center at STScI (MAST)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1084
  release: First public commissioning release; bucket listing of 2026-12-11
  usage_rules: Public, non-proprietary data served from the STScI public bucket.
known_check:
  date: '2026-12-12'
  sources:
  - 'VizieR (CfA mirror) cone searches at every listed position: Milliquas v8, Chandra CSC 2.1, 4XMM-DR13, eRASS1, 2RXS, NVSS,
    FIRST, VLASS, RACS-mid, AllWISE, CatWISE2020, SDSS DR16, DESI DR1 redshifts, Legacy Surveys DR8 photometric redshifts,
    and in COSMOS the COSMOS2020, Chandra COSMOS Legacy, VLA-COSMOS 3 GHz and zCOSMOS tables; each with a wider cone at the
    same position as coverage control'
  - SIMBAD and NED cone searches (10 arcsec) at every listed position
  - 'Transient Name Server through the Fink mirror (not queried directly: it refuses scripted requests) and the ALeRCE brokers
    for the Rubin and ZTF streams, 3 arcsec, with a known object as control for each'
  - 'Skydex index (skydex commit: aa97817368e04fc9bb6e85a77446d53c5ead7490 2026-12-12T09:35:06Z): all positions within 30
    arcsec'
  result: 'No listed object is classified as an active nucleus or quasar in SIMBAD or NED within 2 arcsec (4 with any object
    there). Alert streams: no listed object has an alert in ALeRCE (Rubin, ZTF) within 3 arcsec, and none is in the TNS copy,
    except: cosmos1049_93553, ALeRCE LSST: 2 alert objects (170019716302635024 at 2.9 arcsec, 2 detection(s) on MJD 61088,
    class asteroid, 170046092880642221 at 1.9 arcsec, 1 detection(s) on MJD 61094, class bogus); these alerts predate the
    Roman dates by months and are classed as an asteroid and a bogus detection, not as variability of this nucleus. Skydex:
    the same object (within 1 arcsec) already appears in published entries for 4 of them: pfac1084_40899 in roman-commissioning-tde-search-null;
    pfac1084_46902 in roman-commissioning-tde-search-null; pfac1084_481 in roman-commissioning-tde-search-null; pfac1084_5022
    in roman-commissioning-tde-search-null; other entries have objects 18 to 30 arcsec away, unrelated. NOT CHECKED (the control
    cone returned no rows, so an empty answer means nothing): X-ray catalogues (one or more): not checked for 15 of 15; Milliquas:
    not checked for 7 of 15; radio catalogues (one or more): not checked for 15 of 15; spectroscopic catalogues (SDSS, DESI,
    zCOSMOS; one or more): not checked for 15 of 15. No public spectrum was found for any listed object; none was searched
    for beyond these catalogues.'
reported_to: not yet
---

## Evidence
- **What this is.** A by-product of the tidal-disruption search `roman-commissioning-tde-search-null`: the same nuclear photometry (0.3-arcsec aperture, zero points fitted per detector and exposure, noise from repeat exposures), searched for galaxy nuclei that vary, in the fields with three or more dates (cosmos1049: F062+F158; pfac1084: F087+F129). The rules were written to a dated file before any list was made (`RULES_variable_nuclei_2026-12-12.txt`); later changes, dated in that file with what had been seen, added description columns, fixed a text match in the artefact rule V6 and extended the detector tests to every listed object; no threshold was changed.
- **Rules.** A galaxy outside the bright-star masks; one comparison of two dates in one filter at 5 sigma or more that passes the quality cuts of the transient search (fractional change of 5 per cent or more, each date internally consistent, change concentrated like a point source, no change in displaced apertures); and a second, independent comparison at 3 sigma or more: the other filter with the same sign, or the same filter with at least three dates involved. Objects with an X-ray, Milliquas, radio or WISE-colour flag in the field-wide catalogues are not listed; they are counted as the positive control.
- **Real against control.**

| Field | Comparison | Galaxies measured | 5 sigma in one comparison | Confirmed | of which with a catalogue flag | without |
| --- | --- | --- | --- | --- | --- | --- |
| cosmos1049 | real | 59,145 | 30 | 16 | 12 | 4 |
| cosmos1049 | dates scrambled | 59,145 | 0 | 0 | 0 | 0 |
| cosmos1049 | same-night halves | 36,713 | 0 | 0 | 0 | 0 |
| pfac1084 | real | 48,966 | 60 | 31 | 4 | 27 |
| pfac1084 | dates scrambled | 48,966 | 0 | 0 | 0 | 0 |
| pfac1084 | same-night halves | 44,601 | 0 | 0 | 0 | 0 |

- **Positive control.** 16 of 4,310 galaxies with a catalogue flag pass the rules (0.37 per cent) against 31 of 103,801 without one (0.030 per cent), a ratio of 12. Per field: cosmos1049 0.33 against 0.007 per cent; pfac1084 0.58 against 0.056 per cent. The catalogues are far deeper in COSMOS than elsewhere, so outside COSMOS many true active nuclei have no flag; that is where most of the list comes from.
- **After the transient search's verdicts.** Of the 31 confirmed galaxies without a flag, 14 had been classed by the transient search as transients, known transients or artefacts and are removed (`removed_by_rules_V5_V6.csv`); 17 remain. Two of them are listed for completeness and not counted: the open nuclear transient of the parent entry (RA 264.71734, Dec +73.07223), and pfac1084_11692, which is a transient candidate in the entry roman-pfac-changing-sources-2026 of the project's general transient search (its object P1084_F04) and is covered there. That leaves 15.
- **Overlap with the parent entry.** 4 of the 15 listed objects (pfac1084_481, pfac1084_5022, pfac1084_40899, pfac1084_46902) are already rows of the object tables of `roman-commissioning-tde-search-null`, which makes no claim about them; they are listed here for their variability.
- **Detector tests of every listed object.** Brightest-pixel and detector-position test: change seen at every detector position of both dates (10); change seen at every detector position of both dates; more concentrated than a point source but below the artefact threshold (2); one detector position on a date; shape that of a point source (2); change seen at every detector position of both dates; shape not testable (unresolved core) (1). Latent images of saturated stars (the same detector pixel one and two exposures earlier, any filter): no source brighter than AB 18 for 14 objects; pfac1084_521: a source of AB 17.8 sat on the pixel two exposures earlier in 1 of 59 exposure pairs read; a latent of it would be about 6 nJy in that one exposure (1.2e-4 of its flux, times 0.19 two exposures later), against a change of -190 nJy in the date means, so it cannot make the change.

## Measured

| Object | RA | Dec | AB (0.4 arcsec) | Filter, change | Sigma | Amplitude | Behaviour | z (phot) | M_AB or log mass | W1-W2 | Detector positions |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cosmos1049_93553 | 149.98071 | +2.14842 | 24.0 | F158, +528 nJy | 5.9 | larger than the low state | brightening | - | - | - | 2 and 3 |
| pfac1084_481 | 264.17909 | +72.97153 | 22.3 | F129, -358 nJy | 11.2 | 11% | fading | 1.76 | M -22.4 | 0.88 +- 0.08 | 4 and 2 |
| pfac1084_521 | 264.28993 | +73.00188 | 22.5 | F129, -190 nJy | 5.8 | 6% | fading | - | - | 1.23 +- 0.12 | 3 and 3 |
| pfac1084_1776 | 263.98728 | +73.04507 | 24.3 | F129, +142 nJy | 6.5 | 25% | brightening | - | - | -0.33 +- 0.43 | 4 and 4 |
| pfac1084_3911 | 264.24409 | +73.12907 | 24.0 | F129, -120 nJy | 6.6 | 17% | fading | 1.17 | M -19.8 | - | 2 and 3 |
| pfac1084_4417 | 264.21730 | +73.13306 | 24.5 | F129, -120 nJy | 6.4 | 29% | fading | - | - | - | 3 and 2 |
| pfac1084_5022 | 264.37064 | +73.27950 | 21.3 | F087, -1058 nJy | 14.9 | 21% | fading | 1.48 | M -23.1 | 0.84 +- 0.05 | 3 and 4 |
| pfac1084_13481 | 264.75288 | +72.73211 | 23.2 | F129, +168 nJy | 5.9 | 10% | brightening | 0.61 | M -19.3 | 0.64 +- 0.21 | 2 and 2 |
| pfac1084_22231 | 263.70834 | +73.16186 | 22.8 | F087, -116 nJy | 5.7 | 13% | fading | - | - | 0.69 +- 0.22 | 3 and 3 |
| pfac1084_29183 | 263.10294 | +73.19024 | 24.2 | F129, +118 nJy | 5.2 | 19% | brightening | - | - | - | 1 and 3 |
| pfac1084_38818 | 263.93229 | +73.21326 | 24.5 | F129, -96 nJy | 6.7 | larger than the low state | fading | - | - | - | 1 and 4 |
| pfac1084_40899 | 264.49284 | +73.09905 | 23.1 | F129, +142 nJy | 7.4 | 10% | brightening | 0.98 | M -20.7 | - | 2 and 2 |
| pfac1084_45949 | 262.37721 | +73.06579 | 21.8 | F129, -342 nJy | 5.8 | 6% | fading | 1.77 | M -22.9 | 0.48 +- 0.13 | 2 and 2 |
| pfac1084_46902 | 262.63228 | +73.28363 | 21.6 | F129, +558 nJy | 8.6 | 9% | brightening | 0.90 | M -22.0 | -0.08 +- 0.20 | 2 and 1 |
| pfac1084_47643 | 262.46018 | +73.23707 | 24.4 | F129, -119 nJy | 6.4 | 36% | fading | - | - | - | 2 and 2 |
| pfac1084_9166 (parent entry) | 264.71734 | +73.07223 | 21.6 | F087, +1000 nJy | 16.3 | 26% | brightening | 0.69 | M -21.4 | -0.55 +- 0.25 | 2 and 3 |
| pfac1084_11692 (covered by roman-pfac-changing-sources-2026) | 264.70745 | +73.13758 | 23.4 | F129, +396 nJy | 15.9 | 35% | brightening | 0.41 | M -18.3, low | - | 4 and 2 |

Amplitude: the largest fractional change of the 0.3-arcsec nuclear flux between two dates. W1-W2: CatWISE2020, Vega, within 3 arcsec; 0.8 or more is the colour of an active nucleus (Stern et al. 2012). The field-wide flag used AllWISE, which is shallower, so 3 listed objects have that colour in CatWISE; they stay in the list and are marked. M_AB: in the reddest Roman filter at the photometric redshift (Legacy Surveys DR8, Duncan 2022); photometric redshifts of 22nd to 24th magnitude galaxies from ground-based imaging are uncertain.

## Inferred
- Nuclei that vary in both directions over weeks (0) behave as active nuclei do and not as a single supernova. Nuclei that only brightened or only faded (15) are either active nuclei caught on one slope or transients within the 0.3-arcsec aperture (about 2 kpc at z = 0.5); the data do not separate the two. 3 of them have the WISE colour of an active nucleus, which favours the first reading for those.
- No counted galaxy is flagged as a low-mass host (the one flagged, pfac1084_11692, is the object covered by roman-pfac-changing-sources-2026).

## Confidence
- That the listed nuclei changed: the controls give 0 and 0 objects against 47, and catalogued active nuclei pass 12 times more often than other galaxies. That each is an active nucleus: not established for any; no spectrum, and X-ray data exist only in COSMOS.

## Left out
- Compact objects (quasars and stars) were not eligible. Variability below 5 per cent of the nuclear flux is cut by the rules. Fields with two dates only (hltds1062, c1020, gap1089) cannot give an independent confirmation and were not used. nep1042 (F062 and F146, 10 and 15 dates) was measured with the same code, but the rules do not hold there: scrambled dates give 6 confirmed galaxies without a catalogue flag against 10 real (same-night halves 0), so its list is not given; the cause was not established (with 10 to 15 dates, scrambled pairs can also pair real variable nuclei), and the rules were not changed after seeing it.
- No listed object is classified as an active nucleus or quasar in SIMBAD or NED within 2 arcsec (4 with any object there). Alert streams: no listed object has an alert in ALeRCE (Rubin, ZTF) within 3 arcsec, and none is in the TNS copy, except: cosmos1049_93553, ALeRCE LSST: 2 alert objects (170019716302635024 at 2.9 arcsec, 2 detection(s) on MJD 61088, class asteroid, 170046092880642221 at 1.9 arcsec, 1 detection(s) on MJD 61094, class bogus); these alerts predate the Roman dates by months and are classed as an asteroid and a bogus detection, not as variability of this nucleus. Skydex: the same object (within 1 arcsec) already appears in published entries for 4 of them: pfac1084_40899 in roman-commissioning-tde-search-null; pfac1084_46902 in roman-commissioning-tde-search-null; pfac1084_481 in roman-commissioning-tde-search-null; pfac1084_5022 in roman-commissioning-tde-search-null; other entries have objects 18 to 30 arcsec away, unrelated. NOT CHECKED (the control cone returned no rows, so an empty answer means nothing): X-ray catalogues (one or more): not checked for 15 of 15; Milliquas: not checked for 7 of 15; radio catalogues (one or more): not checked for 15 of 15; spectroscopic catalogues (SDSS, DESI, zCOSMOS; one or more): not checked for 15 of 15. No public spectrum was found for any listed object; none was searched for beyond these catalogues.

## Open questions
- A spectrum of any listed nucleus (broad lines, or narrow-line ratios) would settle its nature; so would a further epoch for the one-directional objects (a supernova fades and does not return).

## Reproduce
Tables and code are attached; `run_all.sh` lists the commands in order. The photometry is that of the parent search.

## Corrections
None.
