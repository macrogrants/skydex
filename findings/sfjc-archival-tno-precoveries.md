---
id: "sfjc-archival-tno-precoveries"
name: "SDO Hunter Phoenix precoveries (lead: 2026 GE27)"
batch_count: 8
short_description: "Years-older sightings of 8 recently found bodies beyond Neptune, from public archives"
claim: "Our archival positions (2013-2019) of 8 trans-Neptunian objects designated by others in 2025-2026; each link has a chance below 1%, passes the two-arc rule (when ours and theirs are single oppositions, one spans 2 weeks or more and our motion fits, chi2 <= 13.8) and extends the observed arc by years."
claim_type: "precovery"
kind: "trans-neptunian-object-precoveries"
uat:
  - "Trans-Neptunian objects"
  - "Kuiper belt"
  - "Astrometry"
moving: true
discoverer: "J. Cody (@sfjc)"
discovered_date: "2026-12-18"
viewer: "solar-orbit"
coords:
  ra_deg: 189.23126
  dec_deg: -12.053095
  epoch_mjd: 56448.02089
identifiers:
  - "2026 GE27"
  - "2026 EY139"
  - "2026 EN147"
  - "2025 NP549"
  - "2026 HS21"
  - "2026 GZ25"
  - "2026 FT37"
  - "2026 GZ131"
summary_rows:
  - label: "bodies"
    value: "8 designated TNOs"
    dim: "our nights 2013-2019, designated 2025-2026"
  - label: "lead"
    value: "2026 GE27: arc now 13.0 years"
    dim: "2 of our nights, 2013-06-05"
  - label: "MPC"
    value: "8 of 8 submitted"
    dim: "the MPC answered 'near-duplicate' for 4: it may already hold positions from the same archival images"
viewer_data:
  export_pill: "8 TNO precoveries · archival DECam · SFJC"
  orbits_file: "findings/code/sfjc-archival-tno-precoveries/catalog.csv"
  el:
    a: 40.7279637
    e: 0.2198234
    i: 16.5147
    node: 349.20078
    peri: 215.13155
    M0: 354.79639
    n: 0.00379197
    epoch: 2456448.52089
  obs_jd:
    - 2456448.52089
    - 2456448.552705
    - 2456449.507279
    - 2456449.52851
reproduce:
  command: null
  files:
    - path: "findings/code/sfjc-archival-tno-precoveries/catalog.csv"
      label: "One row per body: our nights, the published arc before ours, link chance, MPC orbit, MPC state, dating"
    - path: "findings/code/sfjc-archival-tno-precoveries/ades/2026GE27.psv"
      label: "2026 GE27: our ADES 2022 positions as submitted to the MPC (2026-12-16T15:07:20.905_0000CQ6r)"
    - path: "findings/code/sfjc-archival-tno-precoveries/ades/2026EY139.psv"
      label: "2026 EY139: our ADES 2022 positions as submitted to the MPC (2026-12-16T15:07:16.193_0000CQ6q)"
    - path: "findings/code/sfjc-archival-tno-precoveries/ades/2026EN147.psv"
      label: "2026 EN147: our ADES 2022 positions as submitted to the MPC (2026-12-13T18:15:29.177_0000CP3C)"
    - path: "findings/code/sfjc-archival-tno-precoveries/ades/2025NP549.psv"
      label: "2025 NP549: our ADES 2022 positions as submitted to the MPC (2026-12-13T18:15:24.272_0000CP3B)"
    - path: "findings/code/sfjc-archival-tno-precoveries/ades/2026HS21.psv"
      label: "2026 HS21: our ADES 2022 positions as submitted to the MPC (2026-12-18T10:11:09.165_0000CQaU)"
    - path: "findings/code/sfjc-archival-tno-precoveries/ades/2026GZ25.psv"
      label: "2026 GZ25: our ADES 2022 positions as submitted to the MPC (2026-12-16T15:07:25.877_0000CQ6s)"
    - path: "findings/code/sfjc-archival-tno-precoveries/ades/2026FT37.psv"
      label: "2026 FT37: our ADES 2022 positions as submitted to the MPC (2026-12-13T18:15:35.033_0000CP3D)"
    - path: "findings/code/sfjc-archival-tno-precoveries/ades/2026GZ131.psv"
      label: "2026 GZ131: our ADES 2022 positions as submitted to the MPC (2026-12-18T10:11:06.129_0000CQaT)"
    - path: "findings/code/sfjc-archival-tno-precoveries/timestamps/2026-12-12_list.txt"
      label: "Dated fingerprint list of 2026-12-12"
    - path: "findings/code/sfjc-archival-tno-precoveries/timestamps/2026-12-14_list.txt"
      label: "Dated fingerprint list of 2026-12-14"
    - path: "findings/code/sfjc-archival-tno-precoveries/timestamps/2026-12-18_list.txt"
      label: "Dated fingerprint list of 2026-12-18"
  repo: null
  data_inputs: "NOIRLab Astro Data Archive (DECam InstCal images) and NOIRLab Source Catalog DR2"
credit:
  observed_by: "Archival public programmes on DECam/Blanco 4 m (W84); programme IDs per body in catalog.csv; the bodies were discovered and designated by others (MPC)"
  measured_by: "J. Cody on stacked images (4 bodies); NOIRLab Source Catalog DR2 single-exposure positions (4 bodies)"
  found_by: "J. Cody (SDO Hunter Phoenix: the link to the designated orbit)"
data:
  survey: "Archival DECam images and NOIRLab Source Catalog DR2"
  release: "Public archive data as of 2026"
  usage_rules: "Public archival data; credit to the original programmes and NOIRLab"
known_check:
  date: "2026-12-22"
  sources:
    - "MPC orbits (MPCORB) of the designated bodies"
    - "Skydex positions"
    - "GitHub, Zenodo, Hugging Face and arXiv postings"
  result: "Each body is designated by others; our positions are the earlier sightings. Bodies whose earlier positions another searcher posted first are left out."
reported_to: "MPC: 8 of 8 position sets submitted in December 2026 (IDs in catalog.csv); for 4 the MPC answered that it already holds nearly identical positions, likely from the same archival images."
---

## Plain-language summary
These are 8 small bodies beyond Neptune that others discovered in 2025-2026 and that we found again, years earlier, in public archive images. Our older sightings stretch each known orbit from a few weeks to several years.

## Introduction
A newly found distant body has a loosely known orbit until it is seen again years apart. Archival images often caught it long before its discovery; these are such earlier sightings.

## Methods
Our search of archival DECam images (stacked along trial motions) and of the NOIRLab Source Catalog DR2 found these bodies without being told where to look. Each was then matched to a designated body by fitting one orbit through our positions and the published ones; a match is accepted only when chance gives it under 1%. When our arc and the published one are each a single opposition, one of them must also span two weeks or more and our motion must fit the orbit (chi2 <= 13.8); weaker links wait for a third arc and are not listed here.

## Results
The 8 bodies were seen by us in 2013-2019; their designations date from 2025-2026. 4 sets were measured by us on stacked images and 4 come from NOIRLab Source Catalog DR2 single-exposure positions linked by us. Arcs and link chances are in catalog.csv, and positions in ades/.

## Discussion
These positions add years to orbits based on one opposition, but they are not discoveries: credit for each body belongs to its discoverers. The MPC flags several of our submitted sets as near-duplicates, so others may have reported the same archival images. Bodies whose earlier positions another searcher posted first are left out.

## Reproduce
The link chances come from one orbit fitted through our positions and the published ones (catalog.csv). Each day, the position files are fingerprinted and the list of fingerprints is dated in the Bitcoin blockchain with OpenTimestamps (folder timestamps/; the dated_in column names the first list holding each file). Each fingerprint mixes in a private number per file, which J. Cody gives to anyone who wants to check a file's date. The search, fits and checks are run with AI agents (Claude) under J. Cody's direction.

## Corrections
- 2026-12-18: first posting: 7 objects.
- 2026-12-19: Bitcoin dating updated for 2026 EY139, 2026 GE27, 2026 GZ25; renamed from "SFJC archival precoveries" to "SDO Hunter Phoenix precoveries" (the address is unchanged).
- 2026-12-20: catalogue values recomputed for 2026 EY139, 2026 GE27, 2026 GZ25.
- 2026-12-21: added 1 objects (2026GZ131); 2026 GZ131's positions were first posted as SFJC0004 in the SDO Hunter Phoenix discoveries entry, withdrawn there today.
