---
id: tno-candidate-drfv8pv
name: TNO candidate DRFV8PV
short_description: An independent image recovery of a faint moving source
claim: Independent DECam images corroborate motion on the three previously reported dates.
claim_type: confirmation
status: candidate
kind: trans-neptunian-object-candidate
moving: true
discoverer: Aayushman Choudhary
viewer: data-plot
identifiers:
- DRFV8PV W84
viewer_data:
  plot:
    mode: scatter
    x_label: Observation time (MJD, UTC)
    y_label: Measured right ascension (degrees)
    series:
    - label: Public MPC positions
      points:
      - - 59345.052048
        - 215.5752125
      - - 59345.128696
        - 215.5737333
      - - 59725.104387
        - 216.6141
      - - 59725.164701
        - 216.6130292
      - - 59726.11126
        - 216.5968292
      - - 59726.169779
        - 216.5958042
reproduce:
  files:
  - path: findings/code/tno-candidate-drfv8pv/public-observations.txt
    label: Original MPC 80-column astrometry
  - path: findings/code/tno-candidate-drfv8pv/source-inventory.json
    label: Tracklet and measurement inventory
  data_inputs: IAU Minor Planet Center public unlinked-observation astrometry; associated public NOIRLab archive images where noted.
credit:
  observed_by: DECam on the Blanco 4 m telescope (NOIRLab, W84)
  measured_by: Original MPC reporters for the six published positions; independent motion tests from the DRFV8PV archival analysis.
  found_by: Aayushman Choudhary (independent image recovery; original detection credited to the MPC reporters)
data:
  survey: NOIRLab public DECam archive and IAU Minor Planet Center unlinked observations
  release: Public archival data; original measurements retained without coordinate edits.
  usage_rules: Credits apply to the original observations and published catalog positions. No private packet, account details,
    or unpublished astrometry attached.
known_check:
  date: '2026-12-09'
  sources:
  - IAU Minor Planet Center public WAMO / unlinked observations
  - Skydex public index and open Solar System proposals
  result: No match to the checked Skydex Solar System entries or the sampled distant catalogue orbits. Additional original dates
    and independent confirmation are still needed.
reported_to: No new positions submitted to the MPC in this analysis.
coords:
  ra_deg: 216.59580417
  dec_deg: -11.78098333
  epoch_mjd: 59726.169779
---

## Evidence
An orbit fitted to six already published unlinked positions predicts motion in 20 additional images on 2021 May 11, 16 on 2022 May 26 and 18 on 2022 May 27. In off-night background-subtracted image stacks, the moving signal exceeded the no-motion and reversed-motion controls on each date. Both alternating subsets had positive support.

## Measured
All six attached astrometric positions come from the public MPC archive. The extra 54 images supply independent photons, not 54 new MPC positions or a new observing date.

## Inferred
The motion is consistent with a distant object. Different bound trajectories remain plausible, so no precise orbit or size is claimed.

## Open questions
Recover the object on a previously unrecorded date and fit the added arc independently.

## Reproduce
The original W84 record and recovery counts are attached. The dates refer to the observing-night group rather than treating an exposure from the preceding UTC evening as a new night.

