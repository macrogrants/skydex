---
id: gaia-dr4-hd34239-b
name: Gaia DR4 3210313648024869376
short_description: Candidate late-M dwarf moving with the Sun-like star HD 34239, about 590 AU apart, whose distance is new in Gaia DR4
subtitle: Candidate late-M (about M6–M8) companion · 19.25″ (≈ 592 AU) from HD 34239 (G0V) · d = 30.8 pc · no Gaia DR3 parallax
claim: Candidate previously unreported wide companion of HD 34239 (G0V, 30.8 pc). Gaia DR4 3210313648024869376 (G = 16.3,
  photometric type about M6–M8) lies 19.25 arcsec away and shares the star's parallax (32.63 ± 0.20 vs 32.49 mas) and
  proper motion; Gaia DR2 and DR3 gave it only a position.
claim_type: new discovery
status: candidate
kind: wide-binary-companion
moving: false
discoverer: Tim Lantin (@timlantin)
discovered_date: '2026-12-10'
viewer: data-plot
coords:
  ra_deg: 78.9417305
  dec_deg: -4.7932503
  epoch_mjd: 57936.375
identifiers:
- Gaia DR4 3210313648024869376
- Gaia DR3 3210313648024435712 (2-parameter)
- Gaia DR2 3210313648024435712 (2-parameter)
- 2MASS J05154594-0447363
- AllWISE J051545.96-044735.8
- PS1 objID 102240789416038442
- 'primary: HD 34239 = Gaia DR3 3210312170555686272'
images:
  cutout: null
  cutouts:
  - src: findings/assets/gaia-dr4-hd34239-b/2mass_j_1999.webp
    label: 2MASS J · 1998-09-20
  - src: findings/assets/gaia-dr4-hd34239-b/ps1_z_2012.webp
    label: Pan-STARRS1 z · stack, mean epoch ~2012
  - src: findings/assets/gaia-dr4-hd34239-b/vhs_ks.webp
    label: VISTA VHS Ks
  cutout_label: 2MASS J (1998), Pan-STARRS1 z (~2012), VHS Ks · 40″ field centred on the companion's position at each epoch
    predicted from its Gaia DR4 motion · N up, E left; HD 34239 is the bright star at lower right; a wide median filter
    removes its halo
  fov_arcsec: 40
  survey: ps1
  blink_surveys:
  - dss2
  - ps1
  - unwise
  scale_label: 10″ (≈ 310 AU at 30.8 pc)
  figure: findings/assets/gaia-dr4-hd34239-b/vetting_sheet.webp
  figure_caption: 'Nine-survey vetting sheet (40 arcsec, N up, E left). Circle: Gaia DR4 position (2017.5). Cross: position
    predicted at each survey''s epoch from the companion''s DR4 motion. The source is a point source on the track in 2MASS
    J/Ks, Pan-STARRS1 i/z/y and VHS Ks, faint in PS1 g. The fainter object 4.3 arcsec NE is a background star (Gaia DR4
    parallax 0.79 mas).'
summary_rows:
- label: separation
  value: 19.25″ · ≈ 592 AU (projected)
  dim: PA 52.1° from HD 34239 at its Gaia DR4 distance, 30.78 pc
- label: parallax
  value: 32.63 ± 0.20 mas (companion) vs 32.489 ± 0.010 mas (primary)
  dim: Gaia DR4; difference 0.7σ. Gaia DR2 and DR3 have no parallax for the companion
- label: proper motion, Gaia DR4
  value: companion +56.61 ± 0.23, +44.42 ± 0.23 mas/yr; primary +52.35, +37.48 mas/yr
  dim: difference 8.1 mas/yr = 1.2 km/s, below the ≈ 1.9 km/s escape speed at 592 AU for ≈ 1.25 M☉
- label: motion, 2MASS (1998.7) to Gaia DR4 (2017.5) positions
  value: +53.9, +35.9 mas/yr (± about 6)
  dim: Gaia-independent first epoch; matches the primary's motion
- label: photometry
  value: G = 16.31, J = 12.07, H = 11.43, Ks = 11.02
  dim: PS1 i = 15.51, z = 14.36, y = 13.61; G − J = 4.25, J − Ks = 1.05, i − z = 1.15
- label: photometric type
  value: about M6–M8 (combined light)
  dim: M_G = 13.87, M_J = 9.63, M_Ks = 8.57 at 30.8 pc; no spectrum
- label: chance alignment
  value: < 3 × 10⁻⁵
  dim: no unrelated Gaia DR4 source within 1° of HD 34239 matches its parallax and motion as closely
viewer_data:
  export_pill: 'RA offset vs time: 2MASS, Pan-STARRS1, VHS and Gaia DR4 positions vs the primary''s motion'
  plot:
    mode: timeseries
    x_label: Epoch (year)
    y_label: RA offset from the Gaia DR4 position (arcsec, east positive)
    series:
    - label: Primary's Gaia DR4 motion (+52.3 mas/yr), drawn through the companion's DR4 position
      style: line
      color: '#64748b'
      points:
      - [1997.0, -1.073]
      - [2019.0, 0.079]
    - label: No motion
      style: line
      color: '#cbd5e1'
      points:
      - [1997.0, 0.0]
      - [2019.0, 0.0]
    - label: 2MASS J05154594-0447363
      color: '#dc2626'
      points:
      - [1998.720, -1.013, 0.080]
    - label: Pan-STARRS1 DR2 detections (nightly means)
      color: '#1d4ed8'
      points:
      - [2010.094, -0.382, 0.021]
      - [2010.119, -0.361, 0.021]
      - [2010.154, -0.364, 0.021]
      - [2010.733, -0.290, 0.021]
      - [2010.741, -0.287, 0.021]
      - [2010.987, -0.628, 0.021]
      - [2011.030, -0.403, 0.021]
      - [2011.754, -0.254, 0.015]
      - [2011.770, -0.265, 0.021]
      - [2011.953, -0.331, 0.017]
      - [2012.054, -0.494, 0.021]
      - [2012.122, -0.302, 0.030]
      - [2012.123, -0.300, 0.017]
      - [2012.745, -0.195, 0.021]
      - [2012.751, -0.182, 0.021]
      - [2012.947, -0.421, 0.021]
      - [2012.977, -0.239, 0.021]
      - [2012.980, -0.520, 0.021]
      - [2013.122, -0.235, 0.015]
      - [2013.744, -0.151, 0.021]
      - [2013.941, -0.239, 0.021]
      - [2013.946, -0.025, 0.030]
      - [2014.940, -0.122, 0.030]
    - label: VHS DR6
      color: '#b45309'
      points:
      - [2013.000, -0.187, 0.100]
    - label: Gaia DR4 (2017.5)
      color: '#059669'
      points:
      - [2017.5, 0.0, 0.001]
reproduce:
  command: python3 findings/code/gaia-dr4-hd34239-b/10_epochs.py 78.941730490108 -4.793250315026496 56.6113018438072 44.41974798515661
    52.34602882210504 37.48354781794719 hd34239b_epochs.json
  files:
  - path: findings/code/gaia-dr4-hd34239-b/01_scan.py
    label: Gaia DR4 all-sky scan (primaries and companion pool)
  - path: findings/code/gaia-dr4-hd34239-b/02_match.py
    label: Pair tests and offset control
  - path: findings/code/gaia-dr4-hd34239-b/04_cutouts.py
    label: Vetting-sheet cutouts (CDS hips2fits)
  - path: findings/code/gaia-dr4-hd34239-b/05_chance.py
    label: Chance-alignment estimate from local DR4 density
  - path: findings/code/gaia-dr4-hd34239-b/06_simbad.py
    label: SIMBAD check along motion tracks
  - path: findings/code/gaia-dr4-hd34239-b/08b_post_bulk.py
    label: DR3 re-check, DR4 pair tables, Gaia-only class
  - path: findings/code/gaia-dr4-hd34239-b/09_wds.py
    label: WDS check
  - path: findings/code/gaia-dr4-hd34239-b/10_epochs.py
    label: Independent epochs and Gaia-free motion fit
  - path: findings/code/gaia-dr4-hd34239-b/11_assets.py
    label: Page cutouts
  - path: findings/code/gaia-dr4-hd34239-b/12_shortlist.py
    label: Vetting subset, shortlist and funnel counts
  - path: findings/code/gaia-dr4-hd34239-b/13_page_plot.py
    label: Page plot data
  - path: findings/code/gaia-dr4-hd34239-b/README.md
    label: Run order and coverage
  - path: findings/code/gaia-dr4-hd34239-b/THRESHOLDS.txt
    label: Pre-registered cuts and timestamped amendments
  - path: findings/code/gaia-dr4-hd34239-b/funnel.json
    label: Real vs control counts at each step, both shells
  - path: findings/code/gaia-dr4-hd34239-b/hd34239b_epochs.json
    label: Independent epochs for this companion
  - path: findings/code/gaia-dr4-hd34239-b/novelty.tsv
    label: VizieR literature matches for candidates and controls
  - path: findings/code/gaia-dr4-hd34239-b/pix_lat.csv
    label: Per-pixel latitude/density used to set scan start levels
  - path: findings/code/gaia-dr4-hd34239-b/shortlist.csv
    label: All 185 shortlisted pairs with SIMBAD/WDS status and vetting outcome
  repo: null
  data_inputs: 'Public archives only: Gaia DR4 and DR3 (ESA Gaia archive TAP: gaiadr4.gaia_source, gaiadr4.dr3_neighbourhood,
    gaiadr4.gbms_multiples, gaiadr4.nss_resolved_pair, gaiadr3.gaia_source), 2MASS PSC and CatWISE2020 (IRSA TAP), Pan-STARRS1
    DR2 (MAST), VHS DR6 (VSA TAP), SIMBAD and VizieR (CfA mirrors), image cutouts from CDS hips2fits. Queries are in the
    scripts; the full-sky scan output (~0.4 GB of DR4 rows) is not committed.'
credit:
  observed_by: ESA Gaia (DPAC); 2MASS (UMass, IPAC/Caltech); Pan-STARRS1 (IfA Hawaii, STScI/MAST); VISTA Hemisphere Survey
    (ESO, CASU/WFAU VSA); WISE (NASA, JPL-Caltech, IPAC); DSS2 (STScI)
  measured_by: Survey catalogue pipelines (Gaia DR4, 2MASS PSC, Pan-STARRS1 DR2, VHS DR6, AllWISE); pair search, motion
    checks and photometric typing by Tim Lantin with AI assistance (Claude Code)
  found_by: Tim Lantin (@timlantin), all-sky search of Gaia DR4 for comoving companions without a Gaia DR3 parallax, run
    with AI assistance (Claude Code)
data:
  survey: Gaia DR4, Gaia DR3/DR2, 2MASS, Pan-STARRS1 DR2, VHS DR6, AllWISE, DSS2
  release: Gaia DR4 (ESA archive, gaiadr4); Gaia DR3; 2MASS PSC; PS1 DR2 (MAST); VHS DR6 (VSA); AllWISE (VizieR II/328)
  usage_rules: Public data; acknowledge ESA/Gaia/DPAC, 2MASS, Pan-STARRS1, VHS (ESO programme 179.A-2010), WISE, SIMBAD and
    VizieR (CDS) as requested by each archive.
known_check:
  date: '2026-12-10'
  sources:
  - SIMBAD (CfA TAP), any object within 3″ of the companion's motion track 1990–2027 — none; HD 34239's own 25 references
    list no companion
  - Washington Double Star Catalog (VizieR B/wds, CfA) within 20″ of HD 34239 — no entry
  - 'VizieR, 497 catalogues (wide-binary, nearby-star, ultracool, white-dwarf and Gaia-based lists, including El-Badry et
    al. 2021, Hartman & Lépine 2020, GCNS, UltracoolSheet-type compilations), cone on the motion track: only Gaia DR3, 2MASS,
    AllWISE, SDSS photometry and AAVSO VSX (as Gaia DR3 3210313648024435712, an irregular variable, type M); positive
    controls GD 165B, LP 138-33 B (NLTT 44368B), MET 51B and LSPM J0317+6403B were each found in literature tables'
  - Gaia DR4 tables gbms_multiples and nss_resolved_pair — the pair is not listed
  - UltracoolSheet (main and in-progress lists) — nearest entry 366″ away
  - arXiv API full-text-metadata search for "HD 34239" — no results; Skydex repository and its 229 pull requests — no match
  result: No prior report of the companion found. The source itself is catalogued (2MASS, AllWISE, Gaia DR2/DR3 positions,
    VSX variable) but not as a companion of HD 34239 or with a distance.
reported_to: not yet
---

## Evidence

Produced with AI assistance (Claude Code). The object is a **candidate** companion; there is no spectrum and no
radial velocity.

**How it was found.** An all-sky search of Gaia DR4 for faint sources that have a DR4 parallax but no Gaia DR3
parallax (no DR3 counterpart with a parallax within 1″, epoch-propagated), paired with DR4 stars within 50 pc
(shell A) and 50–100 pc (shell B). A pair needs separation 2″ to min(10,000 AU, 300″), parallaxes equal within
3σ, proper-motion difference below the orbital speed for 2.5 M☉ plus 3σ, and the companion fainter than the
primary. Cuts were written down before any candidate list (`THRESHOLDS.txt`); five later amendments are
timestamped there and applied to real and control pairs alike (the fifth, the vetting shortlist, was set after
seeing survivor lists).

**The pair.** Gaia DR4 3210313648024869376 lies 19.25″ (PA 52.1°) from HD 34239 (G0V, G = 6.98, DR4 parallax
32.489 ± 0.010 mas, μ = +52.35, +37.48 mas/yr, RUWE 1.03).

1. **Gaia DR4 distance and motion.** Parallax 32.63 ± 0.20 mas (0.7σ from the primary); μ = +56.61 ± 0.23,
   +44.42 ± 0.23 mas/yr. The 8.1 mas/yr difference is 1.2 km/s at 30.8 pc, below the escape speed at the
   projected separation (≈ 1.9 km/s for ≈ 1.25 M☉ in total), so a bound orbit is allowed. The companion's DR4
   fit is poor (RUWE 3.02, astrometric excess noise 1.5 mas, `unreliable_astrometry` = true; 16 visibility
   periods), so the formal errors are too small; point 2 checks the motion without Gaia.
2. **Independent positions over 19 years lie on the track.** 2MASS (1998.72) is 0.17″ from the position predicted
   by the companion's own DR4 motion and 0.04″ from the track using the primary's motion; had the source not
   moved, it would sit 1.35″ away. The 2MASS → Gaia DR4 positions give μ ≈ +53.9, +35.9 mas/yr (± about 6), which
   matches the primary. Pan-STARRS1 detections (49 epochs, 2010–2014) average 0.04″ from the track; alone they give
   μ ≈ +49 ± 15, +24 ± 7 mas/yr. VHS (epoch taken as 2013.0) is 0.26″ from it.
3. **Colours and brightness fit a late-M dwarf at 30.8 pc.** M_G = 13.87, M_J = 9.63, M_Ks = 8.57;
   G − J = 4.25, J − Ks = 1.05, G − RP = 1.66, PS1 i − z = 1.15, z − y = 0.76 (AB). These place it at about
   M6–M8 for a single star. A background giant or distant star would need to share both the 32.6 mas parallax
   and the motion.
4. **Images.** A clean point source on the predicted track in 2MASS J/Ks (1998), Pan-STARRS1 i/z/y (2010–2014) and
   VHS Ks; faint in PS1 g (g = 18.2, mean); not cleanly separated from the neighbour below in DSS2 red. The 4.3″ NE neighbour is a background star
   (DR4 parallax 0.79 ± 0.06 mas).
5. **Chance alignment.** Within 1° of HD 34239, no other Gaia DR4 source (parallax/error ≥ 3) has a parallax
   within 3σ of 32.49 mas and a motion within 8.1 mas/yr of the primary's; this caps the chance of such a
   source falling within 19.25″ at < 3 × 10⁻⁵.
6. **Search-wide control (can fail).** Every primary was moved 1–8° in a random direction (5 realisations) and the
   whole selection was rerun on the same pool. Real vs control mean per realisation:
   | step | shell A (≤ 50 pc) real / control | shell B (50–100 pc) real / control |
   |---|---|---|
   | all four pair tests | 11,350 / 5,879.2 | 70,133 / 32,745.6 |
   | companion T1 (ruwe<1.4, vis>=10, reliable) | 10 / 0.0 | 94 / 0.4 |
   | Q subset | 920 / 300.0 | 2,804 / 850.6 |
   | Q + DR3 re-check passed | 800 / 248.6 | 2,282 / 566.4 |
   | + not in DR4 pair tables | 563 / 193.6 | 1,374 / 395.4 |
   | shortlist (Amendment 5) | 31 / 3.4 | 154 / 13.0 |

   The T1 row is a quality tier inside the first row; the next rows are cumulative. At the raw pair stage about half
   of the real pairs are matched by the control, mostly faint spurious DR4 solutions in crowded fields. In the
   shortlist the control rate is about 1 in 10 (31 vs 3.4 and 154 vs 13.0), so roughly 17 of the 185 shortlisted
   pairs are expected to be chance pairings; this is why each claimed pair also needs independent epochs and images.
   The pool scan covered 97.5% of the sky by area: 15 dense Galactic-plane and bulge HEALPix pixels (level 3) were
   not scanned and 9 only partly, because the scan was stopped for local disk space; primaries cover the whole sky.
7. **Positive control.** GD 165B (L4 companion of the white dwarf GD 165, 2-parameter in Gaia DR3) passes every
   automated step and is caught by the SIMBAD check. LP 138-33 B, StKM 1-1031 B and LSPM J0317+6403 B pass the pair
   tests and are then removed by the DR3 re-check, because each does have a DR3 parallax (the DR3/DR4 crossmatch flag
   alone missed them). The search's own reference object CWISE J225942.22−061001.2 is not recovered: its DR4
   parallax is 1.9σ, below the pool cut.

## Measured

| Quantity | Value | Source |
|---|---|---|
| Position (ICRS, epoch 2017.5) | 78.9417305, −4.7932503 | Gaia DR4 |
| Parallax | 32.628 ± 0.199 mas | Gaia DR4 |
| Proper motion | +56.611 ± 0.228, +44.420 ± 0.231 mas/yr | Gaia DR4 |
| Astrometric quality | RUWE 3.02, excess noise 1.53 mas, 16 visibility periods, `unreliable_astrometry` true, ipd_frac_multi_peak 50 | Gaia DR4 |
| G, BP, RP | 16.315, 18.978, 14.656 (BP−RP = 4.32; BP may carry light from the primary) | Gaia DR4 |
| J, H, Ks | 12.069 ± 0.030, 11.432 ± 0.030, 11.015 ± 0.026 (AAA; contamination flags c) | 2MASS J05154594−0447363 (1998.72) |
| J, Ks | 12.157, 11.556 (aperture; Ks is near the VHS saturation limit and 0.5 mag fainter than 2MASS, not used) | VHS DR6 |
| i, z, y (AB) | 15.515 ± 0.011, 14.363 ± 0.010, 13.606 ± 0.003; g = 18.24, r = 17.36 | Pan-STARRS1 DR2 mean, 51 detections |
| W1, W2 | 10.341 ± 0.023, 10.177 ± 0.021 (contamination flags dd: diffraction spikes from the primary; not used) | AllWISE |
| Close neighbour | Gaia DR4 3210313648024435715 at 0.13″, G = 17.16, parallax 30.91 ± 0.10 mas, μ = +53.59, +44.89 mas/yr (environment-module astrometry, no RUWE) | Gaia DR4 |
| Separation from HD 34239 | 19.25″, PA 52.1° (epoch 2017.5) | Gaia DR4 |
| Primary | HD 34239, G0V, G = 6.98, parallax 32.489 ± 0.010 mas, μ = +52.346, +37.484 mas/yr, RV +34.1 km/s, RUWE 1.03 | Gaia DR4 |
| Motion, 2MASS → Gaia DR4 | +53.9, +35.9 mas/yr (± about 6) | this work |
| Motion, Pan-STARRS1 detections only | +48.8 ± 15.1, +24.2 ± 7.4 mas/yr | this work |

## Inferred

- **Projected separation ≈ 592 AU**, taking the primary's distance (30.78 pc).
- **Photometric type about M6–M8** from absolute magnitudes and colours (combined light). Not a spectral type.
  Near M7–M8 at field ages the object is a low-mass star close to the hydrogen-burning limit (≈ 0.08–0.10 M☉);
  a substellar mass would need a young age, for which there is no evidence.
- **The companion may itself be a close pair.** Gaia DR4 lists a second source 0.13″ (≈ 4 AU) away with the same
  motion and a similar parallax (30.91 ± 0.10 mas, from the environment module); Gaia DR3 flagged its source as
  duplicated with ipd_frac_multi_peak 45; the DR4 RUWE is 3.0. If both are real, the system is a candidate
  triple (G0V + two late-M dwarfs), and each M dwarf is ~0.4–0.8 mag fainter than the combined values above
  (about M7–M8 each). If the second DR4 source is a split image, the companion is single.
- Gaia DR3 lists the source as an irregular variable (VSX type L, G 16.2–17.6); the DR4 photometry is also flagged
  VARIABLE. Light from the 7th-magnitude primary 19″ away may contribute.

## Confidence

Judgment call, not computed: high that this is a real late-M source at the distance of HD 34239 that moves with it
(Gaia DR4 parallax and motion agree, and 2MASS and Pan-STARRS1 place it on the track independently of Gaia); high
that it is physically associated, given 19″ separation and the chance estimate; moderate that it has not been
reported, because the DR4 astrometry is public and a catalogue-level DR4 wide-binary list could include it
without any paper naming it.

## Left out

- The shortlist has 185 pairs (31 in shell A, 154 in shell B). `shortlist.csv` gives each one with its SIMBAD and WDS
  status and vetting outcome: 82 are already known (SIMBAD or WDS, including the control GD 165B and one pair found
  in GCNS and Hartman & Lépine 2020 by the VizieR check), 2 were vetted as new (this page, and the companion of LSPM J1007+5617, Gaia DR4 1045107934168312192, which was
  reported independently by Richard Atkinson in `gaia-dr4-wide-ultracool-companions` and is not claimed here),
  4 are unconfirmed leads, 2 are too close to bright primaries to vet in seeing-limited images, 1 was rejected and 1
  bright, high-RUWE companion (listed twice, once per primary) is not claimed. The other 92 were not vetted; most were added by the dense
  Galactic-plane chunks of the last scan pass and have no SIMBAD entry, and about 1 in 10 of all shortlisted pairs
  is expected to be a chance pairing (control above). The WDS lookup failed for 9 of the 185 and is recorded as failed,
  not as "no match".
- No white-dwarf candidate survived: every "WD"-coloured companion examined sits within ~20″ of a bright primary,
  where Gaia BP−RP is contaminated, and all were red in Pan-STARRS1 or VHS.
- VHS Ks and AllWISE photometry of this source are not used (saturation and diffraction-spike flags).

## Open questions

- A red-optical or near-infrared spectrum to fix the type (and any youth signature).
- A radial velocity to compare with the primary's +34.1 km/s.
- High-resolution imaging (AO or speckle) to test whether the 0.13″ second Gaia source is a real companion.

## Limits

- Photometric type only. The companion's DR4 astrometry is formally flagged unreliable (RUWE 3.0); the motion
  is confirmed by 2MASS and Pan-STARRS1, but its parallax rests on Gaia alone.
- Novelty rests on CfA mirrors of SIMBAD and VizieR, on lists available on 2026-12-10 and on the arXiv API; NASA
  ADS full text was not searched. A catalogue built from Gaia DR4 could already contain this pair.
- The search is not complete. Pool sources need DR4 parallax/error ≥ 3, and primaries need DR4 parallax/error >
  10 and a reliable DR4 solution; companions with a DR3 parallax are excluded by design; the shortlist (primary
  G ≤ 17, companion parallax/error ≥ 10, ≤ 2 companions per primary) was set after seeing survivors.
- Images are seeing-limited; the 0.13″ question cannot be settled with them.

## Reproduce

Scripts and tables are in `findings/code/gaia-dr4-hd34239-b/` (run order in `README.md`). The header command
rebuilds the independent-epoch table for this object in under a minute. The full search is about 2,500 Gaia
archive queries over several hours.

## Corrections

None.
