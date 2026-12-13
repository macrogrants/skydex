---
id: roman-past-grb-host-candidates
name: Host-galaxy candidates of past gamma-ray bursts in Roman commissioning images
batch_count: 14
short_description: '14 past gamma-ray bursts in Roman images: host candidates for GRB 060116, 230818A, 101112A; 2 known hosts recovered'
claim: 'Of the 1,756 Swift-era bursts with arcsecond X-ray or optical positions, 14 lie inside public Roman WFI commissioning images (9.0 expected from the 0.51% sky fraction covered). With rules fixed
  before any image was opened, an extended source is found within the search radius of 6 and a chance-coincidence probability below 0.05 holds for three: GRB 060116 (a source 0.21 arcsec from the infrared
  afterglow, F158 = 23.7, not detected in F062, like 84% of galaxies of similar F106 in the same image), GRB 230818A (z = 2.42; F146 = 23.2 at 0.22 arcsec) and GRB 101112A (F146 = 23.6 at 0.28 arcsec, 1.9
  arcsec from a star). The published hosts of the short bursts 101224A and 191031D are recovered. Random positions in the same images give an association at least as good 0.6%, 1.6% and 3.0% of the time.
  None has a redshift from these data.'
claim_type: link
status: candidate
kind: gamma-ray-burst-host-galaxy-candidates
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-past-grb-host-candidates/060116_f062.webp
    label: 'GRB 060116 (host candidate): F062, 2026-10-08. 12 arcsec across, N up, E left, burst position at the centre'
  - src: findings/assets/roman-past-grb-host-candidates/060116_f106.webp
    label: 'GRB 060116: F106. 12 arcsec across, N up, E left, burst position at the centre'
  - src: findings/assets/roman-past-grb-host-candidates/060116_f158.webp
    label: 'GRB 060116: F158. 12 arcsec across, N up, E left, burst position at the centre'
  - src: findings/assets/roman-past-grb-host-candidates/060116_f213.webp
    label: 'GRB 060116: F213. 12 arcsec across, N up, E left, burst position at the centre'
  - src: findings/assets/roman-past-grb-host-candidates/230818A_f146.webp
    label: 'GRB 230818A (z = 2.42; host candidate): F146 57 s, 2026-10-09. 12 arcsec across, N up, E left, burst position at the centre'
  - src: findings/assets/roman-past-grb-host-candidates/101112A_f146.webp
    label: 'GRB 101112A (host candidate next to a star): F146 57 s, 2026-11-03. 12 arcsec across, N up, E left, burst position at the centre'
  - src: findings/assets/roman-past-grb-host-candidates/191031D_f146.webp
    label: 'GRB 191031D (short; published host recovered): F146 28 s, 2026-11-03. 12 arcsec across, N up, E left, burst position at the centre'
  - src: findings/assets/roman-past-grb-host-candidates/101224A_f146.webp
    label: 'GRB 101224A (short; positive control, published host): F146 57 s, 2026-10-09. 12 arcsec across, N up, E left, burst position at the centre'
  - src: findings/assets/roman-past-grb-host-candidates/220518A_f158.webp
    label: 'GRB 220518A (faint possible host): F158 3,125 s, 2026-11-05 to 11-17. 12 arcsec across, N up, E left, burst position at the centre'
  - src: findings/assets/roman-past-grb-host-candidates/131108A_f158.webp
    label: 'GRB 131108A (z = 2.40; nothing at the position): F158 614 s, 2026-10-24. 12 arcsec across, N up, E left, burst position at the centre'
  crosshair: true
  fov_arcsec: 12
  survey: auto
  blink_surveys: []
  scale_label: 12" across, 0.055"/pixel coadds
  figure: null
  figure_caption: null
coords:
  ra_deg: 84.692869
  dec_deg: -5.436943
  epoch_mjd: 61321.0
identifiers:
- GRB 060116
- GRB 230818A
- GRB 101112A
- GRB 101224A
- GRB 191031D
- GRB 220518A
- GRB 131108A
- Swift trigger 177533
- Roman WFI program 1083
- Roman WFI program 1087
- Roman WFI program 1020
- Roman WFI program 1089
summary_rows:
- label: Bursts inside Roman images
  value: 14 of 1,756
  dim: UKSSDC Swift-XRT positions (plus UVOT/optical where better); 9.0 expected from the 212 deg2 footprint
- label: GRB 060116 candidate
  value: RA 84.692869, Dec -5.436943
  dim: 0.21 arcsec from the afterglow; F062 > 27.3, F106 25.08, F146 24.02, F158 23.72, F213 23.17 (Kron AB); P_cc 0.004
- label: GRB 230818A candidate
  value: RA 285.887969, Dec +40.896983
  dim: 0.22 arcsec (1.8 kpc at z = 2.42) from the UVOT afterglow; F146 23.17; P_cc 0.006
- label: GRB 101112A candidate
  value: RA 292.228665, Dec +39.352989
  dim: 0.28 arcsec from the optical afterglow; F146 23.60; P_cc 0.018; 1.9 arcsec from a G = 19.7 star
- label: Positive control GRB 101224A
  value: published host recovered
  dim: 0.26 arcsec from the Fong et al. 2022 host position, F146 21.92 (J = 21.72); P_cc 0.16 (not significant with a 3.2 arcsec error circle)
- label: Latent-image test
  value: passed by all candidates
  dim: no star brighter than AB 18 at the same detector pixel in the 1 to 2 preceding exposures
viewer_data:
  export_pill: Roman host candidates for 14 past gamma-ray bursts
  plot:
    mode: line
    x_label: Wavelength (micron), Roman filter pivot
    y_label: Kron AB magnitude (no extinction correction)
    y_invert: true
    series:
    - label: GRB 060116 candidate host
      color: '#d62728'
      style: line
      points:
      - - 1.06
        - 25.08
        - 0.1
      - - 1.46
        - 24.02
        - 0.1
      - - 1.58
        - 23.72
        - 0.1
      - - 2.13
        - 23.17
        - 0.1
    - label: GRB 220518A candidate host
      color: '#257de0'
      style: line
      points:
      - - 0.87
        - 27.35
        - 0.1
      - - 1.06
        - 26.5
        - 0.1
      - - 1.29
        - 26.86
        - 0.1
      - - 1.58
        - 26.89
        - 0.1
      - - 1.84
        - 26.87
        - 0.1
      - - 2.13
        - 26.77
        - 0.1
    - label: GRB 230818A candidate host
      color: '#2ca02c'
      style: points
      points:
      - - 1.46
        - 23.17
        - 0.1
    - label: GRB 101112A candidate host
      color: '#9467bd'
      style: points
      points:
      - - 1.46
        - 23.6
        - 0.1
    - label: GRB 191031D candidate host
      color: '#ff7f0e'
      style: points
      points:
      - - 1.46
        - 22.8
        - 0.1
    - label: GRB 101224A candidate host
      color: '#7f7f7f'
      style: points
      points:
      - - 1.46
        - 21.92
        - 0.1
reproduce:
  command: sh findings/code/roman-past-grb-host-candidates/run_all.sh
  files:
  - path: findings/code/roman-past-grb-host-candidates/trackB_table.csv
    label: 'One row per burst: position, data, Gaia tie, candidate, controls, forced photometry'
  - path: findings/code/roman-past-grb-host-candidates/trackB_predictions.txt
    label: Literature facts, predictions and rules fixed before any image was opened, with amendment R2a
  - path: findings/code/roman-past-grb-host-candidates/12_measure.py
    label: Stacking, detection, Gaia tie, chance probability, controls, forced photometry
  - path: findings/code/roman-past-grb-host-candidates/16_latent.py
    label: Latent-image test
  - path: findings/code/roman-past-grb-host-candidates/minor_tables.txt
    label: Per-burst source lists, forced photometry, summaries and latent tests
  repo: null
  data_inputs: Roman public bucket stpubdata/roman/public, programs 1020, 1083, 1087, 1089, L3 visit coadds (sky-cell cutouts by HTTP range requests); Gaia DR3 via the CfA VizieR mirror; GCN circular archive;
    UKSSDC Swift-XRT positions
credit:
  observed_by: 'NASA Nancy Grace Roman Space Telescope, Wide Field Instrument commissioning programs 1020, 1083, 1087 and 1089 (public data, STScI/MAST). Bursts: Swift BAT/XRT/UVOT team; INTEGRAL IBAS (GRB
    101112A); afterglows and hosts as cited in the text (GCN circulars and Fong et al. 2022)'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
data:
  survey: Roman WFI commissioning, public release
  release: L3 visit coadds, code version 1.2.0
  usage_rules: public, no proprietary period
known_check:
  date: '2026-12-12'
  sources:
  - GCN circular archive (46,315 circulars to 2026-12-11), all circulars of the 14 bursts
  - Fong et al. 2022 (ApJ 940, 56) host table via the CfA VizieR mirror
  - 'Skydex index (rebuilt 2026-12-13 01:56 UTC, 742 findings): nothing within 60 arcsec of any of the 14 burst positions; no other gamma-ray-burst host entry'
  - 'Pan-STARRS1 DR1 via the CfA VizieR mirror: NOT CHECKED (returns no rows even next to a G = 19.7 star)'
  - 'Refereed literature beyond the circulars and Fong et al. 2022: NOT CHECKED (no ADS access; arXiv phrase search returns nothing even for the control burst)'
  result: No host is reported in the circulars of GRB 060116, 230818A or 101112A; the hosts of 101224A and 191031D are published (Fong et al. 2022). Whether hosts of 060116, 230818A or 101112A are published
    in papers could not be checked.
reported_to: not yet
---

## Evidence
- **Sample.** Every burst with an arcsecond position in the Swift GRB table, the UKSSDC XRT position list, HEASARC `swiftgrb`/`grbcat` and the GCN circulars (16,318 position rows) was tested against the outlines of all 12,799 Roman imaging exposures (footprint model checked on 187 real outlines: median corner error 0.22 arcsec). 15 of 1,756 UKSSDC positions fall inside, against 9.0 expected from the covered sky fraction (212 deg2, 0.51%); one, "GRB 060602B", is the Galactic X-ray burster Swift J1749.4-2807 and was dropped. No pre-Swift burst with an afterglow position is inside. Ten bursts are in the Kepler tile (program 1087: one to three 28 s F146 exposures), 060116 and 150801B in the Orion program 1083 (five filters, 882 s each at 060116), 131108A in program 1020 (seven filters, 614 s each) and 220518A in program 1089 (seven filters, 600 to 3,125 s, eleven days).
- **Rules before pixels.** For each burst the circulars and Fong et al. 2022 were read and a prediction written down (`trackB_predictions.txt`) before any cutout was opened. Rule R1: a host candidate is a source at S/N 5 or more within max(3 arcsec, 1.5 times the error radius). Rule R2: chance probability P_cc = 1 - exp(-pi r_e^2 sigma(<m)) (Bloom, Kulkarni and Djorgovski 2002), with sigma counted in the same image. R3: the same search at 500 random positions. R4: bright-star, spike and latent exclusions. R5: Gaia DR3 astrometric tie.
- **Positive control and the one amendment.** GRB 101224A (short burst, host z = 0.454 from Fong et al. 2022) was measured first. The published host is recovered: an extended source 0.26 arcsec from the published host position, elongated north-south as reported in GCN 11492, F146 = 21.92 against J = 21.72. As frozen, R2 counted stars in sigma; in this field at Galactic latitude +17 deg that gives P_cc = 0.27. Amendment R2a (dated, written after seeing only this control) counts only extended sources and requires a candidate to be extended. The control then gives P_cc = 0.16: with a 3.2 arcsec X-ray error circle and 57 s of data, the right galaxy is found but the association is not significant. Every number below uses R2a; the frozen-rule values are in the tables.
- **Second recovery.** For the short GRB 191031D the Fong et al. 2022 host (r = 24.46, photometric z 1.93) lies 0.40 arcsec from an extended Roman source of F146 = 22.9 in a single 28 s exposure (part of a group of three extended pieces 1.3 to 1.8 arcsec from the X-ray position; best P_cc 0.10).
- **Random positions.** The fraction of 500 random positions in the same image that have an extended source with P_cc at least as small as the real one is 0.006 for 060116, 0.016 for 230818A, 0.030 for 101112A, 0.112 for 191031D, 0.18 for 101224A and 0.27 for 220518A (per-burst values in `trackB_table.csv`).
- **Astrometry.** Gaia DR3 stars (proper motions moved to 2026.8) tie the coadds with 17 to 33 mas rms where at least 3 stars are available. No usable Gaia star lies in the 88 arcsec cutouts of 131108A, 150801B and 220518A (0 stars), so their positions rest on the Roman pipeline astrometry, and the tie of 060116 rests on only 3 stars (rms 17 mas), too few to test it. Rule R5 is therefore not met for 131108A, 150801B and 220518A, and only weakly met for 060116. For 220518A this matters: the possible host lies 0.60 arcsec from a position with a 0.55 arcsec error radius, and the untied astrometry adds an unknown error to that offset.
- **Latent images.** For each candidate, every exposure covering it was located with its own WCS, and the one or two preceding exposures on the same detector were searched for a source brighter than AB 18 at that pixel. GRB 060116: 15 exposures, 30 earlier-exposure checks, 0 with a source brighter than AB 18 at the same pixel. 230818A: 2 exposures, 4 earlier-exposure checks, 0 with a source brighter than AB 18 at the same pixel. 101112A: 2 exposures, 4 earlier-exposure checks, 0 with a source brighter than AB 18 at the same pixel. 191031D: 1 exposures, 2 earlier-exposure checks, 0 with a source brighter than AB 18 at the same pixel. 220518A: 191 exposures, 381 earlier-exposure checks, 0 with a source brighter than AB 18 at the same pixel; 1 not checked (previous exposure spectroscopic or not catalogued). Control: a transient already rejected as a latent image by another agent (P1084_T61) is flagged in 6 exposures with a star of AB 16.9 at the same pixel just before.
- **Pixels.** Each cutout was examined by eye. The 060116 source is present in F106, F146, F158 and F213, absent in F062, and broader than the nearby stars.

## Measured
All magnitudes are Kron AB on the visit coadds and are not corrected for extinction. Forced 0.3 arcsec photometry at each burst position is in `trackB_table.csv`.
- **GRB 060116** (Swift; IR afterglow J = 18.3 at 05:38:46.280 -05:26:13.14, Kocevski et al., GCN 4528). Source at RA 84.692869, Dec -5.436943, 0.21 arcsec from the afterglow, half-light radius 0.21 arcsec (stars 0.14). F062 > 27.3 (3 sigma, 0.3 arcsec forced aperture; > 26.6 in the Kron aperture), F106 25.08, F146 24.02, F158 23.72, F213 23.17; S/N 162 in the detection image. P_cc = 0.004. The "faint red object" 2.5 arcsec to the south-west (D'Avanzo et al., GCN 4532) is recovered as predicted: a compact source with F062 25.0 and F146 22.4.
- **GRB 230818A** (z = 2.42, GCN 34485, 34497; UVOT position GCN 34486). Source at RA 285.887969, Dec +40.896983, 0.22 arcsec (1.8 kpc) from the afterglow, half-light radius 0.30 arcsec, F146 = 23.17 in 57 s, S/N 47. P_cc = 0.006.
- **GRB 101112A** (INTEGRAL; optical afterglow GCN 11397, 11398). Source at RA 292.228665, Dec +39.352989, 0.28 arcsec from the afterglow, half-light radius 0.38 arcsec, F146 = 23.60 in 57 s, S/N 20. P_cc = 0.018. It lies 1.9 arcsec from a Gaia star of G = 19.7, whose wings could inflate its size and flux.
- **GRB 220518A** (UVOT, GCN 32063). The nearest extended source is 0.60 arcsec away (90% radius 0.55): F158 = 26.89, P_cc = 0.10, a "possible" host under the rules. A brighter galaxy (F158 25.0) lies 1.4 arcsec away.
- **GRB 090422.** The r' = 21.7 object of GCN 9187 is at 0.43 arcsec with F146 = 20.45 and the size of a star. It is excluded as a host by R2a, and its r' - F146 colour fits a star.
- **No source within the search radius:** 131108A (z = 2.40; 3 sigma limits 26.0 to 26.7 at the position in seven filters), 150801B, 231111A (z = 1.18), 060105, 111208A, 160917A and 200127A. In the last four only compact (star-like) sources lie 2 to 3 arcsec away.

## Inferred
- **GRB 060116.** In matched Kron apertures the source is not detected in F062: F062 - F106 > 1.6 (3 sigma). This colour is not unusual in this Orion field. Of 107 extended sources with 24 < F106 < 26 in the same image, 90 (84%) are also not detected in F062, and the 17 that are have a median F062 - F106 of 1.4: the Galactic foreground reddens every background galaxy here (E(B-V) about 0.26 to 0.8). The colour therefore says nothing about the redshift. The afterglow was argued to be at z = 6.6 or at z of about 4 with dust (GCN 4545, 4583). At z = 6.6, F158 = 23.7 would mean an ultraviolet absolute magnitude near -23, brighter than any known galaxy at that redshift, so a lower redshift is more likely, but no photometric redshift is given.
- **GRB 230818A.** At z = 2.42, F146 = 23.2 samples the rest frame near 430 nm and corresponds to a luminous galaxy (absolute magnitude near -22). A foreground galaxy cannot be excluded without a redshift.
- **Offsets.** Offsets in host half-light radii are 1.0 (060116), 0.7 (230818A) and 0.7 (101112A), typical of long bursts.

## Known and new
- The hosts of GRB 101224A and 191031D are published (Fong et al. 2022); here they are recoveries, used as controls.
- No circular of GRB 060116, 230818A or 101112A reports a host. HST/NICMOS detected the 060116 afterglow in F160W one week after the burst (GCN 4602); a later HST measurement of a host may exist. **The refereed literature could not be searched from this environment, so whether these hosts are published is unknown.** That must be checked before this is called new.

## Confidence
The detections are secure: S/N 20 to 162 in the detection images, they pass the latent-image test, and they are seen in every filter where expected. Whether each source is the host is a probability. P_cc and the random-position rates are computed, but they assume the source counts of the same 2 arcmin2 image, and the error radii are the published ones. Random positions give an extended candidate with P_cc below 0.05 in 4 to 15% of cases; summed over the 14 bursts, 1.2 such chance associations are expected, against 3 found. So one of the three could well be chance. Taken one by one, 060116 is the strongest case, 230818A the next, and 101112A is weakened by the nearby star. The Kepler-tile photometry comes from one or two 28 s exposures and is uncertain by about 0.1 to 0.2 mag at F146 = 23.

## Left out
- Magnitudes are not corrected for Galactic extinction (E(B-V) about 0.26 to 0.8 at 060116, 0.05 to 0.2 elsewhere).
- No photometric redshift (the template set exists, but the extinction toward 060116 is too uncertain), no size in kpc where z is unknown, and no host-subtracted search for late emission.
- External surveys: Pan-STARRS1 through the CfA VizieR mirror returned no rows even at a control star, so it was not checked. VHS, Legacy Surveys DR10 and DES returned nothing within 60 arcsec of 060116 (no coverage or not mirrored; the two cases were not told apart). 2MASS has nothing within 12 arcsec of 060116 (too shallow).
- Astrometric tie (rule R5) missing for 131108A, 150801B and 220518A (no usable Gaia star in the cutout) and weak for 060116 (3 stars). A larger cutout would give more stars; it was not made.

## Open questions
- A redshift for the 060116 source (near-infrared spectroscopy, or Roman grism/prism data of the Orion field if taken).
- A literature check (ADS) for hosts of 060116, 230818A and 101112A.
- Deeper Roman imaging of the Kepler tile would make the association tests significant for the X-ray-only bursts (060105, 111208A, 150801B, 160917A, 200127A).

## Reproduce
Scripts in `findings/code/roman-past-grb-host-candidates/`, run in order by `run_all.sh` (positions and footprint `01`-`06`, cutouts `11`, measurement `12`, extended-source controls `17`, latent test `16`). The rules and amendment R2a are in `trackB_predictions.txt`. The per-burst source lists, forced photometry, summaries and latent-test tables are concatenated in `minor_tables.txt`. The cutout arrays (npz) are not attached; `11_fetch_cutouts.py` rebuilds them from the public bucket.

## Corrections
None.
