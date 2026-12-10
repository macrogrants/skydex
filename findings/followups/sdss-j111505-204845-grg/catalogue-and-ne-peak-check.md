---
parent: sdss-j111505-204845-grg
id: catalogue-and-ne-peak-check
title: "Catalogue check: no published match in 25 lists, including a LoTSS-DR3 one; NE-lobe origin still open"
kind: follow-up
author: "Tim Lantin (@timlantin)"
date: 2026-12-10
summary: "No entry for this source in 25 giant-radio-galaxy and double-source catalogues, including the LoTSS-DR3 list of Manik et al. (arXiv:2611.13185, nearest row 28.2 arcmin). The two NE-peak galaxies have no public spectrum; the NE lobe's origin stays open."
evidence:
  - label: Data checked
    value: "2026-12-10 UTC: 21 VizieR catalogues (47 tables, IDIA mirror), 4 journal/e-print tables, NED, SIMBAD, arXiv listings; DESI DR1, SDSS DR17/DR18, Legacy Surveys DR9/DR10/DR11; LoTSS-DR3, FIRST, VLASS 1.2 images"
  - label: Giant-radio-galaxy catalogues
    value: "0 rows within 5 arcmin of the host in every giant-radio-galaxy table. Nearest entries: 19.81 arcmin (Andernach+ 2025, J1113+2100), 28.19 arcmin (Manik+ 2026, No. 1082 J111331+210616), 40.31 arcmin (Lao+ 2026, J1117+2039)"
  - label: Only positional hit
    value: "van Velzen+ 2015 (J/MNRAS/446/2985 tablea1, recno 23953) at 0.345 arcmin: the 46-arcsec pair the parent already lists, with no host or redshift"
  - label: Query validation
    value: "All 37 positional VizieR tables return a member row through the same cone path; 3C 236 or Alcyoneus recovered by name in 8 catalogues; the Lao+ 2026 match reproduces the parent's 40 arcmin"
  - label: NE-peak galaxies
    value: "A = SDSS J111510.50+205007.1 (2.5 arcsec from the 6-arcsec NE peak, r = 22.73); B = SDSS J111510.11+205005.0 (5.3 arcsec, r = 21.10). No spectrum of either in DESI DR1 or SDSS DR17/DR18"
  - label: Photometric redshifts
    value: "Legacy Surveys DR10: A 0.769 +/- 0.132, B 0.506 +/- 0.145. SDSS DR17: A 0.626 +/- 0.075 (photoErrorClass -7), B 0.640 +/- 0.159. The host z = 0.6633 lies inside every Legacy Surveys 95% interval"
  - label: Compact core at A or B
    value: "FIRST: A 0.39 +/- 0.15, B 0.30 +/- 0.15 mJy/beam. VLASS 1.2: A 0.46 +/- 0.20 (2.3 sigma), B 0.25 +/- 0.20 mJy/beam; 3-sigma limit 0.60 mJy/beam. No detection; host core recovered at 8.1 and 5.5 sigma"
  - label: Controls
    value: "3,000 blank positions per image: 0.97% reach the VLASS value at A, 0.4% the FIRST value at A; injected 5-sigma point sources recovered at 5.9-7.4 sigma"
  - label: Lookups that failed
    value: "CADC and NRAO VLASS services (so epochs 2.2 and 3.2 were not re-measured), CDS Strasbourg, all-VizieR cone, SkyServer DR19, SPARCL, VizieR VLASS catalogues; no ADS token, so no ADS full-text search"
reported_to: "not yet"
reproduce:
  command: "bash findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/run_all.sh"
  files:
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/run_all.sh
      label: Run order, inputs and the services that were offline
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/common.py
      label: Host position and redshift quoted from the parent
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/05_grg_catalogues.py
      label: VizieR cone match with same-table validation and whole-table nearest neighbour
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/06_vizier_named_and_allsky.py
      label: Named validation on 3C 236 and Alcyoneus
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/09_manik2026.py
      label: Match against Table 1 of Manik et al., arXiv:2611.13185
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/09b_lao2026.py
      label: Match against Table 1 of Lao et al. 2026
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/09c_mrt_match.py
      label: Match against Bhukta et al. 2024 and Manik et al. 2025 journal tables
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/10_ned_simbad.py
      label: NED and SIMBAD cone searches with a 3C 236 control
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/08_arxiv.py
      label: arXiv listing search
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/02_lotss.py
      label: LoTSS-DR3 cutouts, lobe peaks and PyBDSF rows
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/03_optical.py
      label: DESI DR1, SDSS DR17 and Legacy Surveys photo-z queries
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/03c_skyserver.py
      label: SDSS PhotoObj and Photoz at the NE peak
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/07_radio_fetch.py
      label: FIRST, NVSS and VLASS 1.2 cutouts from fallback services
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/11_radio_measure.py
      label: Core measurement with blank-sky control and injection
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/12_ne_local_peaks.py
      label: Local peaks near the NE lobe and two-point spectral indices
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/15_cross_check.py
      label: FIRST against VLASS 1.2 cross-check of the marginal features
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/16_chance_alignment.py
      label: Chance-alignment rate of galaxies with a random position
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/tables/grg_catalogue_match.csv
      label: Per-table result for the 21 VizieR catalogues
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/tables/grg_named_validation.csv
      label: Which catalogues return 3C 236 and Alcyoneus
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/tables/manik2026_match.json
      label: Nearest rows in Manik et al. 2026
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/tables/journal_mrt_match.csv
      label: Nearest rows in the three journal tables
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/tables/ne_galaxies_photoz.csv
      label: Photometric redshifts of galaxies A and B as published
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/tables/radio_core_check.csv
      label: Radio measurements at the host, A, B and the lobe peaks
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/tables/radio_core_control.csv
      label: Blank-sky control statistics per image
    - path: findings/followups/sdss-j111505-204845-grg/code/catalogue-and-ne-peak-check/tables/lotss_dr3_gaussians.csv
      label: LoTSS-DR3 PyBDSF Gaussians within 5 arcmin
  data_inputs: "VizieR (vizier.idia.ac.za mirror), NED, SIMBAD (CfA mirror), arXiv API, AAS journal machine-readable tables, ASTRON VO (LoTSS-DR3), lofar-surveys.org cutouts, Astro Data Lab (DESI DR1, SDSS DR17, Legacy Surveys DR9-DR11), SDSS SkyServer, NASA SkyView (FIRST, NVSS), Legacy Surveys viewer (VLASS 1.2). All accessed 2026-12-10 UTC."
---

## Findings

Follow-up to the finding by Paul Barbaste (@Paulhb7), addressing its two open questions with public data. Produced with AI assistance (Claude Code); the numbers below come from the attached scripts and tables. The source remains a candidate.

**1. Is it already catalogued as a giant radio galaxy? No match found.**

- **VizieR.** 21 catalogues (47 tables) were searched: 17 giant-radio-galaxy or giant-radio-quasar lists (Schoenmakers+ 2001; Saripalli+ 2005; Kuźmicz+ 2012, 2018, 2021; Proctor 2016; Dabhade+ 2020 LoTSS and SAGAN I; Andernach+ 2021, 2025; Mahato+ 2022; Simonte+ 2022, 2024; Oei+ 2023, 2024; Mostert+ 2024; Dabhade+ 2025) and 4 double-source lists (Gordon+ 2023 DRAGNs; van Velzen+ 2015; Xu+ 2022; Pan+ 2026). A 5′ cone on the host returns 0 rows in every table except van Velzen+ 2015, recno 23953 at 168.77161738 +20.80751561 (0.345′ from the host), which is the compact pair the parent already reports. Each small table was also downloaded whole and matched locally against the host and both lobe peaks. Nearest rows to the host: Andernach+ 2025 row 69, J1113+2100, 19.81′; Gordon+ 2023 table6, J111456.90+201000.8, 38.80′; Mostert+ 2024 recno 10859, 96.30′; Oei+ 2023 J110953.64+230715.8, 156.29′.
- **A LoTSS-DR3 giant catalogue exists and does not contain it.** Manik, Bhukta, Pal et al., arXiv:2611.13185v1 (submitted 2026-11-09), list 2333 giants from a visual search of LoTSS-DR3. All 2333 rows of their Table 1 were parsed from the e-print source. Nearest row: No. 1082, J111331+210616 (168.38033 +21.10435, z = 0.958, DESI photometric), 28.19′ away. Their list holds only sources they regard as newly identified, so absence means they did not report this one.
- **Journal tables not on VizieR.** Lao+ 2026 (ApJS 286, 14; 5595 rows): nearest J1117+2039 at 40.31′, which reproduces the parent's "40′". Bhukta+ 2024 (ApJS 273, 30; 34 rows): nearest 456′. Manik+ 2025 (ApJS 281, 34; 53 + 316 rows): nearest 400.5′ and 243.1′.
- **NED, 4′ cone:** 388 objects. The radio entries are 7C 1112+2104, [VFK2015] J168.77161+20.80751, NVSS J111504+204818 and NVSS J111509+204957. The 13 objects with a radio entry, a redshift, or a position on the host or NE peak carry 27 distinct reference codes; none is a giant-radio-galaxy paper. **SIMBAD (CfA mirror), 4′ cone:** 6 objects, the host is not among them, and the one radio entry (NVSS J111504+204818) cites only SPECFIND V3.0.
- **arXiv listings** (titles and abstracts; 384 records from 8 giant-radio-galaxy and LoTSS-DR3 queries): 0 hits for "J1115+2048", "J111505.90+204845.1", "7C 1112+2104", "NVSS J111504+204818" or "NVSS J111509+204957". The newest catalogue papers returned are Manik+ (2026-11-09) and Lao+ (2026-08-09); nothing catalogue-like appears between 2026-11-10 and the latest record (2026-12-04).
- **Sky coverage.** The lists built on LoTSS-DR2 or the LoTSS deep fields (Dabhade+ 2020 LoTSS, Simonte+ 2022 and 2024, Oei+ 2023, Dabhade+ 2025, and the new detections in Mostert+ 2024) would not be expected to contain this source: a 5′ cone on the LoTSS-DR2 source catalogue (J/A+A/659/A1) returns 0 rows here, in line with the parent's statement that the field is outside DR2. Saripalli+ 2005 and Andernach+ 2021 are limited southern-sky searches (nearest rows 89° and 95° away). The lists that do cover the field are Proctor 2016 (NVSS), Dabhade+ 2020 SAGAN I (NVSS plus compilation), Kuźmicz+ 2018 and Andernach+ 2025 (literature compilations), Kuźmicz+ 2021 (SDSS quasars), Gordon+ 2023 (VLASS), van Velzen+ 2015 (FIRST), Lao+ 2026, Bhukta+ 2024 and Manik+ 2025 (TGSS), and Manik+ 2026 (LoTSS-DR3).
- **Not covered.** ADS full-text search was not run (no API token). CDS Strasbourg was serving a "page unavailable" notice, so the IDIA mirror was used; its newest catalogue seen is from A&A vol. 710 (2026). A cone across every VizieR table timed out on both mirrors.

**2. The two galaxies on the NE radio peak.**

- The LoTSS-DR3 6″ NE peak pixel is at 168.79369 +20.83464, 102.2″ from the host at PA 38.9° (SW peak 46.1″ at PA 218.8°), matching the parent's 102″, 46″ and 179.9°.
- **A** = SDSS J111510.50+205007.1 (objID 1237667733965373744; Legacy Surveys DR10 ls_id 10995586140471599), 2.5″ from the peak, r = 22.73, type REX. **B** = SDSS J111510.11+205005.0 (objID 1237667733965373743; DR10 ls_id 10995586140471553; NED WISEA J111510.06+205005.4), 5.3″ from the peak, r = 21.10, type REX. They lie 6.1″ apart.
- **Spectra: none public.** DESI DR1 `zpix` has 4 spectra within 5′ of the host, the nearest to the NE peak 172″ away. SDSS DR17 `specobj` has 9, the nearest being the z = 0.5659 galaxy 45″ away that the parent mentions. SkyServer DR17 and DR18 return no spectrum for A or B. DESI DR2 is not public (HTTP 401 on the release directory).
- **Photometric redshifts as published** (mean ± std): A 0.791 ± 0.146 (DR9), 0.769 ± 0.132 (DR10), 0.805 ± 0.163 (DR11), 0.626 ± 0.075 (SDSS DR17, photoErrorClass −7); B 0.531 ± 0.130 (DR9), 0.506 ± 0.145 (DR10), 0.476 ± 0.136 (DR11), 0.640 ± 0.159 (SDSS DR17, class 1). The host redshift 0.6633 is inside the 68% interval for A and inside the 95% interval for B in all three Legacy releases. Neither galaxy can be placed at or away from the host redshift with these.
- **Chance alignment is not rare.** In Legacy Surveys DR10 within 5′, 16.5% of 200,000 random positions have a source with r ≤ 22.74 within 5.32″; 4.3% have one as close and bright as A, 5.0% one like B, 1.4% both.

**3. Is there a compact radio core at A or B? Not detected; the limit is too shallow to exclude an unrelated source.**

- **LoTSS-DR3 catalogue.** The NE peak is the PyBDSF Gaussian ILTJ111510.54+205004.9: total 30.65 mJy, peak 3.87 mJy/beam, 19.5″ × 14.6″ at PA 146° (deconvolved 18.5″ × 13.3″), so it is resolved. Its centre is 2.37″ from A and 6.11″ from B (formal centroid errors 0.17″ and 0.19″). No point-like Gaussian sits on either galaxy.
- **FIRST catalogue (VIII/92):** three components within 3′, the core (J111505.9+204844, Fpeak 1.72 mJy) and two in the SW lobe; none in the NE.
- **FIRST image**, single pixel after local background subtraction: A 0.39 ± 0.15 mJy/beam (2.7σ), B 0.30 ± 0.15 (2.0σ). Against LoTSS at the same positions this gives α(144–1400 MHz) = −1.04 ± 0.17 at A and −1.03 ± 0.22 at B, steeper than at the host core (−0.75 ± 0.06) and the SW peak (−0.63 ± 0.03). The FIRST brightness at A is compatible with steep lobe emission alone (0.42–0.67 mJy/beam expected for α from −1.0 to −0.8). The brightest FIRST pixel within 12″ of the NE peak is 0.71 mJy/beam (4.7σ; reached by 0 of 3,000 blank apertures), 3.6″ from B and 9.6″ from A, consistent with FIRST picking up faint NE-lobe emission below its catalogue threshold.
- **VLASS 1.2 (3 GHz, 2019)**, same method: A 0.46 ± 0.20 mJy/beam (2.3σ; 0.97% of 3,000 blank positions are as high), B 0.25 ± 0.20 (1.3σ; 10%). The brightest pixel within one beam radius of A is 0.72 mJy/beam (3.6σ; 0.33% of blank positions), 0.93″ from A. With two galaxies tested this is a hint at most, and VLASS 1.2 shows nothing at the FIRST peak position (−0.02 ± 0.19). The parent reports no core here in the 2021 and 2024 Single Epoch images; I could not re-measure those because CADC and the NRAO VLASS cache were both offline.
- **Controls.** The host core is recovered at 1.27 ± 0.16 mJy/beam in FIRST (8.1σ) and 1.06 ± 0.19 in VLASS 1.2 (5.5σ), against the parent's 1.17–1.18 in later epochs. A 5σ point source injected at A or B is recovered at 5.9–7.4σ.
- **What the limit means.** The VLASS 3σ limit of 0.60 mJy/beam is 20–25% of the NE component's 3 GHz flux density extrapolated from NVSS (5.1 ± 0.4 mJy at 1.4 GHz, α from −0.7 to −1.0). The host's own core is 7–9% of the whole source on the same extrapolation; a core that weak in a separate NE source would be about 0.2 mJy, below the limit.

**Bottom line.** A wider catalogue check than the parent's, including the one LoTSS-DR3 giant list I found (an arXiv preprint), turns up no earlier identification of this source as a giant. Whether the NE lobe belongs to this host is unchanged: two galaxies with photometric redshifts compatible with z = 0.66 sit within 5.3″ of the peak, no public spectrum exists, and the available radio images neither show nor exclude a core there.

**For a reviewer or the next follow-up.** Measure the VLASS Single Epoch 2.2 and 3.2 images at A (168.79380 +20.83534) once CADC is back; a real 0.7 mJy source would show at about 4σ in each. Run the ADS full-text search. A spectrum of A and B would settle the redshift question.

**Credit.** Parent finding and measurements: Paul Barbaste (@Paulhb7). Data: LOFAR LoTSS-DR3 (Shimwell et al. 2026), VLA FIRST, NVSS and VLASS, SDSS/BOSS, DESI DR1, DESI Legacy Imaging Surveys, NED, SIMBAD (CfA mirror), VizieR (IDIA mirror), Astro Data Lab, NASA SkyView, ASTRON VO, arXiv. Catalogue authors as cited above. Tools: astropy, astroquery, pyvo, numpy, scipy.
