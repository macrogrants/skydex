---
id: gaia-dr4-kepler-tile-pm-stream-search-limits
name: 'Kepler tile: Gaia DR4 linear proper-motion stream search and its limits'
short_description: 'Gaia DR4 linear PM-stream search in Kepler tile: no stream passes frozen gates'
claim: 'A frozen search for linear proper-motion streams in the Gaia DR4 Kepler-tile bulk (6,145,345 sample stars from 314 cached cones, G<=20.0, PM S/N>=8, per-axis PM error<=1 mas/yr) finds no new stream passing its pre-set gates and vetting. Strips of length 2 and 4 deg and width 0.2 and 0.4 deg at 12 angles were scored in 4 mas/yr PM bins against adjacent sidebands in the same PM bin (density-matched local background). The real global maximum S=88.8 exceeds the PM-shuffled control maxima (per-realisation maxima 68.4/68.2/67.3/67.1/68.0; global control max 68.4), driven by peaks on the known open cluster NGC 6791 (positive-control maximum S=81.0 at its SIMBAD position); 5 of 100 member-checked suppressed peaks pass the strip gates before vetting, and all of them fail vetting (the frozen Roman gate is not met, the southern peaks are identified with NGC 6791, and the eastern peak''s PM-box excess matches its total-star density excess). Synthetic streams injected into a shuffled catalogue are recovered as follows: 30 injected members: 2/4 recovered; 60 injected members: 2/4 recovered; 120 injected members: 3/4 recovered. No stream claim is made beyond these gates. The strongest real peak (rank 1, RA 289.4547, Dec +37.7793, L=2.0 deg, W=0.4 deg, angle 0 deg, S=88.8, N=8591, mu=3408.5, PM centre 0/-2 mas/yr) fails: g_midthird.'
claim_type: null-result
status: candidate
kind: gaia-dr4-kepler-pm-stream-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-14'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/gaia-dr4-kepler-tile-pm-stream-search-limits/fig1_sky_map.png
    label: 'Kepler tile Gaia DR4 sample density (tangent plane) with the top PM-stream strip peaks overlaid; white circled points are members of the top-3 peaks; red strips have S>=8'
  - src: findings/assets/gaia-dr4-kepler-tile-pm-stream-search-limits/fig2_real_vs_controls.png
    label: 'Maximum strip score per configuration: real (black) against five PM-shuffled controls with identical search; dashed red line is the frozen candidate gate S=8'
  - src: findings/assets/gaia-dr4-kepler-tile-pm-stream-search-limits/fig3_pmplane_injections.png
    label: 'Left: top-peak members (red) in the proper-motion plane against the bulk sample density, red box = search PM bin. Right: synthetic-stream recovery fraction versus injected members'
  crosshair: false
  fov_arcsec: 240
  survey: auto
  blink_surveys: []
  scale_label: 'tangent-plane degrees about tile centre RA 290.434 Dec +44.379; see attached tables for strip parameters'
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1087 Kepler-tile PM stream search limits gaia-dr4-kepler-tile-pm-stream-search-limits
- Gaia DR4 (gaiadr4.gaia_source, ESA TAP)
summary_rows:
- label: 'Sample (Gaia DR4 cached cones, read-only)'
  value: '6,145,345 stars after frozen cuts from 314 cone files (13,851,828 raw cone rows, 0 cones at the 50,000-row cap in the cached files); tile centre RA 290.434 Dec +44.379'
  dim: 'cuts: 12<=G<=20.0, per-axis PM error<=1.0 mas/yr, PM S/N>=8, mu>=2 mas/yr, ruwe<=1.4; deduped by source_id; canaries: live ESA TAP canaries attempted with back-off in audit.json (FAILED live (ESA Temporarily unavailable, Amendment A2; predecessor canaries used, live canary NOT CHECKED)); cone-45 COUNT spot-check NOT CHECKED (TAP down, Amendment A2); predecessor canaries for this cache on disk passed (kepxp4 verdict PASS, kepgaia4new Sirius PASS)'
- label: 'Real vs PM-shuffled controls (identical search)'
  value: 'real global max S=88.8; control maxima 68.4/68.2/67.3/67.1/68.0 (global 68.4)'
  dim: 'controls permute PM pairs within 1x1 deg strata, positions and density preserved exactly; per-window background is the mean of the two adjacent sideband strips in the same PM bin'
- label: 'Peaks and frozen gates'
  value: '3061 suppressed peaks; 100 with S>=6.5 member-checked; 5 pass all strip gates; 0 claimed after Roman/catalogue vetting'
  dim: 'gates frozen before ranking: S>=8, N>=30, excess>=25, N/mu>=1.35, S above all controls, span>=0.65L, largest gap<=0.40L, middle-third>=0.18, PM MAD scatter<=2.5 mas/yr per axis, elongation>=3; see tables.txt for per-peak pass/fail'
- label: 'Injections (into PM-shuffled catalogue, L=3 deg)'
  value: '30 injected members: 2/4 recovered; 60 injected members: 2/4 recovered; 120 injected members: 3/4 recovered'
  dim: '12 simultaneous synthetic streams (cross-track sigma 0.06 deg, PM sigma 1.2 mas/yr per axis); recovery requires S>=8 within 0.2 deg perpendicular, 20 deg in angle and 3 mas/yr in PM centre'
- label: 'Known-cluster positive controls'
  value: 'NGC6791 max S near centre 81.0; NGC6811 max S near centre 8.1; NGC6819 max S near centre 28.1'
  dim: 'compact clusters are pipeline-sensitivity checks only; expected to fail stream span/elongation gates'
- label: 'Roman cross-check and catalogue checks'
  value: 'Roman cross-checks: peak 2 roman_frac 0.00 (shifted 0.00, 1 matches of 7198 checkable); peak 4 roman_frac 0.00 (shifted 0.00, 1 matches of 6954 checkable); peak 6 roman_frac 0.00 (shifted 0.00, 0 matches of 4847 checkable); peak 7 roman_frac 0.00 (shifted 0.00, 0 matches of 8661 checkable); peak 8 roman_frac 0.00 (shifted 0.00, 0 matches of 27758 checkable) Same-window vetting: peak 2 real S=81.0 vs same-window shuffle S max 37.9 (total-star density ratio strip/sidebands 1.32; 4 Roman-sample sources in strip); peak 4 real S=72.0 vs same-window shuffle S max 25.7 (total-star density ratio strip/sidebands 1.17; 4 Roman-sample sources in strip); peak 6 real S=70.5 vs same-window shuffle S max 17.2 (total-star density ratio strip/sidebands 1.19; 4 Roman-sample sources in strip); peak 7 real S=69.8 vs same-window shuffle S max 33.7 (total-star density ratio strip/sidebands 1.29; 5 Roman-sample sources in strip); peak 8 real S=69.2 vs same-window shuffle S max 68.4 (total-star density ratio strip/sidebands 1.40; 0 Roman-sample sources in strip). A peak whose same-window shuffle score reaches its real score has no demonstrated PM-position correlation at that window and is refuted as a stream in vetting (diagnostic added after QC, can only demote; see Amendment A4). Known-object identification: the southern gate-passing peaks (centres Dec<+40 deg) lie 0.05-2.31 deg from NGC 6791 (SIMBAD open cluster OpC at RA 290.22083, Dec +37.77806), and the maximum-S window within 0.3 deg of that centre has S=81.0, identifying the southern peaks with the known cluster and its extended halo, not a new stream. Centre SIMBAD cones returned the 2000-row cap, so cluster flagging from cone lists alone is truncated; the identification rests on the SIMBAD name query for NGC 6791 and this positive-control coincidence; SIMBAD canary passed (cone at NGC 6791 SIMBAD position); cones checked; Skydex match.py cones (60 arcsec, centre and endpoints): peak 2 centre 0 match(es); peak 2 end1 0 match(es); peak 2 end2 0 match(es); peak 4 centre 0 match(es); peak 4 end1 0 match(es); peak 4 end2 1 match(es); peak 6 centre 14 match(es); peak 6 end1 0 match(es); peak 6 end2 0 match(es); peak 7 centre 0 match(es); peak 7 end1 0 match(es); peak 7 end2 0 match(es); peak 8 centre 0 match(es); peak 8 end1 0 match(es); peak 8 end2 0 match(es)'
  dim: 'Roman: Gaia members propagated to 2026.83 matched to sample_1087 within 1.5 arcsec for G<=19.5 members, against +60 arcsec shifted matches; sample_1087 (>=3 detections) is a sparse subset of the Gaia bulk (30,750 vs 6.1M stars), so its matched fractions are near zero even for genuine stars and the frozen >=0.30 Roman gate fails all candidates as recorded (design flaw disclosed, gate not loosened); latent test inapplicable to Gaia-catalogue strips (stated)'
credit:
  observed_by: 'Gaia DR4 catalogue (ESA Gaia mission, gaiadr4.gaia_source via ESA TAP) for the Kepler tile; Roman WFI program 1087 sample_1087 catalogue (pm cache) for the Roman cross-check; SIMBAD Harvard TAP mirror and the Skydex index for known-object checks.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: 'Gaia DR4 cached cones over the Roman program 1087 Kepler tile (314 pm cones, r=0.5 deg)'
  release: 'Gaia DR4 public release (ESA TAP gaiadr4.gaia_source); Roman commissioning sample_1087 cross-check'
viewer_data:
  export_pill: 'No PM stream passes the frozen gates'
  plot:
    mode: line
    x_label: 'Injected members along the synthetic stream'
    y_label: 'Fraction recovered at S>=8 (catalogue level)'
    y_ref: 0.5
    series:
    - label: 'Injected streams (L=3 deg, sigma_cross=0.06 deg)'
      color: "#257de0"
      points:
      - [30, 0.500, 0.250]
      - [60, 0.500, 0.250]
      - [120, 0.750, 0.217]
reproduce:
  command: 'See run_all.sh in the attached code bundle; steps in order: 00_stepzero.py (TAP canaries with back-off, cached-cone audit, frozen sample), 01_search.py (real and shuffle0-shuffle4 identical strip searches; inject mode for the injected catalogue), 03_inject.py (synthetic streams into a PM-shuffled catalogue), 02_peaks_qc.py (suppression, member QC, frozen gates, positive controls, injection recovery), 04_checks.py (Roman cross-check, Skydex match.py cones, SIMBAD Harvard TAP cones), 04b_samewindow.py (same-window shuffle vetting, Roman completeness audit), 05_figs.py, 06_make_entry.py (this entry and tables.txt). Staged files: entry gaia-dr4-kepler-tile-pm-stream-search-limits.md; figures fig1_sky_map.png, fig2_real_vs_controls.png, fig3_pmplane_injections.png; tables tables.txt; code 00_stepzero.py, 01_search.py, 02_peaks_qc.py, 03_inject.py, 04_checks.py, 04b_samewindow.py, 05_figs.py, 06_make_entry.py, kepstreamlib.py, run_all.sh and RULES.md.'
  data_inputs: 'Read-only Gaia DR4 cone caches work/muse_kepxp4/gaia/cone_*.csv (314 cones) and pm tile cones work/pm/kepler1087/cones.csv; Roman sample_1087 and pm Kepler lists (read-only caches); SIMBAD Harvard TAP (read-only, canary-gated); Skydex index via code/skydex/match.py. No bulk TAP re-query: only canary and spot-check queries with back-off.'
---

## What was searched

Gaia DR4 sources in the Roman program 1087 Kepler tile, from the 314 cached pm cones (r=0.5 deg) in work/muse_kepxp4/gaia/cone_*.csv, merged read-only and deduped by source_id. Those cone fetches were refetched uncapped after the ESA TAP 50,000-row MAXREC truncation was found in an earlier cache (per-cone counts and any 50,000-row cones are audited in the tables). This agent's own live canaries (Sirius cone, 2-arcsec round-trip, cone-45 COUNT spot-check, with back-off) were attempted first: the ESA TAP service was down on 2026-12-14 (Temporarily unavailable page on every attempt), so the live canary and the cone-45 spot-check are NOT CHECKED; per dated Amendment A2 in the attached rules the cached cones were used only because the predecessor canaries for this exact cache pass on disk (muse_kepxp4 verdict PASS including a 2-arcsec round-trip hit; muse_kepgaia4new Sirius CONTROL PASS), and no bulk TAP query was made.  Frozen sample cuts: 12<=G<=20.0, per-axis proper-motion error <=1.0 mas/yr, total PM S/N>=8, mu>=2 mas/yr, RUWE<=1.4. The search scores spatial strips (length 2 and 4 deg, width 0.2 and 0.4 deg, 12 angles) inside 4 mas/yr proper-motion bins, against the two adjacent sideband strips in the same PM bin as the local density-matched background, with a footprint occupancy mask. Rules, gates, controls and injections were frozen in RULES.md before any strip ranking; the method adapts muse_streams (strip statistic, sidebands, controls) and muse_movinggroups (PM-space grouping hygiene, Kepler dedupe) to Gaia DR4 bulk PMs and elongated strips, a scope neither covers. Wave-12 muse_kepstreams has no folders on disk and no Kepler-tile DR4 stream product exists in the Skydex index (dedup recorded in RULES.md).

## Real against controls

Real global maximum S=88.8. Five PM-shuffled controls (PM pairs permuted within 1x1 deg strata; positions and density preserved exactly) give maxima 68.4/68.2/67.3/67.1/68.0. A candidate must exceed every control maximum and pass all other frozen gates (S>=8, N>=30, excess>=25, N/mu>=1.35, along-track span >=0.65L, largest gap <=0.40L, middle-third fraction >=0.18, per-axis PM MAD scatter <=2.5 mas/yr, elongation >=3). 3061 suppressed peaks were found, 100 with S>=6.5 were member-checked, and 5 passed the strip gates before vetting. All five fail vetting below (the frozen Roman gate is not met; the southern peaks are identified with the known cluster NGC 6791; the eastern peak's PM-box excess matches its total-star density excess and its same-window shuffle score nearly reaches its real score), so no stream is claimed and failing peaks are diagnostics in tables.txt. Positive controls (known tile clusters NGC 6791, NGC 6811, NGC 6819): NGC6791 max S near centre 81.0; NGC6811 max S near centre 8.1; NGC6819 max S near centre 28.1.

## Roman cross-check and catalogue checks

Roman cross-checks: peak 2 roman_frac 0.00 (shifted 0.00, 1 matches of 7198 checkable); peak 4 roman_frac 0.00 (shifted 0.00, 1 matches of 6954 checkable); peak 6 roman_frac 0.00 (shifted 0.00, 0 matches of 4847 checkable); peak 7 roman_frac 0.00 (shifted 0.00, 0 matches of 8661 checkable); peak 8 roman_frac 0.00 (shifted 0.00, 0 matches of 27758 checkable) Same-window vetting: peak 2 real S=81.0 vs same-window shuffle S max 37.9 (total-star density ratio strip/sidebands 1.32; 4 Roman-sample sources in strip); peak 4 real S=72.0 vs same-window shuffle S max 25.7 (total-star density ratio strip/sidebands 1.17; 4 Roman-sample sources in strip); peak 6 real S=70.5 vs same-window shuffle S max 17.2 (total-star density ratio strip/sidebands 1.19; 4 Roman-sample sources in strip); peak 7 real S=69.8 vs same-window shuffle S max 33.7 (total-star density ratio strip/sidebands 1.29; 5 Roman-sample sources in strip); peak 8 real S=69.2 vs same-window shuffle S max 68.4 (total-star density ratio strip/sidebands 1.40; 0 Roman-sample sources in strip). A peak whose same-window shuffle score reaches its real score has no demonstrated PM-position correlation at that window and is refuted as a stream in vetting (diagnostic added after QC, can only demote; see Amendment A4). Known-object identification: the southern gate-passing peaks (centres Dec<+40 deg) lie 0.05-2.31 deg from NGC 6791 (SIMBAD open cluster OpC at RA 290.22083, Dec +37.77806), and the maximum-S window within 0.3 deg of that centre has S=81.0, identifying the southern peaks with the known cluster and its extended halo, not a new stream. Centre SIMBAD cones returned the 2000-row cap, so cluster flagging from cone lists alone is truncated; the identification rests on the SIMBAD name query for NGC 6791 and this positive-control coincidence. Skydex match.py cones (60 arcsec, centre and endpoints): peak 2 centre 0 match(es); peak 2 end1 0 match(es); peak 2 end2 0 match(es); peak 4 centre 0 match(es); peak 4 end1 0 match(es); peak 4 end2 1 match(es); peak 6 centre 14 match(es); peak 6 end1 0 match(es); peak 6 end2 0 match(es); peak 7 centre 0 match(es); peak 7 end1 0 match(es); peak 7 end2 0 match(es); peak 8 centre 0 match(es); peak 8 end1 0 match(es); peak 8 end2 0 match(es). SIMBAD canary passed (cone at NGC 6791 SIMBAD position); cones checked (query date and per-point outcomes in tables.txt). The latent/predecessor test is inapplicable here: candidates rest on Gaia catalogue proper motions over the full tile and, for the Roman check, on multi-detection Roman catalogue sources (>=3 detections in sample_1087), not on a single exposure or visit; this is stated rather than claimed as a PASS. Pixel stamps were not downloaded; the Roman check is catalogue-level (positions and detection counts), which is the frozen design for this Gaia-PM search.

## Sensitivity (injections)

Twelve synthetic streams (L=3 deg, cross-track sigma 0.06 deg, PM sigma 1.2 mas/yr per axis) were injected simultaneously into a PM-shuffled catalogue and searched identically: 30 injected members: 2/4 recovered; 60 injected members: 2/4 recovered; 120 injected members: 3/4 recovered. Injected stars carry catalogue errors copied from a template star; magnitudes are not remodelled. Recovery is flat with injected number within these small counts, so chance association with background peaks above threshold cannot be excluded as the recovery mechanism for most trials and no clean surface-density limit is claimed. Recovery is therefore a catalogue-level sensitivity statement for PM-coherent strips of this geometry in this bulk sample, not a completeness claim for any real stream population.

## What was not checked

- Faint streams whose members fall below G=20.0, have PM errors >1 mas/yr, or share the bulk PM centre so densely that a 4 mas/yr bin is background-dominated, are outside the stated sensitivity.
- Distances, ages, membership beyond PM+strip coherence, and stream origin are not measured here.
- SIMBAD checks are cone listings from the Harvard TAP mirror, canary-gated; other stream catalogues were not queried directly. Skydex checks use the on-disk index version recorded in tables.txt.
- Gaia DR4 cone-cache completeness is audited per cone in tables.txt (including any cone at the 50,000-row cap and the cone-45 spot-check); density-matched sidebands and PM shuffles preserve the cached spatial density whatever its origin, but a stream lying exactly in a cache hole would be missed and is not claimed as excluded.
