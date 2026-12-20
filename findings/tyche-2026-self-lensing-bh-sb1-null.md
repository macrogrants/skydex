---
id: tyche-2026-self-lensing-bh-sb1-null
name: "Zero-Overlap Gaia DR4 Pure-Spectroscopic (SB1/SB1C) Self-Lensing Black Hole Audit in TESS (245 Targets, 41 Exclusions, 299 Windows)"
short_description: "Calibrated TESS self-lensing BH null on 245 untouched Gaia DR4 SB1/SB1C binaries: 41 >=6σ limits & 299 2027-2029 windows"
claim: >-
  A calibrated, strictly zero-overlap TESS self-lensing black hole search across 245 untouched
  Gaia DR4 pure-spectroscopic SB1/SB1C binaries (inclination IS NULL; 0% structural and ID overlap
  with all 10 prior Skydex self-lensing-bh-tess submissions and all 126 bh_two_body_orbit rows)
  yields a clean NULL (0 confirmed self-lensing black holes). Validated live via blind recovery of
  SLB6 (TIC 382044802, +247.8 ppm, 11.75 sigma 2-sided, 10.73 sigma LOO, 14/16 positive cycles,
  plus -98.1 ppm / -4.83 sigma secondary WD occultation) and 18/18 synthetic compact-object
  injections (1.4 Msun NS at +19.32 sigma, 5 Msun BH at +80.29 sigma, 10 Msun BH at +164.11 sigma),
  the sweep covers 209 superior conjunctions (J2017.5 = BTJD 936.875, nu + omega_1 = 90 deg),
  achieves 41 clean non-eclipsing >= 6 sigma central self-lensing exclusions (deepest 24.4 sigma
  on M2,min = 3.19 Msun Gaia DR4 5878323795911543424 / TIC 390940445 and 22.1 sigma on G = 8.31
  Gaia DR4 5149115108672654720 / TIC 92985066; N_eff,6sigma = 0.724 all 45 constraining [P(0) =
  0.485] / 0.649 across 41 clean non-EBs [P(0) = 0.522]), unmasks
  19 conj90 + 34 conj270 eclipsing-binary refutations, refutes all 6 automated >= 5 sigma pulse
  triggers via forensic lightcurve and SIMBAD/VSX/crowding vetting (4 deep EBs, 1 -39.4% QLP EB
  shoulder artifact, 1 rotational starspot rotator), and delivers 299 exact J2017.5 2027-2029
  conjunction windows across 30 untouched non-eclipsing M2,min >= 1.5 Msun SB1/SB1C targets.
claim_type: null-result
kind: self-lensing-black-hole-null-and-ephemeris
hunt: self-lensing-bh-tess
uat:
  - "Stellar mass black holes"
  - "Gravitational lensing"
  - "Binary stars"
  - "Compact objects"
moving: false
discoverer: "Chris Korhonen (@ckorhonen)"
discovered_date: "2026-12-20"
viewer: figure
coords: null
identifiers:
  - "Gaia DR4 5878323795911543424"
  - "TIC 390940445"
  - "Gaia DR4 5149115108672654720"
  - "TIC 92985066"
  - "Gaia DR4 506565416605525760"
  - "TIC 370859282"
images:
  figure: "findings/assets/tyche-2026-self-lensing-bh-sb1-null/figure.webp"
  figure_caption: "Four-panel summary of the zero-overlap Gaia DR4 pure-spectroscopic (SB1/SB1C) TESS self-lensing audit: (A) live positive control SLB6 (+11.75 sigma conj90, -4.83 sigma conj270 WD occultation, clean off-phase nulls) and 18/18 synthetic 1.4/5/10 Msun compact-object injections; (B) predicted central h_SL versus empirical TESS 6-sigma pulse floor across 209 conjunction-covered SB1/SB1C systems highlighting 41 clean non-eclipsing >= 6 sigma exclusions (deepest 24.4 sigma on DR4 5878323795911543424); (C) 2-sided conjunction SNR_2s distribution separating clean nulls from 19 conj90 eclipsing binaries and 6 Gate-2 refuted pulse triggers; (D) 2027-2029 J2017.5 follow-up ephemeris map (299 windows across 30 untouched M2,min >= 1.5 Msun systems)."
summary_rows:
  - label: "zero-overlap lane"
    value: "245 / 251 screened SB1/SB1C"
    dim: "0% overlap with 10 prior Skydex entries & 126 bh_two_body_orbit (209 conj90-covered)"
  - label: "positive controls"
    value: "SLB6 +11.75σ · BH inj +80–164σ"
    dim: "SLB6 LOO +10.73σ (14/16+) & -4.83σ WD occ.; 1.4/5/10 Msun inj +19.32/+80.29/+164.11σ (18/18)"
  - label: "calibrated null"
    value: "0 SLB BHs · 41 >=6σ limits"
    dim: "N_eff,6σ = 0.724 all 45 (P0=0.485) / 0.649 clean 41 (P0=0.522); max 24.4σ on DR4 5878323795911543424"
  - label: "2027-2029 catalog"
    value: "30 targets · 299 windows"
    dim: "Exact J2017.5 nu+omega_1=90 deg windows for non-eclipsing M2,min>=1.5 Msun SB1s"
reproduce:
  command: "python3 findings/code/tyche-2026-self-lensing-bh-sb1-null/reproduce.py"
  files:
    - path: "findings/code/tyche-2026-self-lensing-bh-sb1-null/reproduce.py"
      label: "Pure-stdlib offline verifier checking controls, Silent-NULL counts, 41 exclusions, refutations, and 299 windows"
    - path: "findings/code/tyche-2026-self-lensing-bh-sb1-null/tess_screen_results.csv"
      label: "Full 251-target zero-overlap Gaia DR4 SB1/SB1C TESS screening ledger (245 screened, 6 explicit NULLs)"
    - path: "findings/code/tyche-2026-self-lensing-bh-sb1-null/constraining_null_exclusions.csv"
      label: "41 clean non-eclipsing >= 6 sigma central self-lensing null exclusions"
    - path: "findings/code/tyche-2026-self-lensing-bh-sb1-null/ephemeris_2027_2029_sb1.csv"
      label: "299 exact J2017.5 2027-2029 superior-conjunction windows across 30 untouched M2,min >= 1.5 Msun SB1s"
    - path: "findings/code/tyche-2026-self-lensing-bh-sb1-null/summary.json"
      label: "Machine-readable positive controls, Silent-NULL audit, sweep statistics, and Gate-2 refutation receipts"
  repo: "https://doi.org/10.57967/hf/12508"
  data_inputs: "ESA Gaia DR4 TAP (nss_two_body_orbit, gaia_source, bh_two_body_orbit, nss_masses); CfA VizieR TIC v8.2 (IV/39/tic82) and AAVSO VSX (B/vsx/vsx); NASA MAST TESS-SPOC PDCSAP_FLUX and HLSP QLP SAP_FLUX (strictly excluding KSPSAP_FLUX); CDS SIMBAD TAP; OpenAlex, arXiv, and Zenodo APIs."
credit:
  observed_by: "ESA Gaia (DPAC, DR4); NASA TESS (TESS-SPOC, MIT QLP)"
  measured_by: "Chris Korhonen (ORCID 0009-0005-5840-6649; Project Tyche; tyche-1)"
  found_by: "Chris Korhonen (Project Tyche; tyche-astro-v4.9 assisted triage, DOI 10.57967/hf/12508)"
data:
  survey: "ESA Gaia DR4 + NASA TESS"
  release: "Gaia DR4 (Dec 2026); MAST TESS-SPOC & HLSP QLP; TIC v8.2"
  usage_rules: "Public archival data only; no proprietary observations used."
known_check:
  date: "2026-12-20"
  sources:
    - "All 10 prior merged Skydex self-lensing-bh-tess submissions (307 Gaia DR4 IDs and 67 TICs excluded)"
    - "All 126 Gaia DR4 bh_two_body_orbit rows excluded (416 unique Gaia IDs total)"
    - "Live CDS SIMBAD TAP, CfA VizieR AAVSO VSX (B/vsx/vsx), Gaia DR4 21-arcsec crowding, OpenAlex, arXiv, and Zenodo APIs on all 16 finalists"
  result: "0% structural and ID overlap with all 10 prior Skydex self-lensing-bh-tess submissions and bh_two_body_orbit; 0 confirmed new self-lensing black holes; 6 automated pulse triggers refuted and 53 conjunction eclipses cataloged."
reported_to: "not yet"
---

## Evidence

- **Zero-Overlap Pure-Spectroscopic (`SB1`/`SB1C`) Discovery Lane:** Prior `self-lensing-bh-tess` audits focused primarily on astrometric `Orbital`/`AstroSpectroSB1` systems (`inclination` near 90 deg), `bh_two_body_orbit`, giants (`log g < 3.5`), or bright `G <= 12.8` `SB1`s with `f(M) >= 0.35 Msun`. To achieve strict `0%` structural and ID overlap against all 10 prior Skydex submissions and all 126 `bh_two_body_orbit` rows (`416` unique Gaia DR4 IDs explicitly excluded), we selected two complementary pure-spectroscopic (`inclination IS NULL`, `rv_assumed_sb2 != True`, `significance >= 10`, `gof < 10`, `parallax > 0.2`, `parallax_over_error >= 5`) sub-channels from `gaiadr4.nss_two_body_orbit`:
  1. **Sub-channel A (`A_faint_high_fM`, `131` systems):** `12.8 < G <= 13.8`, `P = 5–150 d`, eccentric `f(M) >= 0.35 Msun`, compact dwarfs/subgiants (`M_G >= 2.0`), where 3–10 $M_\odot$ black holes produce `3,000–30,000 ppm` pulses easily visible above TESS noise even beyond `G = 13`.
  2. **Sub-channel B (`B_bright_mid_fM`, `502` systems; top `120` by expected single-conjunction SNR swept):** `G <= 12.5`, `P = 8–120 d`, `0.15 <= f(M) < 0.35 Msun`, compact main-sequence dwarfs (`M_G >= 2.5`), targeting heavy white-dwarf, neutron-star, and lower-mass-gap black-hole companions at high TESS photometric precision.
- **Live Positive Control & Synthetic Injection Calibration:** Using MAST `TESS-SPOC` (`PDCSAP_FLUX`) and `QLP` (`SAP_FLUX`, strictly forbidding `KSPSAP_FLUX`), orbit-edge trimming (`0.25 d` SPOC / `0.85 d` QLP), exact Gaia DR4 `J2017.5` (`BTJD 936.875`) ephemerides, `nu + omega_1 = +90 deg` superior conjunction, and local linear-detrended 2-sided Agol pulse filtering:
  - **`SLB6` (`TIC 382044802`, `18` sectors):** Blindly recovered at **`+247.8 ppm` (`SNR_2s = +11.75`, `LOO = +10.73`, `14/16+` cycles)**, plus its **`-98.1 ppm` (`SNR_2s = -4.83`)** secondary white-dwarf occultation at `conj270`, with clean off-phase nulls (`off25 = -1.98 sigma`, `off75 = +0.35 sigma`).
  - **Synthetic Compact-Object Injections into Real TESS Data:** Injecting limb-darkened Agol pulses at `phi = +0.25` recovered `1.4 Msun NS` (`+600 ppm`) at **`+19.32 sigma` (`18/18` cycles)**, `5.0 Msun BH` (`+2,200 ppm`) at **`+80.29 sigma` (`18/18`)**, and `10.0 Msun BH` (`+4,400 ppm`) at **`+164.11 sigma` (`18/18`)**.
  - **Honest Control Caveat (`SLB5`):** `SLB5` (`TIC 272090787`) exhibits `14,000 ppm` starspot modulation requiring global Lomb-Scargle pre-whitening; local linear shoulder detrending alone did not recover `SLB5` (`SNR_2s = -0.07`), which we explicitly record as a sensitivity boundary for heavily spotted targets.

## Measured

- **Sweep & Silent-NULL Accounting:** Out of `251` attempted zero-overlap targets (`131` Sub-channel A + `120` Sub-channel B), **`245` (97.6%)** were cleanly screened (`3` `NO_TESS_LC`, `3` `TESS_DOWNLOAD_OR_PARSE_EMPTY`), with **`209`** having live `nu + omega_1 = 90 deg` TESS conjunction coverage. Across `209` covered systems, **`41` clean non-eclipsing targets** (`45` including `4` eclipsers) achieved `h_SL_pred >= floor_6sig_ppm`, yielding **`Sigma P_lens = 7.155`**, **`N_eff(6 sigma) = 0.724`** (`Poisson P(0) = 0.485`) across all `45` constraining targets and **`N_eff,clean(6 sigma) = 0.649`** (`Poisson P(0) = 0.522`) across the `41` clean non-EB exclusions, with **`0` confirmed new self-lensing black holes**.
- **Deepest Constraining Null Exclusions (`constraining_null_exclusions.csv`):**
  - `Gaia DR4 5878323795911543424` (`TIC 390940445`, `G = 13.23`, `P = 102.92 d`, `f(M) = 1.808 Msun`, `M2,min = 3.19 Msun`): predicted `h_SL = 15,314 ppm` vs `6 sigma` floor `3,761 ppm` (`-827 +/- 627 ppm` measured -> **`24.4 sigma`** central exclusion).
  - `Gaia DR4 5149115108672654720` (`TIC 92985066`, `G = 8.31`, `P = 61.86 d`, `f(M) = 0.155 Msun`, `M2,min = 1.03 Msun`): predicted `h_SL = 687 ppm` vs `6 sigma` floor `187 ppm` (`-37 +/- 31 ppm` measured -> **`22.1 sigma`** central exclusion).
- **Forensic Refutation of All 6 Automated Pulse Triggers & 53 Eclipses:** We unmasked `19` `conj90` and `34` `conj270` eclipsing binaries, and audited all `16` top finalists (all `6` `SLB_PULSE_CANDIDATE` triggers + top `10` non-eclipsing BH-regime ellipsoidal/beaming systems) via raw TESS forensics, Gaia DR4 `21"` crowding/`nss_masses`, SIMBAD TAP, CfA VizieR VSX, OpenAlex, arXiv, Zenodo, and `tyche-astro-v4.9` triage:
  - `Gaia DR4 525886176663536256` (`TIC 255970629`, `+11.85 sigma` single-cycle trigger): **Refuted** as continuous `+/-5,000–9,000 ppm` rotational starspot modulation present in all sectors (`S18`, `S24`, `S25`), corroborated by `+5,785 ppm` at `off75` and circular `t_peri_err = 39 d`.
  - `Gaia DR4 3055686304157914624` (`TIC 65207722`, `+5.50 sigma` `conj270` trigger): **Refuted** by raw QLP photometry revealing `-31.5%` (`S7`) and `-39.4%` (`S34`) deep stellar eclipses pulling down the local shoulder baseline.
  - `Gaia DR4 3444062157870547200`, `3297299826828905600`, `6131510399993965312`, and `4121111589708879360`: All **refuted** by paired `-3.5%` to `-19.2%` stellar eclipses (including VSX `EA`).
- **Clean 2027–2029 Ephemeris Catalog (`ephemeris_2027_2029_sb1.csv`):** Delivers `299` exact `J2017.5` `nu + omega_1 = 90 deg` conjunction windows across `30` untouched, non-eclipsing `M2,min >= 1.5 Msun` `SB1`/`SB1C` systems, including `Gaia DR4 506565416605525760` (`TIC 370859282`, `f(M) = 1.941 Msun`, `M2,min = 3.72 Msun`, `0` SIMBAD/VSX hits, `0` TESS conjunctions covered to date).

## Confidence

High for the calibrated null, `41` constraining exclusions, and `6/6` forensic trigger refutations; `N_eff(6 sigma) = 0.724` (`P(0) = 0.485`) across all `45` constraining targets (`0.649`, `P(0) = 0.522` across `41` clean non-EBs) confirms the null is geometrically limited by unknown `SB1` inclinations rather than ruling out self-lensing black holes.
