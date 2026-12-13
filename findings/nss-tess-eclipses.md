---
id: nss-tess-eclipses
name: "Gaia spectroscopic binaries with TESS eclipses: 2 new, 54 previously flagged"
batch_count: 56
short_description: "TESS eclipses at the Gaia orbital period in 56 known binaries; 54 were flagged before, 2 are new"
claim: "These 56 stars are known binaries with Gaia DR3 spectroscopic orbits (G < 12, period 1 to 8 d), and TESS shows box-like eclipses at the Gaia period or half of it. The eclipses of 54 of them were reported or flagged before this page: 30 are TESS eclipsing-binary candidates in IJspeert et al. 2024 (A&A 691, A242), 16 more were found by M. Morawski (Eclipses by appointment, October 2026) by folding TESS at Gaia periods, 2 were classified by J. Wallner (Zenodo, 2026-11-27), and 5 have TESS-SPOC FFI threshold-crossing events at the eclipse period as their only earlier record, and 1 (TIC 51997280) is in the RAVEN TESS search tables (Lafarga et al. 2026). The new-discovery claim applies only to the 2 with no earlier report found: TIC 44517396 and 53673385. No radii or inclinations are derived, and all are candidates."
claim_type: new discovery
status: candidate
kind: eclipsing binary candidates
moving: false
discoverer: "IJspeert, Tkachenko, Johnston & Aerts (2024); Michelle Morawski (@Snowstar38); Jack Wallner; Lafarga et al. 2026 (RAVEN); new eclipses in 2 stars and independent recovery: Tim Lantin (@timlantin)"
discovered_date: "2026-12-09"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 120
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
  - "TIC 167482228"
  - "TIC 135883056"
  - "TIC 76171141"
  - "TIC 353049875"
  - "TIC 265241371"
  - "TIC 101217102"
  - "TIC 44517396"
  - "TIC 53673385"
  - "TIC 4156054"
  - "TIC 350346626"
  - "TIC 144417762"
  - "TIC 429991122"
  - "TIC 374807170"
  - "TIC 184783254"
  - "TIC 297876366"
  - "TIC 21379117"
  - "TIC 304274584"
  - "TIC 111152390"
  - "TIC 244978645"
  - "TIC 347134222"
  - "TIC 25159790"
  - "TIC 298310509"
  - "TIC 135362193"
  - "TIC 323007878"
  - "TIC 458892280"
  - "TIC 51997280"
  - "TIC 430533716"
  - "TIC 258860596"
  - "TIC 350074163"
  - "TIC 415751695"
  - "TIC 195214714"
  - "TIC 230166988"
  - "TIC 244327024"
  - "TIC 315849332"
  - "TIC 349273287"
  - "TIC 270181578"
  - "TIC 310959570"
  - "TIC 430315358"
  - "TIC 343654244"
  - "TIC 468357558"
  - "TIC 327209313"
  - "TIC 188258837"
  - "TIC 14291901"
  - "TIC 222284389"
  - "TIC 446227311"
  - "TIC 128460489"
  - "TIC 239649487"
  - "TIC 153284528"
  - "TIC 351595900"
  - "TIC 91628894"
  - "TIC 381495352"
  - "TIC 17814605"
  - "TIC 359299569"
  - "TIC 203053305"
  - "TIC 395130914"
  - "TIC 123220126"
summary_rows:
  - label: sample
    value: "47,151 Gaia DR3 NSS sources (Orbital, SB1, SB1C, SB2, SB2C, AstroSpectroSB1; G < 12; P 1-100 d)"
  - label: searched so far
    value: "15,662 stars with QLP light curves, Gaia period up to 8 d"
  - label: flagged, real vs control
    value: "2,340 on the light curves, 435 on the sign-flipped light curves"
  - label: blind recovery of known EBs
    value: "227 of 231 detached Prsa+ 2022 systems in the sample (315 of 378 of all morphologies)"
  - label: already catalogued, dropped
    value: "1,321 at the first pass and 587 more after light-curve vetting"
  - label: this batch
    value: "56 candidates: 52 at the Gaia period, 4 at half, 0 at twice"
  - label: control after the same final rules
    value: "0 of 11 sign-flipped control stars survive (threshold tuned on them), against 58 real"
  - label: earlier reports
    value: "54 of 56: IJspeert+ 2024 30, Morawski 2026 16, Wallner 2026 2, TESS-SPOC TCE only 5, RAVEN 2026 1"
    dim: "no earlier report found for TIC 44517396, 53673385; per star in catalog.csv, column prior_report"
  - label: status
    value: "candidates; no eclipse model, no spectroscopic confirmation"
viewer_data:
  plot:
    mode: phase
    x_label: "Orbital phase (P = 3.66275 d)"
    y_label: "Relative flux (ppt)"
    series:
      - label: "TIC 374807170 - QLP, 2 sectors, 120 phase bins (median)"
        points: [[-0.4958, -8.691, 0.114], [-0.4875, -8.938, 0.169], [-0.4792, -8.158, 0.4], [-0.4708, -4.157, 0.852], [-0.4625, -0.26, 0.135], [-0.4542, -0.244, 0.083], [-0.4458, 0.027, 0.159], [-0.4375, -0.26, 0.069], [-0.4292, -0.17, 0.108], [-0.4208, -0.279, 0.063], [-0.4125, 0.017, 0.106], [-0.4042, 0.092, 0.096], [-0.3958, -0.179, 0.064], [-0.3875, 0.0, 0.105], [-0.3792, -0.081, 0.087], [-0.3708, 0.011, 0.056], [-0.3625, -0.071, 0.087], [-0.3542, 0.019, 0.08], [-0.3458, -0.012, 0.112], [-0.3375, 0.163, 0.081], [-0.3292, 0.279, 0.124], [-0.3208, 0.043, 0.101], [-0.3125, 0.415, 0.093], [-0.3042, 0.276, 0.083], [-0.2958, 0.378, 0.049], [-0.2875, 0.405, 0.061], [-0.2792, 0.702, 0.061], [-0.2708, 0.539, 0.046], [-0.2625, 0.624, 0.123], [-0.2542, 0.331, 0.046], [-0.2458, 0.402, 0.072], [-0.2375, 0.328, 0.067], [-0.2292, 0.509, 0.097], [-0.2208, 0.488, 0.048], [-0.2125, 0.214, 0.062], [-0.2042, 0.074, 0.056], [-0.1958, 0.12, 0.096], [-0.1875, -0.106, 0.049], [-0.1792, 0.206, 0.11], [-0.1708, 0.035, 0.061], [-0.1625, 0.13, 0.126], [-0.1542, 0.051, 0.044], [-0.1458, -0.221, 0.159], [-0.1375, 0.012, 0.048], [-0.1292, 0.175, 0.151], [-0.1208, 0.077, 0.123], [-0.1125, -0.25, 0.113], [-0.1042, 0.084, 0.116], [-0.0958, -0.107, 0.074], [-0.0875, -0.198, 0.057], [-0.0792, -0.159, 0.064], [-0.0708, -0.169, 0.069], [-0.0625, -0.188, 0.092], [-0.0542, -0.131, 0.093], [-0.0458, -0.319, 0.053], [-0.0375, -0.281, 0.13], [-0.0292, -11.694, 4.786], [-0.0208, -90.575, 2.283], [-0.0125, -96.898, 0.691], [-0.0042, -98.651, 0.158], [0.0042, -97.515, 0.795], [0.0125, -78.46, 7.186], [0.0208, -26.759, 10.109], [0.0292, -2.044, 0.846], [0.0375, -0.177, 0.054], [0.0458, -0.013, 0.038], [0.0542, 0.014, 0.09], [0.0625, 0.0, 0.065], [0.0708, -0.005, 0.153], [0.0792, 0.251, 0.114], [0.0875, -0.153, 0.096], [0.0958, 0.002, 0.071], [0.1042, -0.072, 0.119], [0.1125, 0.081, 0.054], [0.1208, 0.073, 0.058], [0.1292, -0.013, 0.049], [0.1375, -0.048, 0.055], [0.1458, 0.121, 0.088], [0.1542, -0.023, 0.063], [0.1625, -0.097, 0.06], [0.1708, 0.231, 0.1], [0.1792, 0.172, 0.108], [0.1875, 0.202, 0.045], [0.1958, 0.381, 0.129], [0.2042, 0.461, 0.103], [0.2125, 0.365, 0.06], [0.2208, 0.323, 0.084], [0.2292, 0.238, 0.063], [0.2375, 0.457, 0.078], [0.2458, 0.274, 0.062], [0.2542, 0.457, 0.045], [0.2625, 0.479, 0.104], [0.2708, 0.512, 0.054], [0.2792, 0.502, 0.138], [0.2875, 0.486, 0.084], [0.2958, 0.455, 0.12], [0.3042, 0.281, 0.099], [0.3125, 0.619, 0.058], [0.3208, 0.549, 0.128], [0.3292, 0.575, 0.031], [0.3375, 0.483, 0.122], [0.3458, 0.139, 0.108], [0.3542, -0.048, 0.123], [0.3625, 0.179, 0.178], [0.3708, 0.061, 0.109], [0.3792, 0.079, 0.106], [0.3875, -0.137, 0.187], [0.3958, -0.046, 0.057], [0.4042, 0.072, 0.068], [0.4125, -0.144, 0.146], [0.4208, -0.097, 0.131], [0.4292, -0.259, 0.062], [0.4375, -0.114, 0.078], [0.4458, 0.062, 0.084], [0.4542, -0.111, 0.059], [0.4625, -0.143, 0.072], [0.4708, -0.233, 0.106], [0.4792, -0.978, 0.371], [0.4875, -7.466, 0.757], [0.4958, -8.813, 0.141]]
reproduce:
  command: "bash findings/code/nss-tess-eclipses/run_funnel.sh 8 simbad && python3 findings/code/nss-tess-eclipses/11_assemble.py 8 && python3 findings/code/nss-tess-eclipses/13_final.py"
  files:
    - path: findings/code/nss-tess-eclipses/catalog.csv
      label: "The 56 candidates: Gaia orbit, TESS ephemeris, depths, split tests, second reduction, difference image, shape statistic, catalogue flags; column prior_report added 2026-12-12"
    - path: findings/code/nss-tess-eclipses/counts.json
      label: "Counts up to the final cut, written by 11_assemble.py"
    - path: findings/code/nss-tess-eclipses/final_counts.json
      label: "Counts of the final cut, the control, and the catalogue positive controls, written by 13_final.py"
    - path: findings/code/nss-tess-eclipses/before_final_cut.csv
      label: "The 85 stars before the final cut, each with the rule that removed it"
    - path: findings/code/nss-tess-eclipses/final_control.csv
      label: "The control stars put through the final rules"
    - path: findings/code/nss-tess-eclipses/13_final.py
      label: "Final rules F1-F5: period match, independence, box shape, Kostov+ 2025 and VizieR catalogue checks"
    - path: findings/code/nss-tess-eclipses/14_sheets.py
      label: "Contact sheets of the folded light curves (findings/assets/nss-tess-eclipses/sheet_01.png to sheet_04.png)"
    - path: findings/code/nss-tess-eclipses/15_apply_inspection.py
      label: "Applies the visual inspection"
    - path: findings/code/nss-tess-eclipses/simbad_ref_titles.csv
      label: "SIMBAD reference titles for the final stars with five or more references"
    - path: findings/code/nss-tess-eclipses/inspection_drops.csv
      label: "Stars removed on inspection of the sheets, with the reason"
    - path: findings/code/nss-tess-eclipses/final_counts_first_run.json
      label: "Counts of the first run of the final cut, before the two recorded changes"
    - path: findings/code/nss-tess-eclipses/README.md
      label: "Step-by-step method, the exact ADQL, and the order in which rules were fixed"
    - path: findings/code/nss-tess-eclipses/01_sample.py
      label: "Gaia DR3 sample query"
    - path: findings/code/nss-tess-eclipses/02_products.py
      label: "TIC match and MAST light-curve product listing"
    - path: findings/code/nss-tess-eclipses/lc.py
      label: "Light-curve reading, detrending, BLS and Gaia-period fold"
    - path: findings/code/nss-tess-eclipses/03_search.py
      label: "Batch search, real and sign-flipped control"
    - path: findings/code/nss-tess-eclipses/04_select.py
      label: "Detection rule and blind recovery of known EBs"
    - path: findings/code/nss-tess-eclipses/06_vet.py
      label: "Odd/even, split-half, second reduction and difference image"
    - path: findings/code/nss-tess-eclipses/07_known_bulk.py
      label: "First known-object pass (VSX bulk file, Prsa+ 2022, Gaia DR3)"
    - path: findings/code/nss-tess-eclipses/07a_vsx_local.py
      label: "Cut of the VSX bulk file around the sample"
    - path: findings/code/nss-tess-eclipses/08_funnel.py
      label: "Vetting criteria"
    - path: findings/code/nss-tess-eclipses/09a_gaia_dr4.py
      label: "Gaia DR4 check"
    - path: findings/code/nss-tess-eclipses/09b_simbad.py
      label: "SIMBAD types and bibliography check"
    - path: findings/code/nss-tess-eclipses/10_known2.py
      label: "Second known-object pass (Gaia DR4, SIMBAD, Villanova live list, ASAS-SN, TOI/CTOI)"
    - path: findings/code/nss-tess-eclipses/11_assemble.py
      label: "Second reduction, difference image and blend cuts, arXiv and live VSX lookups"
    - path: findings/code/nss-tess-eclipses/12_make_finding.py
      label: "Writes this page from counts.json and catalog.csv"
    - path: findings/code/nss-tess-eclipses/run_funnel.sh
      label: "Driver"
    - path: findings/code/nss-tess-eclipses/tap.py
      label: "TAP helper"
    - path: findings/code/nss-tess-eclipses/inc.py
      label: "Incremental-run helper"
    - path: findings/code/nss-tess-eclipses/dropped_after_vetting.csv
      label: "Stars dropped at the last steps, with the reason"
  repo: null
  data_inputs: "Gaia DR3 nss_two_body_orbit and gaia_source (ESA archive TAP); TESS QLP, TESS-SPOC and SPOC light curves and TESSCut FFI cutouts (MAST); all public"
credit:
  observed_by: "NASA TESS; ESA Gaia"
  measured_by: "Tim Lantin, from light curves made by the MIT Quick-Look Pipeline (QLP) and the TESS Science Processing Operations Center (SPOC)"
  found_by: "Eclipses in 54 of the 56 reported or flagged first by IJspeert, Tkachenko, Johnston & Aerts 2024 (30), Michelle Morawski (@Snowstar38; 16), Jack Wallner (2), Callahan et al. 2025 (TIC 188258837, also in Morawski) TESS-SPOC FFI TCEs (5 with no other record) and RAVEN, Lafarga et al. 2026 (TIC 51997280); TIC 44517396 and 53673385 found by Tim Lantin (@timlantin), with AI assistance (Claude Code), who independently recovered the other 54"
data:
  survey: "NASA TESS; ESA Gaia"
  release: "Gaia DR3 (NSS orbits); TESS QLP, TESS-SPOC and SPOC light curves as held at MAST on 2026-12-09"
  usage_rules: "Public archive data; no restrictions"
known_check:
  date: "2026-12-09"
  sources:
    - "AAVSO VSX bulk file, version 2026-10-18, 10,305,140 rows, 10 arcsec match"
    - "TESS EB catalogue, Prsa et al. 2022 (4,584 systems), by TIC"
    - "Villanova live TESS EB list (tessebs.villanova.edu), one lookup per TIC"
    - "Gaia DR3 vari_eclipsing_binary, vari_classifier_result and NSS Eclipsing* solutions"
    - "Gaia DR4 vari_eclipsing_binary, vari_classifier_result and nss_two_body_orbit"
    - "SIMBAD (Harvard mirror): object types and the titles of every linked paper, 10 arcsec"
    - "ASAS-SN variable-star catalogue (II/366, 687,695 rows), 10 arcsec"
    - "ExoFOP TOI and CTOI tables"
    - "Prizmic 2026 (Zenodo 24094643), 24 new TESS EBs"
    - "arXiv title and abstract search by TIC and Gaia DR3 identifier"
    - "AAVSO VSX live API, 10 arcsec, for the final candidates (2026-12-09, evening)"
    - "Kostov et al. 2025 (ApJS 279, 50; VizieR J/ApJS/279/50): table 2 (872,720 unvetted), table 3 (7,936 new EBs), table 4 (2,065 known EBs), by TIC"
    - "VizieR (Harvard mirror), 10 arcsec, each with its own positive control: J/A+A/652/A120/eb-cat, J/MNRAS/522/29/table3, J/AJ/156/241, J/ApJS/249/18, J/ApJS/237/28, J/AJ/151/68, J/ApJ/912/123, J/ApJS/258/16, J/ApJS/279/50, II/366, B/vsx/vsx, I/358/veb, J/ApJS/268/4"
    - "Skydex findings and pull requests"
  result: "Correction (2026-12-12): the original check missed earlier reports for 54 of the 56; TIC 51997280 is in RAVEN (Lafarga et al. 2026, MNRAS; Zenodo doi:10.5281/zenodo.19661443, 2026-04-20; nsfp09_table: P 4.885996 d, depth 3.9 ppt, listed as a transit-like signal), found after the first correction. IJspeert et al. 2024 does have a VizieR table (J/A+A/691/A242/obaf-eb1, 69,057 rows); the statement below that none was found is wrong, and that table lists 30 of the 56 as TESS eclipsing-binary candidates with consistent periods. M. Morawski (github.com/Snowstar38/eclipses-by-appointment and Zenodo doi:10.5281/zenodo.23351697, both 2026-10-14) reported 16 more by folding TESS at Gaia periods. J. Wallner (Zenodo doi:10.5281/zenodo.24597044, 2026-11-27) classified TIC 468357558 and 430315358 (the latter with a KELT period from Oelkers et al. 2018). Callahan, Rowan, Kochanek & Stanek 2025 (OJAp 8; arXiv:2506.14869) flagged eclipses in TIC 188258837. TESS-SPOC FFI TCEs exist at these periods for 40 of the 56 and are the only earlier record for TIC 101217102, 458892280, 430533716, 244327024, 446227311. Only TIC 44517396 and 53673385 have no earlier report (TIC 51997280: RAVEN, see above). GitHub, Zenodo and the TESS TCE lists were not searched. Original result as first posted: None of the 56 is listed as eclipsing, transiting or variable in the sources above. Not checked: Howard et al. 2022 and IJspeert et al. 2024 as tables (no VizieR table found; covered only through VSX and SIMBAD bibliography links); NASA ADS full-text search (no API key); an arXiv search of titles and abstracts by TIC and Gaia DR3 identifier was run, which would miss a star named only inside a paper or table. Details and positive controls are in Evidence and in the README."
reported_to: "not yet"
---

## Prior reports

Added 2026-12-12 after a novelty audit. Most of these eclipses were not new when this page was posted. The per-star prior report is in the column `prior_report` of `catalog.csv`. By group:

- **IJspeert, Tkachenko, Johnston & Aerts 2024** (A&A 691, A242; VizieR J/A+A/691/A242/obaf-eb1), TESS eclipsing-binary candidates among OBAF stars, with periods consistent with ours (30): TIC 167482228, 135883056, 76171141, 353049875, 265241371, 4156054, 350346626, 144417762, 429991122, 374807170, 184783254, 297876366, 21379117, 304274584, 111152390, 244978645, 347134222, 25159790, 298310509, 350074163, 195214714, 230166988, 310959570, 343654244, 222284389, 153284528, 381495352, 17814605, 203053305, 395130914. This page first said IJspeert et al. 2024 had no VizieR table; it does. Gilang Adam (@bO-05) pointed this out in the Skydex follow-up `ijspeert-2024-layer`.
- **Michelle Morawski (@Snowstar38)**, "Eclipses by appointment" (github.com/Snowstar38/eclipses-by-appointment, created 2026-10-14; Zenodo doi:10.5281/zenodo.23351697, 2026-10-14), who folded TESS at Gaia orbital periods, the same idea as this search, two months earlier (16): TIC 135362193, 323007878, 258860596, 415751695, 315849332, 349273287, 270181578, 327209313, 188258837, 14291901, 128460489, 239649487, 351595900, 91628894, 359299569, 123220126. TIC 188258837 was also flagged as eclipsing by Callahan, Rowan, Kochanek & Stanek 2025 (OJAp 8; arXiv:2506.14869).
- **Jack Wallner** (Zenodo doi:10.5281/zenodo.24597044, 2026-11-27), who classified TIC 468357558 and 430315358 from TESS; the KELT period of TIC 430315358 is in Oelkers et al. 2018. His record also covers some stars of the groups above. He pointed this out in the Skydex follow-up `earlier-listing-98-catalogue`.
- **TESS-SPOC FFI threshold-crossing events only** (5): TIC 101217102, 458892280, 430533716, 244327024, 446227311. The SPOC pipeline detected a periodic signal at the eclipse period; no classification or publication was found. TCEs exist for 40 of the 56 in all.
- **RAVEN TESS search** (1): TIC 51997280, listed by RAVEN (Lafarga et al. 2026, MNRAS; Zenodo doi:10.5281/zenodo.19661443, 2026-04-20; nsfp09_table: P 4.885996 d, depth 3.9 ppt, listed as a transit-like signal). Our period (4.88579 d) agrees with theirs.
- **No earlier report found** (2): TIC 44517396, 53673385. Only these are claimed as new. For TIC 44517396 and 53673385 the second reduction is our own TESSCut photometry of the same pixels, which is less independent than a SPOC light curve (see Measured).

Our original check covered VizieR, VSX, SIMBAD, Gaia, Kostov et al. 2025 and arXiv titles, but did not find the IJspeert table and did not search GitHub, Zenodo or the TESS TCE lists. The pipeline below found all 56 independently; for 54 of them that is a recovery.

## Evidence

**Sample.** Gaia DR3 `nss_two_body_orbit` joined to `gaia_source`, solution types Orbital, SB1, SB1C, SB2, SB2C and AstroSpectroSB1, G < 12, period 1 to 100 d: 47,207 orbits of 47,151 sources. Gaia's own EclipsingBinary and EclipsingSpectro solutions were left out of the sample. Stars are processed in order of increasing Gaia period. This entry covers the first tranche only: Gaia periods up to 8 d, and the 38,800 sources whose TIC identifier could be read from SIMBAD (15,932 of them within the period range). 15,662 had usable QLP light curves and 270 had none.

**Search.** Up to six QLP sectors per star. Each light curve is divided by a one-day running median, trimmed at segment edges and binned to 30 minutes. A box-least-squares search runs on the two longest stretches of continuous data (periods 0.6 d to half the stretch), and a fold runs near the Gaia period, half of it and twice it. A star is flagged when the best box with at least two eclipse epochs has depth S/N >= 12 and at least 2 times the S/N that the same search finds on the sign-flipped light curve.

**Control.** The identical search on the sign-flipped light curves, with the roles swapped, flags 435 stars against 2,340 on the real ones. After the light-curve vetting below, 25 of the 435 control hits still pass; 15 of those are in none of the catalogues, and 11 remain once the sign-flipped box is also required in the SPOC-family light curve (where one exists). The real counts at the same two stages are 131 and, after the second reduction and the difference image, 89. The control was not put through the difference image. So if non-eclipse periodic variables dim as often as they brighten, about 11 of the 89, roughly one in 8, could be such variables and not eclipsers. The control measures how often periodic brightenings mimic the signal; it does not test blends or instrumental dips, which the difference image and the second reduction address.

**Blind recovery.** Of the TESS EB catalogue (Prsa et al. 2022) systems that are in the searched sample, the pipeline flags 315 of 378 without being told about them, and 227 of 231 of those with morphology parameter below 0.5 (detached). The misses are mostly contact and semi-detached systems, whose continuous variation the one-day filter removes: this search is close to blind for them.

**Already known.** 1,321 of the 2,340 flagged stars were dropped at once as catalogued (VSX, Prsa et al. 2022, Gaia DR3). The other 1,019 went through vetting on all their QLP sectors: at least three eclipse epochs, at least 80 per cent of epochs showing a dip above 3 sigma, overall depth S/N >= 10, first and second half each above 4 sigma and within a factor two, odd and even epochs each above 4 sigma, and duration below a fifth of the period. 718 passed. Of those, 587 turned out to be catalogued after all (Gaia DR4, SIMBAD types or literature, the live Villanova list, ASAS-SN, TOI/CTOI), or carried some other variability class in Gaia DR4 or SIMBAD, which left 131.

**Second reduction and pixels.** For each of the 131, the box was measured again at the same ephemeris in a SPOC-family light curve where one exists, otherwise in our own 3x3-pixel photometry of a TESSCut cutout, and had to be above 5 sigma and within a factor two of the QLP depth. A difference image (out-of-eclipse minus in-eclipse frames of the sector with most eclipses) had to peak within one TESS pixel of the target. 89 passed both; 38 failed the second reduction and 36 the difference image (most of them both, as expected for a blended neighbour). Stars whose eclipse period is unrelated to the Gaia period were kept only if no Gaia source bright enough to cause the dip lies within 21 arcsec; that left 85. arXiv and live-VSX lookups by identifier removed 0, which left 85.

**Final cut.** Five rules, fixed before any folded light curve was looked at (with two later changes, described below and in the README), reduce the 85. F1: the TESS period equals the Gaia period, or half or twice it, within 1 per cent (9 fail). F2: the difference image is on target (already applied). F3: the second reduction is a SPOC-family light curve, or eclipses are measured in at least two sectors (4 fail). F4: the fold is box-like, meaning the box lasts at most 0.15 of the period and is at least 4 times as deep as the 5 to 95 per cent range of the binned out-of-eclipse light curve (10 fail; a sinusoid or ellipsoidal curve fails this). 64 pass F1 to F4. F5: the star is in none of the three tables of Kostov et al. 2025 by TIC, and has no entry within 10 arcsec in 13 further VizieR catalogues; this removed 6 (matches by source, a star can be in more than one: J/AJ/156/241 4, Kostov2025_table2 3, J/ApJS/279/50 3; J/AJ/156/241 is the ATLAS variable catalogue of Heinze et al. 2018 and J/ApJS/279/50 is Kostov et al. 2025 by position), and 0 were set aside for failed lookups. 58 remain. Of the 85 before the cut, 3 are in Kostov's table 2 of unvetted candidates, 0 in table 3 and 0 in table 4.

**Control through the final cut.** The 11 sign-flipped control stars that were uncatalogued and passed the vetting went through F1, F3, F4 and F5 on the sign-flipped light curves (they have no difference image, so F2 was not applied, which favours the control). 0 survive (3 fail F1, 0 F3, 11 F4), against 58 real. 

**What the control does and does not show.** (a) F4 first required a depth ratio of 2. At that setting 6 control stars and 70 real ones passed F1 to F4, and the largest control ratio was 3.05. The threshold was raised from 2 to 4 after seeing this, so the zero control survivors is by construction and is not an independent contamination estimate. Before the final cut the control rate was 11 against 85. The smallest ratio among the final stars is 5.81. (b) In the first run of F5, Green et al. 2023 and IJspeert et al. 2021 matched 40 stars and 1 star. Those matches were in Green's table 2 and IJspeert's `oba-cat`, which list every star the authors analysed and not variables, so the lookups were narrowed to Green's table 3 (selected ellipsoidal candidates) and IJspeert's `eb-cat` (eclipsing binaries); these match none of the final stars. (c) Howard et al. 2022, IJspeert et al. 2024 and NASA ADS full text were not checked. (d) Three stars (TIC 13919720, 180179209, 345406164) appear in the 872,720-row unvetted table of Kostov et al. 2025 and were removed.

**Most-referenced stars.** For the 5 final stars with five or more SIMBAD references (TIC 270181578 = TYC 543-936-1, 5 refs, TIC 188258837 = BD+41 3794, 11 refs, TIC 222284389 = HD 147223, 6 refs, TIC 265241371 = BSD 100-889, 7 refs, TIC 4156054 = HD 35052, 8 refs), every reference title was listed (`simbad_ref_titles.csv`). They are spectral-type, radial-velocity, survey and Gaia catalogue papers; none has a title that reports eclipses or a photometric period. Titles were read, not the papers.

**Looked at.** After the cut, the folded light curve of every survivor was drawn on contact sheets (`findings/assets/nss-tess-eclipses/sheet_01.png` to `sheet_04.png`; the control is on `control_sheet_01.png`) and inspected. Two stars were removed: TIC 207148517 (a dip of about 1 ppt that is not clearly visible above the scatter of its fold) and TIC 363264601 (a dip of about 3 ppt judged not convincing at review). The rest show a narrow dip with a flat or slowly varying baseline, and most show a secondary dip. Two have noticeably weaker folds and are the least secure: TIC 239649487 (a deep dip on a light curve with about 50 ppt scatter, unusual for its brightness) and TIC 351595900 (a 5 ppt dip with residual trends). Several (for example TIC 353049875, 430533716, 184783254) show smooth out-of-eclipse modulation as well as eclipses, and TIC 188258837 shows two eclipses of similar depth 0.37 apart in phase with a brightening between them, as an eccentric orbit would. The sheets were inspected by the AI assistant and then by a reviewer.

![Folded TESS light curves, sheet 1 of 4](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/assets/nss-tess-eclipses/sheet_01.png)

![Folded TESS light curves, sheet 2 of 4](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/assets/nss-tess-eclipses/sheet_02.png)

![Folded TESS light curves, sheet 3 of 4](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/assets/nss-tess-eclipses/sheet_03.png)

![Folded TESS light curves, sheet 4 of 4](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/assets/nss-tess-eclipses/sheet_04.png)


**Positive controls on the lookups.** Kostov et al. 2025: 24 of 24 Prizmic 2026 stars (drawn from Kostov table 2) found in table 2. For each VizieR catalogue, one of its own rows was asked for by position and had to come back. FU Pup, a known Algol in the sample, comes back from the VSX file, SIMBAD and Gaia DR3 and DR4; TIC 185259483 from the Villanova list; a TOI from the ExoFOP table; an ASAS-SN variable from the ASAS-SN file. An empty position returns nothing on each path. The VSX file was first downloaded truncated at half its length and was re-fetched until the row count matched its ReadMe.

## Measured

Median difference-image offset from the target is 3.2 arcsec (largest 7.1). Depths run from 3.3 to 169.6 ppt (median 27.7). The second reduction is a SPOC-family light curve for 48 stars and our own TESSCut aperture photometry for 8. Depths are box depths on detrended light curves and are not eclipse-model depths; QLP and SPOC treat crowding differently, so they are not corrected for dilution.

| TIC | Gaia type | G | Gaia P (d) | TESS P (d) | TESS P vs Gaia | Depth (ppt) | Epochs | Secondary S/N | Depth / out-of-eclipse range | Diff-image offset (arcsec) | Second reduction |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TIC 167482228 | SB1 | 11.21 | 1.21784 | 1.21785 | equal | 102.1 | 52 | 10 | 9.2 | 4.1 | SPOC |
| TIC 135883056 | SB1 | 11.06 | 1.97848 | 1.97850 | equal | 28.4 | 15 | 3 | 12.8 | 2.6 | own TESSCut only |
| TIC 76171141 | SB1 | 10.85 | 2.05541 | 2.05551 | equal | 66.6 | 66 | 11 | 18.0 | 4.5 | SPOC |
| TIC 353049875 | SB1 | 10.89 | 2.13012 | 2.13024 | equal | 10.4 | 16 | 20 | 5.9 | 2.4 | SPOC |
| TIC 265241371 | SB1 | 10.79 | 2.13913 | 2.13898 | equal | 64.0 | 42 | 44 | 13.4 | 4.9 | SPOC |
| TIC 101217102 | SB1 | 11.73 | 2.23607 | 2.23644 | equal | 77.3 | 23 | 6 | 17.8 | 4.1 | SPOC |
| TIC 44517396 | SB1 | 11.56 | 2.42561 | 2.42542 | equal | 50.9 | 44 | 130 | 31.2 | 4.2 | own TESSCut only |
| TIC 53673385 | SB1 | 11.32 | 2.49731 | 2.49754 | equal | 6.9 | 59 | 25 | 6.2 | 5.2 | own TESSCut only |
| TIC 4156054 | SB1 | 9.48 | 2.55458 | 2.55464 | equal | 37.8 | 18 | 13 | 9.6 | 4.6 | SPOC |
| TIC 350346626 | SB1 | 11.40 | 2.72554 | 2.72528 | equal | 52.9 | 21 | 65 | 34.4 | 4.4 | SPOC |
| TIC 144417762 | SB1 | 11.71 | 2.74840 | 1.37433 | half | 19.1 | 74 | 4 | 19.3 | 5.3 | SPOC |
| TIC 429991122 | SB1 | 11.41 | 3.40476 | 3.40499 | equal | 23.3 | 23 | 10 | 31.9 | 2.4 | SPOC |
| TIC 374807170 | SB1 | 10.04 | 3.66303 | 3.66275 | equal | 90.7 | 9 | 146 | 133.7 | 3.4 | SPOC |
| TIC 184783254 | SB1 | 10.84 | 3.76567 | 3.76593 | equal | 14.6 | 26 | 33 | 11.7 | 6.0 | SPOC |
| TIC 297876366 | SB1 | 11.13 | 3.77329 | 3.77333 | equal | 41.7 | 10 | 38 | 70.1 | 1.3 | SPOC |
| TIC 21379117 | SB1 | 11.76 | 3.85667 | 3.85599 | equal | 8.2 | 38 | 7 | 8.7 | 1.7 | own TESSCut only |
| TIC 304274584 | SB2 | 9.83 | 3.96442 | 3.96455 | equal | 13.1 | 42 | 348 | 9.2 | 4.5 | SPOC |
| TIC 111152390 | SB1 | 11.62 | 4.11959 | 4.11952 | equal | 7.6 | 28 | 9 | 22.2 | 4.1 | SPOC |
| TIC 244978645 | SB1 | 11.77 | 4.12915 | 4.12874 | equal | 73.1 | 26 | 393 | 195.5 | 1.8 | SPOC |
| TIC 347134222 | SB1 | 11.70 | 4.18158 | 4.18107 | equal | 6.4 | 18 | 2 | 5.8 | 4.8 | SPOC |
| TIC 25159790 | SB1 | 10.61 | 4.36717 | 4.36721 | equal | 8.4 | 20 | 43 | 8.6 | 2.4 | SPOC |
| TIC 298310509 | SB1 | 11.53 | 4.54682 | 4.54738 | equal | 12.1 | 19 | 4 | 22.6 | 5.6 | SPOC |
| TIC 135362193 | SB1 | 11.66 | 4.66888 | 4.66899 | equal | 9.6 | 16 | 7 | 14.4 | 1.8 | SPOC |
| TIC 323007878 | SB1 | 11.46 | 4.70341 | 4.70342 | equal | 21.4 | 51 | 151 | 58.7 | 0.8 | SPOC |
| TIC 458892280 | SB1 | 10.96 | 4.88202 | 4.88285 | equal | 27.9 | 29 | 40 | 75.2 | 1.8 | SPOC |
| TIC 51997280 | SB1 | 11.97 | 4.88707 | 4.88579 | equal | 3.3 | 17 | 2 | 6.7 | 2.7 | SPOC |
| TIC 430533716 | SB1 | 10.44 | 4.89231 | 4.89217 | equal | 8.3 | 35 | 42 | 9.0 | 6.6 | SPOC |
| TIC 258860596 | SB1 | 11.50 | 4.95924 | 4.95929 | equal | 15.9 | 9 | 8 | 36.1 | 3.6 | own TESSCut only |
| TIC 350074163 | SB1 | 10.51 | 4.98221 | 4.98034 | equal | 70.7 | 9 | 84 | 248.8 | 4.2 | SPOC |
| TIC 415751695 | SB1 | 11.40 | 4.99583 | 4.99601 | equal | 59.0 | 21 | 55 | 186.3 | 1.7 | SPOC |
| TIC 195214714 | SB1 | 11.41 | 5.30094 | 5.30043 | equal | 30.1 | 11 | 19 | 70.0 | 0.7 | SPOC |
| TIC 230166988 | SB1 | 11.04 | 5.35786 | 5.35777 | equal | 51.5 | 10 | 36 | 135.5 | 6.6 | SPOC |
| TIC 244327024 | SB1 | 11.86 | 5.39623 | 5.39471 | equal | 27.2 | 16 | 11 | 46.7 | 3.2 | SPOC |
| TIC 315849332 | SB1 | 11.18 | 5.49227 | 5.49213 | equal | 27.1 | 20 | 52 | 47.4 | 3.1 | SPOC |
| TIC 349273287 | SB1 | 11.45 | 5.54742 | 5.54727 | equal | 43.3 | 80 | 39 | 73.0 | 1.9 | SPOC |
| TIC 270181578 | SB1 | 10.63 | 5.57377 | 5.57397 | equal | 27.7 | 7 | 25 | 43.5 | 2.8 | SPOC |
| TIC 310959570 | SB1 | 11.55 | 5.61272 | 5.61355 | equal | 48.5 | 33 | 38 | 58.2 | 2.4 | own TESSCut only |
| TIC 430315358 | SB1 | 11.63 | 5.70527 | 2.85315 | half | 77.0 | 30 | 4 | 216.3 | 2.1 | SPOC |
| TIC 343654244 | SB1 | 11.09 | 5.75417 | 5.75345 | equal | 58.4 | 24 | 41 | 10.8 | 3.2 | SPOC |
| TIC 468357558 | SB2 | 10.54 | 5.91201 | 2.95646 | half | 16.9 | 18 | 8 | 18.6 | 1.1 | SPOC |
| TIC 327209313 | SB1 | 11.17 | 5.93186 | 5.93176 | equal | 45.6 | 16 | 150 | 46.8 | 2.6 | SPOC |
| TIC 188258837 | SB1 | 9.75 | 5.98600 | 5.98553 | equal | 32.4 | 32 | 539 | 9.2 | 1.6 | SPOC |
| TIC 14291901 | SB1 | 11.68 | 5.99908 | 5.99881 | equal | 38.4 | 16 | 25 | 94.0 | 3.5 | SPOC |
| TIC 222284389 | SB1 | 10.68 | 6.10734 | 6.10430 | equal | 8.6 | 10 | 7 | 18.2 | 6.5 | SPOC |
| TIC 446227311 | SB1 | 10.19 | 6.27674 | 6.27446 | equal | 29.9 | 4 | 84 | 78.2 | 4.3 | SPOC |
| TIC 128460489 | SB1 | 11.83 | 6.36339 | 6.36289 | equal | 23.1 | 17 | 32 | 37.2 | 5.7 | own TESSCut only |
| TIC 239649487 | SB2 | 9.53 | 6.41634 | 6.41620 | equal | 169.6 | 10 | 6 | 7.3 | 0.7 | SPOC |
| TIC 153284528 | SB1 | 11.58 | 6.45385 | 6.45409 | equal | 28.4 | 5 | 8 | 40.2 | 1.2 | SPOC |
| TIC 351595900 | SB1 | 9.73 | 6.64777 | 6.64740 | equal | 4.8 | 4 | 4 | 8.0 | 3.6 | SPOC |
| TIC 91628894 | SB1 | 11.68 | 6.76701 | 6.76611 | equal | 9.7 | 17 | 9 | 16.2 | 6.0 | SPOC |
| TIC 381495352 | SB1 | 11.03 | 6.79586 | 6.79608 | equal | 11.8 | 22 | 6 | 9.9 | 7.1 | own TESSCut only |
| TIC 17814605 | SB1 | 11.07 | 6.92515 | 6.92337 | equal | 23.5 | 12 | 15 | 80.0 | 2.6 | SPOC |
| TIC 359299569 | SB1 | 11.09 | 7.14994 | 7.14915 | equal | 8.0 | 17 | 9 | 23.8 | 1.8 | SPOC |
| TIC 203053305 | SB1 | 10.36 | 7.29512 | 7.29570 | equal | 6.1 | 20 | 3 | 21.8 | 1.4 | SPOC |
| TIC 395130914 | SB1 | 10.59 | 7.72096 | 7.72299 | equal | 6.6 | 25 | 21 | 28.6 | 4.7 | SPOC |
| TIC 123220126 | SB1 | 11.76 | 7.96489 | 3.98235 | half | 97.2 | 21 | 2 | 116.3 | 2.6 | SPOC |

Second reduction: SPOC means a SPOC-family light curve from MAST; own TESSCut only means the only second reduction is our aperture photometry of the same pixels QLP used (8 stars: TIC 135883056, TIC 44517396, TIC 53673385, TIC 21379117, TIC 258860596, TIC 310959570, TIC 128460489, TIC 381495352), which is less independent. The column `second_reduction` in `catalog.csv` carries the same flag.

The plotted star, TIC 374807170 (Gaia DR3 1747781484489498112, SB1; among the 30 in IJspeert et al. 2024), has Gaia period 3.66303 d and TESS eclipse period 3.66275 d, depth 90.7 ppt over 9 epochs. It was picked by rule (period equal to Gaia's, SPOC second reduction, no blend-capable neighbour, highest depth S/N), not by eye. 47 of the 56 also show a secondary dip above 5 sigma.

## Inferred

- These are known binaries; the Gaia orbits are published. Because the eclipse period equals the Gaia period (52 stars), or half of it (4) or twice it (0), the eclipses are most simply those of the Gaia binary itself, seen close to edge-on. Half the Gaia period most likely means the box search stacked primary and secondary eclipses of similar depth; twice would mean Gaia's period is half the true one. No inclination, radius or mass is derived here.
- Expected contamination: no control star survives the final rules, but the shape threshold was set using the control, so this is a lower bound on confidence and not a measured rate. Unresolved companions inside one TESS pixel cannot be excluded, but a period equal to the Gaia orbit ties the signal to the target. No false-positive probability is computed per star.

## Confidence

High that the dips are real, on target and eclipse-shaped: each is seen in two halves of the data, in odd and even epochs, in two reductions and in the pixels, at a period tied to the Gaia orbit, and each fold was looked at. On novelty: 54 of the 56 were reported or flagged before (Prior reports); for the remaining 2, moderate, given that the original check missed the others. This is a judgment call, not a computed probability.

## Left out

- Stars beyond a Gaia period of 8 d, and the 8,351 sample sources whose TIC identifier needed a cone search; the batch job keeps running on them and this entry will be updated, not duplicated.
- Contact and ellipsoidal systems, and eclipses longer than about 8 hours, which the one-day filter suppresses.
- Single eclipses: at least three epochs were required.
- 1,908 flagged stars already catalogued, 301 that failed light-curve vetting, and the stars in `dropped_after_vetting.csv`.
- The 29 stars removed by the final cut, listed with reasons in `before_final_cut.csv`: unrelated periods, single-sector detections with no independent light curve, folds that are not box-like, and stars in Kostov et al. 2025 (including its unvetted table 2) or another catalogue.
- Stars listed in VSX, SIMBAD or the Gaia DR4 classifier under any variability type, including non-eclipsing ones (rotational, solar-like, chemically peculiar). An eclipse on such a star may still be new, but it is not claimed here.

## Open questions

- Do the Gaia epoch radial velocities (DR4) put the eclipses at conjunction for the period-matched stars?
- Eclipse modelling for radii and inclinations, starting with the SB2s.

## Reproduce

Code and the catalogue are in `findings/code/nss-tess-eclipses/`; `README.md` there gives the ADQL, the order of steps and when each rule was fixed. The scripts expect a working directory with a Python environment (numpy, scipy, astropy, astroquery, requests) and fetch everything from public archives.

Produced with AI assistance: the search, vetting and catalogue checks were written and run by Claude Code (Anthropic) under Tim Lantin's direction. No light curve was inspected before the rules were fixed; the contact sheets were inspected afterwards.

## Corrections

- 2026-12-12: corrected after a novelty audit: eclipses in 53 of the 56 stars were reported or flagged first (IJspeert et al. 2024: 30; M. Morawski, Oct 2026: 16; J. Wallner, Nov 2026: 2; TESS-SPOC TCEs only: 5); the statement that IJspeert et al. 2024 has no VizieR table was wrong; only TIC 44517396, 53673385 and 51997280 are claimed as new. Renamed, claim and credits updated, and a prior_report column added to catalog.csv.
- 2026-12-12: a second audit pass found TIC 51997280 in the RAVEN tables (Lafarga et al. 2026, Zenodo 19661443, 2026-04-20) at the same period; it is now credited there, and only TIC 44517396 and 53673385 are claimed as new.
