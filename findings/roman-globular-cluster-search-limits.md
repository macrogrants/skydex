---
id: roman-globular-cluster-search-limits
name: 'Roman commissioning fields: globular-cluster search around four nearby galaxies and its limits'
short_description: 'Globular-cluster search around NGC 1433 and three nearby galaxies: no concentrated excess; limits stated'
claim: 'A frozen point-source search (F158 seed, F062-F158 colour 0.7-2.8, F158 magnitude within 1.5 mag of the expected globular-cluster luminosity-function peak at the adopted distance, radius 2-35 kpc) around NGC 1433 (9.04 Mpc, program 1089), NGC 3213 (21.98 Mpc, 1020), NGC 7145 (23.60 Mpc, 1020) and PGC 028923 (27.79 Mpc, 1049) finds no concentrated excess over the 50-90 kpc annulus background in any target: excesses are -65+-33, -5+-14, -5+-17 and +14+-11 sources (-1.9, -0.4, -0.3 and +1.3 sigma), and offset-centre apertures in the same fields give comparable or higher counts in three targets. No target meets the pre-set criteria for a credible globular-cluster system, so no individual globular cluster is claimed. Catalogue-level injections recover 0.999, 0.993, 0.944 and 0.702 of injected clusters in the magnitude window. The corresponding 95% upper limits on globular clusters at 2-35 kpc that pass the point-source cuts are 71, 45, 38 and 60, i.e. specific frequencies S_N(2-35 kpc) below 1.7, 3.7, 0.37 and 5.5. These limits do not apply to clusters projected on the bright galaxy body (inside about 10 kpc), where the catalogue point-source completeness on galaxy light is poor and unmeasured at pixel level.'
claim_type: null-result
status: candidate
kind: globular-cluster-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: figure
images:
  figure: findings/assets/roman-globular-cluster-search-limits/mag_profile_excess.png
  figure_caption: 'Excess of globular-cluster-box point sources in the 2-35 kpc aperture over the scaled 50-90 kpc annulus, in 1-mag bins relative to the expected GCLF peak, per target. No bin shows a concentrated excess at the peak.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1089
- Roman WFI program 1020
- Roman WFI program 1049
- NGC 1433
- NGC 3213
- NGC 7145
- PGC 028923
summary_rows:
- label: Targets searched
  value: 'NGC 1433 (9.04 Mpc), NGC 3213 (21.98 Mpc), NGC 7145 (23.60 Mpc), PGC 028923 (27.79 Mpc)'
  dim: 'chosen before counting from the 50MGC host table in the dwarf-galaxy search: centre inside programs 1089/1020/1049, distance at most 28 Mpc, M_B at most -17, F062 and F158 coverage at the centre'
- label: Primary excess (2-35 kpc, minus annulus background)
  value: '-65+-33 (NGC 1433), -5+-14 (NGC 3213), -5+-17 (NGC 7145), +14+-11 (PGC 028923)'
  dim: 'counts 520, 137, 235, 107 against annulus expectations 585.0, 141.9, 239.7, 92.6; offset-centre means 92.5-244.4 where measurable'
- label: Injection recovery in the GCLF window
  value: '0.999, 0.993, 0.944, 0.702 (same target order)'
  dim: 'catalogue-level only: 20000 injected sources per target, empirical flux errors, frozen S/N, colour and magnitude cuts'
- label: 95% limits, GCs at 2-35 kpc passing point cuts
  value: 'N below 71, 45, 38, 60; S_N(2-35 kpc) below 1.7, 3.7, 0.37, 5.5'
  dim: 'conservative sigma is the larger of Poisson and offset-centre scatter; limits exclude clusters lost on the bright galaxy body inside about 10 kpc'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1089, 1020 and 1049; data processed and served by the Roman Science Operations Center at STScI (MAST). Galaxy distances: 50MGC host table (NED-D and CF3-Z methods, as labelled per target in the text); known-object positions: SIMBAD (Harvard mirror TAP).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1089, 1020 and 1049
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No globular-cluster excess around any of the four galaxies; scoped upper limits stated
  plot:
    mode: line
    x_label: F158 magnitude minus expected GCLF peak (mag)
    y_label: Catalogue-level injection recovery into the frozen box
    y_ref: 0.5
    series:
    - label: "NGC 1433"
      color: "#257de0"
      points:
      - [-1.75, 0.9995, 0.0]
      - [-1.25, 1.0, 0.0]
      - [-0.75, 1.0, 0.0]
      - [-0.25, 1.0, 0.0]
      - [0.25, 1.0, 0.0]
      - [0.75, 1.0, 0.0]
      - [1.25, 0.9935, 0.0]
    - label: "NGC 3213"
      color: "#f47230"
      points:
      - [-1.75, 0.996, 0.0]
      - [-1.25, 1.0, 0.0]
      - [-0.75, 1.0, 0.0]
      - [-0.25, 1.0, 0.0]
      - [0.25, 1.0, 0.0]
      - [0.75, 0.9995, 0.0]
      - [1.25, 0.947, 0.0]
    - label: "NGC 7145"
      color: "#2aa56b"
      points:
      - [-1.75, 0.991, 0.0]
      - [-1.25, 1.0, 0.0]
      - [-0.75, 1.0, 0.0]
      - [-0.25, 1.0, 0.0]
      - [0.25, 0.9885, 0.0]
      - [0.75, 0.929, 0.0]
      - [1.25, 0.6715, 0.0]
    - label: "PGC 028923"
      color: "#8e44ad"
      points:
      - [-1.75, 0.9865, 0.0]
      - [-1.25, 0.997, 0.0]
      - [-0.75, 0.939, 0.0]
      - [-0.25, 0.7065, 0.0]
      - [0.25, 0.3805, 0.0]
      - [0.75, 0.049, 0.0]
      - [1.25, 0.0, 0.0]
reproduce:
  command: 'See attach/ scripts and run_all.sh in the attached code bundle; they rebuild every table in the bundle from the public bucket catalogues (via the cached sky-cell catalogue set described in the text).'
  data_inputs: 'Public Roman bucket L3 sky-cell L4 catalogues and L3 F158 coadd images read by HTTP range requests (anonymous, read-only); SIMBAD Harvard TAP cone searches; Skydex index match.py'
---

## What was searched

Four nearby galaxies, chosen before any globular-cluster (GC) counts from the 50MGC host table built for the earlier dwarf-galaxy search (galaxies under 30 Mpc in or near Roman footprints), with the frozen inclusion rule: centre inside a detector footprint in program 1089, 1020 or 1049; distance at most 28 Mpc; M_B at most -17; both F062 and F158 coverage at the centre. The targets are NGC 1433 (55.506354, -47.222014; 9.04 Mpc by NED-D; M_B -19.06; program 1089), NGC 3213 (155.322197, +19.651721; 21.984 Mpc by CF3-Z; M_B -17.73; 1020), NGC 7145 (328.334196, -47.882563; 23.60 Mpc by NED-D; M_B -20.04; 1020) and PGC 028923 (150.043203, +2.155949; 27.79 Mpc by CF3-Z; M_B -17.59; 1049 COSMOS). Harvard SIMBAD TAP cones at the host-table positions return the named galaxies for NGC 1433, NGC 3213 and NGC 7145 (the NGC 1433 control cone returns objects, confirming the query path); PGC 028923 returns only COSMOS field galaxies in its top rows, so its CF3-Z distance is the least certain of the four. Excluded by the frozen rule, for the record: NGC 300 (centre outside the footprint), PGC 054545 and PGC 135733 (too faint in M_B for a plausible GC system), NGC 2822 (no F062 at the centre) and NGC 3227 (centre outside).

This search is distinct from the published low-surface-brightness dwarf near NGC 1433 (Roman J034248.2-473222, PR 619), which is not re-claimed or re-measured here, and from the wave-1 galaxy-cluster search. The Skydex index (match.py used as-is, no rebuild, 2026-12-12) contains no GC entry for these fields: within 300 arcsec of the four centres it returns only unrelated entries (the NGC 1433 transient and dwarf-candidate tables, a program-1020 KBO table at NGC 3213, and COSMOS control-sample tables at PGC 028923; nothing at NGC 7145).

Samples are matched point sources from the public L4 catalogues of the L3 sky-cell coadds (family-L cells only, 100-pixel unique-area inset), one visit set per target chosen from the catalogue metadata before counting: NGC 1433 epoch 05033 (F158 366 s, F062 122 s, plus F087/F106/F129/F184/F213), NGC 3213 visit 03002 (441 s in seven filters), NGC 7145 (184 s per filter, seven filters) and PGC 028923 COSMOS epoch 01001 (F062 and F158, 207 s). F158 detections are seeds matched to the other filters within 0.35 arcsec. The matched seed counts are 255,561 (NGC 1433), 184,406 (NGC 3213), 186,609 (NGC 7145) and 103,124 (PGC 028923). The frozen point-source cuts (written in the attached dated rules file before the radial counts, with a calibration note added after the bright-star morphology prints and before any count) are S/N at least 8 in F158 and 5 in F062 (aper02), fluxfrac_radius_50 at most 0.22 arcsec in F158 and 0.20 in F062 (the bright-star locus is 0.13 and 0.10 arcsec), |sharpness| at most 2.0 in F158, ellipticity at most 0.5, not flagged extended in F158, and nearest-neighbour distance at least 0.8 arcsec. Image flags were not used as cuts. The GC box is F062-F158 between 0.7 and 2.8 mag and F158 within 1.5 mag of the expected GCLF peak, adopting M_F158,peak = -8.5 +- 0.7 (turnover M_V about -7.4 for a sigma 1.2 mag Gaussian, minus V-H about 1.1-1.8): peaks 21.28, 23.21, 23.36 and 23.72 mag. Point-like samples are 11,666, 14,808, 14,045 and 6,536 sources.

## Real against controls

In the primary 2-35 kpc aperture the GC-box counts are 520, 137, 235 and 107. The 50-90 kpc annulus backgrounds, scaled by covered area (coverage from a 5-arcsec grid tested against the F158 catalogue density; primary-aperture coverage fractions 0.981, 0.987, 0.999 and 1.000), predict 585.0, 141.9, 239.7 and 92.6: excesses -65+-33, -5+-14, -5+-17 and +14+-11 (-1.9, -0.4, -0.3, +1.3 sigma). The peak-centred +-1 mag excesses are -28+-27, +9+-11, +14+-14 and +6+-10, and no 1-mag bin in the attached figure, and neither adjacent 1.5-mag sideband window, shows a significant concentrated excess. Radial bins are likewise flat or negative outside the galaxy body (for example NGC 7145 at 10-20 kpc: 77 counted against 59.0 expected, +2.0 sigma in that bin alone, against -5.9 in the 20-35 kpc bin).

Offset-centre controls (12 apertures per target at 2-4 times the 35-kpc angle, same frozen algorithm and seed for every target, coverage at least 0.8) give coverage-corrected counts with mean+-sd 160.0+-21.2 at NGC 3213 (real 137), 244.4+-12.1 at NGC 7145 (real 235) and 92.5+-9.2 at PGC 028923 (real 107, +1.6 sd of the offset distribution). At NGC 1433 the pointing is too small for any offset aperture of this size to reach 0.8 coverage, so that control has zero usable centres and is reported as failed, not as a pass. A colour-permutation control (50 permutations of F062-F158 among point sources inside 90 kpc) gives means 355, 121, 273 and 124 against real primary counts 520, 137, 235 and 107; this control tests the colour-magnitude correlation of bright field sources, not radial concentration (an azimuthal scramble preserves each source radius and therefore cannot test a radial excess either), so it is reported as a diagnostic only and was not part of the pass criteria. The pre-set pass criteria for a credible GC system (annulus excess at least 5 sigma, above mean+3 sd of the offsets, and peak+-1 mag excess at least 3 sigma) are met by no target.

Known-object checks: SIMBAD all-types cones out to the 35-kpc angle around each centre (control cone on NGC 1433 returns rows) show field stars and galaxies and the target galaxy itself, with no catalogued globular cluster in the returned rows; a SIMBAD TAP query filtered on object type GCl was not possible (the TAP service reports GCl as an unknown object type, as it does for two alternative codes tried), so a type-filtered catalogued-GC check is recorded as not checked. The pixel check below concerns the eight brightest-ranked box members.

## Pixel verification

The two GC-box members per target closest to the expected peak magnitude (8 sources) were rendered from the Roman L3 F158 sky-cell coadds by range-request image reads (no image files retained). All eight are point-like in the pixels: the peak pixel is within 1 pixel of the catalogue position, moment ellipticities are 0.01-0.12, and catalogue r50 values are 0.12-0.16 arcsec, indistinguishable from neighbouring stars. The box members are therefore real point sources (foreground stars and compact background objects dominate the box), not catalogue artefacts, and not individual GC claims: with no system-level excess, no individual source is claimed as a cluster member.

## Sensitivity, limits, and the inner-galaxy caveat

Catalogue-level injections (20,000 per target: F158 magnitudes in 0.5-mag bins from peak-2 to peak+3, F062-F158 uniform in 0.9-2.4, noise from the empirical flux-error relation measured per target and filter, frozen cuts applied to the perturbed fluxes) recover into the box, within the +-1.5 mag window, fractions of 0.999 (NGC 1433), 0.993 (NGC 3213), 0.944 (NGC 7145) and 0.702 (PGC 028923; the COSMOS window reaches the F062/F158 detection limit at its faint end, where recovery falls to 0.38-0.05 in the faintest bins). Pixel-level injection was not done; the injection therefore measures the field completeness of a source that the catalogue already lists as a point source, not the completeness on top of galaxy light.

That distinction matters inside about 10 kpc. A diagnostic on the matched samples (attached tables) shows that at 2-10 kpc most catalogue sources on the galaxy body fail the point-source cuts: for NGC 7145 only 2.8% of inner matched sources pass the F158 r50 cut against 56.1% in the annulus, and 3.1% pass the not-extended cut against 40.5%; for NGC 3213 the corresponding figures are 13.5% against 44.4% and 8.1% against 25.4%, and at NGC 1433 the S/N and neighbour cuts pass far fewer inner sources than annulus sources. GCs projected on the bright galaxy are therefore largely lost before the colour box is applied, by an amount this search does not measure. The limits below are accordingly scoped to GCs at 2-35 kpc that pass the point-source cuts as catalogued, with the loss concentrated at the inner radii; they are not limits on the total GC population of any target.

With the conservative sigma taken as the larger of the Poisson annulus sigma and the offset-centre scatter, the 95% upper limits (measured excess floored at zero, plus 1.645 sigma, divided by recovery x primary coverage x 0.789, the GCLF fraction in the +-1.5 mag window for sigma 1.2) are N_GC(2-35 kpc) below 71, 45, 38 and 60, and S_N(2-35 kpc) = N x 10^0.4(M_B+15) below 1.7, 3.7, 0.37 and 5.5, in the target order above. The +-0.7 mag uncertainty in the adopted peak magnitude and any distance error (largest for PGC 028923) move these numbers by factors of order two for the far targets and are not folded into the quoted limits.

Latent-image (persistence) test: no individual source is claimed, so the per-source predecessor-exposure test (code reference in the attached bundle notes) is not applicable as a pass/fail; the search rests on one visit set per target, and latent images of saturated stars are distributed over the field like the bright-star population rather than concentrated on the target galaxy, so they enter the annulus background in the same proportion and cannot manufacture the radial excess that was tested for. This is stated as reasoning, not as a completed per-source test.

## What was not checked

- Pixel-level injection completeness, and catalogue completeness on galaxy light inside about 10 kpc (see above); a GC system concentrated mostly on the galaxy body would be missed or understated.
- Galaxies excluded by the frozen inclusion rule, including NGC 300 at 2.09 Mpc (centre outside the footprint; a separate edge-of-field analysis would be needed), NGC 2822 (no F062), and the fainter hosts PGC 054545 and PGC 135733.
- The other epochs and visit sets available for NGC 1433 (the search uses the single deepest multi-filter epoch, 05033); pooling epochs could deepen the F062 colour limit there.
- A type-filtered SIMBAD catalogued-GC check (the TAP object-type filter was rejected, above), and NED/VizieR cones for individual box members (no individual source is claimed, so only centre cones were run).
- Secondary colours (F106-F158, F129-F158, F158-F184) were measured and are in the attached tables for the box members, but were not part of the primary count and no candidate list rests on them.
- Distances are adopted from the host table, not re-derived; PGC 028923 in particular rests on a CF3-Z redshift-based distance with no SIMBAD name confirmation.
- The per-source latent-image test was not run (no source is claimed; see the reasoning above).

## Reproduce

The attached code bundle contains the SIMBAD identity check, the matched-sample builder (family-L cells, frozen visit sets), the radial/annulus/offset/scramble analysis, the SIMBAD cone checks, the inner-completeness diagnostic, the catalogue-level injections, the L3 pixel renderer (range-request reads; images are not bundled and nothing is retained) and the limits/figure script, plus the dated rules file with its calibration note and the concatenated output tables. `run_all.sh` lists the commands in order; each step is single-threaded. The sample builder reads the cached sky-cell catalogue set under the project (built from the public bucket by the highz catalogue fetcher); if that cache is absent it is rebuilt from the bucket first.
