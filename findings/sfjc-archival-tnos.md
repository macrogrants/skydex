---
id: "sfjc-archival-tnos"
name: "SDO Hunter Phoenix (lead: SFJC0018)"
batch_count: 24
short_description: "24 faint worlds beyond Neptune found by one amateur in public telescope archives"
claim: "24 trans-Neptunian object candidates found in archival DECam images (plus CFHT MegaCam and VST where available), each measured on 3-5 nights over 7-58 days, at 32-59 AU, none identified with a known or posted object (an identification needs a chance coincidence below 1%); 20 of 24 submitted to the MPC."
claim_type: "new discovery"
status: "candidate"
kind: "trans-neptunian-object-candidates"
uat:
  - "Trans-Neptunian objects"
  - "Kuiper belt"
  - "Astrometry"
  - "Orbit determination"
moving: true
discoverer: "J. Cody (@sfjc)"
discovered_date: "2026-12-18"
viewer: "solar-orbit"
coords:
  ra_deg: 24.754196
  dec_deg: -0.479383
  epoch_mjd: 59501.130636
identifiers:
  - "SFJC0001 (MPC trkSub S17748E)"
  - "SFJC0003 (MPC trkSub S20444D)"
  - "SFJC0006 (MPC trkSub S02328A)"
  - "SFJC0007 (MPC trkSub S02343A)"
  - "SFJC0008 (MPC trkSub S02304A)"
  - "SFJC0009 (MPC trkSub S02310A)"
  - "SFJC0010 (MPC trkSub S02322A)"
  - "SFJC0011 (MPC trkSub S02318A)"
  - "SFJC0013 (MPC trkSub S02334A)"
  - "SFJC0014 (MPC trkSub S02349A)"
  - "SFJC0015 (MPC trkSub S02359A)"
  - "SFJC0016 (MPC trkSub S02434B)"
  - "SFJC0017 (MPC trkSub S02436D)"
  - "SFJC0018 (MPC trkSub S02454F)"
  - "SFJC0019 (MPC trkSub S02304B)"
  - "SFJC0020 (MPC trkSub S02320A)"
  - "SFJC0021 (MPC trkSub S02349B)"
  - "SFJC0023 (MPC trkSub S01533A)"
  - "SFJC0024"
  - "SFJC0029 (MPC trkSub S15020C)"
  - "SFJC0030"
  - "SFJC0031"
  - "SFJC0032"
  - "SFJC0033 (MPC trkSub S12553C)"
summary_rows:
  - label: "objects"
    value: "24 TNO candidates"
    dim: "3-5 nights over 7-58 days each, 2003-2023"
  - label: "distances"
    value: "32-59 AU from the Sun"
    dim: "H_r 7.0-9.8, about 40-240 km"
  - label: "lead object"
    value: "SFJC0018: 58.9 AU, i 11.3 deg"
    dim: "3 nights over 56 days, 2021"
  - label: "MPC"
    value: "20 of 24 submitted (Dec 2026)"
    dim: "20 waiting for the MPC to verify our archival station code; the rest not yet"
viewer_data:
  export_pill: "24 TNO candidates · archival DECam · SDO Hunter Phoenix"
  orbits_file: "findings/code/sfjc-archival-tnos/catalog.csv"
  el:
    a: 59.46791
    e: 0.184899
    i: 11.27705
    node: 83.43504
    peri: 201.14889
    M0: 76.4354
    n: 0.0021492161
    epoch: 2459520.677245
  obs_jd:
    - 2459501.630636
    - 2459501.667801
    - 2459502.70206
    - 2459502.785335
    - 2459557.628872
    - 2459557.648766
reproduce:
  command: null
  files:
    - path: "findings/code/sfjc-archival-tnos/catalog.csv"
      label: "One row per object: nights, typical orbit and 10-90% ranges, H_r, MPC state, dating"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0001.psv"
      label: "SFJC0001: ADES 2022 positions as submitted to the MPC (2026-12-18T10:11:02.421_0000CQaS)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0003.psv"
      label: "SFJC0003: ADES 2022 positions as submitted to the MPC (2026-12-16T15:07:10.797_0000CQ6p)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0006.psv"
      label: "SFJC0006: ADES 2022 positions as submitted to the MPC (2026-12-18T10:10:50.931_0000CQaP)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0007.psv"
      label: "SFJC0007: ADES 2022 positions as submitted to the MPC (2026-12-13T18:15:01.484_0000CP35)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0008.psv"
      label: "SFJC0008: ADES 2022 positions as submitted to the MPC (2026-12-18T10:10:36.465_0000CQaM)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0009.psv"
      label: "SFJC0009: ADES 2022 positions as submitted to the MPC (2026-12-13T18:14:52.653_0000CP33)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0010.psv"
      label: "SFJC0010: ADES 2022 positions as submitted to the MPC (2026-12-13T18:15:18.055_0000CP39)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0011.psv"
      label: "SFJC0011: ADES 2022 positions as submitted to the MPC (2026-12-18T10:10:41.989_0000CQaN)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0013.psv"
      label: "SFJC0013: ADES 2022 positions as submitted to the MPC (2026-12-13T18:15:22.641_0000CP3A)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0014.psv"
      label: "SFJC0014: ADES 2022 positions as submitted to the MPC (2026-12-13T18:15:05.876_0000CP36)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0015.psv"
      label: "SFJC0015: ADES 2022 positions as submitted to the MPC (2026-12-18T10:10:54.624_0000CQaQ)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0016.psv"
      label: "SFJC0016: ADES 2022 positions as submitted to the MPC (2026-12-16T06:53:43.088_0000CQ1n)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0017.psv"
      label: "SFJC0017: ADES 2022 positions as submitted to the MPC (2026-12-18T10:10:58.613_0000CQaR)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0018.psv"
      label: "SFJC0018: ADES 2022 positions as submitted to the MPC (2026-12-16T06:53:46.674_0000CQ1o)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0019.psv"
      label: "SFJC0019: ADES 2022 positions as submitted to the MPC (2026-12-13T18:14:48.243_0000CP32)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0020.psv"
      label: "SFJC0020: ADES 2022 positions as submitted to the MPC (2026-12-18T10:10:46.293_0000CQaO)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0021.psv"
      label: "SFJC0021: ADES 2022 positions as submitted to the MPC (2026-12-16T15:06:55.966_0000CQ6l)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0023.psv"
      label: "SFJC0023: ADES 2022 positions as submitted to the MPC (2026-12-16T06:53:39.161_0000CQ1m)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0024.psv"
      label: "SFJC0024: ADES 2022 positions (not yet submitted)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0029.psv"
      label: "SFJC0029: ADES 2022 positions as submitted to the MPC (2026-12-21T09:06:33.376_0000CRMG)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0030.psv"
      label: "SFJC0030: ADES 2022 positions (not yet submitted)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0031.psv"
      label: "SFJC0031: ADES 2022 positions (not yet submitted)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0032.psv"
      label: "SFJC0032: ADES 2022 positions (not yet submitted)"
    - path: "findings/code/sfjc-archival-tnos/ades/SFJC0033.psv"
      label: "SFJC0033: ADES 2022 positions as submitted to the MPC (2026-12-22T08:55:18.315_0000CRUY)"
    - path: "findings/code/sfjc-archival-tnos/timestamps/2026-12-12_list.txt"
      label: "Dated fingerprint list of 2026-12-12"
    - path: "findings/code/sfjc-archival-tnos/timestamps/2026-12-14_list.txt"
      label: "Dated fingerprint list of 2026-12-14"
    - path: "findings/code/sfjc-archival-tnos/timestamps/2026-12-18_list.txt"
      label: "Dated fingerprint list of 2026-12-18"
    - path: "findings/code/sfjc-archival-tnos/timestamps/2026-12-21_list.txt"
      label: "Dated fingerprint list of 2026-12-21"
    - path: "findings/code/sfjc-archival-tnos/timestamps/2026-12-22_list.txt"
      label: "Dated fingerprint list of 2026-12-22"
  repo: null
  data_inputs: "NOIRLab Astro Data Archive (DECam InstCal images), CADC (CFHT MegaCam), ESO archive (VST OmegaCAM)"
credit:
  observed_by: "Archival public programmes on DECam/Blanco 4 m (W84), CFHT MegaCam (T14) and VST/OmegaCAM (X11); programme IDs per object in catalog.csv"
  measured_by: "J. Cody (positions and magnitudes on stacks of archival images, Gaia DR3)"
  found_by: "J. Cody (SDO Hunter Phoenix)"
data:
  survey: "Archival DECam, CFHT MegaCam and VST images"
  release: "Public archive data as of 2026"
  usage_rules: "Public archival data; credit to the original programmes and to NOIRLab, CADC and ESO"
known_check:
  date: "2026-12-22"
  sources:
    - "MPC orbit file (MPCORB) and unlinked-observation file (ITF), JPL"
    - "Skydex positions and orbits, including Cerati's GCT catalogue and web list"
    - "GitHub, Zenodo, Hugging Face and arXiv postings"
  result: "No identification with a known or posted object at a chance below 1%. Objects matched to another searcher's posting are left out."
reported_to: "MPC: 20 of 24 submitted in December 2026 (submission IDs and states in catalog.csv); 20 held by the MPC pending verification of our archival station code. The other 4: not yet."
---

## Plain-language summary
These are 24 small icy bodies orbiting the Sun beyond Neptune, found by one amateur in old images from public telescope archives. None was in any public list when checked; each was seen on at least three nights over a week or more, enough to show how far away it is.

## Introduction
Public archives of large survey cameras hold many faint trans-Neptunian objects that nobody has reported. This entry lists every SDO Hunter Phoenix candidate whose positions span a week or more. It is updated in place as arcs grow and new candidates pass their checks.

## Methods
Archival DECam images (and CFHT MegaCam and VST images where available) are shifted and stacked along trial motions of distant bodies, night by night. A candidate must recur on several nights along one orbit and look like a point source on each night's stack. Positions and magnitudes are measured on the stacks against Gaia DR3. A match to a known or posted body counts only when chance gives it under 1%.

## Results
The 24 candidates were seen in 2003-2023 on 3-5 nights over 7-58 days. They lie 32-59 AU from the Sun, with H_r 7.0-9.8 (about 40-240 km across for albedos 0.15-0.05). The lead object, SFJC0018, is 59 AU away. 20 have been submitted to the MPC. Orbits with their ranges are in catalog.csv, and positions in ades/.

## Discussion
These are candidates until someone confirms them independently. Arcs of weeks fix distance and inclination well but leave a and e loose: catalog.csv gives 10-90% ranges, and the orbit view shows one typical orbit for each. Some candidates are not listed yet: those still being compared with other searchers or observing teams, and those waiting to be measured. New images at the predicted places would confirm each orbit.

## Reproduce
Every number in catalog.csv comes from the attached report files alone (two-body barycentric orbit samples). Each day, the position files are fingerprinted and the list of fingerprints is dated in the Bitcoin blockchain with OpenTimestamps (folder timestamps/; the catalog's dated_in column names the first list holding each file). Each fingerprint mixes in a private number per file, which J. Cody gives to anyone who wants to check a file's date. The search, fits and checks are run with AI agents (Claude) under J. Cody's direction.

## Corrections
- 2026-12-18: first posting: 24 objects.
- 2026-12-19: Bitcoin dating updated for SFJC0001, SFJC0002, SFJC0003, SFJC0004, SFJC0005, SFJC0015, SFJC0022; renamed from "SFJC survey" to "SDO Hunter Phoenix" (the address and the SFJC codes are unchanged).
- 2026-12-21: added 5 objects (SFJC0025, SFJC0026, SFJC0027, SFJC0028, SFJC0029); SFJC0004 withdrawn as a discovery: it is 2026 GZ131, designated by others in 2026 (one orbit fits their 2026 positions and our 2019 ones; the chance of a coincidence is far below 1%); its row and positions stay here marked withdrawn, and the positions are now listed in the SDO Hunter Phoenix precoveries entry.
- 2026-12-22: added 4 objects (SFJC0030, SFJC0031, SFJC0032, SFJC0033); SFJC0027 withdrawn as a reported discovery: likely a real body, but a frame-by-frame check after posting found some of its positions too faint to stand, and the nights measured well enough (20 and 22 Aug 2019) make too short an arc to report; its row and positions stay here marked withdrawn, its MPC submission (S33834G) is being withdrawn too, and it can return if more images strengthen it; SFJC0028 withdrawn as a reported discovery: probably a real body but faint on every night; a frame-by-frame check after posting found some of its positions too faint to stand, and the nights measured well enough (20 and 22 Aug 2019) make too short an arc to report; its row and positions stay here marked withdrawn, its MPC submission (S33855M) is being withdrawn too, and it can return if more images strengthen it.
- 2026-12-22: SFJC0021 corrected: its two 27 Oct 2021 positions are removed because a frame-by-frame check found one of them too faint to stand; 6 positions on 3 nights over 11 days remain, and the same correction is being asked of the MPC (S02349B); SFJC0024 corrected: its two 10 May 2023 positions are removed because a frame-by-frame check found them too faint to stand; 8 positions on 4 nights over 19 days remain (not yet sent to the MPC); Bitcoin dating updated for SFJC0029, SFJC0030, SFJC0031, SFJC0032, SFJC0033; SFJC0005 withdrawn as a reported discovery: likely a real body (its whole nights agree in brightness), but a frame-by-frame check after posting found each of its half-night positions too faint to stand on its own; its row and positions stay here marked withdrawn, its MPC submission (S20418I) is being withdrawn too, and it can return if more images strengthen it; SFJC0026 withdrawn as a reported discovery: likely a real body (its whole nights agree in brightness), but a frame-by-frame check after posting found its 6 May 2018 positions too faint to stand, leaving two nights; it was never sent to the MPC, its row and positions stay here marked withdrawn, and it can return if more images strengthen it; SFJC0025 withdrawn as a reported discovery: likely a real body (its whole nights agree in brightness), but a frame-by-frame check after posting found its 24 May 2018 position too faint to stand, leaving two nights; it was never sent to the MPC, its row and positions stay here marked withdrawn, and it can return if more images strengthen it; SFJC0022 withdrawn as a reported discovery: likely a real body (its whole nights agree in brightness), but a frame-by-frame check after posting found its 16 and 27 Oct 2021 positions too faint to stand, leaving one night; it was never sent to the MPC, its row and positions stay here marked withdrawn, and it can return if more images strengthen it; SFJC0012 withdrawn as a reported discovery: likely a real body (its whole nights agree in brightness), but a frame-by-frame check after posting found its 13 and 16 Oct and 10 Dec 2021 positions too faint to stand, leaving one night; its row and positions stay here marked withdrawn, its MPC submission (S02322B) is being withdrawn too, and it can return if more images strengthen it.
- 2026-12-22: MPC state updated for SFJC0033; SFJC0002 withdrawn as a reported discovery: likely a real body (its whole nights agree in brightness), but a frame-by-frame check after posting found its 8 Mar, 6 Apr and 7 Apr 2019 positions too faint to stand, leaving one night; its row and positions stay here marked withdrawn, its MPC submission (S20410C) is being withdrawn too, and it can return if more images strengthen it.
