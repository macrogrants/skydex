---
id: tno-candidate-hk7q1lz
name: TNO candidate Hk7Q1Lz
short_description: A possible distant object linking Mayall and DECam observations
claim: Three publicly archived groups may trace one distant moving object.
claim_type: link
status: candidate
kind: trans-neptunian-object-candidate
moving: true
discoverer: Aayushman Choudhary
viewer: data-plot
identifiers:
- Hk7Q1Lz W84
- INiP1QW W84
- MA65037 695
viewer_data:
  plot:
    mode: scatter
    x_label: Observation time (MJD, UTC)
    y_label: Measured right ascension (degrees)
    series:
    - label: Public MPC positions
      points:
      - - 56807.20627
        - 203.4782083
      - - 56807.30727
        - 203.47675
      - - 58576.21534
        - 215.36725
      - - 58576.22047
        - 215.367125
      - - 58576.25658
        - 215.3663333
      - - 58576.29624
        - 215.3655833
      - - 58576.33245
        - 215.3649167
      - - 58576.34808
        - 215.3645417
      - - 58576.38768
        - 215.3637083
      - - 59350.1052
        - 218.7269583
      - - 59350.1138
        - 218.72675
      - - 59350.13274
        - 218.7263333
      - - 59350.13963
        - 218.726125
      - - 59350.14134
        - 218.726125
      - - 59350.14306
        - 218.7260833
      - - 59350.14477
        - 218.7260417
      - - 59350.16353
        - 218.725625
      - - 59350.16699
        - 218.7255417
      - - 59350.17385
        - 218.7254167
      - - 59350.17556
        - 218.7253333
      - - 59350.17901
        - 218.72525
      - - 59350.19103
        - 218.725
      - - 59350.20135
        - 218.7247917
      - - 59350.20307
        - 218.72475
      - - 59350.20481
        - 218.7247083
      - - 59350.20652
        - 218.7246667
      - - 59350.21863
        - 218.724375
      - - 59350.22209
        - 218.7243333
      - - 59350.22902
        - 218.724125
      - - 59350.23073
        - 218.724125
      - - 59350.23247
        - 218.7240833
      - - 59350.23419
        - 218.7240417
      - - 59350.24635
        - 218.7237917
      - - 59350.25671
        - 218.7235417
      - - 59350.2619
        - 218.7234167
      - - 59350.27398
        - 218.7231667
reproduce:
  files:
  - path: findings/code/tno-candidate-hk7q1lz/public-observations.txt
    label: Original MPC 80-column astrometry
  - path: findings/code/tno-candidate-hk7q1lz/source-inventory.json
    label: Tracklet and measurement inventory
  data_inputs: IAU Minor Planet Center public unlinked-observation astrometry; associated public NOIRLab archive images where noted.
credit:
  observed_by: DECam on the Blanco 4 m telescope (NOIRLab, W84); Mayall at Kitt Peak (695)
  measured_by: Original MPC reporters for the published positions. Additional image measurements were made in the archival analysis
    and are not attached.
  found_by: Aayushman Choudhary (independent archival linkage; no original discovery credit claimed)
data:
  survey: Public DECam and Mayall observations; IAU Minor Planet Center archive
  release: Public archival data; original measurements retained without coordinate edits.
  usage_rules: Credits apply to the original observations and published catalog positions. No private packet, account details,
    or unpublished astrometry attached.
known_check:
  date: '2026-12-10'
  sources:
  - IAU Minor Planet Center public WAMO / unlinked observations
  - Skydex public index and open Solar System proposals
  - Gioele Cerati's OrbitSift Archival Survey (GCT0296)
  result: The published orbit of GCT0296 is a possible match. The public table does not include positions needed to confirm identity.
reported_to: Private observatory review requested; this packet was not submitted to the MPC.
coords:
  ra_deg: 218.72316667
  dec_deg: -14.72263889
  epoch_mjd: 59350.27398
---

## Evidence
The public files contain 34 DECam positions from 2019 and 2021, and two Mayall positions from 2014. In separate checks of original DECam images, the source moved about 13 arcseconds in just over four hours in 2019 and about 14 arcseconds in four hours in 2021.

## Measured
The attached source file preserves the original publicly archived astrometry. The longer private review packet is not attached.

## Inferred
A trial orbit is consistent with a distant Solar System object. It may overlap Gioele Cerati's [GCT0296 in the OrbitSift catalog](https://arxiv.org/html/2611.14330v4). The identity is unconfirmed, and this entry documents an independent archival linkage rather than a claim of discovery credit.

## Open questions
Obtain independent review of the linkage and add a well-calibrated observation from another night.

## Reproduce
The attached file lists the three exact tracklet IDs and preserves the published coordinates and times.

