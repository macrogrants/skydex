---
id: tess-1230-uncovered-galaxies-kilonova-null
name: "1,230 TESS galaxies never searched before: kilonova null with end-to-end injections"
batch_count: 1230
short_description: "No kilonova in 470 galaxy-years of TESS data on 1,230 nearby galaxies, plus 37 GW alerts and 6 short GRBs"
claim: >-
  A whole-galaxy TESS FFI difference-imaging search of 1,230 nearby (≤ 60 Mpc) GLADE+ galaxies that none of the three
  earlier kilonovae-in-tess entries covered (6,475 galaxy-sectors, 470 galaxy-years, 577 northern) finds 0 kilonova
  candidates. Two numbers are given, both measured end to end with 17,810 injections pushed through the full vetting
  chain: the pre-registered vetoes give a weak limit, R95 < 1.08 per MWEG per year for AT2017gfo-like events, and a
  clearly labelled post-hoc variant gives R95 < 0.089 per MWEG per year (< 1.0e6 Gpc^-3 yr^-1). A targeted 0–10 day
  pass on 37 LVK alerts (including GW190425) and 6 short GRBs is also null, and the native-cadence channel recovers the AT2026angk GRB
  afterglow at z = 30.
claim_type: null-result
kind: kilonova search
uat:
  - Gamma-ray bursts
  - Transient detection
  - Gravitational wave sources
  - Neutron stars
moving: false
hunt: kilonovae-in-tess

discoverer: "Danielius Stasiulis (@xndanius)"
discovered_date: "2026-12-19"

viewer: data-plot
images:
  cutout: null
  cutout_label: null
  figure: "findings/assets/tess-1230-uncovered-galaxies-kilonova-null/fig3_injection_recovery.jpg"
  figure_caption: "End-to-end recovery of injected GW170817-like kilonovae against distance, for three vetting levels"
  figures:
    - src: "findings/assets/tess-1230-uncovered-galaxies-kilonova-null/fig1_sky_coverage.jpg"
      caption: "Galaxies searched: this entry (blue), the three earlier entries (red), GW-targeted (green), short-GRB (orange), AT2026angk (star)"
    - src: "findings/assets/tess-1230-uncovered-galaxies-kilonova-null/fig2_depth.jpg"
      caption: "Median 5-sigma depth against bin size, by FFI cadence"
    - src: "findings/assets/tess-1230-uncovered-galaxies-kilonova-null/fig4_rate_limits.jpg"
      caption: "AT2017gfo-like rate limits: earlier best entry, this search (pre-registered), this search (post hoc)"
    - src: "findings/assets/tess-1230-uncovered-galaxies-kilonova-null/fig5_at2026angk_control.jpg"
      caption: "Positive control: AT2026angk / GRB 261026B in Sector 109 at native 200-s cadence (peak z = 30.4 at +0.16 h)"
    - src: "findings/assets/tess-1230-uncovered-galaxies-kilonova-null/fig6_sn_controls.jpg"
      caption: "Known-supernova controls with the unchanged pipeline (none recovered; honest failure)"
    - src: "findings/assets/tess-1230-uncovered-galaxies-kilonova-null/fig7_NGC2577_asteroid_6150_Neukum.jpg"
      caption: "Best-looking post-hoc survivor (NGC 2577, S72): main-belt asteroid (6150) Neukum at its stationary point"

coords: null
identifiers: ["DOI 10.5281/zenodo.25416381 (data and code)", "AT2026angk", "GRB 261026B", "GW230529 (S230529ay)", "(6150) Neukum"]

summary_rows:
  - label: galaxies (new)
    value: "1,230 (577 northern), 6,475 galaxy-sectors"
  - label: exposure
    value: "470 galaxy-yr; 161.3 MWEG-yr raw"
  - label: depth (5σ, median)
    value: "17.4 native · 18.8 (2 h) · 19.4 (12 h) TESS mag"
  - label: end-to-end efficiency (M_T = −16)
    value: "1.7% pre-registered · 24% post hoc"
  - label: R95 AT2017gfo-like
    value: "< 1.08 (pre-registered) · < 0.089 (post hoc) MWEG⁻¹ yr⁻¹"
  - label: targeted
    value: "37 LVK alerts (22,207 galaxy-days) + 6 short GRBs: 0 candidates"
  - label: positive control
    value: "AT2026angk recovered, native z = 30.4"

viewer_data:
  plot:
    mode: scatter
    x_label: "distance (Mpc)"
    y_label: "end-to-end recovery fraction, peak M_T = −16"
    series:
      - label: "triggered (before vetting)"
        points: [[15, 0.675], [25, 0.652], [35, 0.651], [45, 0.582], [55, 0.546]]
      - label: "post-hoc vetoes (v3)"
        points: [[15, 0.260], [25, 0.306], [35, 0.281], [45, 0.253], [55, 0.214]]
      - label: "pre-registered vetoes (v2)"
        points: [[15, 0.000], [25, 0.017], [35, 0.014], [45, 0.016], [55, 0.019]]

reproduce:
  command: "python3 findings/code/tess-1230-uncovered-galaxies-kilonova-null/run_v2.py targets_all_uncovered_le60.csv results_v2 cut && python3 findings/code/tess-1230-uncovered-galaxies-kilonova-null/aggregate_v2.py results_v2 && python3 findings/code/tess-1230-uncovered-galaxies-kilonova-null/aggregate_v3.py results_v2"
  files:
    - path: findings/code/tess-1230-uncovered-galaxies-kilonova-null/knpipe.py
      label: "Difference-imaging pipeline, search, vetting metrics and injections"
    - path: findings/code/tess-1230-uncovered-galaxies-kilonova-null/run_v2.py
      label: "Driver: search + injections per cutout"
    - path: findings/code/tess-1230-uncovered-galaxies-kilonova-null/aggregate_v2.py
      label: "Pre-registered vetoes + 4 checks, end-to-end efficiency, rate limits"
    - path: findings/code/tess-1230-uncovered-galaxies-kilonova-null/aggregate_v3.py
      label: "Post-hoc variant (relaxed coincidence and recurrence vetoes)"
    - path: findings/code/tess-1230-uncovered-galaxies-kilonova-null/tgt_analyze_par.py
      label: "GW/GRB targeted pass: 0-10 d windows and native-cadence check"
    - path: findings/code/tess-1230-uncovered-galaxies-kilonova-null/targets_all_uncovered_le60.csv
      label: "Target list (GLADE+), with separation from earlier entries' hosts"
    - path: findings/code/tess-1230-uncovered-galaxies-kilonova-null/candidates_manual_vetting_v3.csv
      label: "The 23 post-hoc survivors with by-eye verdicts"
    - path: findings/code/tess-1230-uncovered-galaxies-kilonova-null/injection_recovery_end_to_end.csv
      label: "End-to-end injection recovery, pre-registered (v2)"
    - path: findings/code/tess-1230-uncovered-galaxies-kilonova-null/injection_recovery_end_to_end_by_distance.csv
      label: "End-to-end recovery by distance (v2)"
    - path: findings/code/tess-1230-uncovered-galaxies-kilonova-null/injection_recovery_end_to_end_v3.csv
      label: "End-to-end injection recovery, post hoc (v3)"
    - path: findings/code/tess-1230-uncovered-galaxies-kilonova-null/injection_recovery_end_to_end_by_distance_v3.csv
      label: "End-to-end recovery by distance (v3)"
    - path: findings/code/tess-1230-uncovered-galaxies-kilonova-null/results_gw_coverage.csv
      label: "GW-targeted coverage per galaxy-sector"
  repo: "https://doi.org/10.5281/zenodo.25416381"
  data_inputs: "MAST TESScut 15x15 FFI cutouts (Sectors 1-110); GLADE+ (VizieR VII/291); GraceDB public superevents and skymaps; Swift GRB table; Fermi GBM burst catalog (HEASARC). Full package: doi:10.5281/zenodo.25416381"

credit:
  observed_by: "NASA TESS (FFIs via MAST TESScut)"
  measured_by: "Danielius Stasiulis, with AI assistance (Anthropic Claude) for code and analysis"
  found_by: "Danielius Stasiulis, with AI assistance (Anthropic Claude)"

data:
  survey: "TESS FFIs; GLADE+; LVK GraceDB; Swift/BAT+XRT; Fermi/GBM"
  release: "TESS Sectors 1–110; GLADE+ v1; GraceDB O3–O4 public alerts"
  usage_rules: "public archival data"

known_check:
  date: "2026-12-19"
  sources: ["TNS cone 60\"", "AAVSO VSX 60\"", "ALeRCE/ZTF 30\"", "JPL SB-Ident (geocentric, 0.25 deg)", "JPL Horizons from TESS (500@-95)", "earlier kilonovae-in-tess entries (host overlap)"]
  result: "No kilonova candidate. All 23 post-hoc survivors explained as artefacts, variable stars or one asteroid ((6150) Neukum); 0 of 1,230 hosts within 120\" of any earlier entry's host."

reported_to: "not yet"
---

## Plain-language summary
Kilonovae, the glow from merging neutron stars, should occasionally go off in nearby galaxies that the TESS satellite happens to be watching. We checked 1,230 nearby galaxies that nobody had searched before, plus galaxies in the days after 37 gravitational-wave alerts and 6 short gamma-ray bursts, and found none. This sets a limit on how common they are, and we are explicit about how much that limit depends on our vetting choices.

## Introduction
Three earlier `kilonovae-in-tess` entries searched 414 galaxies, mostly southern, using the nuclear pixels: [`tess-ffi-nearby-galaxy-kilonova-search-and-rate-bound`](https://skydex.org/tess-ffi-nearby-galaxy-kilonova-search-and-rate-bound), [`tess-cvz-extended-kilonova-null`](https://skydex.org/tess-cvz-extended-kilonova-null) and [`tess-sn2026aaoq-335gal-kilonova-null`](https://skydex.org/tess-sn2026aaoq-335gal-kilonova-null). Separately, TESSELLATE (Roxburgh, Ridden-Harper et al. 2025, built on TESSreduce, Ridden-Harper et al. 2021) recently found the first TESS short-GRB optical counterpart, AT2026angk (GCN 46441; Freeburn et al.). Our search differs in three ways: it targets the days-long kilonova timescale rather than minutes-long afterglows, it is galaxy-targeted and stacks from native cadence up to 12 h, and it searches every pixel box within 95″ of each galaxy rather than only the nucleus.

## Methods
- **Data and difference light curves.** TESScut 15×15 FFI cutouts. Each pixel is regressed against an off-galaxy ring, pointing offsets fitted on outer pixels only, and 4 outer-pixel PCA modes.
- **Search.** Every 2×2 box within 4.5 px is searched with kilonova and SN-rise matched filters on 2 h bins, plus a 12 h generic channel. A trigger needs SNR ≥ 6.
- **Vetting.** Pre-registered vetoes (gap/edge, cross-galaxy coincidence, off-galaxy signal, dipole, centroid motion, systematics correlation, recurrence), plus four checks frozen after the first by-eye look (FWHM < 3 h, near any gap, core dipole, any-camera coincidence). The post-hoc variant only relaxes the coincidence and recurrence logic.
- **Efficiency.** 17,810 GW170817-like injections at each galaxy's distance were pushed through exactly the same vetting, with context from the 10,325 real triggers.
- **Controls.** AT2026angk (positive control) and three known supernovae.

## Results
No kilonova candidate survives.

| | Pre-registered (v2) | Post hoc (v3) |
|---|---:|---:|
| Survivors → by-eye verdict | 0 | 23 → all rejected (one is asteroid (6150) Neukum, matched to 1 px with a TESS-centred ephemeris) |
| End-to-end efficiency, M = −16 / −15 / −14 | 1.7% / 1.8% / 0.5% | 24% / 12% / 2.7% |
| R95, AT2017gfo-like (MWEG⁻¹ yr⁻¹) | < 1.08 | < 0.089 (< 1.0×10⁶ Gpc⁻³ yr⁻¹) |

- **Targeted pass:** 37 LVK alerts and 6 short GRBs. First pass (18 significant alerts: 12 ADVOK, 6 later retracted): 1,514 galaxy-sectors, 10,431 galaxy-days in 0–10 d windows, 686 window triggers, 2 automatic survivors, both rejected; one of them precedes GW230529. Second pass (19 alerts, added 2026-12-19, see Corrections): 1,854 galaxy-sectors, 11,776 galaxy-days, 638 window triggers; 0 pre-registered survivors (0.7 expected from null windows), 2 post-hoc survivors (3.1 expected), both rejected.
- **AT2026angk:** the native-cadence channel detects it at z = 30.4, 0.16 h after the GRB.

## Discussion
- **The pre-registered vetoes are the weak link.** At ~10k noise triggers, "another galaxy triggered within a day" and "this pixel triggered in another sector" delete ~95% of real injected events. The honest pre-registered limit is therefore weaker than the earlier best (< 0.266). The post-hoc limit is ~3× tighter, but it should be read as a post-hoc variant.
- **Supernova controls failed.** The unchanged pipeline recovered none of SN 2020fqv, SN 2023bee or SN 2018fhw (gap-straddling or weeks-long rises), so the kilonova efficiency rests on the injections. Injections use a Gaussian PSF, not the SPOC PRF.
- **GW-pass depth.** GW galaxies at ~100–145 Mpc are only probed for events brighter than M ≈ −17. GW190425 (~157 Mpc) is probed only weakly: median 6 h depth 19.4 mag against an expected AT2017gfo-like peak of ~20.0 mag, with 1.4% of its sky probability on TESS silicon.
- **Decisive next step.** A coincidence veto that models CCD-wide systematics instead of counting other galaxies' triggers, plus an automatic TESS-centred asteroid veto.
- **Data and code.** Full tables, figures and scripts: Zenodo, doi:10.5281/zenodo.25416381.
- **AI assistance.** Code, analysis and this text were produced with AI assistance (Anthropic Claude), under the direction of Danielius Stasiulis.

## Corrections
- 2026-12-19: The first version said the targeted pass covered "18 LVK alerts". Those were the significant public alerts that passed our filter, not every alert with a neutron star. GW190425 (S190425z) should have been among them but was dropped by a software error: its sky-map file was gzip-compressed and our reader failed. A second pass with the same pipeline and vetoes now reads its multi-order sky map correctly and adds 19 alerts: GW190425; GW200105 and GW200115; the sub-solar-mass candidate S251112cm, whose southern lobe falls on TESS Sector 98 (1.2% of its probability, 8 galaxies at 28–103 Mpc, 200 s cadence, 3 days of pre-merger baseline); S250818k; and 14 other low-significance O4 alerts with nonzero NS probability and mean distance ≤ 150 Mpc. Totals: 37 alerts, 3,368 galaxy-sectors, 22,207 galaxy-days. The result is unchanged: 0 pre-registered survivors, and every post-hoc survivor was rejected. For GW190425 the one post-hoc survivor rises before the merger time and repeats at the next orbit start. For S251112cm, single-frame spikes near the merger time come from a detector-wide burst of particle hits on 11–12 Nov 2025 seen in all eight cutouts, not from a source. For S230825bf the survivor starts 9 days after the merger, at the galaxy core, just before a data gap. The AT2026angk positive control, re-run with the same code, is unchanged.
