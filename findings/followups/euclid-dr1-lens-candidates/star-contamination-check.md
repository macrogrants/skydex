---
parent: euclid-dr1-lens-candidates
id: star-contamination-check
title: "Star and catalogue check of the 22 point-source pairs: no reliable stellar motion in Gaia DR4, one pair independently reported"
kind: audit
author: "Tim Lantin (@timlantin)"
date: 2026-12-10
summary: "Gaia DR4 reaches 5 of the 44 images (4 pairs): none has a reliable 3-sigma parallax or proper motion; P213 has a 5-sigma motion with disturbed astrometry. P545 is J1808+7607 of He, Tang & Shu (arXiv:2611.39459). No public spectrum."
evidence:
  - label: Data checked
    value: "2026-12-10 UTC: Euclid DR1 MER and PHZ tables (IRSA), Gaia DR3 and DR4 (ESA archive), NOIRLab Source Catalog DR2, CatWISE2020, unWISE, DESI DR1, SDSS DR17 and DR19, LAMOST DR10, 10 lens and dual-quasar lists, Milliquas v8, SIMBAD, NED, Gaia lens-search tables"
  - label: Gaia coverage
    value: "5 of 44 images have a Gaia DR4 source (P138 A, P386 A, P355 A and B, P213 A). The other 39 images, VIS 21.1-23.5, have none within 0.5 arcsec, so Gaia does not test 18 of the 22 pairs at all"
  - label: Parallax and proper motion
    value: "P138 A, P386 A, P355 A, P355 B: parallax/error -1.2 to +1.2, proper motion 0.03-1.6 mas/yr (0.02-2.0 sigma), RUWE 0.96-1.05. P213 A: 8.6 mas/yr at 5.1 sigma, RUWE 1.51, excess noise 12.7 mas, 10 visibility periods, 0.64 arcsec companion"
  - label: Sensitivity control
    value: "Of 1,354 Gaia DR4 field sources with 20 < G < 21.3 and RUWE < 1.4 within 6 arcmin of the pairs, 1,202 (89%) reach 3 sigma in parallax or proper motion"
  - label: Known-lens control
    value: "10 Gaia DR4 images of DES J0405-3308, HE 0435-1223, SDSS J1004+4112 and Q0957+561: none reaches 3 sigma. In DR3 two images of DES J0405-3308 showed 6 and 10 sigma motions (RUWE 1.7 and 2.2) that DR4 removes"
  - label: Lens and quasar lists
    value: "P545 = J1808+7607 (0.01 arcsec; He, Tang & Shu, arXiv:2611.39459, 29 Nov 2026), a candidate there too. P355 is a two-source system in the Gaia FPR and DR4 lens-search tables, ungraded. No other pair within 5 arcsec of any list entry"
  - label: Spectra
    value: "No spectrum within 5 arcsec of any pair in DESI DR1, SDSS DR17 (SDSS, BOSS, eBOSS) or the SPARCL index. 15 pairs lie south of Dec -23, outside SDSS and LAMOST"
  - label: WISE colours
    value: "No pair is resolved by WISE. CatWISE2020 W1-W2 agrees with the parent to 0.01 mag, with errors of 0.02-0.31 mag; six pairs have errors above 0.17 mag and P291 has no W2 error (limit). P566 has a G = 19.7 star 2.8 arcsec away"
  - label: Lookups that failed
    value: "CDS Strasbourg and all VizieR mirrors (so the Gaia GraL X table was not matched); the live Gravitationally Lensed Quasar Database page (2024 archive copy used); SkyServer DR18; SkyServer DR19 for P566, P591, P462, P545 and P540; no ADS full-text search"
reported_to: "not yet"
reproduce:
  command: "bash findings/followups/euclid-dr1-lens-candidates/code/star-contamination-check/run_all.sh"
  files:
    - path: findings/followups/euclid-dr1-lens-candidates/code/star-contamination-check/run_all.sh
      label: Run order and the services that were offline
    - path: findings/followups/euclid-dr1-lens-candidates/code/star-contamination-check/common.py
      label: TAP helper; a failed lookup raises instead of returning zero rows
    - path: findings/followups/euclid-dr1-lens-candidates/code/star-contamination-check/01_components.py
      label: Euclid DR1 MER sources around each pair
    - path: findings/followups/euclid-dr1-lens-candidates/code/star-contamination-check/01b_pick_components.py
      label: Selects the two images of each pair (separation matches the parent to 0.02 arcsec)
    - path: findings/followups/euclid-dr1-lens-candidates/code/star-contamination-check/02_gaia.py
      label: Gaia DR3 and DR4 cone queries for pairs and known lenses
    - path: findings/followups/euclid-dr1-lens-candidates/code/star-contamination-check/03_gaia_assign.py
      label: 3-sigma tests, reliability flags and the field-star control
    - path: findings/followups/euclid-dr1-lens-candidates/code/star-contamination-check/04_wise_phz.py
      label: CatWISE2020, unWISE and Euclid PHZ class probabilities
    - path: findings/followups/euclid-dr1-lens-candidates/code/star-contamination-check/05_lensdb.py
      label: Match against 10 downloaded lens and dual-quasar lists, with positive and shifted-sky controls
    - path: findings/followups/euclid-dr1-lens-candidates/code/star-contamination-check/06_remote.py
      label: Milliquas v8, SIMBAD, NED and Gaia lens-search table cone queries
    - path: findings/followups/euclid-dr1-lens-candidates/code/star-contamination-check/07_spectra.py
      label: DESI DR1, SDSS, SPARCL and LAMOST spectrum search
    - path: findings/followups/euclid-dr1-lens-candidates/code/star-contamination-check/08_nsc_pm.py
      label: NOIRLab Source Catalog DR2 proper motions with a Gaia-star control
    - path: findings/followups/euclid-dr1-lens-candidates/code/star-contamination-check/09_summary.py
      label: Builds the per-pair table
    - path: findings/followups/euclid-dr1-lens-candidates/code/star-contamination-check/tables/per_pair_summary.csv
      label: Per-pair result table (all columns)
    - path: findings/followups/euclid-dr1-lens-candidates/code/star-contamination-check/tables/gaia_components.csv
      label: Gaia DR3 and DR4 astrometry per image, with flags
    - path: findings/followups/euclid-dr1-lens-candidates/code/star-contamination-check/tables/components.csv
      label: Euclid coordinates of both images of each pair
  data_inputs: "Public archives only: IRSA TAP (Euclid DR1, CatWISE2020, unWISE), ESA Gaia archive TAP (DR3, DR4, FPR), NOIRLab Data Lab TAP (NSC DR2, DESI DR1, SDSS DR17, SPARCL), SkyServer, LAMOST DR10 cone search, HEASARC (Milliquas v8), SIMBAD (CfA mirror), NED, Zenodo 19654904 and 15025832, arXiv 2611.39459, 2611.38152, 2206.07714, 2301.11080 lists"
---

## Findings

This audit asks two things about the 22 point-source pairs in the catalogue by Joshua Wolk (@WoshuaJolk): is either image a Galactic star, and is any pair already in a lens or dual-quasar list. Nothing here confirms or rules out a lens. All 22 stay candidates.

**What the parent had already done.** The catalogue file carries Gaia DR3 magnitudes and parallax and proper-motion significances for P138, P386 and P355, a Gaia magnitude for P213, Euclid star probabilities, and unWISE/CatWISE colours of the combined light. Its known-object check used NED, the Euclid ECLIPSE grades and published lensed-quasar lists. New here: Gaia DR4 astrometry (the first proper motions for P213 A and P355 B), a measured sensitivity for the star test, two papers posted after the parent's 26 November selection check, a spectrum search, and errors and blend checks on the WISE colours.

**Per-pair result.** A is the brighter image in VIS, B the fainter. "Untested" means no Gaia source exists for either image, so the astrometric test says nothing about that pair.

| Pair | Sep (″) | Star test (Gaia DR4) | Already catalogued | Public spectrum / redshift | W1−W2 (CatWISE, blend) | Euclid star prob. A/B |
|---|---|---|---|---|---|---|
| P222 | 0.85 | untested (neither image in Gaia) | no | none | 0.72 ± 0.17 | 0.99/0.98 |
| P189 | 1.51 | untested (neither image in Gaia) | no | none | 1.54 ± 0.02 | 0.67/0.95 |
| P191 | 2.26 | untested (neither image in Gaia) | no | none | 1.17 ± 0.06 | 0.00/0.00 |
| P138 | 2.37 | no evidence of a star: A only, B untested | image A in Gaia quasar lists (single source); not as a pair | none | 1.07 ± 0.05 | 0.00/0.00 |
| P564 | 0.49 | untested (neither image in Gaia) | no | none | 0.68 ± 0.04 | 0.46/0.91 |
| P207 | 1.05 | untested (neither image in Gaia) | no | none | 0.81 ± 0.06 | 0.01/0.03 |
| P215 | 1.06 | untested (neither image in Gaia) | no | none | 1.04 ± 0.07 | 0.00/0.00 |
| P386 | 1.07 | no evidence of a star: A only, B untested | image A in Gaia quasar lists (single source); not as a pair | none | 1.15 ± 0.08 | 0.00/0.07 |
| P196 | 1.02 | untested (neither image in Gaia) | no | none | 1.35 ± 0.06 | 0.00/0.00 |
| P236 | 1.17 | untested (neither image in Gaia) | no | none | 1.24 ± 0.05 | 0.00/0.00 |
| P291 | 0.37 | untested (neither image in Gaia) | no | none | 0.77 (W2 has no error: limit) | 0.39/0.50 |
| P355 | 3.36 | no evidence of a star: A and B | two-source quasar system in Gaia FPR and DR4 lens-search tables; ungraded | none | 1.17 ± 0.04 | 0.00/0.00 |
| P566 | 0.39 | untested (neither image in Gaia) | no | none | 0.64 ± 0.27 | 0.99/0.99 |
| P197 | 1.0 | untested (neither image in Gaia) | no | none | 1.30 ± 0.13 | 0.05/0.03 |
| P591 | 1.47 | untested (neither image in Gaia) | no | none | 0.76 ± 0.04 | 0.02/0.01 |
| P242 | 2.58 | untested (neither image in Gaia) | no | none | 0.96 ± 0.06 | 0.13/0.00 |
| P462 | 1.95 | untested (neither image in Gaia) | no | none | 0.65 ± 0.08 | 0.00/0.00 |
| P545 | 0.42 | untested (neither image in Gaia) | yes, as a candidate: J1808+7607, He, Tang & Shu (arXiv:2611.39459) | none | 1.31 ± 0.05 | 0.00/0.00 |
| P213 | 0.64 | inconclusive: 5.1σ motion on A, astrometry disturbed | no | none | 0.81 ± 0.26 | 0.86/0.80 |
| P214 | 2.06 | untested (neither image in Gaia) | no | none | 0.60 ± 0.18 | 0.01/0.05 |
| P365 | 1.51 | untested (neither image in Gaia) | no | none | 0.94 ± 0.31 | 0.57/0.12 |
| P540 | 2.71 | untested (neither image in Gaia) | no | none | 0.79 ± 0.19 | 0.95/0.97 |

**Astrometry.**
- The two images of each pair were recovered from the Euclid DR1 MER catalogue; all 22 separations match the parent to 0.02″.
- Test used: parallax/error ≥ 3, or a proper-motion chi-squared (two components, with their correlation) ≥ 11.83, which is a 3σ tail. A flag counts as reliable only with RUWE < 1.4 and no second image within 1.5″.
- P138 A (G = 20.67): parallax/error +1.2, proper motion 0.62 mas/yr (2.0σ), RUWE 1.01. P355 A (G = 20.21): −0.7, 0.03 mas/yr (0.02σ), RUWE 0.98. P355 B (G = 21.08): −1.2, 1.6 mas/yr (1.1σ), RUWE 0.96. P386 A (G = 20.76): −0.1, 0.28 mas/yr (0.5σ), RUWE 1.05, with image B 1.07″ away. DR3 gave nulls for P138 A, P386 A and P355 A as well, so the result holds in the first half of the Gaia data and in the full set.
- These nulls are informative: 89% of faint Gaia DR4 field sources near the pairs (1,202 of 1,354; 20 < G < 21.3, RUWE < 1.4, within 6′) reach 3σ. That sample includes some galaxies and quasars, so the rate for true stars is at least this high.
- P213 A (G = 21.35) is the one flag: proper motion 8.5 ± 1.9 mas/yr in RA and 0.9 ± 4.2 in Dec, chi-squared 29.7 (5.1σ), parallax 10.6 ± 6.0 mas (1.8σ). The solution is poor: RUWE 1.51, astrometric excess noise 12.7 mas, 10 visibility periods, and image B sits 0.64″ away and 1.3 mag fainter. The motion points at position angle 84° and image B lies at 264°, so the motion runs along the pair axis to within the ±26° the errors allow, as a blending artefact would. Treat P213 as inconclusive. A star is not excluded and not shown.
- Caveat, demonstrated on a known lens: two images of the quadruple lensed quasar DES J0405-3308 show proper motions of 8 and 13 mas/yr at 6σ and 10σ in Gaia DR3, with RUWE 1.7 and 2.2. In DR4 the same images drop to 1.7σ and 0.9σ. Close pairs can produce false motions of the size seen in P213 A.
- NOIRLab Source Catalog DR2 gives ground-based proper motions for 17 pairs, mostly of the blend, with 1σ errors of 1.5–27 mas/yr (P591: 334 mas/yr, no constraint). Its control works (56 of 58 Gaia stars moving faster than 10 mas/yr are recovered at 3σ; median difference from Gaia 1.8 mas/yr). One row reaches 3σ: P138 A at 11.6 ± 3.0 mas/yr, which Gaia DR4 contradicts (0.62 mas/yr, RUWE 1.01), so it is taken as a false positive. For P213 the blend moves 5.8 ± 4.0 mas/yr, which neither supports nor contradicts Gaia. No other row reaches 3σ; with these errors that excludes only motions above roughly 5–80 mas/yr, depending on the pair. P462, P540, P545, P564 and P566 have no NSC motion.
- CatWISE2020 motions have errors of 11–245 mas/yr (median 39) and none reaches 3σ. They would catch a nearby dwarf like LP 944-20 (recovered at 426 mas/yr) and nothing slower.

**Lens and quasar lists.**
- P545 matches J1808+7607 (RA 272.15167, Dec +76.13165, separation 0.42″) in He, Tang & Shu, "Searching for lensed quasars in Euclid DR1-Foundation I" (arXiv:2611.39459, submitted 29 November 2026), to 0.01″. That paper lists it as one of 26 new candidates from its own Euclid DR1 search. It is an independent selection of the same pair and carries no spectrum, so it is not a confirmation. None of that paper's other 25 candidates is in the parent list.
- P355 is recorded as a two-source system around a quasar candidate in the Gaia Focused Product Release table `gaiafpr.lens_candidates` (DR3Gaia061847.472-484135.44) and in Gaia DR4 `grav_lens_component` (DR4Gaia061847.472-484135.45, mean HESIOD score 0.56 against a mean of 0.55 for all 114,666 two-source systems). These tables hold every multi-source system near a quasar candidate; neither grades P355 as a lens candidate, and its name is absent from the candidate tables in the FPR paper's source. Image A is a Gaia DR4 quasar candidate (class probability 0.99997, AGN variability score 0.84) and is in Gaia-CRF4.
- P138 A and P386 A are single-source entries in the Gaia FPR table (P386 A also in the DR4 one) and both are in Gaia-CRF4, which supports a quasar for those images. Gaia's low-resolution redshift estimates for P138 A, P386 A, P355 A and P355 B all carry warning flags and change between DR3 and DR4 (P355 A: 1.21 then 1.60), so none is quoted as a redshift.
- No pair lies within 5″ of an entry in: the Gravitationally Lensed Quasar Database of Lemon et al. (217 systems, archived copy of 11 October 2024), lenscat (32,838 entries), Lemon et al. 2023 (186 observed targets), Dawes et al. 2023 (436 candidates), He et al. 2023 (971 candidates and 57 known lenses), Cooper, Belokurov & Koposov (arXiv:2611.38152, 436 dual and lensed candidates), the Euclid DR1 ECLIPSE catalogue (26,662 objects, grades A to C and X), the Euclid Q1 Strong Lensing Discovery Engine list (2,584 objects), Milliquas v8 or SIMBAD. NED holds only AllWISE source entries at 15 of the pairs (two typed as galaxies, P207 and P386), none typed as a quasar or lens and none with a redshift.
- Controls: DES J0405-3308, HE 0435-1223, SDSS J1004+4112 and Q0957+561 are recovered by the lists that should contain them; all 22 positions shifted 3′ north return zero matches in every list and service.

**Spectra.** No DESI DR1 fibre, SDSS DR17 spectrum (SDSS, BOSS, eBOSS) or SPARCL entry lies within 5″ of any pair, so no public redshift exists for any image and fibre blending does not arise. The same queries return the known spectra of HE 0435-1223 (DESI, z = 1.697), Q0957+561 (DESI and BOSS, z = 1.418 and 1.417) and SDSS J1004+4112 (z = 1.731 and 1.738). Fifteen pairs lie south of Dec −23°, outside SDSS and LAMOST. LAMOST DR10 has no spectrum within 5″ of any of the 22 positions, as expected for objects this faint; a known LAMOST star is returned by the same call. SDSS DR19 (SkyServer) returned no spectrum for P564 and P386 and the known spectra of Q0957+561; the service failed or was not reached for the other five northern pairs, so SDSS-V spectra of P566, P591, P462, P545 and P540 remain unchecked.

**WISE colours.**
- WISE cannot separate any pair (beam about 6″, widest pair 3.4″), so every colour is for combined light. CatWISE2020 reproduces the parent's W1−W2 to 0.01 mag.
- The errors matter for six faint pairs: P222 0.72 ± 0.17, P540 0.79 ± 0.19, P214 0.60 ± 0.18, P213 0.81 ± 0.26, P566 0.64 ± 0.27, P365 0.94 ± 0.31. Each is redder than a normal star (W1−W2 near 0) at 2.4–4.3σ, and none is separated from the 0.6 quasar cut by more than 1.1σ.
- P291: W2 is undetected (S/N 1.6, no catalogued error), so 0.77 is an upper limit on W1−W2.
- P222 (tier A): the CatWISE source (W1 S/N 13) sits 2.6″ south of the pair midpoint. The only Euclid object nearer to it lies 0.75″ away, has no VIS flux and is about 30 times fainter than the pair in H. Whether the WISE colour belongs to the pair is uncertain. Euclid's own classifier gives both P222 images a star probability of 0.99 and 0.98.
- P566: a G = 19.7 Gaia star with an 8.6 mas/yr proper motion lies 2.8″ from the pair and is 2 mag brighter in W1. unWISE lists only that star (W1−W2 = 0.10); CatWISE splits off a W1 = 18.7 source near the pair.
- P564: a brighter source with W1−W2 = −0.04 lies 5.4″ away, and unWISE assigns the pair's source only 24% and 42% of the flux in its own beam.
- The M9 dwarf LP 944-20 has W1−W2 = 0.36 in CatWISE, a reminder that late-type dwarfs are redder than 0.

**Euclid star probability.** The PHZ classifier reproduces the parent's values and flags both images as star-like (above 0.79) in P222, P566, P540 and P213. It also gives 0.67 and 0.95 to the two images of P189, where the parent detects a broad emission line at S/N 86 in both, so a high star probability does not by itself mark a star. The classifier's quasar probability is zero for all 44 images and looks unpopulated.

**Bottom line.**
- Star-contaminated on reliable evidence: none.
- Inconclusive: P213 (flagged motion, disturbed astrometry, star-like Euclid class, colour error 0.26).
- No evidence of a star where Gaia can test: P355 (both images), P138 A, P386 A.
- Untested by Gaia: the other 18 pairs. Among them P222, P566 and P540 have star-like Euclid classes and weak or contaminated WISE colours, so a pair of stars is a live alternative there.
- Already catalogued: P545 as a candidate by He, Tang & Shu; P355 as an ungraded Gaia multi-source system.
- Public redshifts: none.

**Limits.**
- Gaia tests 5 of 44 images. For the rest, the bound is NSC DR2's, which is loose.
- The Gravitationally Lensed Quasar Database was checked from a 2024 archive copy because the live site returned HTTP 500. The Gaia GraL X catalogue (Ducourant et al. 2026, 364 systems) is hosted at CDS, which was offline, so it was not matched directly; He, Tang & Shu used it as their reference list and still report J1808+7607 as new.
- No ADS full-text search was run (no token). Lens lists that exist only inside PDFs were not searched.
- The 9 galaxy-arc candidates were not examined.

Produced with AI assistance (Claude Code). Thanks to Joshua Wolk (@WoshuaJolk) for publishing the catalogue file, and to ESA Euclid, ESA Gaia (DPAC), NOIRLab Astro Data Lab, IRSA, HEASARC, NED, SIMBAD, DESI, SDSS, LAMOST, the CatWISE and unWISE teams, lenscat, and the authors of the lists named above.
