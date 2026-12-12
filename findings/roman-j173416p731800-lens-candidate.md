---
id: roman-j173416p731800-lens-candidate
name: "Roman J173416.98+731800.9"
short_description: "Strong-lens candidate: thin blue arc and counter-arc on opposite sides of a red galaxy in the Roman deep field"
subtitle: "Arc at 1.60″ + counter-image at 0.98″ · SIS θ_E ≈ 1.28″ · 4 Roman WFI filters, two programs · deflector z_phot ≈ 0.78 (flagged)"
claim: "Candidate: an uncatalogued galaxy-scale strong gravitational lens in public Roman WFI sky-cell coadds of program 1084, a thin tangential arc 1.60″ west-north-west and a curved counter-image 0.98″ south-east of a red galaxy (F158 = 19.1 AB), both about 0.75 mag bluer than the galaxy in F087−F158, seen in four filters, in both halves of the data and in an independent program (1088); a position-only isothermal model gives an Einstein radius of about 1.28″. No spectroscopy; a star-forming arm or ring fragment of the galaxy itself is not excluded."
claim_type: new discovery
status: candidate
kind: strong-gravitational-lens-candidate
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: data-plot
images:
  cutout: findings/assets/roman-j173416p731800-lens-candidate/j1734_color.webp
  cutouts:
    - src: findings/assets/roman-j173416p731800-lens-candidate/j1734_color.webp
      label: "Colour F158/F129/F087 · program 1084 · 6.7″"
    - src: findings/assets/roman-j173416p731800-lens-candidate/j1734_resid.webp
      label: "Same after subtracting an elliptical-annulus median model of the galaxy · arc WNW, counter-image SE"
    - src: findings/assets/roman-j173416p731800-lens-candidate/j1734_f087_image.webp
      label: "F087, one visit, no model subtracted · both features visible directly"
    - src: findings/assets/roman-j173416p731800-lens-candidate/j1734_resid_f158_halfA.webp
      label: "F158 residual, half A of the visits"
    - src: findings/assets/roman-j173416p731800-lens-candidate/j1734_resid_f158_halfB.webp
      label: "F158 residual, half B of the visits"
    - src: findings/assets/roman-j173416p731800-lens-candidate/j1734_resid_f106_prog1088.webp
      label: "Independent data: F106 residual, program 1088, mean of 3 visits (24 exposures)"
  cutout_label: "Roman WFI L3 sky-cell coadds (standard grid, cell 261p72x40y69); north is 2.5° clockwise of up, east left"
  crosshair: false
  fov_arcsec: 6.66
  scale_label: "6.7″ across (about 51 kpc if z = 0.775)"
coords:
  ra_deg: 263.570746
  dec_deg: 73.300260
identifiers:
  - "WISEA J173416.72+731801.4"
  - "Legacy Surveys DR8 8001648005002298"
  - "Roman program 1084, sky cell 261p72x40y69, x 2145.0 y 1899.9"
summary_rows:
  - label: "images"
    value: "arc r = 1.60″, PA −60° · counter-image r = 0.98″, PA +137°"
    dim: "163° apart about the galaxy; arc subtends 49°, counter-image 55°; both concave towards the galaxy"
  - label: "colour F087−F158"
    value: "arc 0.57 ± 0.07 · counter-image 0.50 ± 0.10 · galaxy 1.30"
    dim: "the two features agree with each other and are 0.73 and 0.81 mag bluer than the galaxy core"
  - label: "detections"
    value: "S/N 20 (F087), 9 (F106), 12–20 (F129), 12–22 (F158)"
    dim: "each feature at S/N ≥ 5 in both halves of F158, F129 and F106; F087 has one visit"
  - label: "independent data"
    value: "program 1088 F106: arc S/N 10.0, counter-image 8.9"
    dim: "same footprints, 24 other exposures of another program; footprints turned by 90°, 180°, 270°: |S/N| ≤ 2.0"
  - label: "Einstein radius (inferred)"
    value: "θ_E = 1.28 ± 0.05″"
    dim: "SIS on two image positions, rms 0.17″; SIE with the light's shape (q = 0.90): 1.27″, rms 0.13″"
  - label: "deflector"
    value: "F158 = 19.12 AB (r = 1.5″) · z_phot 0.775 ± 0.065"
    dim: "Duncan 2022 (Legacy Surveys DR8), both quality flags unset; no spectroscopic redshift"
  - label: "blind grading"
    value: "grade A; controls 0 of 80 graded A or B"
    dim: "1 of 300 real panels graded A; first-pass grade was C, raised on the enlarged second pass, before unblinding"
  - label: "search completeness"
    value: "2% of injected lenses end to end (7% at lensed F158 21.5–22.5)"
    dim: "no published COSMOS lens passed both stages of the same method (0 of 16 highest-tier COWLS, 0 of 14 Faure best)"
  - label: "known check"
    value: "none within 10″ in NED, lenscat, Huang+2021, Skydex"
    dim: "2026-12-12 · SIMBAD NOT checked (service down) · Master Lens Database and Storfer+2024 only through lenscat"
viewer_data:
  export_pill: "Roman J173416.98+731800.9 · strong-lens candidate · θ_E ≈ 1.28″ · Roman WFI F087–F158"
  plot:
    mode: spectrum
    x_label: "Observed wavelength (µm), Roman WFI F087, F106, F129, F158"
    y_label: "AB magnitude (galaxy: r = 0.6″ aperture; features: residual flux in the detection footprint)"
    invert_y: true
    y_min: 19.0
    y_max: 26.2
    legend_pos: bottom-right
    series:
      - label: "Deflector galaxy (r = 0.6″ aperture)"
        color: '#d97706'
        style: line+points
        points:
          - [0.869, 20.993]
          - [1.060, 20.359]
          - [1.293, 20.037]
          - [1.577, 19.689]
      - label: "Arc (r = 1.60″, PA −60°)"
        color: '#2563eb'
        style: line+points
        points:
          - [0.869, 25.634, 0.053]
          - [1.060, 25.570, 0.126]
          - [1.293, 25.425, 0.055]
          - [1.577, 25.061, 0.049]
      - label: "Counter-image (r = 0.98″, PA +137°)"
        color: '#7c3aed'
        style: line+points
        points:
          - [0.869, 25.563, 0.055]
          - [1.060, 25.443, 0.114]
          - [1.293, 25.488, 0.089]
          - [1.577, 25.065, 0.088]
reproduce:
  command: "sh findings/code/roman-j173416p731800-lens-candidate/run_all.sh   # lists every command in order; network access to the public bucket needed"
  files:
    - path: findings/code/roman-j173416p731800-lens-candidate/RULES_2026-12-11.md
      label: "Cuts, grading rules and dated amendments, written before any survivor was looked at"
    - path: findings/code/roman-j173416p731800-lens-candidate/j1734_segments.csv
      label: "Every residual segment of the candidate: position, size, flux and S/N per filter and per half-stack, colour"
    - path: findings/code/roman-j173416p731800-lens-candidate/j1734_indep_1088_f106.csv
      label: "Independent check in program 1088 F106: flux in the same footprints per visit, with rotated-footprint controls"
    - path: findings/code/roman-j173416p731800-lens-candidate/j1734_model.txt
      label: "SIS and SIE fits to the two image positions, sensitivity to angle and position scatter, implied velocity dispersion"
    - path: findings/code/roman-j173416p731800-lens-candidate/j1734_checks.txt
      label: "Catalogue checks: what was queried, canaries, and what was not checked"
    - path: findings/code/roman-j173416p731800-lens-candidate/search_counts.csv
      label: "Real against control counts at the machine stage and in the blind grading, both fields"
    - path: findings/code/roman-j173416p731800-lens-candidate/injection_efficiency.csv
      label: "Injected-lens efficiency by magnitude, Einstein radius and colour, machine stage and end to end"
    - path: findings/code/roman-j173416p731800-lens-candidate/known_recovery_cosmos.csv
      label: "Blind recovery of published COSMOS lenses and candidates, per catalogue tier"
    - path: findings/code/roman-j173416p731800-lens-candidate/survivors.csv
      label: "All seven objects graded A or B on real panels, with model results and the reason six were not drafted"
    - path: findings/code/roman-j173416p731800-lens-candidate/graded_1084.csv
      label: "Grade and reason for each of the 420 deep-field panels viewed (real, controls, injections)"
    - path: findings/code/roman-j173416p731800-lens-candidate/graded_1049.csv
      label: "Grade and reason for each of the 461 COSMOS panels viewed"
    - path: findings/code/roman-j173416p731800-lens-candidate/run_all.sh
      label: "Commands in order; the numbered Python scripts sit beside it"
  repo: null
  data_inputs: "Public NASA Roman WFI Level-3 per-visit sky-cell coadds, https://stpubdata.s3.amazonaws.com/roman/public/<program>/L3/ (programs 1084, 1088, 1049, 1062), standard sky-cell grid only, data blocks read by HTTP range requests"
credit:
  observed_by: "NASA Nancy Grace Roman Space Telescope, Wide Field Instrument: program 1084 (PFAC deep field; F158, F129, F106, F087) and program 1088 (F106, independent check); public products in the STScI open-data bucket (MAST)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)"
data:
  survey: "NASA Roman Space Telescope WFI, commissioning programs 1084 and 1088"
  release: "Level-3 sky-cell coadds as listed in the STScI open-data bucket on 2026-12-11 UTC"
  usage_rules: "Public files in the STScI open-data bucket; no proprietary period"
known_check:
  date: "2026-12-12"
  sources:
    - "NED TAP cone, 10″ (canary: a COSMOS lens position returned 19 objects)"
    - "lenscat compilation, 32,838 entries including Huang et al., Storfer et al., SuGOHI, SLACS, SL2S and the Master Lens Database export, 10″"
    - "Huang et al. 2021 DESI Legacy Surveys lens candidates, VizieR J/ApJ/909/27, cone of 3° (query path confirmed with a 10° cone)"
    - "Skydex index at commit 133d6f9c (478 findings), match.py, 10″, and all entries of program 1084"
    - "SIMBAD: NOT checked, the CDS TAP service returned HTTP 404 and the mirror and X-Match did not answer on 2026-12-12"
    - "Master Lens Database / SLED and Storfer et al. 2024 queried directly: NOT checked (HTTP 403, unreachable, or table not found); only through lenscat"
    - "Euclid Q1 strong-lens catalogue: NOT checked; the position is about 7.6° from the centre of the Euclid Deep Field North, outside the Q1 area"
    - "Literature search by position (ADS, arXiv): NOT done"
  result: "No lens or lens candidate listed within 10″. NED lists only the galaxy as WISEA J173416.72+731801.4, without type or redshift. Nearest lenscat entry is 66′ away (RXC J1730.4+7422); nearest Huang et al. 2021 candidate is 5.2° away. Skydex: no entry within 10″; the existing Roman lens-candidate entries are in other fields."
reported_to: "not yet"
---

## Evidence
This is a candidate found by an automatic residual search followed by blind grading by eye. It has no spectroscopy and has not been examined by an independent team.

**What is seen.** After subtracting a smooth model of the galaxy (the median in elliptical annuli), two thin features remain on opposite sides of it:
- an arc 1.60″ from the centre at position angle −60° (west-north-west), subtending 49° as seen from the centre, with an rms length of 0.30″ along the tangent against 0.11″ across it;
- a shorter curved feature 0.98″ from the centre at position angle +137° (south-east), subtending 55°.

Both are concave towards the galaxy. They are 163° apart in position angle and at different radii, as the two images of a singular isothermal lens are, and unlike the two sides of a ring centred on the galaxy. Both are visible in the F087 image without any subtraction (third cutout).

**Colour.** The arc has F087−F158 = 0.57 ± 0.07 and the counter-image 0.50 ± 0.10; they agree. The galaxy core has 1.30, so both features are bluer than the galaxy by 0.73 and 0.81 mag.

**Repeatability within the search data (program 1084).** The search stack uses the visit coadds with the most exposures, 4 in F158, 3 in F129, 3 in F106 and 1 in F087 (plan fixed in the rules file before any pixel was read). Split into two halves by visit, each feature is detected in both halves: arc S/N 20.5 and 20.9 in F158, 18.7 and 15.0 in F129, 9.6 and 5.4 in F106; counter-image 10.9 and 12.3 in F158, 12.0 and 11.6 in F129, 9.0 and 7.0 in F106. In the single F087 visit the S/N is 20.5 (arc) and 19.8 (counter-image).

**Independent data (program 1088).** The same sky cell was observed in F106 by program 1088 with other exposures (detectors WFI11, WFI12 and WFI15; the program-1084 F106 exposures of this cell are on WFI05, 08, 09, 15 and 18). Using the geometry and the footprints fixed from program 1084, the mean of the three program-1088 visit coadds with the most exposures (9, 8 and 7) gives 207 ± 21 nJy for the arc (S/N 10.0; 215 ± 25 nJy in program 1084) and 176 ± 20 nJy for the counter-image (S/N 8.9; 241 ± 25 nJy in program 1084, a 2σ difference). The same footprints turned by 90°, 180° and 270° about the galaxy give |S/N| ≤ 2.0. Both features are visible in the program-1088 residual (sixth cutout).

**Blind grading and controls.** Rules and grades were fixed in a dated file before any survivor was looked at. The panel of this object was graded among 420 shuffled anonymous panels of the deep field: 300 real targets, 40 targets of a blue non-deflector sample that passed the same machine cuts, 40 red targets that failed them, and 40 injected simulated lenses. Final blind grades:

| panels | n | A | B | C | none |
|---|---|---|---|---|---|
| real | 300 | 1 | 4 | 2 | 293 |
| blue-sample control | 40 | 0 | 0 | 0 | 40 |
| machine-rejected control | 40 | 0 | 0 | 1 | 39 |
| injected lenses | 40 | 6 | 1 | 4 | 29 |

This object is the single real grade A. Its first-pass grade on the small panel was C; it was raised to A on the enlarged second-pass view (per-filter and half-stack residuals), still before the key was opened. 140 of the 300 real panels were diffraction spikes or other artefacts, so about 160 real galaxies were effectively examined.

**The machine stage alone is not evidence.** In the deep field 561 of 4,462 red targets passed the machine cuts, against 315 when the bluest residual was turned by 90° (control Q), 724 when radial features were asked for instead of tangential ones (control R) and 42 when red features were asked for instead of blue ones (control X). The machine grade of this object is B, not A. The selection rests on the blind grading.

**Completeness of the search (low).** Simulated lensed sources (singular isothermal ellipsoids, Einstein radius 0.4–3″, lensed F158 magnitude 21.5–25.5) were injected on real red galaxies:
- 14.5% of 6,000 reached machine grade A or B, 10.5% with the priority needed to be among the 300 viewed;
- of 30 such injections viewed blind, 6 were graded A or B;
- end to end this is about 2% of all injected lenses, and about 7% for lensed F158 magnitudes 21.5–22.5 (6 of 15 by eye). None of 15 fainter viewed injections was graded A or B.

**Known lenses, same method, COSMOS (program 1049, F158 and F062, about 1.0 deg²).** No published lens or candidate passed both the machine stage and the blind grading:
- COWLS highest tier (M25): 16 in the area, 12 with a stored target, 2 machine A or B, 0 of 12 graded A or B by eye;
- Faure et al. 2008 "best": 14 in the area, 13 with a target, 1 machine A or B, 2 of 13 graded B by eye (both rejected by the machine);
- lenscat "confident": 30 in the area, 15 with a target, 1 machine A or B, 3 of 15 graded A or B by eye (all three rejected by the machine).

The method therefore finds only a small fraction of real lenses, and a null result elsewhere in these fields would not mean much.

## Measured
Positions are ICRS from the sky-cell coordinates; the Legacy Surveys DR8 position of the galaxy agrees to 0.02″. Fluxes of the two features are sums of the residual image inside the detection footprint (181 and 125 pixels of 0.055″), so they depend on the galaxy model; errors include a correction for correlated noise.

| quantity | galaxy | arc | counter-image |
|---|---|---|---|
| RA, Dec (deg) | 263.570746, +73.300260 | 263.569410, +73.300484 | 263.571391, +73.300059 |
| radius, position angle (E of N) | – | 1.60″, −59.8° | 0.98″, +137.3° |
| angle subtended at the centre | – | 49° | 55° |
| F087 (AB) | 20.99 (r = 0.6″) | 25.63 ± 0.05 | 25.56 ± 0.06 |
| F106 (AB) | 20.36 | 25.57 ± 0.13 | 25.44 ± 0.11 |
| F129 (AB) | 20.04 | 25.43 ± 0.06 | 25.49 ± 0.09 |
| F158 (AB) | 19.69 (19.12 within r = 1.5″) | 25.06 ± 0.05 | 25.07 ± 0.09 |
| F087−F158 | 1.30 | 0.57 ± 0.07 | 0.50 ± 0.10 |

- Galaxy light: axis ratio 0.90, major axis at position angle about +30° east of north, poorly constrained at this axis ratio (elliptical-annulus fit in F158); Legacy Surveys DR8 morphological type DEV.
- Flux ratio arc / counter-image: 1.00 ± 0.09 in F158, 1.06 in F129, 0.89 in F106, 0.94 in F087.
- A compact round object lies 2.16″ east of the galaxy (position angle +96°), F158 = 23.14 AB inside its footprint, F087−F158 = 0.43 ± 0.02. Whether it is a star or a galaxy was not determined.
- The galaxy-subtracted image has a negative lobe north of the core and a positive one at the core (see the residual cutouts): the simple annulus model does not describe the inner 0.5″ well.
- Orientation of the cutouts: north is 2.5° clockwise of the vertical axis, east to the left; pixel scale 0.055″.

## Inferred
- **Einstein radius.** A singular isothermal sphere centred on the galaxy and fitted to the two image centroids gives θ_E = 1.28″ with an image-plane rms of 0.17″ (one degree of freedom). Adding the ellipticity and orientation of the light (q = 0.90) gives θ_E = 1.27″ and rms 0.13″. Scattering both positions by 0.08″ changes θ_E by ± 0.05″. The rule declared beforehand asked for rms ≤ 0.15″: the ellipsoid with the light's shape passes, the sphere does not.
- **Mass scale, assuming the flagged photometric redshift z = 0.775 ± 0.065 for the deflector and a source redshift that is not measured:** θ_E corresponds to 9.8 kpc; the isothermal velocity dispersion is 343, 306 and 279 km/s for source redshifts 1.5, 2 and 3 (272 to 364 km/s over the redshift error), and the projected mass inside θ_E is 8.4, 6.7 and 5.5 × 10¹¹ M☉. These are high but possible values for a galaxy of this luminosity; the declared limit was 400 km/s.
- **Not consistent with the simplest model:** an isothermal sphere predicts the outer image 1.6 times brighter than the inner one; the measured ratio is 1.0. The inner feature sits next to the poorly modelled core, so its flux may be contaminated; this was not resolved.

## Confidence
Moderate, and a judgment call. That the two features are real sources on the sky is well established (four filters, both halves, an independent program). That they are two images of one background source is supported by the opposite positions at unequal radii, the matching colours, the tangential shapes and a workable position model, but it is not demonstrated: there is no source redshift, the flux ratio does not match the simplest model, and the deflector redshift carries catalogue quality flags. The blind controls give 0 of 80 false grades A or B, which bounds artefacts of the method, not astrophysical look-alikes.

Alternatives that remain:
- two star-forming arm segments or fragments of an off-centre ring in the galaxy itself (its Legacy Surveys type is DEV, and no disc is evident in the Roman images, but a faint one is not excluded);
- tidal debris from an interaction, possibly with the compact object 2.2″ east if that is a galaxy at the same redshift;
- two unrelated thin background or satellite galaxies that happen to lie tangentially on opposite sides.

## Left out
- Six other objects were graded B on real panels (four in the deep field, two in COSMOS) and are not part of this entry. None passes the position-model test (rms 0.35–0.91″ for the four deep-field ones) and their components differ in colour or have a nearby catalogued source at the galaxy's redshift. They are listed with reasons in `survivors.csv`.
- 261 machine-flagged deep-field targets below the viewing cap of 300 were not viewed; the injections indicate this costs about 0.4 percentage points of efficiency. The decision was recorded after the first batch was unblinded.
- The blue (non-deflector) sample and targets fainter than F158 = 20.5 within 1.5″ were not searched for lenses.
- Program 1062 was used only as a positive control on two sky cells (the Skydex candidate 1062_A is recovered at machine grade B; the lenscat lens DESJ0352-4928 is not); the other fields of the release were not searched.
- Only 11 of the 64 program-1084 visit coadds of this sky cell were used (the search plan), and F184 not at all; the deeper data were not measured.
- No pixel-level lens model, no point-spread-function deconvolution, no source reconstruction.

## Open questions
- A spectrum of the galaxy and of the arc (source redshift above the deflector's would settle most of it).
- A pixel-level lens model with a proper two-component light model of the galaxy, to test whether one source reproduces both features and their flux ratio.
- Whether the compact object 2.2″ east is a star (proper motion, point-source fit).
- A direct SIMBAD query and a literature search by position, which were not possible or not done here.

## Reproduce
All scripts, the rules file and the tables are attached under `findings/code/roman-j173416p731800-lens-candidate/`. `run_all.sh` lists the commands in order. The candidate is target 13 of sky cell 261p72x40y69 in program 1084:
- `11_assets.py 1084 261p72x40y69 13 <outdir> j1734 "4:arc,2:counter-image"` rebuilds the cutouts and `j1734_segments.csv`;
- `12_indep.py 1084 261p72x40y69 13 1088 f106 3 <prefix> "4:arc,2:counter-image"` rebuilds the independent check;
- `09_model.py "1.41,0.75;-0.70,-0.69" 0.90 -62.9 0.775` rebuilds the position model (offsets west and north in arcseconds).

The blind grades (`graded_1084.csv`, `graded_1049.csv`) were assigned by an AI agent looking at the panels; they are a record, not something a script regenerates.

## Corrections
None yet.
