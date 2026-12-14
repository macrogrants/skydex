---
id: roman-program-1054-bulge-eclipsing-binary-template-search
name: 'Roman program 1054 bulge eclipsing-binary template search in F146 night-2 light curves (pixel-vetted candidates and limits)'
short_description: '1054 F146 EB template search (1054 night 2 + night-1 aliases): 2 pixel-vetted unknown candidates'
claim: 'An eclipsing-binary template search was run on Roman program 1054 night-2 (2026-09-29/30) F146 light curves (108 units, 2738641 sample stars) with a frozen sliding-box trigger, a binned box prescreen and an exact two-eclipse (primary plus secondary at phase 0.5, with a 2P odd/even test) template, per-star 199-permutation scrambled false-alarm gates, and a night-1 alias-family test (141 aliases across the 13.5 d gap). Rules were frozen on 2026-12-13 before any template fit (Amendments A1-A4 in the rules file). Real trigger, A2, binned, exact-gate and scrambled/inverted control counts are in the tables. 537 candidate(s) pass all template gates including the scrambled FAP gate, 447 are unknown to the on-disk VSX/OGLE-OCVS/VIVACE catalogues at 1 arcsec and to the earlier muse_eclipse bulge BLS passer list at 2 arcsec, and 2 capped pixel-vetted finalist(s) pass Level-2 in-eclipse/out-of-eclipse pixel checks (listed in the UNKNOWN-OBJECTS table with periods and depths). No candidate is claimed as a confirmed eclipsing binary beyond these gates, and no detached/contact subclass is claimed.'
claim_type: candidate list
batch_count: 2
status: candidate
kind: bulge-eclipsing-binary-template-search
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-program-1054-bulge-eclipsing-binary-template-search/stage_counts.webp
  figure_caption: 'Stage counts from sample stars through trigger, A2 repeat prescreen, binned prescreen, exact EB-template gates, scrambled-FAP gate, catalogue exclusion and pixel PASS.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1054 (Galactic bulge), F146 night 2 2026-09-29/30 (primary) and night 1 2026-09-15/16 (alias-family diagnostic)
- On-disk catalogues read-only: work/bulge2/known_variables.csv (VSX, OGLE-OCVS, VIVACE); muse_eclipse bulge BLS passer list and muse_bulgevarnew candidate list flagged per candidate
summary_rows:
- label: 'sample stars searched (night 2)'
  value: '2738641'
  dim: '108 units, clean_f sample (lcproc cuts); trigger and A2 counts in tables'
- label: 'pass all template gates incl FAP'
  value: '537'
  dim: 'exact primary SNR>=10, depth>=0.10, events, drop-best, sine and centroid guards, p_scr<=0.01'
- label: 'unknown candidates'
  value: '447'
  dim: 'no known_variables row within 1 arcsec and no muse_eclipse bulge passer within 2 arcsec'
- label: 'pixel PASS headline candidates'
  value: '2'
  dim: 'cap 12 finalists; in/out Level-2 pixel depth, centroid, single-pixel, saturation-proxy and latent checks'
- label: 'cuts frozen'
  value: '2026-12-13'
  dim: 'before any EB-template fit; Amendments A1 (trigger mechanics), A2 (exact scan range, timing), A3 (binned guard, seeds, secondary-offset bugfix), A4 (night-1 unusable-unit flag)'
reproduce:
  command: sh findings/code/roman-program-1054-bulge-eclipsing-binary-template-search/run_all.sh
  files:
  - path: findings/code/roman-program-1054-bulge-eclipsing-binary-template-search/tables.txt
    label: 'Concatenated result tables: stage summaries, headline and failure tables, pixel results, cones log, injections'
  - path: findings/code/roman-program-1054-bulge-eclipsing-binary-template-search/run_all.sh
    label: 'Gated chain (1 worker, load<40): gated per-unit search, night-1 aliases, exclusion, injections, pixel, cones, figures, entry'
  - path: findings/code/roman-program-1054-bulge-eclipsing-binary-template-search/01_search.py
    label: 'Frozen trigger, binned prescreen, exact EB template, gates 1-8, per-star scrambled FAP (per-unit parts)'
  - path: findings/code/roman-program-1054-bulge-eclipsing-binary-template-search/02_n1alias.py
    label: 'Night-1 alias-family test (141 aliases, 50-permutation scramble control)'
  - path: findings/code/roman-program-1054-bulge-eclipsing-binary-template-search/03_exclude.py
    label: 'On-disk VSX/OGLE-OCVS/VIVACE exclusion, muse_eclipse and bulgevarnew overlap flags'
  - path: findings/code/roman-program-1054-bulge-eclipsing-binary-template-search/03b_inject.py
    label: 'EB box injections (36 cells, 720 stars) through trigger+binned+exact gates'
  - path: findings/code/roman-program-1054-bulge-eclipsing-binary-template-search/04_pixel.py
    label: 'Level-2 in/out-of-eclipse pixel vetting (cap 12) with saturation-proxy and latent predecessor checks'
  - path: findings/code/roman-program-1054-bulge-eclipsing-binary-template-search/05_cones.py
    label: 'Fresh VSX/SIMBAD/GaiaDR4 (incl vari_eclipsing_binary)/OGLE-probe/Skydex disposition cones with controls'
  - path: findings/code/roman-program-1054-bulge-eclipsing-binary-template-search/05b_vsx_retry.py
    label: 'VSX control retry with alternate TAP syntaxes (optional; updates cones.csv only if a control passes)'
  - path: findings/code/roman-program-1054-bulge-eclipsing-binary-template-search/06_figs.py
    label: 'Stage-count, folded light-curve and in/out stamp figures'
  - path: findings/code/roman-program-1054-bulge-eclipsing-binary-template-search/07_entry.py
    label: 'This entry generator'
  - path: findings/code/roman-program-1054-bulge-eclipsing-binary-template-search/eblib.py
    label: 'Detrending import (read-only code/bulge), trigger, binned and exact template machinery'
  - path: findings/code/roman-program-1054-bulge-eclipsing-binary-template-search/calcut.py
    label: 'Level-2 cutout range-request reader (copied from earlier bulge pixel work)'
  - path: findings/code/roman-program-1054-bulge-eclipsing-binary-template-search/occ_common.py
    label: 'Range-request helpers'
  data_inputs: Roman program 1054 F146 night-1/night-2 light-curve matrices of the earlier bulge searches (read-only) detrended with prior bulge code read-only; on-disk VSX/OGLE-OCVS/VIVACE tables for exclusion; public Level-2 cal images by range request for pixel vetting; fresh read-only TAP cones 2026-12-13 (see body)
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope, program 1054 (public commissioning release)'
reported_to: not yet
---
# Roman program 1054 bulge eclipsing-binary template search

## Headline UNKNOWN-OBJECTS table

Overlap note (material): headline candidate 1 (f0_n2_wfi05 star 28124) coincides at 0.0 arcsec with a muse_bulgevarnew candidate (1-harmonic period 4.53 h, unknown there) that FAILED that search pixel vetting at its catalogue maximum/minimum epochs. Our EB-template fit for the same star gives a different period (P_claim 0.0696 d, EB2) and passes our in-eclipse/out-of-eclipse pixel test; the two period measurements disagree and the disagreement is unresolved here. Candidate 2 has no bulgevarnew candidate within 37 arcsec. Per-candidate bvnew_overlap and eclipse_overlap flags are in tables.txt.

Pixel-PASS EB-template candidates absent from the on-disk catalogues and from the earlier muse_eclipse bulge BLS passer list (rules frozen 2026-12-13). P_claim is the claimed template period (2P for EB2, where the secondary eclipse is distinct); P_best is the single-box best period before the 2P test. Depths are fractional primary (and secondary, where fitted) depths from the exact template. EB-template candidate means the frozen gates passed; it is not a confirmed eclipsing binary and no detached/contact subclass is claimed.

| # | unit star | RA deg | Dec deg | mag | tier | P_claim d | P_best d | primary depth | secondary depth | class | exact SNR | p_scr | night-1 alias | nearest known (sep) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | f0_n2_wfi05 28124 | 266.788091 | -29.196130 | 20.09 | CLEAN | 0.06964 | 0.03482 | 0.321 | 0.197 | EB2 | 57.1 | 0.005 | N1_NOMATCH | Gaia DR3 4057278690574891648 (VSX, 23.41 arcsec) |
| 2 | f1_n2_wfi10 29673 | 267.361206 | -30.052340 | 18.99 | CLEAN | 0.06109 | 0.03055 | 0.176 | 0.127 | EB2 | 55.0 | 0.005 | N1_NOMATCH | OGLE-BLG-LPV-052649 (VSX, 9.62 arcsec) |

## What was searched

Program 1054 F146 night 2 (2026-09-29/30): 108 field-detector units, 35 good exposures each over about 5.0 h. Sample, detrending, masked-core cleaning and errors reuse the earlier bulge products read-only (code/bulge lcproc, 04_search.prepare, 04b_varindex.clean_f; varindex-style per-star sigma). Night 1 (2026-09-15/16, 10 exposures per unit) is used only for the alias-family test: for each night-2 candidate, frequencies f_best + k/Dt (k=-70..70, Dt the about 13.5 d centre gap) are folded on the position-matched night-1 star, because the night-2 period uncertainty spans many alias cycles across the gap. The best alias, its depth/SNR and a 50-permutation scramble p-value are recorded per candidate; night-1 coverage is partial (many stars have no night-1 counterpart within 0.5 arcsec, recorded N1_NOMATCH).

## Novelty and dedup (bulgevarnew, muse_eclipse)

- muse_bulgevarnew is a general-variable census: 1-harmonic and 2-harmonic Fourier refits (periods 0.25-12 h). Its rules state BLS is out of scope there and no eclipsing subclass is claimed. It contains no box/EB template search, so the EB-specific gates here are not a duplicate of its funnel. Overlap with its candidate list (2 arcsec) is flagged per candidate in tables.txt.
- muse_eclipse (complete, limits draft) ran a single-box BLS on bulge night 2 (P 0.03-0.21 d): 58 real passers against 98 scrambled and 20 inverted, 0 bulge pixel passes among 50 vetted, VSX not checked (control timeout), no Gaia DR4, and night 1 excluded entirely. This search is incremental to that work, stated plainly: (a) a two-eclipse template (primary plus secondary at phase 0.5 and a 2P odd/even resolution, EB1/EB2 classes) instead of single-box only; (b) the night-1 alias-family test; (c) fresh per-finalist OGLE/VSX/SIMBAD/Gaia-DR4 cones; (d) pixel vetting capped on EB-template survivors in the bulge. Any candidate within 2 arcsec of a muse_eclipse bulge passer is flagged prior-search-known and excluded from the headline UNKNOWN table (listed in tables.txt), so nothing here re-claims its passers.
- muse_occulters (single dips, PR714) and the exoplanet BLS searches (target populations, different gates) are different observables/populations and are not duplicated.

## Frozen gates (2026-12-13T22:31Z, before any template fit in this task)

Trigger (sliding boxes W=1,2,3 exposures, weighted local out-of-eclipse): best S_box>=8.5 and depth>=0.08; A2 requires at least 2 distinct windows with S>=4.5. Binned prescreen (50 phase bins, widths 2/3/6/10 bins, P 0.03-0.21 d, df=0.01/T_span): SNR>=8, depth>=0.08 to exact refit. Exact template: local period scan, duties 0.03/0.06/0.12/0.20, primary box plus secondary box at phase 0.5. Candidate gates (all): primary SNR>=10; depth>=0.10; at least 3 in-primary points and at least 2 primary events with a z<=-3 point; drop-best-event SNR>=7; median in-primary z<=-1.5 and duty<=0.30; odd/even agreement within 3 sigma and ratio in [0.5,2] (or EB2 at 2P with a distinct secondary depth>=0.05 at >=3 sigma); out-of-eclipse binned range <0.5xdepth (not a sine wave); centroid shift <3 sigma; per-star scrambled FAP p<=0.01 from 199 permutations on a coarse 200-frequency grid. Saturation tiers: mag>=17.5 CLEAN, mag<17.5 SATRISK (headline only with pixel PASS including no saturated-proxy pixel in the central 7x7). Amendments: A1 weighted trigger out-mean (mechanics, before any trigger run); A2 exact scan +-1% (timing, after one pilot unit; binned peak accuracy argument in the rules); A3 binned overflow guard, deterministic crc32 seeds, and a secondary-window offset bugfix in the exact scan (all before the full run); A4 night-1 unusable-unit flag for units with zero good exposures (diagnostic only, after the first alias run; pixel selection verified unchanged).

## Real versus controls

```
units=108 sample_stars=2738641
trigger real=80540 inverted=67996 scrambled1=89834
A2 real=63759 inverted=55113 scrambled1=64626
binned pass=53989 gates18=5838 pass_all(+FAP)=537
pass_all rows=537 EB1=156 EB2=381
 tier CLEAN n=361
 tier SATRISK n=176
candidates=537
 N1_NOMATCH: 410
 N1_INCONSISTENT: 98
 N1_UNUSABLE: 24
 N1_ALIAS_WEAK: 4
 N1_ALIAS_CONSISTENT: 1
candidates=537 known(<1as)=89 eclipse_overlap(<2as)=1 unknown=447
 tier CLEAN: n=361 unknown=313
 tier SATRISK: n=176 unknown=134
 n1 N1_ALIAS_CONSISTENT: n=1 unknown=1
 n1 N1_ALIAS_WEAK: n=4 unknown=4
 n1 N1_INCONSISTENT: n=98 unknown=84
 n1 N1_NOMATCH: n=410 unknown=341
 n1 N1_UNUSABLE: n=24 unknown=17
P=0.06 dp=0.15 duty=0.06 ds/dp=0.0 rec=0/21 harm=2
P=0.06 dp=0.15 duty=0.06 ds/dp=0.5 rec=2/21 harm=2
P=0.06 dp=0.15 duty=0.15 ds/dp=0.0 rec=0/21 harm=6
P=0.06 dp=0.15 duty=0.15 ds/dp=0.5 rec=0/21 harm=2
P=0.06 dp=0.3 duty=0.06 ds/dp=0.0 rec=0/21 harm=2
P=0.06 dp=0.3 duty=0.06 ds/dp=0.5 rec=2/21 harm=2
P=0.06 dp=0.3 duty=0.15 ds/dp=0.0 rec=0/21 harm=5
P=0.06 dp=0.3 duty=0.15 ds/dp=0.5 rec=2/21 harm=2
P=0.06 dp=0.5 duty=0.06 ds/dp=0.0 rec=0/21 harm=6
P=0.06 dp=0.5 duty=0.06 ds/dp=0.5 rec=2/21 harm=1
P=0.06 dp=0.5 duty=0.15 ds/dp=0.0 rec=0/21 harm=3
P=0.06 dp=0.5 duty=0.15 ds/dp=0.5 rec=4/21 harm=4
P=0.12 dp=0.15 duty=0.06 ds/dp=0.0 rec=0/21 harm=0
P=0.12 dp=0.15 duty=0.06 ds/dp=0.5 rec=1/21 harm=2
P=0.12 dp=0.15 duty=0.15 ds/dp=0.0 rec=1/21 harm=0
P=0.12 dp=0.15 duty=0.15 ds/dp=0.5 rec=0/21 harm=0
P=0.12 dp=0.3 duty=0.06 ds/dp=0.0 rec=0/21 harm=0
P=0.12 dp=0.3 duty=0.06 ds/dp=0.5 rec=6/21 harm=0
P=0.12 dp=0.3 duty=0.15 ds/dp=0.0 rec=0/21 harm=1
P=0.12 dp=0.3 duty=0.15 ds/dp=0.5 rec=2/21 harm=0
P=0.12 dp=0.5 duty=0.06 ds/dp=0.0 rec=0/21 harm=0
P=0.12 dp=0.5 duty=0.06 ds/dp=0.5 rec=3/21 harm=0
P=0.12 dp=0.5 duty=0.15 ds/dp=0.0 rec=0/21 harm=0
P=0.12 dp=0.5 duty=0.15 ds/dp=0.5 rec=0/21 harm=0
P=0.18 dp=0.15 duty=0.06 ds/dp=0.0 rec=0/18 harm=0
P=0.18 dp=0.15 duty=0.06 ds/dp=0.5 rec=1/18 harm=1
P=0.18 dp=0.15 duty=0.15 ds/dp=0.0 rec=0/18 harm=2
P=0.18 dp=0.15 duty=0.15 ds/dp=0.5 rec=2/18 harm=1
P=0.18 dp=0.3 duty=0.06 ds/dp=0.0 rec=0/18 harm=3
P=0.18 dp=0.3 duty=0.06 ds/dp=0.5 rec=1/18 harm=0
P=0.18 dp=0.3 duty=0.15 ds/dp=0.0 rec=0/18 harm=3
P=0.18 dp=0.3 duty=0.15 ds/dp=0.5 rec=1/18 harm=0
P=0.18 dp=0.5 duty=0.06 ds/dp=0.0 rec=0/18 harm=1
P=0.18 dp=0.5 duty=0.06 ds/dp=0.5 rec=3/18 harm=3
P=0.18 dp=0.5 duty=0.15 ds/dp=0.0 rec=0/18 harm=0
P=0.18 dp=0.5 duty=0.15 ds/dp=0.5 rec=1/18 harm=1
P_in=0.06 overall rec=12/252 harm=37
P_in=0.12 overall rec=13/252 harm=3
P_in=0.18 overall rec=9/216 harm=15
```

Trigger-stage controls are one inverted (-flux) run and one per-star scrambled realization per unit through the identical trigger/A2. Template-stage control is the per-star 199-permutation FAP gate above. Known-object positive control is via the on-disk exclusion (candidates matching known variables are counted in summary03; their periods/depths are in tables.txt) rather than a separate recovery run.
Pixel vetting (cap 12; frozen selection: night-1 alias-consistent first, CLEAN first, exact SNR descending, at most 2 per unit) uses Level-2 cutouts at the deepest in-primary exposure and the nearest out-of-eclipse exposure(s): PASS requires peak within 3 px and aperture(r=4 px)/catalogue aper04 in [0.5,1.6] at both phases, pixel depth between 0.5x and 2.0x the catalogue depth, deficit centroid within 1.5 px, largest single-pixel deficit <60% of the summed deficit, no saturated-proxy pixel (data >=900 DN/s) in the central 7x7 at out-of-eclipse, and the preceding-exposure latent test passed (same-pixel 3x3 mag<17 flags suspect). Pixel-selected failures:

| unit star | RA | Dec | mag | tier | P_claim d | night-1 | pixel fail reasons |
|---|---|---|---|---|---|---|---|
| f0_n2_wfi17 17354 | 266.305696 | -28.966686 | 18.70 | CLEAN | 0.14613 | N1_ALIAS_CONSISTENT | in_ratio;in_peak;pix_depth |
| f0_n2_wfi11 6544 | 266.528438 | -28.978642 | 17.91 | CLEAN | 0.21366 | N1_INCONSISTENT | in_ratio;out1_ratio;pix_depth;centroid;satproxy_out |
| f0_n2_wfi10 65425 | 266.459627 | -29.189488 | 20.15 | CLEAN | 0.30979 | N1_NOMATCH | in_ratio;out1_ratio;pix_depth;centroid |
| f3_n2_wfi16 13092 | 267.618897 | -29.353932 | 17.56 | CLEAN | 0.18208 | N1_UNUSABLE | in_ratio;out1_ratio;pix_depth;centroid;satproxy_out |
| f2_n2_wfi16 8764 | 267.292043 | -29.624416 | 18.61 | CLEAN | 0.06227 | N1_NOMATCH | in_ratio;centroid |
| f0_n2_wfi02 27216 | 266.668974 | -29.040518 | 19.38 | CLEAN | 0.30979 | N1_NOMATCH | pix_depth;centroid |
| f2_n2_wfi13 24990 | 267.495996 | -29.675915 | 18.63 | CLEAN | 0.06227 | N1_NOMATCH | in_ratio;out1_ratio;pix_depth;centroid |
| f3_n2_wfi17 6029 | 267.591661 | -29.152029 | 17.63 | CLEAN | 0.19353 | N1_UNUSABLE | pix_depth;centroid;satproxy_out |
| f0_n2_wfi15 58670 | 266.459852 | -28.787405 | 20.51 | CLEAN | 0.34906 | N1_NOMATCH | in_ratio;out1_ratio;pix_depth;centroid |
| f5_n2_wfi10 9948 | 268.293095 | -28.640904 | 17.55 | CLEAN | 0.19652 | N1_NOMATCH | centroid;satproxy_out |

## Fresh disposition cones (2026-12-13)

Per service, a must-return control was run first (OGLE-BLG-ECL-172899 cone for VSX, Algol for SIMBAD, the same bulge EB position for the Gaia DR4 source cone); a service whose control failed is recorded NOT CHECKED per candidate below and in the cones log. VSX via VizieR TAP (type and period recorded), SIMBAD via the Harvard mirror TAP, Gaia DR4 via ESA TAP (gaiadr4.gaia_source cone, then gaiadr4.vari_eclipsing_binary and the DR4 vari classifier/summary tables by source_id for the nearest source; the vari tables are source_id-keyed), OGLE via a VizieR TAP schema probe plus the on-disk OGLE-OCVS exclusion already applied, and the Skydex index at 10 arcsec. Cones queried at 5 arcsec radius with separations recorded (2 arcsec is the primary-match flag in the tables). Per-candidate results:

- f0_n2_wfi17 17354 (pixel_pass=False): SIMBAD: [PDT2018] G359.929+00.058 sep=1.5 otype=smm VSX: NOT CHECKED (VSX control failed) GaiaDR4: nearest sid=4057485982841512832 sep=0.06 as; vari containing sid: {'gaiadr4.vari_eclipsing_binary': [], 'gaiadr4.vari_classifier_result': [4057485982841512832, 4057485982841512832], 'gaiadr4.vari_summary': [4057485982841512832]} OGLE: NOT CHECKED (no queryable OGLE EB table confirmed; on-disk OGLE-OCVS exclusion applied)
- f0_n2_wfi11 6544 (pixel_pass=False): SIMBAD: CXOGC J174607.1-285843 sep=4.7 otype=X VSX: NOT CHECKED (VSX control failed) GaiaDR4: no gaiadr4.gaia_source within 5 arcsec OGLE: NOT CHECKED (no queryable OGLE EB table confirmed; on-disk OGLE-OCVS exclusion applied)
- f0_n2_wfi10 65425 (pixel_pass=False): SIMBAD: none within 5 arcsec VSX: NOT CHECKED (VSX control failed) GaiaDR4: no gaiadr4.gaia_source within 5 arcsec OGLE: NOT CHECKED (no queryable OGLE EB table confirmed; on-disk OGLE-OCVS exclusion applied)
- f3_n2_wfi16 13092 (pixel_pass=False): SIMBAD: none within 5 arcsec VSX: NOT CHECKED (VSX control failed) GaiaDR4: nearest sid=4057229002082988928 sep=3.17 as; vari containing sid: {'gaiadr4.vari_eclipsing_binary': [], 'gaiadr4.vari_classifier_result': [], 'gaiadr4.vari_summary': []} OGLE: NOT CHECKED (no queryable OGLE EB table confirmed; on-disk OGLE-OCVS exclusion applied)
- f2_n2_wfi16 8764 (pixel_pass=False): SIMBAD: none within 5 arcsec VSX: NOT CHECKED (VSX control failed) GaiaDR4: nearest sid=4057195299453929088 sep=2.64 as; vari containing sid: {'gaiadr4.vari_eclipsing_binary': [], 'gaiadr4.vari_classifier_result': [], 'gaiadr4.vari_summary': []} OGLE: NOT CHECKED (no queryable OGLE EB table confirmed; on-disk OGLE-OCVS exclusion applied)
- f0_n2_wfi02 27216 (pixel_pass=False): SIMBAD: none within 5 arcsec VSX: NOT CHECKED (VSX control failed) GaiaDR4: no gaiadr4.gaia_source within 5 arcsec OGLE: NOT CHECKED (no queryable OGLE EB table confirmed; on-disk OGLE-OCVS exclusion applied)
- f2_n2_wfi13 24990 (pixel_pass=False): SIMBAD: 2MASS J17495920-2940373 sep=4.7 otype=LP? VSX: NOT CHECKED (VSX control failed) GaiaDR4: nearest sid=4057191897837985408 sep=1.85 as; vari containing sid: {'gaiadr4.vari_eclipsing_binary': [], 'gaiadr4.vari_classifier_result': [4057191897837985408], 'gaiadr4.vari_summary': [4057191897837985408]} OGLE: NOT CHECKED (no queryable OGLE EB table confirmed; on-disk OGLE-OCVS exclusion applied)
- f3_n2_wfi17 6029 (pixel_pass=False): SIMBAD: none within 5 arcsec VSX: NOT CHECKED (VSX control failed) GaiaDR4: nearest sid=4057245292883818240 sep=3.40 as; vari containing sid: {'gaiadr4.vari_eclipsing_binary': [], 'gaiadr4.vari_classifier_result': [], 'gaiadr4.vari_summary': []} OGLE: NOT CHECKED (no queryable OGLE EB table confirmed; on-disk OGLE-OCVS exclusion applied)
- f0_n2_wfi05 28124 (pixel_pass=True): SIMBAD: none within 5 arcsec VSX: NOT CHECKED (VSX control failed) GaiaDR4: nearest sid=4057278686244980352 sep=3.20 as; vari containing sid: {'gaiadr4.vari_eclipsing_binary': [], 'gaiadr4.vari_classifier_result': [4057278686244980352], 'gaiadr4.vari_summary': [4057278686244980352]} OGLE: NOT CHECKED (no queryable OGLE EB table confirmed; on-disk OGLE-OCVS exclusion applied)
- f0_n2_wfi15 58670 (pixel_pass=False): SIMBAD: 2MASS J17455069-2847133 sep=4.5 otype=LP* VSX: NOT CHECKED (VSX control failed) GaiaDR4: no gaiadr4.gaia_source within 5 arcsec OGLE: NOT CHECKED (no queryable OGLE EB table confirmed; on-disk OGLE-OCVS exclusion applied)
- f1_n2_wfi10 29673 (pixel_pass=True): SIMBAD: none within 5 arcsec VSX: NOT CHECKED (VSX control failed) GaiaDR4: nearest sid=4056425606996671616 sep=3.14 as; vari containing sid: {'gaiadr4.vari_eclipsing_binary': [], 'gaiadr4.vari_classifier_result': [4056425606996671616], 'gaiadr4.vari_summary': [4056425606996671616]} OGLE: NOT CHECKED (no queryable OGLE EB table confirmed; on-disk OGLE-OCVS exclusion applied)
- f5_n2_wfi10 9948 (pixel_pass=False): SIMBAD: none within 5 arcsec VSX: NOT CHECKED (VSX control failed) GaiaDR4: nearest sid=4057370637295418752 sep=0.11 as; vari containing sid: {'gaiadr4.vari_eclipsing_binary': [], 'gaiadr4.vari_classifier_result': [], 'gaiadr4.vari_summary': []} OGLE: NOT CHECKED (no queryable OGLE EB table confirmed; on-disk OGLE-OCVS exclusion applied)

## Limits and not checked

- Periods above 0.21 d (one night-2 span) are out of the periodic headline scope: a single eclipse per night separated by about 13.5 d admits a dense alias family, so two-night event pairs are counted only as the single-event trigger class and never claimed as periodic. The night-1 test therefore confirms or weakens a night-2 period only within its alias family; it does not produce a unique 13.5 d ephemeris.
- The binned prescreen and the duty grid (0.03-0.20) lose very narrow or very long eclipses; injection recovery fractions (tables) bound this loss for the injected grid. Contact systems with continuous variation fail the not-a-sine gate by design (they are the harmonic-search territory of muse_bulgevarnew).
- Aperture confirmation at catalogue level is replaced here by the centroid guard plus the pixel stage (stated limitation in the rules); blends with nn_distance <0.4 arcsec are flagged in tables.txt and a pixel PASS does not exclude a sub-pixel blend.
- Night-1 flags are diagnostics, not gates: night 1 has 10 exposures over about 1.35 h with trailed first exposures removed, and partial footprint coverage (N1_NOMATCH is a coverage statement).
- Any service whose control or query failed on 2026-12-13 is NOT CHECKED with the reason in tables.txt/cones log; the on-disk OGLE-OCVS/VSX/VIVACE exclusion was still applied to every candidate. Nothing was submitted to any catalogue or index.

## Artefacts in this folder

- findings/assets/roman-program-1054-bulge-eclipsing-binary-template-search/stage_counts.webp
- findings/assets/roman-program-1054-bulge-eclipsing-binary-template-search/finalist_lightcurves.webp
- findings/assets/roman-program-1054-bulge-eclipsing-binary-template-search/finalist_stamps.webp
- findings/code/roman-program-1054-bulge-eclipsing-binary-template-search/tables.txt
