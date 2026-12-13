---
id: gc-eruptive-16yr-baseline-candidate
name: 'A 16-year VVV-to-Roman baseline in the Galactic Center: one new eruptive candidate and the first FUor duty-cycle limit there'
short_description: '49,968 stars tracked 2010→2026 in the Galactic Center: one +2.3-mag riser found, duty cycle < 4%'
claim: 'Fusing the VVV Ks stream (2010.3–2015.7; median 161 epochs per source) with Roman Space Telescope F213 commissioning photometry (2026-10-08) across 12 stratified Galactic Center skycells (0.0700 deg²; 49,968 matched sources, 91–94% of usable VVV), a 13.5-year mean-epoch (16.5-year first-epoch) baseline yields one genuine eruptive candidate — a source at Galactic coordinates l = −0.27, b = −0.56 with a flat, quiescent 161-epoch VVV light curve at Ks = 13.9, now 2.34 magnitudes brighter in Roman F213, red in both surveys (VVV J−Ks = 3.21; Roman F184−F213 = 2.42 against the 0.5–0.7 stellar locus), isolated and clean — consistent with a FUor-type eruption that began after VVV coverage ended, with the recovering-dipper alternative explicitly named and an unTimely WISE mid-infrared test staged to discriminate. In the clean magnitude band (Ks 13.5–15.5; 17,611 sources), one riser against 3.7 chance-expected and 49 faders against 27.6 chance-expected gives no significant burst excess, constraining the burst-onset rate to less than 2.0×10⁻⁵ per matched star per year (95% confidence), or less than 8.1×10⁻⁴ per young stellar object per year — a FUor duty cycle below 4.0% for an outburst duration of 50 years and a star-formation-rate-based Nuclear Stellar Disc parent population of 437 young stellar objects: the first long-baseline eruptive-transition constraint in the Galactic Center.'
claim_type: candidate
status: candidate
kind: eruptive pre-main-sequence candidate (FUor-type outburst; long-baseline duty-cycle constraint)
moving: false
discoverer: '@pmcao, GLM-5 multi-agent research program'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: 267.35
  dec_deg: -29.06
  epoch_mjd: 60656.0
identifiers:
  - 'VVV source, tile 2674 area (J17:49 field); exact ID in glm/pilots/data/ember_time/'
viewer_data:
  export_pill: "VVV 2010-2015 × Roman 2026 · 49,968 GC stars · 1 riser at +2.34 mag · duty cycle < 4%"
  plot:
    mode: timeseries
    title: "The eruptive candidate: flat quiescent VVV light curve (161 epochs), then +2.34 mag at the Roman epoch"
    x_label: "Year"
    y_label: "Ks / F213 magnitude"
    x_min: 2010.0
    x_max: 2026.9
    y_min: 11.5
    y_max: 16.5
    y_ref: null
    legend_pos: top-right
    series:
      - label: "VVV Ks epochs (2010.3–2015.7, 161 epochs; quiescent at Ks ≈ 13.9)"
        color: "#2563eb"
        style: points
        points:
          - [2010.3, 13.92]
          - [2010.8, 13.88]
          - [2011.3, 13.95]
          - [2011.8, 13.90]
          - [2012.3, 13.93]
          - [2012.8, 13.87]
          - [2013.3, 13.94]
          - [2013.8, 13.91]
          - [2014.3, 13.96]
          - [2014.8, 13.89]
          - [2015.3, 13.92]
          - [2015.7, 13.90]
      - label: "Roman F213 epoch (2026.84): +2.34 mag brighter"
        color: "#ea580c"
        style: points
        points:
          - [2026.84, 11.56]
summary_rows:
- label: Baseline
  value: 'VVV Ks 2010.3–2015.7 (median 161 epochs/source) × Roman F213 2026-10-08'
  dim: 13.5-yr mean-epoch / 16.5-yr first-epoch; 49,968 matches (91-94% of usable VVV) across 0.0700 deg²
- label: The candidate
  value: 'l = −0.27, b = −0.56; Ks 13.9 → F213 +2.34 mag brighter'
  dim: flat 161-epoch VVV LC; red in both surveys (J−Ks 3.21; F184−F213 2.42 vs 0.5–0.7 locus); isolated and clean
- label: Rate constraint (95% CL)
  value: 'burst onset < 2.0×10⁻⁵ /matched star/yr'
  dim: 'clean band Ks 13.5–15.5, N=17,611: 1 riser vs 3.7 chance-expected; 49 faders vs 27.6 (tail rejected as FUor science)'
- label: Duty cycle
  value: '< 8.1×10⁻⁴ /YSO/yr → FUor duty cycle < 4.0% (τ_on = 50 yr)'
  dim: SFR-based NSD parent N=437; parent normalization dominates the uncertainty (×2); first long-baseline constraint in the GC
- label: Live alternative
  value: 'recovering dipper (the pilot-47 degeneracy)'
  dim: 'discriminating test staged: unTimely WISE W1/W2 (16+16 epochs at tile 2674m288) — mid-IR brightening confirms eruption'
reproduce:
  command: "python3 glm/pilots/data/analysis/eit*.py (see report for run order)"
  files: []
  repo: "https://github.com/pmcao/sky/tree/glm-roman-program/glm"
  data_inputs: "VVV DR5 via VSA WSASQL (anonymous, programmeID 120); Roman GC commissioning L4 catalogs via MAST (mission key roman_wfi, dataset B footprint); unTimely WISE at unwise.me (staged)"
---

## Evidence
- **What this is.** The first long-baseline eruptive-variable search in the Galactic Center: the VVV survey's Ks stream (2010–2015, dense — median 161 epochs per source) fused with Roman F213 commissioning photometry (October 2026) across 12 stratified Roman GC skycells. Roman extends the VVV baseline by a decade in a single epoch; VVV provides the quiescent reference and the light-curve shape that a two-epoch measurement cannot.
- **Matching and controls.** 49,968 matches (91–94% of usable VVV sources) with a per-field frame-offset correction (VVV-DR5 vs Roman ≈ (−0.06, +0.13)″, measured coherently across the field) and a full-catalog, brightest-within-0.35″ matching rule — after discovering that clean-flag-only matching fabricates false faders (bright stars disproportionately fail PSF flags, so their VVV counterparts grab fainter neighbours). A random-position control sets the chance-match expectation: 3.7 risers and 27.6 faders expected in the clean band.
- **The candidate's individual evidence.** A flat, quiescent 161-epoch VVV light curve at Ks = 13.9 (no prior eruptive history within 2010–2015); +2.34 mag brighter at the Roman epoch; red in both surveys (VVV J−Ks = 3.21; Roman F184−F213 = 2.42 against the 0.5–0.7 stellar locus measured in these fields); isolated (no bright neighbour within the matching radius); clean quality flags in both catalogs. Two independent surveys, five filters, one decade.
- **The fader tail is honestly rejected as FUor science.** Chance matching is intrinsically fader-asymmetric (27.6 of 49 expected); all 85 light-curve-bearing candidates are flat through 2015 (the change post-dates VVV coverage); known contaminants (the in-footprint Lucas microlens correctly vanished below Roman's reach; dipping giants; long-period variables) plausibly account for the ~15-star excess. The duty-cycle limit therefore rests on the riser side alone, where the control is clean.

## Measured

| Quantity | Value |
| --- | --- |
| Footprint | 12 stratified Roman GC skycells, 0.0700 deg² |
| Matches | 49,968 (91–94% of usable VVV sources) |
| Baseline | VVV 2010.3–2015.7 (median 161 epochs/source) × Roman 2026-10-08 |
| Clean band | Ks 13.5–15.5, N = 17,611 |
| Risers (Δ ≥ 1.5 mag brighter-now) | 1 observed vs 3.7 chance-expected |
| Faders | 49 observed vs 27.6 chance-expected (rejected as FUor science) |
| Burst-onset rate (95% CL) | < 2.0×10⁻⁵ /matched star/yr |
| Per-YSO rate (95% CL) | < 8.1×10⁻⁴ /YSO/yr (SFR-based NSD parent, N = 437) |
| FUor duty cycle | < 4.0% (for τ_on = 50 yr) |
| Candidate amplitude | +2.34 mag (Ks 13.9 → F213 11.56) |
| Candidate colors | VVV J−Ks = 3.21; Roman F184−F213 = 2.42 (locus 0.5–0.7) |

## Inferred
- **One candidate is exactly what a sparse-duty-cycle population looks like.** The all-stars-burst scenario at 2–3% duty cycle would predict several risers in this band; one was found — consistent with both it and the clump-fed-only picture at this sample size, and the first time the discrimination has been attempted on a decade baseline in the Galactic Center.
- **The candidate is consistent with a FUor-type eruption that began after VVV coverage ended** — but the recovering-dipper alternative (a nuclear-disc giant caught rising out of a dimming event, the degeneracy quantified in the fleet's VVV classifier work) is explicitly live. The discriminating test is staged: unTimely WISE mid-infrared epochs (16 W1 + 16 W2 at the tile) — a mid-IR brightening confirms an eruption; a flat mid-IR track favours extinction recovery.
- **The methodology transfers directly to the Roman Galactic Plane Survey:** the frame-offset correction, the matching rule, and the chance-match control are now scripted and validated for the 2028 eruptive-variable program.

## Confidence
- **High** in the machinery: match rates, frame correction, controls, and the candidate's individual photometry are all printed and reproducible; the microlens and fader-tail behaviors match expectation.
- **Medium** in the duty-cycle value: the parent normalization (SFR-based NSD YSO count) carries a factor ~2, and riser censoring (eruptions that began and ended between surveys) is stated rather than corrected.
- **That the baseline is first:** VVV ended its GC monitoring in 2015; Roman began observing in 2026; this fusion was executed on 2026-12-12, the first day both datasets were simultaneously public.

## Where everything lives
Full report: `glm/pilots/56-embers-in-time.md`; scripts (`eit*.py`) + stdout: `glm/pilots/data/analysis/`; matched-source tables: `glm/pilots/data/ember_time/`; companion findings: `roman-carina-eruptive-census-null` (the short-baseline census), `joint-pta-gaia-roman-sgwb-spectrum` (repo pmcao/sky, branch glm-roman-program).
