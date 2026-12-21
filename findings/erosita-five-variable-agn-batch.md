---
id: erosita-five-variable-agn-batch
name: PGC 129582 + 4 eROSITA Variable AGN
batch_count: 5
short_description: "Five known or candidate variable AGN found by cross-matching eROSITA DR1/DR2 with decades of X-ray and IR archives."
claim: "Archival cross-matching of eROSITA DR1/DR2 against ROSAT, XMM-Newton Slew, Swift/XRT, WISE/NEOWISE-R, VLASS, ZTF, Gaia DR3, and optical spectra finds five known or candidate AGN/LLAGN with newly compiled multi-instrument variability, including a ~34-48x 1990-2020 soft X-ray fade in PGC 129582 and 5.0-10.1 sigma eRASS:1-to-eRASS:2+3 fades in three more with 0.2-0.5 mag mid-infrared variability."
claim_type: link
kind: variable active galactic nuclei catalogue batch
uat:
  - X-ray active galactic nuclei
  - Low-luminosity active galactic nuclei
  - Time domain astronomy
moving: false
discoverer: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
discovered_date: "2026-12-20"
viewer: data-plot
images:
  cutout: null
  fov_arcsec: 36
  survey: legacy
  blink_surveys:
    - dss2
    - legacy
    - unwise
coords:
  ra_deg: 70.296896
  dec_deg: -49.217425
  epoch_mjd: null
identifiers:
  - "PGC 129582"
  - "IRAS F04398-4918"
  - "2MASX J04411124-4913028"
  - "WISEA J044111.25-491302.7"
  - "1eRASS J044111.1-491257"
  - "3eRASS J044111.2-491301"
  - "2RXS J044110.9-491255"
  - "1RXS J044110.8-491255"
  - "LEDA 129582"
  - "6dFGS g0441112-491303"
  - "APMBGC 202-086-040"
  - "Z 8-14"
  - "CGCG 008-014"
  - "PGC 28929"
  - "1eRASS J100020.2+003019"
  - "3eRASS J100020.2+003020"
  - "XMMSL3 J100020.6+003025"
  - "VLASS1QLCIR J100020.34+003021.5"
  - "WISEA J100020.33+003021.5"
  - "SDSS J100020.34+003021.4"
  - "2MASX J10002032+0030215"
  - "DESI 39627799325050565"
  - "Gaia DR3 3833626549291553536"
  - "LEDA 125590"
  - "LCRS B103342.3-025030"
  - "DESI 39627714918876354"
  - "1eRASS J103614.7-030605"
  - "XMMSL3 J103615.1-030606"
  - "3eRASS J103614.7-030606"
  - "2RXS J103614.6-030602"
  - "1RXS J103614.6-030600"
  - "XMMSL1 J103615.4-030604"
  - "XMMSL2 J103615.1-030606"
  - "WISEA J103614.81-030605.8"
  - "2dFGRS TGN225Z137"
  - "KUG 0330+025"
  - "WISEA J033319.65+024429.9"
  - "Gaia DR3 3274138854907307520"
  - "1eRASS J033319.8+024428"
  - "3eRASS J033319.7+024428"
  - "2SXPS J033319.6+024429"
  - "2MASX J03331966+0244300"
  - "1eRASS J222636.1-444057"
  - "PGC 106899"
  - "LCRS B222335.5-445614"
  - "Gaia DR3 6520480952058236800"
  - "3eRASS J222636.1-444057"
  - "2RXS J222635.8-444112"
  - "WISEA J222635.96-444057.7"
  - "2MASX J22263593-4440573"
summary_rows:
  - label: batch size
    value: "5 objects"
    dim: "known AGN or AGN candidates"
  - label: lead object
    value: "PGC 129582"
    dim: "z = 0.0266"
  - label: X-ray span
    value: "1990-2021"
    dim: "ROSAT/XMM/Swift/eROSITA"
  - label: corroboration
    value: ">=2 instruments"
    dim: "all 5 members"
viewer_data:
  plot:
    mode: scatter
    title: "eROSITA 0.2-2.3 keV flux, eRASS:1 vs cumulative eRASS:1-3 (grey line = no change; below it = fainter after eRASS:1)"
    x_label: "eRASS:1 (DR1) flux (erg s^-1 cm^-2)"
    y_label: "eRASS:1-3 (DR2, cumulative) flux (erg s^-1 cm^-2)"
    x_log: true
    y_log: true
    x_min: 1.0e-14
    x_max: 1.0e-11
    y_min: 1.0e-14
    y_max: 1.0e-11
    series:
      - label: "no change (DR2 cumulative = DR1)"
        color: "#9ca3af"
        style: line
        points:
          - [1.0e-14, 1.0e-14]
          - [1.0e-11, 1.0e-11]
      - label: "PGC 129582"
        color: "#257de0"
        style: points
        points:
          - [3.23e-14, 6.82e-14, 0.79e-14]
      - label: "Z 8-14"
        color: "#1a9850"
        style: points
        points:
          - [4.93e-13, 3.45e-13, 0.42e-13]
      - label: "LEDA 125590"
        color: "#9b59b6"
        style: points
        points:
          - [2.108e-12, 1.464e-12]
      - label: "KUG 0330+025"
        color: "#c0392b"
        style: points
        points:
          - [2.142e-12, 1.323e-12]
      - label: "1eRASS J222636.1-444057"
        color: "#6b7280"
        style: points
        points:
          - [2.192e-12, 1.255e-12]
reproduce:
  command: "python3 findings/code/erosita-five-variable-agn-batch/verify.py"
  files:
    - path: findings/code/erosita-five-variable-agn-batch/verify.py
      label: Standard-library script that recomputes the summary rows, redshifts, instrument counts and bundled flux ratios (the claim's fade factors, fade significances and mid-IR amplitudes come from the program notes; see README)
    - path: findings/code/erosita-five-variable-agn-batch/members.csv
      label: Five-object summary table
    - path: findings/code/erosita-five-variable-agn-batch/erass_fluxes.csv
      label: eROSITA DR1/DR2 0.2-2.3 keV fluxes per member, plus the ROSAT and XMM Slew fluxes the table relies on
    - path: findings/code/erosita-five-variable-agn-batch/searches.json
      label: Literature and catalogue cross-check log
  repo: null
  data_inputs: "Public eROSITA DR1/DR2, ROSAT 2RXS, XMM-Newton Slew, Swift/XRT, WISE/NEOWISE-R, VLASS, ZTF, Gaia DR3/DR4, SDSS, and DESI DR1 archives."
credit:
  observed_by: "SRG/eROSITA, ROSAT, XMM-Newton, Swift, WISE/NEOWISE, VLA/VLASS, ZTF, Gaia, SDSS, DESI"
  measured_by: "Public survey pipelines and this archival compilation"
  found_by: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
data:
  survey: "eROSITA DR1/DR2, ROSAT 2RXS, XMMSL1/2/3, Swift/XRT, WISE/NEOWISE-R, VLASS, ZTF, Gaia DR3, SDSS, DESI DR1"
  release: "Public archival releases"
  usage_rules: "Standard public-archive acknowledgements apply."
known_check:
  date: "2026-12-20"
  sources:
    - "ADS, SIMBAD, OzSSy1, eRO-ExTra, Sazonov+2024, Hon+2025, VizieR AGN catalogues"
  result: "The five AGN/LLAGN members have prior galaxy, QSO, or AGN entries in SIMBAD, Mahony+2010/Haakonsen+2009, Gaia DR3 (I/356/qsocand, I/358/vagn, I/358/varisum), Secrest+2015 (2015ApJS..221...12S), DESI DR1, LCRS, 2dFGRS, or Toba+2014 (2014ApJ...788...45T), with no prior reports of the X-ray, mid-IR or radio variability compiled here (Gaia DR3 already flags the optical variability of KUG 0330+025 and 1eRASS J222636.1-444057); NED refs remain unread. Full query log: findings/code/erosita-five-variable-agn-batch/searches.json."
reported_to: "not yet"
---

## Plain-language summary
Cross-matching eROSITA DR1/DR2 against multi-decade X-ray, infrared, radio, and optical archives yields five variable galactic nuclei, led by PGC 129582. They are nuclei worth X-ray monitoring and optical spectroscopy.

## Introduction
Comparing all-sky X-ray surveys from 1990–2021 reveals unreported variability in low-redshift (z ≲ 0.14) galactic nuclei. This batch collects five vetted sources; changing-look Seyfert Fairall 0867 is submitted separately, while previously reported changing-look AGN, bright benchmark quasars, and Galactic flare stars are excluded.

## Methods
Candidates came from three archival eROSITA DR1/DR2 screens—nuclear ultrasoft matches to GLADE+ galaxies, optically bright X-ray/WISE-variable AGN candidates, and an XMMSL3 cross-match—requiring variability or corroboration across ≥2 independent instruments and zero prior variability reports. Each was checked against ROSAT 2RXS, XMMSL1/2/3, Swift/XRT, WISE/NEOWISE-R (comparison-star differential with aperture checks), calibrator-normalized VLASS cutouts where covered, ZTF/Gaia DR3 light curves, and archival spectra, with field-source exposure ratios, raw camera splits, and comparison stars as controls. Spatial-only background matching predicts substantial chance alignments across all-sky galaxy lists (e.g., ~29 chance matches of any eRASS1 source within 8.5″ of 113,350 GLADE+ galaxies, ~0.6 for soft sources; ≤0.02–5.3 bound background fading AGN for PGC 129582), so nuclear DR2 astrometry and synchronous IR/radio/optical variability drive purity rather than positional coincidence alone.

## Results
All five members vary in two or more independent instruments. eROSITA counts as one instrument because cumulative DR2 shares photons with DR1.

| Object | z | Key Verified Signals | Main Caveat |
|---|---:|---|---|
| PGC 129582 | 0.0266 | ~34–48x ROSAT→2020 fade; 3.8σ rebound; 0.30 mag 2015 W2 flare + 2020–21 bump | No spectrum; 3.8σ ROSAT B-band bkg deficit (150–420″) |
| Z 8-14 | 0.0332 | 0.52 mag W2; −42–46% VLASS (3.3σ CAL, 2.8σ w/ 10%); 3.1σ X-ray; tentative ~2.1–2.4x [O III] | No CL shift; 3.0″ vs 1.5″ fibers |
| LEDA 125590 | 0.1312 | 4.9x (3.6σ) 2RXS→XMMSL; 5.0σ eROSITA; 0.40–0.46 mag IR; ZTF g +0.87 mag fainter | Known QSO; VLASS dropped; XMMSL Γ=1.7 ECF |
| KUG 0330+025 | phot 0.14±0.21 | 10.1σ soft fade; hard Swift (5/11 ≥2.3 keV); 0.4 IR / 0.76–0.78 ZTF / 0.68 Gaia DR3 (catalogued) | No spectrum; hard rise ~1.8–4.1x (obscuration degeneracy) |
| 1eRASS J222636.1-444057 | 0.1010 | 8.2σ fade (~3.0–3.2σ >2.3 keV); 0.59 mag W2 since 2010 (NEOWISE-R: 0.24 W2, 0.31 W1); 0.38 Gaia DR3 (catalogued) | Typical amplitudes; known Gaia AGN; low-SAA WISE 2010 |

## Discussion
None demonstrates a new optical changing-look shift, and KUG 0330+025's hard 2015 Swift/XRT spectrum allows an absorbed state, so its 2015–2020 hard-band change is only ~1.8–4.1x (1–1.7σ). Shared caveats include unread NED references and small-count hard-band uncertainties. Optical spectra spanning Hbeta–Halpha for PGC 129582 and KUG 0330+025 would settle their Seyfert classifications and KUG 0330+025's redshift.
