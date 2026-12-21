---
id: rubin-alert-dipole-cool-white-dwarf-candidates
name: 19 Cool White Dwarf Candidates from Rubin Alert Dipoles
batch_count: 19
short_description: "19 faint, fast-moving stars that look like old, cool white dwarfs, two of them likely from the Galactic halo"
claim: We identify 19 faint (r = 20.7-22.6) high-proper-motion sources (131-483 mas/yr) as candidate cool white dwarfs (Teff about 3500-5700 K, photometric distances about 60-300 pc). They were found as repeating dipoles in public Rubin alerts and confirmed as movers from 10-30 yr archival tracks. Most of the motions are already catalogued without a classification; the white-dwarf identifications are new, and none has a spectrum.
claim_type: new discovery   # new identification as white dwarfs; most motions were already in NSC DR2, Gaia DR4 or GPS1+ (see catalog.csv)
kind: candidate cool white dwarfs (high proper motion; two halo-like)
uat:
  - White dwarf stars
  - Proper motions
  - Milky Way stellar halo
moving: false

discoverer: "Andrew (@andrewbutz22-cosmic)"
discovered_date: "2026-12-12"   # C and D found 2026-12-12; the other 17 on 2026-12-19

viewer: data-plot

images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: ["legacy", "ps1"]
  scale_label: '10" (~2,000 au at 200 pc)'
  crosshair: { ra_deg: 53.89431, dec_deg: -27.14253 }   # W12 at epoch 2016.0; archival cutouts predate its 2026 position by ~4"
  figure: null
  figure_caption: null

coords:
  ra_deg: 53.89470            # lead object W12, epoch 2026.9 from the motion fit
  dec_deg: -27.14368
  epoch_mjd: 61370.0

identifiers:
  - "W12: ALeRCE Rubin oid 313958955530846296"
  - "C: ALeRCE Rubin oid 313756649425731619"
  - "D: ALeRCE Rubin oid 170446339036938459"
  - "All 19 ALeRCE oids and positions: findings/code/rubin-alert-dipole-cool-white-dwarf-candidates/catalog.csv"

summary_rows:
  - label: Candidates
    value: "19 cool white dwarfs"
    dim: "no spectra"
  - label: Proper motions
    value: "131-483 mas/yr"
    dim: "10-30 yr archival tracks"
  - label: Lead object W12
    value: "396 mas/yr, ~160-215 pc"
    dim: "v_tan ~300-400 km/s (halo)"
  - label: Gaia DR4 parallaxes
    value: "W7 7.3±1.25, W9 8.5±1.15 mas"
    dim: "errors inflated x1.25"
  - label: Blind recoveries
    value: "2 known white dwarfs"
    dim: "WDJ231909.52-061249.96, SDSS J231617.67-104411.0"

viewer_data:
  plot:
    mode: scatter
    x_label: "g - r (AB)"
    y_label: "Reduced proper motion H_r = r + 5 log10(mu) + 5"
    invert_y: true
    series:
      - label: "W12 (lead, halo)"
        points: [[0.99, 25.1]]
      - label: "Other 18 candidates"
        points: [[1.25, 23.4], [1.05, 24.6], [0.86, 22.3], [0.96, 22.7], [0.79, 21.6], [0.88, 23.0], [0.99, 22.3], [1.09, 22.4], [0.69, 22.7], [0.87, 22.7], [0.94, 22.9], [0.97, 24.2], [0.63, 22.1], [1.19, 24.2], [0.69, 23.4], [0.94, 23.5], [0.39, 22.3], [0.86, 22.3]]

reproduce:
  command: null
  files:
    - path: findings/code/rubin-alert-dipole-cool-white-dwarf-candidates/catalog.csv
      label: "All 19 candidates with positions (2016 and 2026), motions, photometry, Teff, distances, v_tan, kinematics and prior catalogue records"
    - path: findings/code/rubin-alert-dipole-cool-white-dwarf-candidates/scripts/README.md
      label: "How to run the scripts, the order, and what to supply (Montreal cooling tables)"
    - path: findings/code/rubin-alert-dipole-cool-white-dwarf-candidates/scripts/fetch_alerts.py
      label: "Step 0: download Rubin dipole alerts and candidate detections from ALeRCE TAP"
    - path: findings/code/rubin-alert-dipole-cool-white-dwarf-candidates/scripts/group.py
      label: "Group dipoles by object; angle consistency and refraction (DCR) test"
    - path: findings/code/rubin-alert-dipole-cool-white-dwarf-candidates/scripts/screen3.py
      label: "Cross-match with Gaia DR3/DR4, NSC DR2 and CatWISE2020"
    - path: findings/code/rubin-alert-dipole-cool-white-dwarf-candidates/scripts/select3.py
      label: "Independent-mover selection and white-dwarf colour and reduced-proper-motion cuts"
    - path: findings/code/rubin-alert-dipole-cool-white-dwarf-candidates/scripts/known3.py
      label: "Known-object checks for the candidates"
    - path: findings/code/rubin-alert-dipole-cool-white-dwarf-candidates/scripts/candidates-v3.csv
      label: "Input list of the 19 reviewed candidates (W1-W19, incl. W8 known and W17 probable)"
    - path: findings/code/rubin-alert-dipole-cool-white-dwarf-candidates/scripts/fetch.py
      label: "Download archive data around each target for the final check"
    - path: findings/code/rubin-alert-dipole-cool-white-dwarf-candidates/scripts/tap.sh
      label: "TAP query helper with retries used by fetch.py"
    - path: findings/code/rubin-alert-dipole-cool-white-dwarf-candidates/scripts/track.py
      label: "Proper-motion track fits from Rubin, Gaia, NSC, PS1 and CatWISE positions"
    - path: findings/code/rubin-alert-dipole-cool-white-dwarf-candidates/scripts/phot.py
      label: "Combined photometry per object"
    - path: findings/code/rubin-alert-dipole-cool-white-dwarf-candidates/scripts/wdfit.py
      label: "Teff and photometric distance fits to Montreal WD cooling models"
  repo: null
  data_inputs: "ALeRCE TAP (https://tap.alerce.online/tap/sync): alerce_tap.lsst_detection joined to detection, isdipole='true', dipolelength 0.15-2 arcsec, reliability>0.3, alerts through 2026-12-17; Gaia DR3/DR4 (ESA TAP, incl. DR4 epoch astrometry); NSC DR2 (NOIRLab Data Lab TAP); CatWISE2020 (IRSA); PS1 DR2 (MAST); SDSS; GSC 2.3; Euclid Q1/DR1; VHS"

credit:
  observed_by: "Vera C. Rubin Observatory (LSST alert stream via the ALeRCE broker); archival Gaia, DECam (DES/DELVE via NSC DR2), Pan-STARRS1, SDSS, Euclid, VISTA, photographic plates (GSC 2.3)"
  measured_by: "Andrew (@andrewbutz22-cosmic), with AI assistance (Anthropic Claude models ran the queries, fits and review passes)"
  found_by: "Andrew (@andrewbutz22-cosmic), with AI assistance (Anthropic Claude)"

data:
  survey: "Rubin LSST public alerts; Gaia DR3/DR4; NOIRLab Source Catalog DR2; Pan-STARRS1 DR2; SDSS; Euclid; VHS"
  release: "Rubin alerts April to December 2026 via ALeRCE; other archives as listed"
  usage_rules: "Public archive data only; no proprietary (e.g. Rubin DP2) data used"

known_check:
  date: "2026-12-21"
  sources:
    - "Montreal White Dwarf Database (full table, 163,231 objects), matched along each 2000-2028 track: nearest entry 198 arcsec or more for all 19 (positive controls: two known WDs in our sample matched at 6.5 and 17 arcsec)"
    - "Gentile Fusillo et al. 2021 Gaia WD catalogue (VizieR CfA mirror): no match"
    - "Munn et al. 2017, Dame et al. 2016, Kilic et al. 2026 WD samples: no match (2026-12-19)"
    - "Skydex: 278 entries on white dwarfs, proper motions or the halo, plus catalogue files of 6 related batch entries (incl. euclid-dr1-faint-infrared-faint-white-dwarf-candidates and roman-euclid-edfs-faint-proper-motion-candidates): nearest entry 37 arcmin away; no catalogue row within 6 arcsec of any track"
    - "Zenodo record 24956918 (23 Gaia DR4 cool-WD co-moving systems) and Zenodo search for recent WD/proper-motion records: no match"
    - "arXiv API and OpenAlex (December 2026 white dwarf / proper motion / Rubin papers): no mention"
    - "VizieR CfA mirror multi-epoch sweep of WD, high-proper-motion and quasar catalogues: no WD classification (some objects carry other labels, see catalog.csv prior_records)"
    - "NED (automated checker, 2026-12-21): nearest objects to W12 are SVA1_COADD 2939604045, a z=2.975 quasar 6.0 arcsec away, and two Spitzer SSTSL2 sources at 6.7-6.9 arcsec; the quasar is a static neighbour, not W12, whose 10-yr track moves 4 arcsec"
    - "FAILED, not a no-match: SIMBAD (CfA mirror timeout, CDS 404 on 2026-12-19 and 2026-12-21); main CDS VizieR (404); TNS and Lam et al. 2019 not checked"
  result: "No prior white-dwarf identification found for any of the 19. Most motions are already catalogued (NSC DR2, Gaia DR4, GPS1+, APOP) without a classification, and some objects carry other labels (photometric quasar or galaxy candidates, a DES transient, a DESI 'GALAXY' spectrum). SIMBAD could not be checked."

reported_to: "not yet"
---

## Plain-language summary
Rubin's public alert stream flags stars that have shifted since its reference images, and some of the faint ones are old, cool white dwarfs: the cooled cores of stars that died billions of years ago. We found 19 such candidates within a few hundred parsecs, including two moving at 300-400 km/s that probably belong to the Milky Way's ancient halo.

## Introduction
Cool white dwarfs are cosmic clocks for the age of the Galactic disk and halo, but most below Gaia's limit (r > 20.5) are still unidentified. Rubin difference images record a star's motion as a repeating dipole, which is a new way to find them.

## Methods
We selected ALeRCE Rubin alerts with dipoles of 0.15-2 arcsec repeating on 2 or more nights in a fixed direction, and rejected chromatic-refraction look-alikes using the parallactic angle and airmass. After removing 207 known Gaia DR3 movers, we fitted position tracks from independent archival epochs (PS1, NSC DR2, SDSS, Gaia, GSC 2.3, Euclid). We then selected white-dwarf colours and reduced proper motion H_r > 21, and checked each object by hand. Thirteen of the 17 round-3 objects (W1-W14, minus known W8) passed these cuts directly. We added W15, W16, W18 and W19 by hand: they have white-dwarf colours but catalogued motions too weak for the automatic cut, and their track fits then confirmed the motions. C and D came from our first round; D has no catalogued motion at all, so these cuts alone would miss it. The blind recovery of two known white dwarfs serves as a control. Two review passes followed, an adversarial red team and a separate final check; both were AI passes (Anthropic Claude models) using the same public archives, so they are not independent confirmation.

## Results
All 19 have single, straight archival tracks (131-483 mas/yr, ±0.5-8 mas/yr). The tracks agree with the dipole direction, and archival-only fits predict the Rubin positions to 0.17 arcsec or better. Pure-H/He model colours give Teff about 3500-5700 K and distances of about 60-300 pc. Gaia DR4 parallaxes confirm white-dwarf luminosities for W7 (137 pc) and W9 (118 pc). W12 (396 mas/yr, v_tan about 300-400 km/s) and D (483 mas/yr, about 330 km/s) are halo-like; W11 probably is too. Full table: `catalog.csv`.

## Discussion
Without spectra these remain candidates. Featureless DC spectra (W6 from DESI, W12 from OzDES) fit the white-dwarf reading, but the spectra are low S/N. Distances other than W7 and W9 assume 0.6 Msun models; C's joint Gaia+Rubin parallax (8.1 ± 3.4 mas) agrees with its photometric 125 pc. We left out W17, a real mover whose photometry is inconsistent between surveys, and one candidate already classified (SDSS J231617.67-104411.0, Dame et al. 2016). SIMBAD was unavailable, so a prior identification cannot be fully excluded. The decisive test is a low-resolution optical spectrum on a 6-8 m telescope, starting with W12, W7 and W9.
