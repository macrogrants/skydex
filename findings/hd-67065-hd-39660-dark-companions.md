---
id: hd-67065-hd-39660-dark-companions
name: HD 67065 & HD 39660
batch_count: 2
short_description: Two bright F0 subgiants with ~1.8-Sun invisible companions, above the white-dwarf limit
subtitle: Gaia DR4 dark-companion candidates · equal-mass twin binaries ruled out at 3.5σ / 3.4σ · the SPHEREx infrared rise is a detector seam
claim: HD 67065 (HIP 39785) and HD 39660 (HIP 28054) are dark-companion candidates — not detections — each
  an F0 subgiant whose Gaia DR4 astrometric orbit requires a 1.82 / 1.77 M☉ companion contributing under
  2% of the G-band light, above the 1.4 M☉ white-dwarf limit and inconsistent with an equal-mass twin binary.
claim_type: new discovery
status: candidate
kind: dark-companion-candidates
moving: false
discoverer: Angad Gill (@gillasg)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 121.952208
  dec_deg: 38.580606
identifiers:
- HD 67065
- HIP 39785
- TYC 2973-103-1
- SAO 60578
- BD+38 1861
- 2MASS J08074851+3834502
- TIC 159140331
- Gaia DR4 908925688127793792
- HD 39660
- HIP 28054
- TYC 2920-201-1
- SAO 40707
- BD+41 1304
- 2MASS J05555658+4119240
- TIC 354390353
- Gaia DR4 192035070208792832
images:
  cutouts:
  - src: findings/assets/hd-67065-hd-39660-dark-companions/hd67065_sky.webp
    label: HD 67065 · Pan-STARRS1 g+r+i, DSS2 colour, AllWISE W1 · 1' panels
  - src: findings/assets/hd-67065-hd-39660-dark-companions/hd39660_sky.webp
    label: HD 39660 · Pan-STARRS1 g+r+i, DSS2 colour, AllWISE W1 · 1' panels
  - src: findings/assets/hd-67065-hd-39660-dark-companions/spherex_stamps.webp
    label: Raw SPHEREx DR1 7x7 pixels · 3.293 µm (centre blanked) vs 3.833 µm (centre bright)
  - src: findings/assets/hd-67065-hd-39660-dark-companions/orbit_fit.webp
    label: Gaia DR4 photocentre ellipses, SB1 RV solution, Hipparcos–Gaia PM residuals
  cutout_label: DSS2 OPTICAL COLOR · 1.0' FOV (N up, E left)
  fov_arcsec: 60.0
  scale_label: 1' (~0.06 pc at 189 pc)
  figure: findings/assets/hd-67065-hd-39660-dark-companions/hero.webp
  figure_caption: HD 67065 (left) and HD 39660 (right), DSS2 colour, 1 arcmin across. Gaia DR4
    gives 1,433 d and 351.6 d photocentre orbits with 1.82 and 1.77 M☉ companions, while the
    companion light stays under 2% of the G band.
summary_rows:
- label: pair
  value: 2 / 2 F0 IV subgiants · G 7.05 & 6.60
  dim: 189 pc & 164 pc · Gaia DR4 NSS orbits
- label: orbit
  value: P 1433.3 d (e 0.57) · P 351.6 d (e 0.39)
  dim: a0 9.09 & 4.22 mas · i 58.9° & 91.3°
- label: companion mass
  value: 1.82 (1.72–1.92) & 1.77 (1.73–1.82) M☉
  dim: both above the 1.4 M☉ white-dwarf limit
- label: light budget
  value: < 2% of G band (84% upper limits)
  dim: β = -0.056 / -0.077 · β_upper84 = -0.033 / -0.047
- label: twin test
  value: 0.9+0.9 M☉ pair gives 2.50% / 2.39% of G
  dim: above the 2% bound; hiding needs L1 > ~68 L☉
- label: infrared check
  value: SPHEREx rise is a detector seam
  dim: 0/68 centre pixels below 3.83 µm · W2 match 98% / 94%
viewer_data:
  export_pill: 2 dark-companion candidates · M2 = 1.82 / 1.77 M☉ · < 2% of G-band light
known_check:
  date: '2026-12-11'
  sources:
  - SIMBAD (Harvard mirror TAP; otype, hierarchy, bibliographic notes, 72" cone)
  - ESO ist.xshooter, ESO HARPS/UVES, GES DR5, HARPS_RVCAT, AMBRE-HARPS archives
  - APOGEE DR17 (exact Gaia EDR3 source_id), LAMOST DR10/DR12, GALAH DR4, DESI DR1 MWS
  - Keck/KOA HIRES, ESO FEROS (no table published)
  - Gaia DR4 source, NSS orbit, nss_masses, spurious_signal, ap_rvs_epoch tables
  - CDS/VizieR SB9, WDS and Tycho-2 (attempted 2026-12-11)
  result: 0 of 2 spectroscopically testable - no archival spectrum or binarity note exists for
    either star in any queried archive. SIMBAD shows no companion within 72", no hierarchy, no
    SB note. SB9, WDS and Tycho-2 remain unqueried (CDS Strasbourg TAP timeouts, web 404s, Harvard
    mirror backend errors on 2026-12-11), so they are not clear, only unchecked.
reported_to: 'not yet'
credit:
  observed_by: ESA Gaia (DR3/DR4 astrometry and RVS), NASA SPHEREx DR1, AllWISE, Pan-STARRS1, DSS2, Hipparcos and the Hipparcos–Gaia Catalog of Accelerations (Brandt 2021)
  measured_by: ESA Gaia DPAC (NSS astrometric orbits, nss_masses, RVS), SPHEREx DR1 cubes, AllWISE Atlas
  found_by: Angad Gill
data:
  survey: ESA Gaia Data Release 4 + NASA SPHEREx DR1 + AllWISE + Pan-STARRS1 + DSS2
  release: Gaia DR4 NSS (2016-2020 window), SPHEREx DR1 cubes, AllWISE Atlas, PS1 DR2 stacks
  usage_rules: Public archival releases; cutouts and cube pixels used for display and validation only, no re-publication of survey data beyond the compressed panels in this entry.
reproduce:
  command: python3 findings/code/hd-67065-hd-39660-dark-companions/twin_exclusion_check.py
  files:
  - path: findings/code/hd-67065-hd-39660-dark-companions/twin_exclusion_check.py
    label: Twin-star exclusion arithmetic (absolute magnitude, luminosity, beta_G, hiding threshold)
  - path: findings/code/hd-67065-hd-39660-dark-companions/results.json
    label: Derived table for both stars (distances, M_G0, L1, beta_G, beta_bol)
  data_inputs: Gaia DR4 TAP (gaiadr4.nss_two_body_orbit, nss_masses, ap_rvs_epoch), NASA SPHEREx
    DR1 cube tiles (channel 62 / detector 4 at 3.293 µm, channel 68 / detector 5 at 3.833 µm),
    IRSA AllWISE Atlas tiles, Pan-STARRS1 stacks via STScI fitscut, DSS2 colour via CDS Alasky.
---

## Evidence

Two bright, otherwise ordinary-looking F0 subgiants each carry a Gaia DR4
astrometric orbit that a normal star cannot explain.

- **Independent orbit solutions agree.** For HD 67065 the astrometric solution
  gives `P = 1433.32 ± 0.83 d` with `K_dark ≈ 13.9 km/s`; the RV-only SB1 orbit
  gives `P = 1434.5 d` and `K1 = 14.1 ± 0.53 km/s`. For HD 39660 the astrometric
  period is `351.58 ± 0.19 d` and the SB1 orbit gives `P = 352.41 ± 0.43 d` with
  `K1 = 22.97 ± 0.29 km/s` (Δω = 182.8°, as expected for the opposite node). Two
  different data sets, one with no parallax degeneracy, land on the same period
  and amplitude.
- **The long baseline shows no outer perturber.** The 24.4-year Hipparcos–Gaia
  (HGCA) long-term proper motion matches the DR4 barycentre proper motion within
  1.5σ for both stars: `(−0.067 ± 0.047, +0.019 ± 0.032) mas/yr` for HD 67065
  and `(−0.038 ± 0.027, +0.029 ± 0.019) mas/yr` for HD 39660 (HGCA χ² = 3.36,
  clean). The reflex motion is the inner orbit, not a distant third body.
- **An equal-mass twin binary is ruled out by the light budget.** See the
  arithmetic below: two 0.9 M☉ main-sequence stars would supply 2.50% / 2.39% of
  the G-band light, above the < 2% bound from the Gaia RVS-versus-astrometry
  test, about 3.5σ / 3.4σ from the measured value.
- **The apparent infrared excess is an instrument artefact, not a cool
  companion.** SPHEREx DR1 flux rises steeply toward 5 µm in the first pass.
  In the DR1 cubes the centre pixel is blank, in all 68 detector-1-to-4 channels
  shortward of 3.83 µm, for both stars, because a bright core saturates the
  detector. Aperture fluxes below that seam therefore retain only PSF wings,
  about 10% of the flux. At the detector-5 boundary (3.833 µm) the measured flux
  steps up by a factor 7.8 (HD 67065) and 7.5 (HD 39660) in a single channel, a
  faint control star in the same cubes shows no step, and the above-seam SPHEREx
  flux matches the AllWISE W2 flux at 98% and 94%. Blue flux is lost below the
  seam; nothing is gained above it.

## Measured

| | HD 67065 | HD 39660 |
|---|---|---|
| Gaia DR4 `source_id` | `908925688127793792` | `192035070208792832` |
| Position (J2000) | 08 07 48.53 +38 34 50.18 | 05 55 56.60 +41 19 23.94 |
| G / BP−RP (mag) | 7.054 / 0.450 | 6.596 / 0.404 |
| Parallax ϖ (mas) | 5.296 ± 0.025 (188.8 pc) | 6.092 ± 0.087 (164.1 pc) |
| Spectral type (SIMBAD) | F0, subgiant from M_G0 = 0.60 | F0, subgiant from M_G0 = 0.55 |
| NSS period P (d) | 1433.32 ± 0.83 | 351.58 ± 0.19 |
| Eccentricity e | 0.565 ± 0.004 | 0.387 ± 0.010 |
| Photocentre semi-major a0 (mas) | 9.094 ± 0.023 | 4.221 ± 0.034 |
| Inclination i | 58.9° | 91.3° |
| Catalogue mass M1 (M☉) | 2.21 | 2.24 |
| Catalogue mass M2 (M☉) | 1.82 (1.72–1.92) | 1.77 (1.73–1.82) |
| Mass ratio q | 0.82 | 0.79 |
| SB1 K1 (km/s) | 14.1 ± 0.53 | 22.97 ± 0.29 |
| SB1 γ (km/s) | −6.62 | +0.42 |
| Light-fraction audit β | −0.056 | −0.077 |
| 84% upper limit β_upper84 | −0.033 | −0.047 |
| HGCA PM residual (mas/yr) | (−0.067 ± 0.047, +0.019 ± 0.032) | (−0.038 ± 0.027, +0.029 ± 0.019) |

Photometry used in the SED and twin tests (Gaia DR4, 2MASS, AllWISE; all in mag):
HD 67065 U/B/V —/7.41/7.08, J/H/Ks 6.441/6.303/6.273, W1/W2/W3 6.226/6.146/6.259;
HD 39660 U/B/V 7.04/6.91/6.63, J/H/Ks 5.985/5.839/5.814, W1/W2/W3 5.851/5.735/5.840.

SPHEREx DR1 raw cube values at the seam: channel 62 (3.293 µm, detector 4)
centre pixel NaN for both stars; channel 68 (3.833 µm, detector 5) centre pixel
128 MJy/sr (HD 67065) and 153 MJy/sr (HD 39660) on an identical 0–160 MJy/sr
stretch. All 68 centre pixels below 3.83 µm are blank for both targets, while
the AllWISE W2 comparison above the seam returns 98% and 94%.

Primary parameters from DR4 Apsis (XP): HD 67065 `Teff = 7345 K, logg = 3.88,
[M/H] = +0.25, A_G = 0.078`; HD 39660 `Teff = 7098 K, logg = 3.56, [M/H] = +0.10,
A_G = −0.027`. Both are F0 IV subgiants, `L1 ≈ 48` and `≈ 50 L☉`, `R1 ≈ 4.3`
and `≈ 4.7 R☉`.

### The twin-star arithmetic

The obvious impostor is an unresolved pair of ordinary stars totalling a
similar mass, whose combined light masquerades as part of the primary. Take the
most favourable case: two equal 0.9 M☉ main-sequence stars, each about 0.70 L☉
and `M_G ≈ 5.33`, so the pair sits at `M_G = 4.57` and 1.40 L☉.

- **HD 67065:** `M_G0 = 0.60`, `L1 ≈ 48 L☉`. The twin pair would supply
  `β_G = 2.50%` of the G-band light, above the < 2% bound
  (`β_upper84 = −0.033`), placing the twin prediction about 3.5σ from the
  measured value. Hiding the pair under 2% needs `L1 > ~68 L☉` (`M_G0 < ~0.0`);
  the observed luminosity misses that by more than 0.5 mag.
- **HD 39660:** `M_G0 = 0.55`, `L1 ≈ 50 L☉`. The twin prediction is
  `β_G = 2.39%`, again above the bound (`β_upper84 = −0.047`), about 3.4σ away,
  and the same `L1 > ~68 L☉` hiding condition fails.

Both primaries are subgiants, not giants luminous enough to swallow a twin
pair's light, so the exclusion holds. `twin_exclusion_check.py` recomputes the
chain from the catalogue values and prints 2.51% / 2.40% (reported 2.50% /
2.39%, a 0.01 percentage-point rounding difference) with a 68.6 L☉ bolometric
hiding threshold.

## Inferred

- If the astrometric orbits are real, the companions have `M2 = 1.82` and
  `1.77 M☉` (16th–84th percentile ranges 1.72–1.92 and 1.73–1.82 M☉), both
  above the `1.4 M☉` white-dwarf limit.
- A main-sequence star of that mass at these periods would contribute far more
  than 2% of the G-band light, and an equal-mass pair is excluded by the
  arithmetic above. A companion that is both that heavy and that faint must be
  compact — a massive white dwarf, or something more exotic.
- Both are therefore **dark-companion candidates, not detections**. Nothing here
  measures the companion's light directly; the darkness is an upper limit from
  the RVS-versus-astrometry audit plus the SED tests.

## Confidence

Moderate. The orbital signal is strong (NSS significance 396.0 and 123.3; a0
measured to 0.3% and 0.8%), the RV-only and astrometry-only solutions agree in
period and amplitude, and the 24-year HGCA baseline is consistent with the DR4
barycentre. The weakness is that neither companion has ever been seen
spectroscopically: the darkness rests on a light-fraction upper limit, not on a
measured spectrum, and the twin exclusion is a 3.4–3.5σ result against a model
(two 0.9 M☉ stars) rather than a null detection. Both entries stay `candidate`.

## Left out

- **No DR4 epoch radial velocities.** `gaiadr4.ap_rvs_epoch` and
  `vari_epoch_radial_velocity` return 0 rows for both `source_id`s, so the RV
  panels in `orbit_fit.webp` are evaluated from the published SB1 elements and
  are labelled as solutions, not fitted points.
- **Saturated optical cores are not photometry.** Both stars saturate the
  Pan-STARRS1 stacks and the DSS2 plate cores; the cutouts are shown for
  position and context only. All photometry in the tables is catalogued
  AllWISE, 2MASS and Gaia.
- **No revised DR3-based luminosity.** HD 39660's DR3 five-parameter parallax
  (7.976 mas) is orbit-contaminated, so its luminosity uses the NSS parallax.

## Open questions

1. **No archival spectrum exists for either star (0 of 2 spectroscopically
   testable).** Darkness rests on Gaia catalogue RVS scatter versus astrometry
   plus the SED tests above; a single spectrum (SB2 check, or epoch RVs at the
   predicted phases) would settle these candidates, and would refute them if a
   luminous companion or a collapsed RV amplitude appeared.
2. **HD 39660's period (351.6 d) sits within 4% of one year**, on the
   parallax/orbit degeneracy axis (parallax correlations up to 0.78, maximum
   orbit correlation 0.995; its DR3 five-parameter parallax of 7.976 mas shifts
   to the NSS value of 6.092 mas once the orbit is fitted). The RV-only orbit
   agreement and the clean HGCA baseline (χ² = 3.36) keep the orbit standing,
   but its mass precision carries this degeneracy. HD 67065 carries its own
   weakest points (orbital goodness-of-fit 5.92; SB1 bootstrap probability
   0.889).
3. **SB9, WDS and Tycho-2 are unqueried, not clear.** CDS Strasbourg was
   unreachable on 2026-12-11 (TAP timeouts, web endpoints 404; the Harvard
   mirror errors on Tycho-2/SB9 and returns no WDS rows). A direct SB9 / WDS /
   Tycho-2 query, when CDS recovers, remains an open check for both stars — as
   does any archival spectrum, the single observation that would confirm or kill
   either candidate.

## Reproduce

```bash
python3 findings/code/hd-67065-hd-39660-dark-companions/twin_exclusion_check.py
# writes the derived table with --json results.json
```

The script uses only catalogue values quoted above and prints the absolute
magnitude, luminosity, twin light fraction and hiding threshold for both stars.
The images were rebuilt from live survey data (Pan-STARRS1 stacks, DSS2 colour,
AllWISE W1 and W2 Atlas tiles, SPHEREx DR1 cube pixels read by HTTP range
requests) and the stored Gaia DR4 solutions; each panel is a real telescope or
cube product, with the survey credit rendered on the image.

## Corrections

- **2026-12-11:** First posting. Visuals rebuilt from live survey data the same
  day; the earlier infographic hero was discarded.
