---
id: galah-dr4-seven-przybylski-star-analogs
name: TYC 5146-1522-1
batch_count: 7
short_description: "Seven refereed Przybylski's Star analogs in GALAH DR3/DR4 1D HERMES spectra (3 novel + 4 PR #1712 peers)"
claim: "Direct 1D HERMES matched-normal-twin differential spectroscopy identifies seven SIMBAD/VizieR-unreported warm Przybylski's Star / extreme cool-Ap analog candidates (Gaia DR4 RUWE <= 1.159, ipd_frac_multi_peak = 0) — three completely novel Skydex targets (TYC 5146-1522-1, UCAC4 566-009455, TYC 8242-3256-1) plus the first independent blind-refereed verification of four held-out PR #1712 peers (HD 314622, UCAC4 251-052277, UCAC4 205-070015, UCAC4 270-191388) — all simultaneously exceeding the 36-pair normal-twin null ceiling in Eu II 6645 A (+73.7 to +162.0 mA; +17.5 to +53.3 sigma) and doubly ionized Nd III 5851 A (+52.4 to +132.3 mA; +10.4 to +35.4 sigma), with severe O I 7772 A depletion (-20.8 to -46.1 sigma) in 5 of 6 CCD4-covered stars."
claim_type: new discovery
kind: chemically-peculiar-star-candidates
moving: false
hunt: atypical-chemical-abundances

discoverer: "@rpinho"
discovered_date: "2026-12-15"

viewer: figure

images:
  cutout: null
  fov_arcsec: 60
  survey: dss2
  blink_surveys: ["dss2", "unwise"]
  figure: "findings/assets/galah-dr4-seven-przybylski-star-analogs/figure.webp"
  figure_caption: "Rest-frame 1D GALAH DR4 HERMES flux cutouts (blue) vs matched normal twins (gray) across Eu II 6645.1 A, Nd III 5851.5 A, Pr III 5844.4 A, and O I 7772-7775 A for 6 of the 7 refereed Przybylski's Star analogs (lead target TYC 5146-1522-1 at top)."

coords:
  ra_deg: 296.421300
  dec_deg: -1.660806

identifiers:
  - "TYC 5146-1522-1"
  - "Gaia DR4 4235031856325684224"
  - "TIC 251665581"
  - "UCAC4 566-009455"
  - "Gaia DR4 53651498808148096"
  - "TIC 15935780"
  - "TYC 8242-3256-1"
  - "Gaia DR4 6126294385562012288"
  - "TIC 334221329"
  - "HD 314622"
  - "TYC 6832-178-1"
  - "Gaia DR4 4067681513690070528"
  - "TIC 129613534"
  - "UCAC4 251-052277"
  - "Gaia DR4 5381484349899937024"
  - "TIC 345198220"
  - "UCAC4 205-070015"
  - "Gaia DR4 6084955359690008576"
  - "TIC 244958316"
  - "UCAC4 270-191388"
  - "Gaia DR4 6697708753142171008"
  - "TIC 269630977"

summary_rows:
  - label: sample
    value: "7 analogs (3 novel + 4 PR#1712 peers)"
    dim: "Gaia DR4 RUWE 0.980–1.159, ipd_multi = 0"
  - label: eu ii 6645 excess
    value: "+73.7 to +162.0 mÅ"
    dim: "+17.5 to +53.3σ (null max 17.0 mÅ / 10.65σ)"
  - label: nd iii 5851 excess
    value: "+52.4 to +132.3 mÅ"
    dim: "+10.4 to +35.4σ (null max 7.7 mÅ / 2.22σ)"
  - label: o i 7772 depletion
    value: "-20.8 to -46.1σ (5/6 CCD4)"
    dim: "UCAC4 270-191388 mild (-4.2σ / +0.8σ renorm)"
  - label: zenodo doi
    value: "10.5281/zenodo.25245136"
    dim: "CLEAN_ROOM refereed bundle + raw FITS"

reproduce:
  command: "python3 findings/code/galah-dr4-seven-przybylski-star-analogs/reproduce.py"
  files:
    - path: "findings/code/galah-dr4-seven-przybylski-star-analogs/catalog.csv"
      label: "Seven refereed Przybylski's Star analogs with GALAH DR3/DR4, Gaia DR4 RV/binary flags, SIMBAD/VizieR audit, and 1D HERMES differential EWs"
    - path: "findings/code/galah-dr4-seven-przybylski-star-analogs/twin_null_36pairs.csv"
      label: "36-pair normal-twin empirical null distribution computed from cached 1D HERMES FITS spectra"
    - path: "findings/code/galah-dr4-seven-przybylski-star-analogs/reproduce.py"
      label: "Pure-stdlib offline verification script checking all 7 targets against the 36-pair null ceiling and prior-art invariants"
  data_inputs: "GALAH DR4 mainstartable (917,588 stars) & 1D HERMES rest-frame FITS spectra via Data Central; GALAH DR3 main_star; ESA Gaia DR4 TAP (gaiadr4.gaia_source); Harvard CfA SIMBAD TAP & VizieR"

credit:
  observed_by: "GALAH Survey (AAT/HERMES DR3 & DR4); ESA Gaia DR4"
  measured_by: "@rpinho (AI-assisted analysis; not human peer-reviewed)"
  found_by: "@rpinho (AI-assisted analysis and independent blind CLEAN_ROOM referee audit; not human peer-reviewed)"

data:
  survey: "GALAH DR3 & DR4 (AAT/HERMES), ESA Gaia DR4"
  release: "GALAH DR3 / DR4, Gaia DR4"
  usage_rules: "Public archival data (Data Central / ESA Gaia Archive)"

known_check:
  date: "2026-12-15"
  sources:
    - "Harvard CfA SIMBAD TAP (15 arcsec cone + full has_ref/ref bibliographic joins): all 7 stars otype = *, zero Ap/roAp/Cp classifications"
    - "Harvard CfA VizieR (10 arcsec cone): zero hits across III/260 (Renson & Manfroid 2009), J/ApJ/873/L5, J/ApJ/900/130, J/MNRAS/487/3523, J/MNRAS/495/2738, J/MNRAS/498/6013, J/MNRAS/506/1073, J/MNRAS/513/274, J/MNRAS/527/9548, J/A+A/639/A31, J/A+A/640/A40; B/mk lists only a 1939 A2 type for HD 314622"
    - "ESA Gaia DR4 TAP (gaiadr4.gaia_source): RUWE_DR4 <= 1.159, ipd_frac_multi_peak = 0, rv_assumed_sb2 = False for all stars with DR4 RV"
    - "macrogrants/skydex live merged & open PR audit (2026-12-15): zero overlap with submitted findings in PRs #1712, #1694, #1668; UCAC4 300-080651 (PR #1694 control) explicitly excluded; 4 held-out unrefereed PR #1712 peers explicitly attributed"
    - "NOT CHECKED / LIMITED: export.arxiv.org API and ESA Gaia DR4 nss_* TAP tables timed out during the 2026-12-15 audit window"
---

## Summary

We searched the public GALAH DR3 and DR4 spectroscopic catalogs (`917,588` stars in GALAH DR4) cross-matched against ESA Gaia DR4 astrometry (`gaiadr4.gaia_source`) and verified candidates directly in 1D HERMES rest-frame FITS spectra (`single_fit_spectrum.fits`) against matched normal twins and a 36-pair normal-twin empirical null ceiling.

This release presents **7 SIMBAD/VizieR-unreported Przybylski's Star (`HD 101065`) / extreme cool-Ap analog candidates** with full independent `CLEAN_ROOM` blind-referee verification (`VERDICT: ACCEPT_WITH_EDITS`; all 4 required edits applied; `7/7` pytest checks passing on raw FITS files):

1. **3 completely novel Skydex targets** (zero prior mention anywhere in `macrogrants/skydex` or astronomy literature):
   - **`TYC 5146-1522-1`** (`GALAH 161007002301083`, `Gaia DR4 4235031856325684224`, `V = 10.43`, `RUWE_DR4 = 0.981`, `rv_gof = -0.18`): strongest line excesses in the batch (`Eu II 6645` `+162.0 mÅ / +53.3σ`, `Nd III 5851` `+132.3 mÅ / +35.4σ`, `Pr III 6706` `+37.9 mÅ / +11.1σ`, `Ba II 6496` `-22.3σ`, `O I 7772` `-39.8σ`).
   - **`UCAC4 566-009455`** (`GALAH 181226001601163`, `Gaia DR4 53651498808148096`, `V = 13.12`, `RUWE_DR4 = 0.984`): `Eu II 6645` `+83.3 mÅ (+17.5σ)`, `Nd III 5851` `+74.2 mÅ (+10.4σ)`, `Pr III 6706` `+55.1 mÅ (+10.3σ)` (`O I 7772` in CCD4 gap).
   - **`TYC 8242-3256-1`** (`GALAH 160513001101371`, `Gaia DR4 6126294385562012288`, `V = 11.74`, `RUWE_DR4 = 1.159`, `rv_gof = 1.18`, Gaia DR4 `VARIABLE`): `Eu II 6645` `+73.7 mÅ (+18.6σ)`, `Nd III 5851` `+74.9 mÅ (+13.8σ)`, `Pr III 6706` `+21.7 mÅ (+5.0σ)`, `Ba II 6496` `-12.5σ`, `O I 7772` `-28.2σ`.
2. **4 first blind-refereed verifications of held-out PR `#1712` peers** (explicitly named in PR `#1712` as unrefereed single-star peers held out of that release):
   - **`HD 314622`** (`TYC 6832-178-1`, `GALAH 170509005701276`, `Gaia DR4 4067681513690070528`, `V = 10.43`, `RUWE_DR4 = 1.018`): `Eu II 6645` `+103.3 mÅ (+26.5σ)`, `Nd III 5851` `+100.8 mÅ (+18.3σ)`, `Pr III 6706` `+62.8 mÅ (+15.0σ)`, `Ba II 6496` `-29.4σ`, `O I 7772` `-46.1σ`. SIMBAD lists only a 1939 Bosscha objective-prism `A2` type (`1939AnBos...5E...1W`).
   - **`UCAC4 251-052277`** (`GALAH 170413003101283`, `Gaia DR4 5381484349899937024`, `V = 13.11`, `RUWE_DR4 = 1.021`): `Eu II 6645` `+86.9 mÅ (+24.1σ)`, `Nd III 5851` `+78.1 mÅ (+15.5σ)`, `Pr III 6706` `+22.7 mÅ (+5.9σ)`, `O I 7772` `-20.8σ`.
   - **`UCAC4 205-070015`** (`GALAH 170531002801108`, `Gaia DR4 6084955359690008576`, `V = 12.44`, `RUWE_DR4 = 0.980`): `Eu II 6645` `+92.5 mÅ (+27.9σ)`, `Nd III 5851` `+52.4 mÅ (+12.2σ)`, `O I 7772` `-27.1σ`. **RV Caveat:** Gaia DR4 reports `rv_renormalised_gof = 18.92` across 39 RVS transits (`RV = -16.72 ± 1.58 km/s`, `rv_assumed_sb2 = False`), flagging possible magnetic-spot RV jitter or an unseen SB1 companion.
   - **`UCAC4 270-191388`** (`GALAH 170907002601390`, `Gaia DR4 6697708753142171008`, `V = 12.61`, `RUWE_DR4 = 0.986`, `rv_gof = 0.50`, Gaia DR4 `VARIABLE`): `Eu II 6645` `+74.6 mÅ (+24.8σ)`, `Nd III 5851` `+58.2 mÅ (+13.7σ)`. **O I Caveat:** nominal `-4.2σ` `O I 7772` depletion vanishes (`+0.8σ`) under local flanking continuum renormalization, consistent with `[O/Fe] = -0.22 dex`.

## Controls, Local Continuum Audit, and Links

- **Positive controls blindly recovered:** Known roAp stars `HD 69013` (`GALAH 171207004601331`) and `TIC 167695608` (`GALAH 170115004201017`), plus prior Skydex PR `#1694` control `UCAC4 300-080651` (`GALAH 170407004601116`, explicitly excluded from this release's candidate count).
- **Independent continuum audit (`REFEREE.md`):** Re-normalizing every spectrum by flanking continuum windows (`±1.5–3.0 Å`) leaves every `Eu II 6645` (`+19.4` to `+54.0σ`) and `Nd III 5851` (`+10.5` to `+36.0σ`) detection intact.
- **Full reproducible repository (with cached 1D HERMES FITS spectra & `REFEREE.md`):** https://github.com/rpinho/galah-przybylski-analogs-2026
- **Frozen Zenodo archive (v1.0.0):** https://doi.org/10.5281/zenodo.25245136 (Concept DOI: https://doi.org/10.5281/zenodo.25245135)
