---
id: v345-lac-tess-eclipsing-binary-candidates
name: TIC 414274124
batch_count: 27
short_description: "Twenty-seven eclipsing-binary candidates found in TESS data around V345 Lacertae"
claim: "A search of public TESS QLP light curves around V345 Lacertae found 27 eclipsing-binary systems or candidates not previously cataloged as eclipsing binaries, with periods from 1.29 to 100.8 d (two with no period fixed yet). All are TESS-only candidates awaiting ground-based confirmation; lead object TIC 414274124 is an eccentric EA candidate with P = 7.5062619 d, a 5.70% primary, and a secondary at phase 0.319."
claim_type: new discovery
kind: eclipsing-binary-candidate
uat:
  - Eclipsing binary stars
  - Light curves
moving: false
discoverer: "Sean League (@nadventr2)"
discovered_date: "2026-10-09"
viewer: data-plot
images:
  cutout: findings/assets/v345-lac-tess-eclipsing-binary-candidates/finder_close.webp
  cutout_label: "Close finder chart of lead object TIC 414274124, 8 × 8 arcmin, DSS2 red (N up, E left)"
  crosshair: false
  fov_arcsec: 480
  survey: auto
  blink_surveys:
    - dss2
    - ps1
  scale_label: "8 × 8 arcmin field"
  figure: findings/assets/v345-lac-tess-eclipsing-binary-candidates/phase_lead.webp
  figure_caption: "Lead object TIC 414274124: TESS light curve folded on P = 7.5062619 d, with the secondary eclipse at phase 0.319."
coords:
  ra_deg: 336.911958
  dec_deg: 55.124639
  epoch_mjd: null
identifiers:
  - "TIC 326807892"
  - "Gaia DR3 2005296767120061696"
  - "TIC 328038154"
  - "TYC 3973-2590-1"
  - "Gaia DR3 2005726092050118656"
  - "TIC 328409385"
  - "Gaia DR3 2198030847543905408"
  - "TIC 328546841"
  - "TYC 3973-1834-1"
  - "BD+53 2792"
  - "Gaia DR3 2005652596567308032"
  - "TIC 328548852"
  - "TYC 3973-2754-1"
  - "Gaia DR3 2005681871064654208"
  - "TIC 330136776"
  - "Gaia DR3 2198379736322859648"
  - "TIC 330137446"
  - "Gaia DR3 2198375097758073472"
  - "TIC 330247030"
  - "TYC 3986-528-1"
  - "Gaia DR3 2005420908854866432"
  - "TIC 330613879"
  - "Gaia DR3 2006128444581048320 and 2006128444569373824"
  - "TIC 330614546"
  - "Gaia DR3 2006113635533667584"
  - "TIC 330615780"
  - "BD+54 2721"
  - "TYC 3986-232-1"
  - "Gaia DR3 2006084017438486656"
  - "TIC 330732812"
  - "TYC 3982-2982-1"
  - "Gaia DR3 2004594316625138048"
  - "TIC 330734153"
  - "Gaia DR3 2005034808470704000"
  - "TIC 330735422"
  - "TYC 3986-864-1"
  - "Gaia DR3 2005042432021371392"
  - "TIC 330739083"
  - "TYC 3986-1685-1"
  - "Gaia DR3 2005897340986880640"
  - "TIC 414274124"
  - "TYC 3987-412-1"
  - "Gaia DR3 2005134829669184128"
  - "TIC 415460747"
  - "TYC 3987-764-1"
  - "Gaia DR3 2006430088714032000"
  - "TIC 422108500"
  - "TYC 3986-1954-1"
  - "Gaia DR3 2006040414935614336"
  - "TIC 422108893"
  - "Gaia DR3 2006044022708105344"
  - "TIC 422224891"
  - "TYC 3986-2730-1"
  - "Gaia DR3 2005211898564062080"
  - "TIC 428180639"
  - "Gaia DR3 2007554713011699072"
  - "TIC 431027162"
  - "Gaia DR3 2001273207393243776"
  - "TIC 431033666"
  - "Gaia DR3 2004767798943260288"
  - "TIC 467474053"
  - "TYC 3982-755-1"
  - "Gaia DR3 2001807428293570816"
  - "TIC 467546768"
  - "TYC 3983-1343-1"
  - "Gaia DR3 2001557293708235264"
  - "TIC 470019013"
  - "TYC 3969-494-1"
  - "Gaia DR3 2005522201357433472"
  - "TIC 64079704"
  - "Gaia DR3 2006670400733005696"
  - "TIC 2015971564"
summary_rows:
  - label: sample
    value: "27 eclipsing-binary systems and candidates"
    dim: "TESS QLP sectors 16, 17, 56, 57, 76, 77, 83, 84; none ground-confirmed yet"
  - label: lead object
    value: "TIC 414274124 · eccentric EA candidate"
    dim: "P = 7.5062619 ± 0.0000025 d; primary 5.70%; secondary at phase 0.319"
  - label: period range
    value: "1.288 d to 100.8 d"
    dim: "TIC 330136776 and TIC 330732812 have no fixed period yet"
  - label: next eclipses
    value: "predicted from each T0 and P"
    dim: "next event after 2026-12-24 10:00 UTC in catalog.csv"
  - label: details
    value: "seansastronomyshop.com/tess-eclipses/"
    dim: "star pages and research notes linked per row in catalog.csv"
viewer_data:
  plot:
    mode: phase
    title: "TIC 414274124: TESS QLP SAP flux folded on P = 7.5062619 d"
    x_label: "Phase (P = 7.5062619 d, primary at 0)"
    y_label: "Normalized SAP flux (median per bin)"
    series:
      - label: "TIC 414274124, sectors 16, 17, 56, 57, 76, 77, 83, 84 (200 bins)"
        color: '#163f62'
        style: points
        points:
        - [-0.4975, 1.00075]
        - [-0.4925, 1.00126]
        - [-0.4875, 1.0005]
        - [-0.4825, 1.00072]
        - [-0.4775, 1.00072]
        - [-0.4725, 1.00088]
        - [-0.4675, 1.00061]
        - [-0.4625, 1.00101]
        - [-0.4575, 1.00088]
        - [-0.4525, 1.00084]
        - [-0.4475, 1.00107]
        - [-0.4425, 1.00068]
        - [-0.4375, 1.00027]
        - [-0.4325, 1.00056]
        - [-0.4275, 1.0001]
        - [-0.4225, 1.00008]
        - [-0.4175, 1.0006]
        - [-0.4125, 1.00007]
        - [-0.4075, 1.00058]
        - [-0.4025, 1.00049]
        - [-0.3975, 1.00019]
        - [-0.3925, 1.0002]
        - [-0.3875, 1.00077]
        - [-0.3825, 1.0002]
        - [-0.3775, 0.99978]
        - [-0.3725, 0.99998]
        - [-0.3675, 1.00018]
        - [-0.3625, 1.00003]
        - [-0.3575, 1.00006]
        - [-0.3525, 1.00019]
        - [-0.3475, 1.0002]
        - [-0.3425, 0.9999]
        - [-0.3375, 0.99996]
        - [-0.3325, 1.00013]
        - [-0.3275, 1.00018]
        - [-0.3225, 1.00006]
        - [-0.3175, 0.99927]
        - [-0.3125, 0.99948]
        - [-0.3075, 0.99943]
        - [-0.3025, 1.0002]
        - [-0.2975, 0.99991]
        - [-0.2925, 0.99889]
        - [-0.2875, 0.99981]
        - [-0.2825, 0.99974]
        - [-0.2775, 0.99942]
        - [-0.2725, 0.99995]
        - [-0.2675, 0.9997]
        - [-0.2625, 0.99939]
        - [-0.2575, 1.00029]
        - [-0.2525, 1.0005]
        - [-0.2475, 1.00008]
        - [-0.2425, 1.00025]
        - [-0.2375, 0.9996]
        - [-0.2325, 0.99986]
        - [-0.2275, 0.99999]
        - [-0.2225, 0.99991]
        - [-0.2175, 0.9997]
        - [-0.2125, 0.99971]
        - [-0.2075, 1.00004]
        - [-0.2025, 0.99994]
        - [-0.1975, 0.99946]
        - [-0.1925, 0.99982]
        - [-0.1875, 0.99962]
        - [-0.1825, 1.00017]
        - [-0.1775, 1.00041]
        - [-0.1725, 1.00011]
        - [-0.1675, 0.99983]
        - [-0.1625, 0.99963]
        - [-0.1575, 0.99995]
        - [-0.1525, 1.00042]
        - [-0.1475, 1.00055]
        - [-0.1425, 1.00057]
        - [-0.1375, 0.9999]
        - [-0.1325, 0.99983]
        - [-0.1275, 1.00009]
        - [-0.1225, 1.00008]
        - [-0.1175, 1.00007]
        - [-0.1125, 1.00013]
        - [-0.1075, 1.00045]
        - [-0.1025, 1.00018]
        - [-0.0975, 1.00057]
        - [-0.0925, 1.00071]
        - [-0.0875, 1.00104]
        - [-0.0825, 1.00038]
        - [-0.0775, 1.00067]
        - [-0.0725, 1.00054]
        - [-0.0675, 1.0003]
        - [-0.0625, 1.00044]
        - [-0.0575, 1.00024]
        - [-0.0525, 1.00043]
        - [-0.0475, 1.00061]
        - [-0.0425, 1.00007]
        - [-0.0375, 1.0003]
        - [-0.0325, 1.00025]
        - [-0.0275, 1.00023]
        - [-0.0225, 1.00012]
        - [-0.0175, 0.99974]
        - [-0.0125, 1.00038]
        - [-0.0075, 0.98932]
        - [-0.0025, 0.94832]
        - [0.0025, 0.94794]
        - [0.0075, 0.98962]
        - [0.0125, 0.99965]
        - [0.0175, 0.99968]
        - [0.0225, 0.99954]
        - [0.0275, 0.99942]
        - [0.0325, 0.99987]
        - [0.0375, 0.99978]
        - [0.0425, 1.00072]
        - [0.0475, 1.00039]
        - [0.0525, 1.00039]
        - [0.0575, 1.00051]
        - [0.0625, 1.00087]
        - [0.0675, 1.00084]
        - [0.0725, 1.00068]
        - [0.0775, 1.00083]
        - [0.0825, 1.0004]
        - [0.0875, 1.0003]
        - [0.0925, 1.00061]
        - [0.0975, 1.00067]
        - [0.1025, 1.00044]
        - [0.1075, 1.00062]
        - [0.1125, 1.00045]
        - [0.1175, 1.00078]
        - [0.1225, 1.00054]
        - [0.1275, 1.0007]
        - [0.1325, 1.00019]
        - [0.1375, 1.0004]
        - [0.1425, 1.00089]
        - [0.1475, 1.00097]
        - [0.1525, 1.00109]
        - [0.1575, 1.00096]
        - [0.1625, 1.00117]
        - [0.1675, 1.00083]
        - [0.1725, 1.00071]
        - [0.1775, 1.00078]
        - [0.1825, 1.00106]
        - [0.1875, 1.00042]
        - [0.1925, 1.00007]
        - [0.1975, 0.99998]
        - [0.2025, 1.00017]
        - [0.2075, 1.00045]
        - [0.2125, 1.00054]
        - [0.2175, 1.00037]
        - [0.2225, 1.00001]
        - [0.2275, 1.00013]
        - [0.2325, 1.0003]
        - [0.2375, 1.00028]
        - [0.2425, 1.00049]
        - [0.2475, 1.00004]
        - [0.2525, 1.00049]
        - [0.2575, 1.00045]
        - [0.2625, 1.00039]
        - [0.2675, 1.00067]
        - [0.2725, 1.00045]
        - [0.2775, 1.00034]
        - [0.2825, 1.00072]
        - [0.2875, 1.00068]
        - [0.2925, 0.99997]
        - [0.2975, 0.99752]
        - [0.3025, 0.99365]
        - [0.3075, 0.99001]
        - [0.3125, 0.98724]
        - [0.3175, 0.98616]
        - [0.3225, 0.98702]
        - [0.3275, 0.98882]
        - [0.3325, 0.99307]
        - [0.3375, 0.99663]
        - [0.3425, 0.99933]
        - [0.3475, 1.00097]
        - [0.3525, 1.00068]
        - [0.3575, 1.0004]
        - [0.3625, 1.00027]
        - [0.3675, 1.00055]
        - [0.3725, 1.00075]
        - [0.3775, 1.00048]
        - [0.3825, 1.00047]
        - [0.3875, 1.00037]
        - [0.3925, 1.00029]
        - [0.3975, 1.00021]
        - [0.4025, 1.00015]
        - [0.4075, 1.00017]
        - [0.4125, 1.0002]
        - [0.4175, 1.0001]
        - [0.4225, 1.00005]
        - [0.4275, 0.99988]
        - [0.4325, 0.99963]
        - [0.4375, 1.0001]
        - [0.4425, 0.99974]
        - [0.4475, 1.00031]
        - [0.4525, 1.00047]
        - [0.4575, 1.00054]
        - [0.4625, 1.00071]
        - [0.4675, 1.00078]
        - [0.4725, 1.00039]
        - [0.4775, 1.00044]
        - [0.4825, 1.00065]
        - [0.4875, 1.0005]
        - [0.4925, 1.00041]
        - [0.4975, 1.00094]
reproduce:
  command: null
  files:
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/catalog.csv
      label: "Master catalog of the 27 systems: aliases, position, V, type, T0 (BJD_TDB), period, secondary phase, next predicted eclipse after 2026-12-24 10:00 UTC with uncertainty window, research-note date, status, notes, links to each star page and research note, plus Gaia DR3, Tmag, eclipse depth and duration, sectors, pixel/host, blend, spectroscopy, VSX, and cross-match columns"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/star_notes.md
      label: "Star-by-star notes for all 27 systems: identifiers, Gaia DR3 and TIC v8.2 parameters, eclipse depths and durations, sectors, pixel and blend checks, spectroscopy, timing, VSX status, cross-matches, and ground-observing notes"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic326807892_folded_sap.csv
      label: "TIC 326807892: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic328038154_folded_sap.csv
      label: "TIC 328038154: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic328409385_folded_sap.csv
      label: "TIC 328409385: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic328546841_folded_sap.csv
      label: "TIC 328546841: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic328548852_folded_sap.csv
      label: "TIC 328548852: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic330136776_folded_sap.csv
      label: "TIC 330136776: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic330137446_folded_sap.csv
      label: "TIC 330137446: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic330247030_folded_sap.csv
      label: "TIC 330247030: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic330613879_folded_sap.csv
      label: "TIC 330613879: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic330614546_folded_sap.csv
      label: "TIC 330614546: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic330615780_folded_sap.csv
      label: "TIC 330615780: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic330732812_folded_sap.csv
      label: "TIC 330732812: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic330734153_folded_sap.csv
      label: "TIC 330734153: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic330735422_folded_sap.csv
      label: "TIC 330735422: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic330739083_folded_sap.csv
      label: "TIC 330739083: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic414274124_folded_sap.csv
      label: "TIC 414274124: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic415460747_folded_sap.csv
      label: "TIC 415460747: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic422108500_folded_sap.csv
      label: "TIC 422108500: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic422108893_folded_sap.csv
      label: "TIC 422108893: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic422224891_folded_sap.csv
      label: "TIC 422224891: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic428180639_folded_sap.csv
      label: "TIC 428180639: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic431027162_folded_sap.csv
      label: "TIC 431027162: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic431033666_folded_sap.csv
      label: "TIC 431033666: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic467474053_folded_sap.csv
      label: "TIC 467474053: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic467546768_folded_sap.csv
      label: "TIC 467546768: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic470019013_folded_sap.csv
      label: "TIC 470019013: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
    - path: findings/code/v345-lac-tess-eclipsing-binary-candidates/folded/tic64079704_folded_sap.csv
      label: "TIC 64079704: phase-binned median TESS QLP SAP flux (sector-median normalized, QUALITY = 0)"
  repo: null
  data_inputs: "TESS Quick-Look Pipeline (QLP) FFI light curves from MAST, sectors 16, 17, 56, 57, 76, 77, 83, 84, SAP_FLUX with QUALITY = 0, each sector divided by its median"
credit:
  observed_by: "NASA TESS mission (MAST)"
  measured_by: "Sean League"
  found_by: "Sean League"
data:
  survey: "TESS"
  release: "TESS Quick-Look Pipeline (QLP) FFI light curves; Gaia DR3"
  usage_rules: "Public NASA MAST and ESA Gaia archive products."
known_check:
  date: "2026-12-24"
  sources:
    - "Skydex llms.txt index, findings/*.md, findings/_aliases.json, and open pull requests: 0 matches by TIC ID or Gaia DR3 ID for any of the 27"
    - "SIMBAD (IDIA mirror), by Gaia DR3 ID and 90 arcsec cone: no eclipsing-binary or variable classification on any of the 27 targets; SIMBAD types are star, double star, or spectroscopic binary"
    - "AAVSO VSX (VizieR B/vsx mirror at CfA), 90 arcsec cone: no VSX entry on any target except TIC 330247030, listed as Gaia DR3 2005420908854866432, type VAR, P = 0.0246243 d"
    - "ExoFOP-TESS JSON: 0 TOIs and 0 CTOIs for all 27"
    - "arXiv API, OpenAlex, Zenodo: 0 records matching any of the 27 TIC numbers or Gaia DR3 IDs"
    - "Sean's checks of 21 November 2026 on each star page: Villanova TESS EB catalogue, Prša et al. (2022), IJspeert et al. (2021), VSX and GCVS within 5 arcsec"
  result: "No catalog, literature, or Skydex entry describes any of the 27 as an eclipsing binary as of 2026-12-24, except that TIC 330247030 is already in VSX as an unspecified Gaia variable with a 35-minute period; its 12.48-day eclipses are the new result. TIC 330739083 and TIC 467474053 are known Gaia DR3 spectroscopic binaries, but neither was cataloged as eclipsing."
reported_to: "TIC 330739083 submitted to VSX 2026-10-09 (in review); VSX drafts saved for TIC 330735422, TIC 431033666, and TIC 330247030 (not public); others not yet"
---

## Plain-language summary
Twenty-seven stars around V345 Lacertae fade on regular clocks in public TESS satellite data, the pattern made when two stars orbit each other and pass in front of one another. None of them was cataloged as an eclipsing binary before, and none has yet been checked with a ground-based telescope.

## Introduction
Sean League searched TESS Quick-Look Pipeline light curves in growing rings around the known eclipsing binary V345 Lacertae for repeating dips that the variable-star catalogs do not describe. The search grew from 0.60° out to 2.50°, and the systems were written up in research notes between 9 October and 21 November 2026. Three ground-confirmed systems from the same search, TIC 415156807, TIC 430806628, and TIC 422106434, already have their own Skydex entries.

## Methods
Each sector's QLP SAP flux was divided by its sector median, keeping QUALITY = 0 cadences, and searched for repeating dips with harmonic periodograms and box-search cross-checks; a dip counted only if it repeated, was smooth, and fell on clean cadences. The same tests recover known variables, which were set aside. Each star was checked against SIMBAD, VSX, the Villanova and published TESS eclipsing-binary catalogs, Gaia DR3, and the literature, and TESScut pixel checks were used where possible to see which star fades.

## Results
The 27 systems have periods from 1.288 d (TIC 328409385) to 100.85 d (TIC 330615780, BD+54 2721), with primary depths from about 2% to about 50%. Several are eccentric, with the secondary away from phase 0.5 (TIC 414274124 at phase 0.319, TIC 328038154 at 0.271, TIC 422108500 at 0.739). For TIC 330136776 and TIC 330732812 too few eclipses were caught to fix a period, and for TIC 64079704 and TIC 422108893 the period is either the listed value or twice it. The master catalog gives each star's T0, period, next predicted eclipse or secondary after 2026-12-24 10:00 UTC, and the prediction window; the wide windows are marked (for example ±2 h to ±5 h, and a roughly 15-hour window for TIC 330739083).

| Group | Stars |
|---|---|
| Eclipse on the target in a pixel check | TIC 414274124, TIC 330734153, TIC 328409385 |
| Host uncertain at TESS resolution | TIC 431027162, TIC 330614546, TIC 330613879, TIC 326807892, TIC 415460747, TIC 431033666, TIC 422224891, TIC 328548852 |
| Period not fixed or unsettled | TIC 330136776, TIC 330732812, TIC 64079704, TIC 422108893 |

## Discussion
These are candidates: TESS pixels are 21 arcsec wide, so a neighbor can supply the fade, and several apertures are blended. TIC 330247030 is already in VSX as an unspecified Gaia variable, so only its eclipses are new. Predicted times, including the approximate windows, are listed in the attached catalog and are updated on the [TESS eclipses index](https://seansastronomyshop.com/tess-eclipses/); each row links the star's page, and the papers are on the [TESS papers page](https://seansastronomyshop.com/tess-papers/). Ground-based photometry that resolves each target from its neighbors, as done for the three confirmed systems, is the decisive next test.

## Corrections

- 2026-12-24: expanded catalog.csv with verified per-star columns (Gaia DR3 source, G, BP-RP, parallax, RUWE, Tmag, spectral type, TIC v8.2 Teff, radius and contamination ratio, primary and secondary depths and durations, eclipse counts, TESS sectors, pixel/host check, neighbor and blend notes, Gaia RV/NSS notes, spectroscopy, timing, alias, residual-signal, VSX, cross-match, and ground-observing notes, and a short summary), keeping all earlier columns unchanged, and added star_notes.md with detailed notes for each of the 27 stars.
- 2026-12-24: TIC 414274124, Gaia DR4 and archival follow-up (details in star_notes.md and the notes column of catalog.csv): DR4 parallax 0.6854 ± 0.0252 mas (about 1,459 pc, versus about 1,857 pc in DR3); 22 selected DR4 RV epochs span −68.40 to +66.27 km/s (range 134.7 km/s, rv_chisq_pvalue = 3.33e-16), not yet folded on the 7.5062619 d TESS period because the DR4 epoch RVs were not downloaded; DR4 RUWE = 1.93 with 0.403 mas excess noise (about 0.59 AU photocenter displacement, about five times wider (4.6–5.4 times) than the entire separation of the 7.51-day pair), consistent with a candidate wide, unresolved tertiary companion on a period longer than 5.5 yr (a candidate hierarchical triple; not a confirmed discovery, and scan-angle image interference remains an open alternative), while the 2.65 arcsec G = 18.31 neighbor is a likely chance alignment because its proper motion differs by about 2.0 mas/yr; the NED hit WISEA J222738.90+550728.6 is the star's own AllWISE mid-infrared counterpart, not a background galaxy.
