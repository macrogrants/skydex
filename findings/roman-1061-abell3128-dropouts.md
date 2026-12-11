---
id: roman-1061-abell3128-dropouts
name: 7 Roman 1061 (Abell 3128) Photometric Dropouts
batch_count: 7
short_description: "Seven F062-dropout sources in the Abell 3128 Roman mosaic, pixel-confirmed in F213"
subtitle: Roman Program 1061 · 7 red dropouts · F213 mags 21.29-23.71 · no optical counterparts
claim: "Seven sources in Roman Program 1061 (Abell 3128) pass strict catalogue dropout cuts and L2 pixel confirmation in at least two F213 exposures. Photometric dropouts only; no redshift is claimed for any source."
claim_type: new discovery
status: candidate
kind: photometric-dropout-candidates
moving: false
discoverer: "Angad Gill (@gillasg)"
discovered_date: "2026-12-11"
viewer: figure
images:
  figure: "findings/assets/roman-1061-abell3128-dropouts/hero.webp"
  figure_caption: "Optical (Legacy Survey DR10 g/r/z) versus Roman F213 for the two cleanest optically empty dropout candidates (cand24, cand21). Each box is 4.51 arcsec; the 2 arcsec scale bar is on the optical panel."
  cutouts:
    - src: "findings/assets/roman-1061-abell3128-dropouts/cand13.webp"
      label: "cand13 · F213 21.29 AB · Optical (Legacy DR10) + F106 + F146 + F158 + F213"
    - src: "findings/assets/roman-1061-abell3128-dropouts/cand15.webp"
      label: "cand15 · F213 22.21 AB · Optical (Legacy DR10) + F106 + F146 + F158 + F213"
    - src: "findings/assets/roman-1061-abell3128-dropouts/cand20.webp"
      label: "cand20 · F213 23.35 AB · Optical (Legacy DR10) + F106 + F146 + F158 + F213"
    - src: "findings/assets/roman-1061-abell3128-dropouts/cand21.webp"
      label: "cand21 · F213 23.51 AB · Optical (Legacy DR10) + F106 + F146 + F158 + F213"
    - src: "findings/assets/roman-1061-abell3128-dropouts/cand22.webp"
      label: "cand22 · F213 23.54 AB · Optical (Legacy DR10) + F106 + F146 + F158 + F213"
    - src: "findings/assets/roman-1061-abell3128-dropouts/cand23.webp"
      label: "cand23 · F213 23.60 AB · Optical (Legacy DR10) + F106 + F146 + F158 + F213"
    - src: "findings/assets/roman-1061-abell3128-dropouts/cand24.webp"
      label: "cand24 · F213 23.71 AB · Optical (Legacy DR10) + F106 + F146 + F158 + F213"
summary_rows:
  - label: cand13
    value: "03h29m20.4s -52d57m06s"
    dim: "F213 21.29 AB · nearest F062 source 5.8 arcsec"
  - label: cand15
    value: "03h28m46.2s -52d58m16s"
    dim: "F213 22.21 AB · nearest F062 source 5.9 arcsec"
  - label: cand20
    value: "03h30m45.8s -52d12m06s"
    dim: "F213 23.35 AB · nearest F062 source 6.9 arcsec"
  - label: cand21
    value: "03h28m57.1s -52d24m26s"
    dim: "F213 23.51 AB · nearest F062 source 5.3 arcsec"
  - label: cand22
    value: "03h29m41.6s -53d00m02s"
    dim: "F213 23.54 AB · nearest F062 source 5.5 arcsec"
  - label: cand23
    value: "03h29m44.1s -52d15m05s"
    dim: "F213 23.60 AB · nearest F062 source 5.2 arcsec"
  - label: cand24
    value: "03h30m44.7s -52d08m27s"
    dim: "F213 23.71 AB · nearest F062 source 5.9 arcsec"
identifiers:
  - "Roman Program 1061 (Abell 3128)"
  - "run-2 IDs cand13, cand15, cand20, cand21, cand22, cand23, cand24"
reproduce:
  command: null
  files:
    - path: findings/code/roman-1061-abell3128-dropouts/candidates.csv
      label: "7 packaged candidates extracted from run-2 candidates.json (F213 brightness order)"
  repo: null
  data_inputs: "Public Roman data s3://stpubdata/roman/public/1061/ (unsigned). Selection, pixel confirmation and crossmatches: reports/roman-1061-full-run2.md in the source repository."
credit:
  observed_by: "NASA Roman Space Telescope, Program 1061 (public S3 release)"
  measured_by: "Angad Gill (@gillasg)"
  found_by: "Run-2 sweep and Phase B pixel confirmation over the 1061 mosaic (118 centres, 2026-12-10)"
data:
  survey: "Roman WFI F062/F106/F146/F158/F213 (L2/L4 public products)"
  release: "s3://stpubdata/roman/public/1061/ as of 2026-12-10"
  usage_rules: "Public data; acknowledgement via the Zenodo note"
known_check:
  date: "2026-12-11"
  sources:
    - "Gaia DR3/DR4 (epoch-propagated to 2026.75, <=1 arcsec): no match for any of the 7"
    - "NED (2 arcsec): no match"
    - "SIMBAD Harvard TAP (2 arcsec): no match"
    - "DES DR2 (2 arcsec): no match (cand15 query timed out in run-2 record; treated as incomplete)"
    - "Legacy DR10 (2 arcsec): cand13 EXP at 1.57 arcsec; cand22 PSF (flux_z only) at 0.10 arcsec"
    - "macrogrants/skydex at 2c4079a (296 findings): no coordinate, Abell 3128, or 1061 match"
    - "PaulB7/astronomy-candidates CSV exports: no match"
  result: "No catalogue counterpart at the dropout positions except the two recorded Legacy DR10 neighbours. No prior Skydex entry."
reported_to: "Zenodo note to be minted before submission (draft in source bundle paper/)."
---

## Evidence
- Sweep of 106 remaining skycell centres (118 total over runs 1-2): 13,188,393 detections, 976,750 clusters, 50 strict dropouts after dedup. Ranked pool of 25 (top-12 dropouts, top-12 arcs, cand08) went to Phase B pixel confirmation.
- All 7 packaged sources are detected in at least 2 independent dithered F213 exposures at aperture SNR >= 5 with peak fraction < 0.7, and in F106/F146/F158 catalogue detections.
- Every asset now pairs the Roman L2 stacks with real optical imaging from Legacy Survey DR10 (DECam south, g/r/z, layer `ls-dr10`, 0.11 arcsec/px, 4.51 arcsec boxes fetched from the Legacy Survey viewer). No panel is blank: the run-2 set has no F062 L2 stamp at these positions (there is no F062 catalogue detection there, by the dropout definition), so an optical panel takes that slot and is labelled as optical.
- Optical verdicts (3-px aperture at the catalogue position against the same-aperture null in each 7.04 arcsec cutout): cand13, cand20, cand21, cand23 and cand24 are empty in all four bands (|sigma| <= 2.4); cand22 has a faint z-band detection at the position (3.5 sigma, the Legacy PSF flux_z-only neighbour already recorded as a caveat); cand15 is blended with a bright elongated optical galaxy inside the 4.5 arcsec box. The hero therefore features cand24 and cand21, not the two brightest F213 sources.
- Control context from the same run: all 12 ranked arcs failed visual QA as diffraction spikes or known galaxies; positional-null and ellipticity controls are recorded per batch in the run-2 report. 38 further strict dropouts beyond the rank cap were not pixel-vetted (stated coverage limit).

## Measured
- F213 catalogue median mags 21.29-23.71; F062 implied limits (red mag + colour term) 26.44-26.62; nearest F062 catalogue source 5.2-6.9 arcsec; minimum seam distances 3.3-123.1 arcsec (cand20 lowest at 3.3 arcsec, with its second F213 confirmation at 62.6 arcsec).
- Optical 3-px aperture significance (g, r, i, z): cand13 0.1, 1.3, 1.1, 1.3; cand15 0.0, 0.0, 0.5, 0.7 (box contains a bright galaxy 2.5 arcsec away); cand20 1.2, -0.5, 0.3, 0.3; cand21 -1.5, 2.0, 1.7, 1.0; cand22 -0.6, 2.6, 2.1, 3.5; cand23 -1.9, 0.9, 2.7, 2.5; cand24 0.9, -0.6, 2.4, 1.2. Per-candidate verdicts: `optical_verdict.csv` in the source bundle.
- F106-F146 colours: -1.02 (cand13), -0.47 (cand15), +0.66 to +0.87 (cand20-cand24).

## Inferred
- The 7 sources are photometric dropouts in Roman 1061. No redshift is inferred: no SED fit has been run for these sources, and the run-2 cand08 lesson (below) shows such fits can move a candidate from z >= 8 to z = 4.5.
- cand08 (RA 52.52154, Dec -52.45890) is excluded from this entry. Its run-2 single-source SED fit is a Lyman-break galaxy at z = 4.50 (chi2 = 10.2); z >= 8 is worse by delta-chi2 >= 126 in every variant, and dusty z = 2-4 templates are disfavoured (delta-chi2 >= 48).

## Confidence
Selection and pixel confirmation are computed and reproducible from the run-2 candidate table. Classification as high-redshift galaxies is untested for these 7 sources. The Legacy DR10 neighbours of cand13 (1.57 arcsec) and cand22 (0.10 arcsec, z-band flux only) are unresolved same-source ambiguities. The new optical cutouts leave five of the seven empty at the catalogue position down to the Legacy DR10 south depth; cand15 is visibly blended and cand22 is marginally detected in z.

## Left out
cand08 and all failed pool members (12 arcs; cand14, cand16, cand17, cand18, cand19 dropouts). Forced F062 photometry exists only for cand08 (weighted mag 26.6 +/- 0.25) and is not claimed for the 7. cand13 and cand15 are not presented as clean dropouts: cand15 is blended with a bright optical galaxy in the box, and cand13 has a bright compact optical neighbour 1.6 arcsec east.

## Open questions
- SED fits including Legacy/DES forced photometry at each position (the cand08 test), and forced F062 photometry for all 7.
- Spectroscopy or deep blue imaging to separate z ~ 4-7 LBGs from dusty lower-redshift galaxies and blends.
- Pixel vetting of the remaining 38 strict dropouts beyond the rank cap.

## Reproduce
Selection table: findings/code/roman-1061-abell3128-dropouts/candidates.csv (extracted from run-2 candidates.json). Full method, batch controls, and crossmatch records: reports/roman-1061-full-run2.md (source repository). Inputs are public (Roman S3, Legacy DR10, DES DR2, Gaia DR3/DR4, NED, SIMBAD).

## Corrections
