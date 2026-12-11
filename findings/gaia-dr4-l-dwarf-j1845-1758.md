---
id: gaia-dr4-l-dwarf-j1845-1758
name: Gaia DR4 4098705333732705152 (2MASS J18450790-1758244)
short_description: "Candidate L dwarf 24 pc away, hidden in the Galactic plane"
claim: "Gaia DR4 4098705333732705152 is a candidate new L dwarf (photometric type about L2-L4) at 23.8 +- 0.2 pc that no catalogue or paper we checked lists; it has no spectrum yet."
claim_type: new discovery
kind: nearby ultracool dwarf (L dwarf candidate)
moving: false

discoverer: "@ncvedi"
discovered_date: "2026-12-10"

viewer: sky-cutout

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
  ra_deg: 281.28327
  dec_deg: -17.97436
  epoch_mjd: 57936.375      # J2017.5, the Gaia DR4 reference epoch; proper motion +65.9, -171.3 mas/yr

identifiers:
  - "Gaia DR4 4098705333732705152"
  - "Gaia DR3 4098705333732705152 (2-parameter solution, no parallax)"
  - "2MASS J18450790-1758244"
  - "CWISE J184507.99-175827.5"
  - "WISEA J184507.96-175826.6"

summary_rows:
  - label: distance
    value: "23.77 +- 0.21 pc"
    dim: "Gaia DR4 parallax 42.07 +- 0.37 mas"
  - label: proper motion
    value: "183.6 mas/yr"
    dim: "+65.9, -171.3 mas/yr (Gaia DR4); 2MASS to VHS +61.4, -165.3"
  - label: type
    value: "about L2-L4 (photometric)"
    dim: "no spectrum yet"
  - label: magnitudes
    value: "G 19.454, J 14.516, Ks 12.992, W2 12.286"
    dim: "Gaia DR4, 2MASS, CatWISE2020"
  - label: colours
    value: "G-J 4.94, J-Ks 1.52, W1-W2 0.20"
    dim: "M_J 12.64, M_Ks 11.11"

viewer_data: {}

reproduce:
  command: "python3 findings/code/gaia-dr4-l-dwarf-j1845-1758/reproduce.py"
  files:
    - path: findings/code/gaia-dr4-l-dwarf-j1845-1758/reproduce.py
      label: Queries Gaia DR4/DR3, 2MASS, CatWISE2020 and VHS DR5 and recomputes every number in this entry
    - path: findings/code/gaia-dr4-l-dwarf-j1845-1758/reproduce_output.txt
      label: Output of reproduce.py, run 2026-12-11
  repo: null
  data_inputs: "Public archives only, via anonymous TAP: ESA Gaia archive (gaiadr4.gaia_source, gaiadr3.gaia_source), IRSA (fp_psc, catwise_2020), NOIRLab Astro Data Lab (vhs_dr5.vhs_cat_v3)."

credit:
  observed_by: "ESA Gaia (DR4, DR3), 2MASS, ESO VISTA Hemisphere Survey (VHS DR5), NASA WISE/NEOWISE (CatWISE2020)"
  measured_by: "@ncvedi (with AI coding agent assistance)"
  found_by: "@ncvedi"

data:
  survey: "Gaia DR4 + Gaia DR3 + 2MASS + VISTA VHS DR5 + CatWISE2020"
  release: "Gaia DR4 / Gaia DR3 / 2MASS All-Sky PSC / VHS DR5 / CatWISE2020"
  usage_rules: "Public archive data (ESA Gaia archive, IRSA, NOIRLab Astro Data Lab)."

known_check:
  date: "2026-12-11"
  sources:
    - "SIMBAD cone searches at the J2017.5 and J2000 positions (2026-12-11)"
    - "VizieR, all catalogues, 10 arcsec cones at the 2017.5, 2000 and 1985 positions with motion applied (2026-12-11)"
    - "NASA ADS: object position search, all four designations, full text J1845-1758 and J18450790-1758244 (2026-12-11)"
    - "Backyard Worlds: Planet 9 Talk forum, J1845-1758 and 184507 (2026-12-11)"
    - "Schneider et al. 2026 (arXiv:2604.01323), 3,086 Backyard Worlds L/T candidates, position match with motion applied"
    - "Karpov et al. 2025 unTimely moving objects (Zenodo 14651236)"
    - "UltracoolSheet v2.1 and in-progress version (Zenodo 15802304)"
    - "Gaia DR4 tables gbms, gbms_multiples, ap_xp (ESP-UCD), nearest_stars_dynamics; Gaia Catalogue of Nearby Stars (main and rejected)"
    - "Folkes et al. 2012 southern Galactic-plane ultracool dwarf catalogue (paper table and the 284 SIMBAD objects linked to it)"
    - "arXiv full text of 65 papers (Gaia DR3/DR4 ultracool and nearby-star papers, Backyard Worlds, AllWISE/CatWISE motion surveys, VVV, UKIDSS GPS, DENIS, 20 and 25 pc samples) and arXiv listings through 2026-12-11"
    - "Zenodo, about 1,600 records including Gaia DR4 reports since release and the Montreal DR4 hackday ultracool dwarf list (2026-12-11)"
    - "Web search for the designations (2026-12-11)"
    - "Skydex: merged findings and all 310 pull request branches (2026-12-11)"
  result: "No prior identification as an ultracool dwarf, nearby star or high proper motion object. SIMBAD has nothing within 43 arcsec (the nearest entry is an unrelated star of SIMBAD type Pe*). VizieR has only general survey rows (2MASS, AllWISE, Pan-STARRS, Gaia, USNO, NOMAD, PPMXL, XPM, TIC); no published table lists a source within 7 arcsec. ADS returned 0 results for every query. Nearest entries in the Schneider 2026 and Karpov 2025 lists are 3.9 deg away, and in UltracoolSheet 4.4 deg. Absent from the Gaia DR4 binary and ultracool tables (which need BP/RP, which this source lacks) and from the GCNS."

reported_to: "not yet"
---

## Evidence

- Gaia DR4 gives a 5-parameter solution with parallax 42.07 +- 0.37 mas (112 sigma), RUWE 1.25 and 19 visibility periods. Gaia DR3 had only a 2-parameter solution (no parallax, no colour), so earlier Gaia-based nearby-star and ultracool-dwarf searches could not select it.
- Three independent infrared epochs follow the Gaia motion: the 2MASS source (1998.34) lies 0.16 arcsec from the DR4 position propagated back, and 3.46 arcsec from where the object is now; the VISTA VHS source (2014.29) lies 0.13 arcsec from the propagated position.
- The 2MASS-to-VHS motion, which uses no Gaia data, is (+61.4, -165.3) mas/yr against Gaia DR4 (+65.9, -171.3); CatWISE2020 measures (+75 +- 7, -206 +- 7) mas/yr.
- Infrared colours and absolute magnitudes at the Gaia distance fall on the field L dwarf sequence.

## Measured

| Quantity | Value | Source |
| --- | --- | --- |
| Position (ICRS, J2017.5) | RA 281.28327, Dec -17.97436; l 16.16, b -6.74 | Gaia DR4 |
| Parallax | 42.07 +- 0.37 mas | Gaia DR4 |
| Proper motion | +65.9, -171.3 mas/yr (total 183.6) | Gaia DR4 |
| RUWE, visibility periods | 1.25, 19 | Gaia DR4 |
| G | 19.454 (no BP/RP) | Gaia DR4 |
| J, H, Ks | 14.516 +- 0.035, 13.607 +- 0.031, 12.992 +- 0.033 (AAA) | 2MASS, 1998.34 |
| J, Ks | 14.337 +- 0.003, 12.988 +- 0.003 | VHS DR5, 2014.29 |
| W1, W2 | 12.485, 12.286 | CatWISE2020 |
| Proper motion | +75 +- 7, -206 +- 7 mas/yr | CatWISE2020 |

## Inferred

- Distance 23.77 +- 0.21 pc (inverse parallax); tangential velocity 20.7 km/s.
- M_G 17.57, M_J 12.64, M_Ks 11.11, M_W2 10.41; G-J 4.94, J-Ks 1.52, W1-W2 0.20.
- Photometric spectral type about L2-L4, from approximate published field relations. Not confirmed by a spectrum.

## Confidence

Candidate. The distance and motion are secure (high-significance Gaia parallax plus three independent epochs). The L-dwarf type is photometric only, a judgment from colours and absolute magnitudes, not a computed probability.

## Left out

- Found by reviewing every clean-astrometry Gaia DR4 source with parallax > 40 mas that is missing from the Gaia Catalogue of Nearby Stars (221 sources).
- A background star, Gaia DR4 4098705329472927232 (G 19.03, parallax 0.09 +- 0.22 mas), lies 0.69 arcsec away. It blocks Gaia BP/RP and blends the optical photometry (Pan-STARRS, SkyMapper); the infrared sources follow the moving object, not this star.
- Optical photometry from Pan-STARRS and SkyMapper is not used because of that blend.

## Open questions

- Near-infrared spectrum (e.g. IRTF/SpeX prism) to confirm the L type and check gravity and binarity.
- High-resolution imaging to separate the 0.69 arcsec background star and measure clean optical colours.

## Reproduce

`python3 findings/code/gaia-dr4-l-dwarf-j1845-1758/reproduce.py` (needs requests, pandas, numpy) queries the public archives listed under `reproduce.data_inputs` and prints every number above. Its output from 2026-12-11 is in `reproduce_output.txt`.

## Corrections

None yet.
