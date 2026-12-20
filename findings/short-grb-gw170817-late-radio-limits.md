---
id: short-grb-gw170817-late-radio-limits
name: "Late-time radio limits at 0.89–3 GHz at 24 short or kilonova GRBs and GW170817"
batch_count: 28
short_description: "Late-time radio limits at 0.89–3 GHz at 24 gamma-ray bursts and GW170817, the first we found for 13 of the bursts"
claim: >-
  ASKAP RACS images (354 independent epochs at 887.5, 943.5, 1367.5 and 1655.5 MHz) show no source above 3σ (maximum
  2.93σ) at 28 positions (25 Swift short GRBs, the kilonova GRBs 211211A and 230307A, and GW170817), with deepest
  post-trigger limits (flux plus 3σ) of 0.42–1.0 mJy/beam at Δt = 47–2,435 d at 25 of them (GRBs 250221A, 250520A and
  250821A have pre-trigger images only), and VLASS 3 GHz images add 90%-completeness limits of 0.64–207 mJy at 17
  positions; these are the first late-time (>100 d) limits we found below 1 GHz at 21 GRB positions, at 1.66 GHz at 15
  and at any frequency for 13 short GRBs. At the 11 positions with published late-time limits (arXiv:2407.11883,
  arXiv:2510.09744, arXiv:2205.14788, arXiv:2308.10936, arXiv:2205.03419) RACS is 10–190 times shallower, whether GRB
  230307A has such a limit is unresolved, and this limits table does not test kilonova-afterglow or
  magnetar-boosted-remnant models.
claim_type: null-result
kind: late-time radio limits (catalogue batch)
uat:
  - Gamma-ray bursts
  - Gravitational wave sources
  - Radio transient sources
  - Radio continuum emission
moving: false

discoverer: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
discovered_date: "2026-12-20"

viewer: data-plot

images:
  cutout: null
  cutout_label: null
  figure: null
  figure_caption: null

coords: null

identifiers:
  - GW170817
  - AT 2017gfo
  - SSS17a
  - GRB 170127B
  - GRB 170428A
  - GRB 170728A
  - GRB 180204A
  - GRB 180402A
  - GRB 180727A
  - GRB 180805A
  - GRB 181123B
  - GRB 190627A
  - GRB 200411A
  - GRB 200522A
  - GRB 200907B
  - GRB 210323A
  - GRB 210726A
  - GRB 210919A
  - GRB 211023B
  - GRB 211106A
  - GRB 211211A
  - GRB 220730A
  - GRB 230217A
  - GRB 230307A
  - GRB 231117A
  - GRB 241113A
  - GRB 250221A
  - GRB 250322A
  - GRB 250520A
  - GRB 250821A

summary_rows:
  - label: sample
    value: "28 positions"
    dim: "25 Swift short GRBs (2017–2025), GRB 211211A, GRB 230307A, GW170817 (AT 2017gfo); 90% radii 0.4–6.6″"
  - label: data
    value: "354 independent ASKAP RACS epochs"
    dim: "216 post-trigger, 130 pre-trigger, 8 undated; 887.5, 943.5, 1367.5 and 1655.5 MHz; plus 75 VLASS 3 GHz epochs"
  - label: detections
    value: "0 above 3σ (maximum 2.93σ, GRB 181123B)"
    dim: "S/N mean −0.013, s.d. 0.912; 0.48 chance > 3σ epochs expected for Gaussian noise"
  - label: deepest post-trigger 3σ limits
    value: "0.42–1.02 mJy/beam (median 0.54)"
    dim: "25 events; limit = max(0, flux) + 3σ; Δt of the deepest limits 47–2,435 d; post-trigger epochs 22–2,982 d"
  - label: VLASS 3 GHz limits
    value: "0.64–207 mJy at 17 positions"
    dim: "90%-completeness; 0.64–1.3 mJy at 5 positions with radius ≤ 1″, 0.99–207 mJy (median 3.0) at 12 X-ray positions"
  - label: new coverage
    value: "below 1 GHz at 21 GRBs; 1.66 GHz at 15"
    dim: "RACS epochs > 100 d; no published late-time limits found at these frequencies"
  - label: first late-time radio limits
    value: "13 short GRBs"
    dim: "no published late-time radio limit found; GRB 230307A unresolved"
  - label: GW170817
    value: "L_ν < 1.2 × 10²⁷ erg s⁻¹ Hz⁻¹"
    dim: "1367.5 MHz, Δt = 1,249 d (0.62 mJy/beam, 40.7 Mpc)"
  - label: GRB 211211A / GRB 230307A
    value: "L_ν < 7.7 × 10²⁸ / < 1.0 × 10²⁹ erg s⁻¹ Hz⁻¹"
    dim: "943.5 MHz at 752 d / 1367.5 MHz at 885 d"
  - label: 8 other short GRBs with redshift
    value: "L_ν < 9.0 × 10²⁹ to 4.9 × 10³¹ erg s⁻¹ Hz⁻¹"
    dim: "z = 0.24–1.94; 16 events have no redshift (flux limits only)"
  - label: published deeper limits
    value: "11 positions; RACS 10–190× shallower"
    dim: "MeerKAT 1.3 GHz, VLA 3 and 6 GHz, ATCA 5.5 GHz; frequencies differ"
  - label: no post-trigger image
    value: "GRB 250221A, GRB 250520A, GRB 250821A"
    dim: "pre-trigger limits only"

viewer_data:
  export_pill: "No radio source in post-event ASKAP RACS images at 25 merger positions; first late-time radio limits for 13 short GRBs"
  plot:
    mode: scatter
    title: "Deepest post-trigger RACS luminosity limits (11 events with a distance) and published deeper limits"
    x_label: "Δt after trigger (days)"
    y_label: "3σ L_ν limit (erg s⁻¹ Hz⁻¹)"
    x_log: true
    y_log: true
    x_min: 30
    x_max: 6000
    y_min: 1.0e+24
    y_max: 3.0e+32
    annotations:
      - {x: 1249.4, y: 2.6e+27, text: "GW170817", align: center}
      - {x: 700.0, y: 7.735e+28, text: "GRB 211211A", align: right}
      - {x: 950.0, y: 1.036e+29, text: "GRB 230307A", align: left}
      - {x: 52.0, y: 8.981e+29, text: "GRB 231117A", align: left}
      - {x: 120.0, y: 9.193e+29, text: "GRB 210919A", align: left}
      - {x: 2250.0, y: 3.018e+30, text: "GRB 170428A", align: right}
      - {x: 152.0, y: 3.275e+30, text: "GRB 250322A", align: left}
      - {x: 1904.3, y: 8.5e+30, text: "GRB 200522A", align: center}
      - {x: 840.0, y: 1.124e+31, text: "GRB 211023B", align: left}
      - {x: 2350.0, y: 4.113e+31, text: "GRB 181123B", align: left}
      - {x: 1750.0, y: 4.918e+31, text: "GRB 190627A", align: right}
      - {x: 1800.0, y: 6.477e+24, text: "GW170817, VLA 3 GHz", align: left}
      - {x: 560.0, y: 1.192e+27, text: "GRB 211211A, VLA 6 GHz", align: right}
      - {x: 310.0, y: 8.118e+28, text: "GRB 210919A, MeerKAT", align: right}
      - {x: 760.0, y: 4.527e+29, text: "GRB 200522A, MeerKAT", align: right}
    series:
      - label: "RACS 887.5/943.5 MHz, deepest post-trigger limit"
        color: "#257de0"
        style: points
        points:
          - [751.5, 7.735e+28]
          - [47.2, 8.981e+29]
          - [2435.0, 3.018e+30]
          - [791.0, 1.124e+31]
          - [1674.6, 4.918e+31]
      - label: "RACS 1367.5 MHz, deepest post-trigger limit"
        color: "#f47230"
        style: points
        points:
          - [1249.4, 1.214e+27]
          - [885.3, 1.036e+29]
          - [139.4, 3.275e+30]
          - [1904.3, 4.858e+30]
          - [2167.9, 4.113e+31]
      - label: "RACS 1655.5 MHz, deepest post-trigger limit"
        color: "#1a9850"
        style: points
        points:
          - [110.6, 9.193e+29]
      - label: "Published late-time limits, latest epoch (3σ or 3 × rms; 1.3–6 GHz)"
        color: "#6b7280"
        style: points
        points:
          - [1644.0, 6.477e+24]
          - [608.4, 1.192e+27]
          - [335.3, 8.118e+28]
          - [816.6, 4.527e+29]

reproduce:
  command: "python3 -I findings/code/short-grb-gw170817-late-radio-limits/verify.py"
  files:
    - path: findings/code/short-grb-gw170817-late-radio-limits/members.csv
      label: "The per-event limits table (28 rows, including the 3 events with no post-trigger RACS epoch)"
    - path: findings/code/short-grb-gw170817-late-radio-limits/verify.py
      label: "Standard-library script that recomputes members.csv and every number quoted here"
    - path: findings/code/short-grb-gw170817-late-radio-limits/racs_epochs_independent.csv
      label: "All 411 independent RACS measurements (image names, CASDA image-cube ids, dates, peak, rms, S/N, blank-sky S/N, flags)"
    - path: findings/code/short-grb-gw170817-late-radio-limits/vlass_epochs.csv
      label: "The 75 VLASS 3 GHz epochs at these positions (22 events): observation date, position radius, 90%-completeness flux limit"
    - path: findings/code/short-grb-gw170817-late-radio-limits/racs_events.csv
      label: "Per-event positions, trigger times, redshifts, distances and published late-time limits with references"
    - path: findings/code/short-grb-gw170817-late-radio-limits/searches.json
      label: "Literature, ADS and Skydex checks, with the items left unchecked"
    - path: findings/code/short-grb-gw170817-late-radio-limits/README.md
      label: "Column definitions, method and caveats"
  repo: null
  data_inputs: >-
    RACS-low, RACS-mid and RACS-high images from the CSIRO ASKAP Science Data Archive (CASDA); the image name and CASDA
    image-cube id of every measurement are in racs_epochs_independent.csv. VLASS 3 GHz Quick Look images (NRAO, via the Canadian Astronomy Data Centre) for the epoch dates and our forced-photometry limits in vlass_epochs.csv. Positions: Swift XRT/UVOT enhanced positions
    and the AT 2017gfo position. Redshifts and published limits: references in racs_events.csv.

credit:
  observed_by: >-
    CSIRO ASKAP, Rapid ASKAP Continuum Survey (RACS-low, RACS-mid, RACS-high; images from CASDA); NRAO VLA Sky Survey
    (VLASS) Quick Look images. Positions from the
    Neil Gehrels Swift Observatory (XRT and UVOT) and the AT 2017gfo optical counterpart of GW170817.
  measured_by: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
  found_by: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"

data:
  survey: "ASKAP RACS-low (887.5 and 943.5 MHz), RACS-mid (1367.5 MHz), RACS-high (1655.5 MHz); VLASS Quick Look (3 GHz)"
  release: >-
    RACS images from the CSIRO ASKAP Science Data Archive (CASDA). ASKAP is part of the Australia Telescope National
    Facility, managed by CSIRO; the Murchison Radio-astronomy Observatory (Inyarrimanha Ilgari Bundara) is on Wajarri
    Yamaji Country.
  usage_rules: >-
    Public archival data. This entry carries only our own forced measurements (numbers), not survey pixels. Published
    limits and redshifts are quoted with their references.

known_check:
  date: "2026-12-19"
  sources:
    - "NASA ADS (read-only): event names in full text and abstracts, GCN circulars indexed in ADS"
    - "Full text of arXiv:2407.11883 and arXiv:2510.09744"
    - "Skydex findings (event-name match)"
  result: >-
    For 13 of the 25 events with post-trigger RACS images we found no published late-time (>100 d) radio limit; 11 have
    deeper MeerKAT, VLA or ATCA limits at 1.3–6 GHz; GRB 230307A is unresolved. We found no published
    late-time limit below 1 GHz at the 24 GRB positions with post-trigger images (GW170817 has LOFAR 144 MHz limits at 130–374 d; GRB 231117A a GMRT 0.55 GHz limit at 31 d) and no ASKAP
    limit at any of the 28 positions. No Skydex entry gives radio limits at these positions (name and position match). We did not search separately for published 3 GHz survey limits at these positions. Full log: findings/code/short-grb-gw170817-late-radio-limits/searches.json.

reported_to: "not yet"
---

## Plain-language summary
Merging neutron stars should leave debris that glows faintly at radio wavelengths for years. Archival ASKAP and VLA sky-survey images taken after 24 gamma-ray bursts and GW170817 show no radio source; for 13 bursts these are the first late-time radio limits we found.

## Introduction
Merger ejecta sweeping up gas (Nakar & Piran 2011), perhaps energised by a magnetar remnant (Metzger & Bower 2014), should emit radio waves for months to years; deep VLA and MeerKAT searches cover few events (Fong et al. 2016; Chastain et al. 2024). The Rapid ASKAP Continuum Survey (RACS; McConnell et al. 2020; Duchesne et al. 2023, 2025) images the sky at 0.89–1.66 GHz.

## Methods
The sample is 25 Swift short GRBs (T90 < 2 s, 2017–2025; an incomplete list) with XRT or UVOT 90% radii ≤ 10″ and Dec ≤ +41°, plus the kilonova bursts GRB 211211A and GRB 230307A (long, extended emission) and GW170817 (AT 2017gfo position), all smaller than the RACS beam. In 354 independent RACS images we read the pixel at each fixed position and quote max(0, peak) + 3 × the rms in a 20–60″ annulus as the upper limit; distances are Planck18, or 40.7 Mpc for GW170817 (Hjorth et al. 2017). The control repeats the measurement at 200 blank positions per image; Gaussian noise predicts 0.5 chance epochs above 3σ. At 3 GHz we measured VLASS Quick Look images at the same positions and quote the flux recovered at 3σ in 90% of injection trials that include the position uncertainty and a 10% flux-scale error.

## Results
No RACS epoch exceeds 3σ (maximum 2.93σ, GRB 181123B; S/N standard deviation 0.91). VLASS limits exist at 17 positions: 0.64–1.3 mJy where the radius is ≤ 1″ (5 events) and 0.99–207 mJy (median 3.0) at 12 X-ray positions. "—": no VLASS limit (outside the footprint, 6; no post-trigger epoch, 3; radius too large, GRB 230217A; afterglow 3″ outside the XRT circle, GRB 231117A).

| Event | RACS limit (mJy/beam) | L_ν (erg s⁻¹ Hz⁻¹) | VLASS 3 GHz limit, mJy (Δt d) | Deeper published limit (μJy) |
|---|---|---|---|---|
| GRB 170127B | 0.43 L | – | 4.8 (1835) | none |
| GRB 170428A | 0.54 L | <3.0×10³⁰ | 3.7 (1677) | none |
| GRB 170728A | 0.56 M | – | 0.71 (2997) | none |
| GW170817 | 0.62 M | <1.2×10²⁷ | 0.66 (1634) | <3.3, 4.5 yr [B22] |
| GRB 180204A | 0.58 H | – | 0.99 (472) | none |
| GRB 180402A | 0.50 L | – | 2.9 (1391) | none |
| GRB 180727A | 0.42 M | – | — | none |
| GRB 180805A | 0.47 H | – | — | none |
| GRB 181123B | 0.51 M | <4.1×10³¹ | 1.3 (2026) | none |
| GRB 190627A | 0.51 L | <4.9×10³¹ | 0.72 (1818) | none |
| GRB 200411A | 0.44 L | – | — | rms 7, 863 d [C24] |
| GRB 200522A | 0.58 M | <4.9×10³⁰ | 3.8 (988) | rms 18, 817 d [C24] |
| GRB 200907B | 0.45 M | – | 1.5 (916) | rms 15, 710 d [C24] |
| GRB 210323A | 0.48 H | – | 2.9 (230) | rms 9, 518 d [C24] |
| GRB 210726A | 0.54 M | – | 3.2 (114) | <16, 151 d [S24] |
| GRB 210919A | 0.61 H | <9.2×10²⁹ | 207 (494) | rms 18, 335 d [C24] |
| GRB 211023B | 0.55 L | <1.1×10³¹ | 0.64 (44) | none |
| GRB 211106A | 0.72 H | – | — | rms 15, 117 d [L22] |
| GRB 211211A | 0.54 L | <7.7×10²⁸ | 1.4 (445) | <6.9–13.2, 197–608 d [S26] |
| GRB 220730A | 0.52 M | – | — | rms 7, 276 d [C24] |
| GRB 230217A | 0.63 M | – | — | rms 8, 156 d [C24] |
| GRB 230307A | 1.02 M | <1.0×10²⁹ | — | unresolved |
| GRB 231117A | 0.52 L | <9.0×10²⁹ | — | none |
| GRB 241113A | 0.77 M | – | 1.3 (446) | none |
| GRB 250221A | – | – | — | – |
| GRB 250322A | 0.69 M | <3.3×10³⁰ | 10 (241) | none |
| GRB 250520A | – | – | — | – |
| GRB 250821A | – | – | — | – |

L = 887.5/943.5 MHz, M = 1367.5 MHz, H = 1655.5 MHz. [B22] VLA 3 GHz (Balasubramanian et al. 2022); [C24] MeerKAT 1.3 GHz, 1σ rms (Chastain et al. 2024); [L22] ATCA 5.5 GHz, 1σ rms (Laskar et al. 2022); [S24], [S26] VLA 6 GHz, 3σ (Schroeder et al. 2024, 2026).

## Discussion
RACS is 10–190 times shallower than the published limits at the eleven positions that have them, so the table does not test kilonova-afterglow or magnetar-boosted-remnant models. The RACS calibration is noise-only (no positive control or flux injections, ~10% flux-scale error excluded), 16 events lack redshifts, and the published late-time status of GRB 230307A is unresolved. Next step (new observing time): a few-μJy MeerKAT or VLA image of GRB 230307A, the nearer kilonova GRB.
