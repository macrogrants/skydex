---
id: tess-whole-archive-self-lensing-bh-limit
name: "Whole-Archive Blind 2-Minute TESS Self-Lensing Black Hole Search (97 Sectors, 1.22M Star-Sectors)"
short_description: "Blind 97-sector TESS 2-min search (1.22M bright star-sectors, 83,799 star-yr): 4/4 Tier-1 refuted, f_SLB < 1.34e-5"
subtitle: "97/99 TESS sectors · 1,224,304 bright star-sectors (416,751 stars) · 4/4 Tier-1 refuted · f_SLB,edge-on < 1.34×10^-5"
claim: "A Gaia-orbit-independent blind GPU single-pulse search of 97 of 99 NASA TESS 2-minute SPOC sectors (S1–16, S18–19, S21–99; 1,591,161 FITS light curves yielding 1,224,304 bright T <= 12.5 star-sectors across 416,751 unique stars and 83,799 star-years) blindly recovers 8 periodic eccentric heartbeat binaries and rejects 4,756 moving Solar System asteroids via Target Pixel File vetting, reducing 161,713 raw triggers to 4 visually verified Tier-1 symmetric brightening candidates (TIC 19068998, TIC 257246725, TIC 137839572, TIC 455737585). Complete forensic auditing (spacecraft-jitter-corrected MOM_CENTR − POS_CORR centroid S-curves, 15-min TPF difference-image drift, Gaia DR4 nss_two_body_orbit, and exact finite-source limb-darkened self-lensing shape fits) decisively refutes all 4/4 Tier-1 candidates: three show moving foreground point-source centroid dipoles (+7.6σ, −4.4σ, +7.5σ slopes; 0.45–1.63 px TPF pre-to-post shifts, with TIC 19068998 additionally excluded at 21.3σ by its Gaia DR4 orbit inclination i = 120.90 ± 1.45 deg), and TIC 455737585 (T = 5.11) is a saturated CCD bleed/background-spike artifact (SAP_BKG +7.03σ, r_psf = 0.378, 88.6σ FSLD shape rejection, amplitude-mismatched S17/S57/S84 repeats). The clean zero-candidate null places Gaia-independent 95% C.L. edge-on occurrence bounds of f_SLB,edge-on(10 M_sun, P=100 d) < 1.34×10^-5 and f_SLB,edge-on(5 M_sun, P=100 d) < 1.68×10^-5."
claim_type: null-result
status: candidate
kind: self-lensing-black-hole-null
hunt: self-lensing-bh-tess
uat:
  - "Stellar mass black holes"
  - "Gravitational lensing"
  - "Binary stars"
  - "Compact objects"
  - "Gravitational microlensing"
moving: false
discoverer: "Brian Jordan (@bcjordan)"
discovered_date: "2026-12-21"
viewer: figure
images:
  figure: findings/assets/tess-whole-archive-self-lensing-bh-limit/figure.webp
  figure_caption: "(a) 97-sector blind 2-min SPOC vetting funnel from 1.22M bright star-sectors to 4 Tier-1 candidates and 0 surviving self-lensing BHs after forensic audit. (b) Complete 4/4 Tier-1 forensic refutation diagnostics (MOM−POS slope, TPF pre-to-post shift, and FSLD flat-top shape rejection). (c) Eight periodic eccentric heartbeat binaries blindly recovered across the archive. (d) Gaia-independent 95% C.L. edge-on self-lensing occurrence bounds for 10, 5, and 1.4 M_sun lenses."
  crosshair: false
  scale_label: "97-sector blind TESS 2-min self-lensing BH funnel, 4/4 Tier-1 forensic audit, and 95% upper limits"
  cutout_label: "97-sector survey overview and 4/4 Tier-1 centroid S-curve forensics"
  cutouts:
    - src: findings/assets/tess-whole-archive-self-lensing-bh-limit/figure.webp
      label: "97-sector funnel (1.22M star-sectors), 4/4 Tier-1 refutations, 8 heartbeat binaries, and 95% C.L. bounds"
    - src: findings/assets/tess-whole-archive-self-lensing-bh-limit/tier1_centroid_forensics.webp
      label: "MOM_CENTR − POS_CORR centroid S-curves for all 4 Tier-1 stars (TIC 19068998, 257246725, 137839572, 455737585)"
coords: null
identifiers:
  - "TIC 19068998"
  - "TIC 257246725"
  - "TIC 137839572"
  - "TIC 455737585"
  - "TIC 394248317"
summary_rows:
  - label: blind footprint
    value: "97/99 TESS sectors · 1,224,304 star-sectors"
    dim: "416,751 unique bright (T <= 12.5) stars · 83,799 star-yr · zero Gaia-orbit prerequisite"
  - label: positive controls
    value: "SLB6 (+10.82σ) · 8 heartbeat binaries"
    dim: "SLB5 detected (+24.35σ) but flagged by single-pulse dip/shoulder veto; 4,756 asteroids caught via TPF"
  - label: Tier-1 forensics
    value: "4 / 4 Tier-1 candidates decisively refuted"
    dim: "3 moving-source S-curves (+7.6σ, −4.4σ, +7.5σ) + DR4 i=120.9° (21.3σ) + 1 T=5.1 bleed/bkg artifact"
  - label: 95% UL (10 M_sun)
    value: "f_SLB,edge-on < 1.34×10^-5 (P=100 d)"
    dim: "< 4.88×10^-5 at P=365 d (N_eff = 224,354 / 61,425; ε = 0.733)"
  - label: 95% UL (5 & 1.4 M_sun)
    value: "< 1.68×10^-5 (5 M_sun) · < 2.94×10^-5 (1.4 M_sun)"
    dim: "At P = 100 d (clean N_BH = 0 null; ε = 0.583 / 0.333)"
reproduce:
  command: "python3 findings/code/tess-whole-archive-self-lensing-bh-limit/reproduce.py"
  files:
    - path: findings/code/tess-whole-archive-self-lensing-bh-limit/reproduce.py
      label: "Pure-stdlib verification of 97-sector funnel, 4/4 Tier-1 refutations, N_eff, and 95% upper limits"
    - path: findings/code/tess-whole-archive-self-lensing-bh-limit/summary.json
      label: "97-sector mission totals, positive/negative controls, and headline occurrence bounds"
    - path: findings/code/tess-whole-archive-self-lensing-bh-limit/vetting_funnel.csv
      label: "11-stage vetting funnel merging 28-sector and 69-sector runs to 0 final candidates"
    - path: findings/code/tess-whole-archive-self-lensing-bh-limit/tier1_complete_audit.csv
      label: "Complete centroid S-curve, TPF drift, Gaia DR4, and FSLD forensic audit of all 4 Tier-1 stars"
    - path: findings/code/tess-whole-archive-self-lensing-bh-limit/heartbeat_binaries.csv
      label: "All 8 blindly recovered periodic eccentric heartbeat binaries"
    - path: findings/code/tess-whole-archive-self-lensing-bh-limit/upper_limits.csv
      label: "Calibrated 95% C.L. edge-on occurrence bounds across 1.4, 5, and 10 M_sun at P = 100 and 365 d"
  repo: null
  data_inputs: "Public NASA TESS SPOC 2-minute light curves (_lc.fits) and Target Pixel Files (_tp.fits) streamed ephemerally from AWS S3 stpubdata across 97 sectors (S1–16, S18–19, S21–99), ESA Gaia DR3/DR4 TAP (nss_two_body_orbit, nss_acceleration_astro, nss_masses), SIMBAD, JPL Horizons (500@-95), and MPCORB.DAT.gz."
credit:
  observed_by: "NASA TESS Mission (SPOC 2-minute archive via MAST / AWS S3 stpubdata); ESA Gaia DR3 & DR4"
  measured_by: "Brian Jordan (@bcjordan), with AI-assisted GPU matched-filter and forensic audit pipelines"
  found_by: "Brian Jordan (@bcjordan), with AI-assisted analysis"
data:
  survey: "TESS SPOC 2-minute archive; ESA Gaia DR3 & DR4"
  release: "TESS Sectors 1–16, 18–19, 21–99 (97/99 sectors, 1,591,161 FITS); Gaia DR4 NSS"
  usage_rules: "Public archival NASA TESS SPOC and ESA Gaia data; derived summary tables and figures only."
known_check:
  date: "2026-12-21"
  sources:
    - "Prior Skydex self-lensing-bh-tess entries (all Gaia DR4 NSS orbit-targeted; zero blind whole-archive 2-min searches)"
    - "Kawahara et al. 2026 (arXiv:2612.16695) and Yamaguchi et al. 2024 (arXiv:2410.13939)"
    - "ESA Gaia DR4 TAP (gaiadr4.nss_two_body_orbit, nss_acceleration_astro, nss_masses), SIMBAD, JPL Horizons (500@-95)"
  result: "Complementary to all Gaia-led self-lensing-bh-tess searches by requiring zero prior Gaia orbit. All 4/4 blind Tier-1 survivors are decisively refuted; zero self-lensing black hole binaries remain."
reported_to: "not yet"
---

## Plain-language summary

When a dormant black hole passes directly in front of its companion star, gravity bends the starlight into a brief, symmetric, flat-topped brightening called a self-lensing pulse. Instead of restricting to binaries with pre-solved Gaia orbits, we ran a blind GPU search across 97 of 99 NASA TESS 2-minute sectors covering 1.22 million bright star-sectors, refuted all four visually surviving candidates via centroid-motion, Gaia DR4, and pulse-shape forensics, and bounded edge-on 10-solar-mass self-lensing black hole binaries below 1.34 × 10⁻⁵ per bright star at 100-day periods.

## Introduction

Prior entries in the `self-lensing-bh-tess` hunt targeted pre-selected Gaia DR4 non-single-star orbits, which miss long-period, low-astrometric-SNR, or unmodeled binaries. Here we execute a Gaia-orbit-independent blind GPU single-pulse search of `97 / 99` TESS 2-minute SPOC sectors (`S1–16, S18–19, S21–99`; `S17` and `S20` omitted due to incomplete manifest coverage), testing the entire bright ($T \le 12.5$) 2-minute archive directly.

## Methods

We streamed `1,591,161` SPOC 2-minute `_lc.fits` files ephemerally from AWS S3 (`stpubdata`) onto NVIDIA T4 GPUs (`1,242.9 LC/s/GPU`), analyzing `1,224,304` bright ($T \le 12.5$, $\ge 400$ cadences) star-sectors across `416,751` unique TICs (`83,799` star-years) with 9 limb-darkened templates (`2–36 hr`, `SNR >= 8.0`). Automated vetoes removed shoulder jumps, `PDCSAP`/`SAP` mismatches, dips/oscillations, FRED flares, sector clusters, periodic/recurring signals (`LS > 0.25`), and `4,952` Target Pixel File (`_tp.fits`) / `SAP_BKG` contaminants (`4,756` moving asteroids). Folded controls recovered `SLB6` (`TIC 382044802`, `+307.6 ppm`, `10.82σ`, passing all vetoes) and detected `SLB5` (`TIC 272090787`, `24.35σ`, flagged by our single-pulse shoulder/dip veto from ellipsoidal modulation); synthetic single-pulse injections calibrated efficiencies $\epsilon_{10\,M_\odot} = 0.733$, $\epsilon_{5\,M_\odot} = 0.583$, and $\epsilon_{1.4\,M_\odot} = 0.333$. Visually verified Tier-1 survivors underwent jitter-corrected centroid S-curve (`MOM_CENTR − POS_CORR`) slope tests against out-of-pulse controls, 15-min TPF difference-image drift, TESS-centric (`500@-95`) `MPCORB` + Horizons checks, Gaia DR4 NSS queries, and exact finite-source limb-darkened (FSLD) fits.

## Results

The blind search recovered **8 periodic eccentric heartbeat binaries** (`P = 8.79–19.54 d`; `heartbeat_binaries.csv`) and reduced `161,713` raw triggers to **4 visually verified Tier-1 candidates**, all **4 / 4** decisively refuted:

| TIC ID | Sec | $T$ / $b_{\text{ecl}}$ | In-Pulse `MOM−POS` (vs. Ctrl) | TPF Pre→Post | Gaia DR4 & RV | Shape vs. FSLD | Verdict |
| :--- | :---: | :---: | :--- | :---: | :--- | :--- | :--- |
| `19068998` | S46 | 8.41 / −4.8° | **`+7.6σ` X** (`8.2σ` dipole; ctrl `p=0.64`) | `0.45 px` | **`P=3,510 d, i=120.9±1.5°` (`21.3σ`)** | $\beta=1.57$; Flat `+229` (`15.1σ`) | **REFUTED** (Moving source + DR4 orbit) |
| `257246725` | S70 | 9.00 / +2.5° | **`−4.4σ` X** (ctrl `+0.7/+0.9σ`), `−7.3σ` Y | **`0.48 px`** (`+3.4σ`) | Single (`RUWE=0.94`, `RV=2.1`) | $\beta=3.05$; Flat `+181` (`13.4σ`) | **REFUTED** (Moving source `2.5"/hr`) |
| `137839572` | S96 | 8.98 / −10.2° | **`+7.5σ` X** (`8.1σ` S-curve; ctrl `−1.4σ`) | **`1.63 px`** (`34.1"`) | Single (`RUWE=1.00`, `RV=1.8`) | $\beta=3.36$; Flat `+25` (`5.0σ`) | **REFUTED** (Moving source `7.3"/hr`) |
| `455737585` | S57 | 5.11 / +34.0° | Flat (`+1.0σ`), **`SAP_BKG +7.03σ`** | `0.11 px`; **`r_psf=0.38`** | Single (`RUWE=0.99`, `RV=1.0`, `N=22`) | $\beta=1.64$; Flat **`+7,847` (`88.6σ`)** | **REFUTED** (`T=5.1` bleed/glint; S17/57/84) |

With `N_BH = 0` ($\mu_{95} = 3.00$) and $N_{\text{eff}} = 1{,}224{,}304 \times (25.0\text{ d}/P) \times \epsilon$, the clean 95% C.L. edge-on occurrence bounds are:

| Lens Mass | Period $P$ | Effective Stars $N_{\text{eff}}$ | Clean 95% UL ($N_{\text{BH}} = 0$) | Pre-Audit UL ($N = 4$) |
| :--- | :---: | ---: | :---: | :---: |
| 10.0 $M_\odot$ (BH) | 100 d | 224,354 | **$< 1.34 \times 10^{-5}$** | $< 4.08 \times 10^{-5}$ |
| 10.0 $M_\odot$ (BH) | 365 d | 61,425 | **$< 4.88 \times 10^{-5}$** | $< 1.49 \times 10^{-4}$ |
| 5.0 $M_\odot$ (BH) | 100 d | 178,442 | **$< 1.68 \times 10^{-5}$** | $< 5.13 \times 10^{-5}$ |
| 5.0 $M_\odot$ (BH) | 365 d | 48,855 | **$< 6.14 \times 10^{-5}$** | $< 1.87 \times 10^{-4}$ |
| 1.4 $M_\odot$ (NS/WD) | 100 d | 101,923 | **$< 2.94 \times 10^{-5}$** | $< 8.98 \times 10^{-5}$ |
| 1.4 $M_\odot$ (NS/WD) | 365 d | 27,905 | **$< 1.07 \times 10^{-4}$** | $< 3.28 \times 10^{-4}$ |

## Discussion

Slow-moving foreground sources (`2.5–7.3"/hr`, uncataloged in `MPCORB.DAT.gz`) slipped past our `0.25 px` core-window TPF veto on all three low-latitude Tier-1 stars (`TIC 19068998`, `257246725`, `137839572`), but were immediately exposed at `4.4σ–8.2σ` by the `MOM_CENTR − POS_CORR` S-curve slope test; adding this S-curve check plus `r_psf` / `SAP_BKG` gating directly to automated pipelines removes both slow movers and saturated bleeds. Caveats: our `SLB5` control honesty check shows single-pulse dip/shoulder vetoes lose sensitivity on ellipsoidal variables, and our limits constrain edge-on ($|\cos i| \lesssim R_*/a$) bright ($T \le 12.5$) SPOC stars. Extending blind S-curve-vetted searches to full-frame QLP/TGLC light curves ($\sim 10\times$ more stars) is the direct next step.
