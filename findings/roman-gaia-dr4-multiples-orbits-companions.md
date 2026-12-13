---
id: roman-gaia-dr4-multiples-orbits-companions
name: "Roman Space Telescope NIR Direct-Imaging Search Around ESA Gaia DR4 Multiple-Star Orbits and Nearby Astrometric Accelerators: Four Tier 2 Hierarchical Tertiary Candidates and 0.15\"-3.50\" Contrast Limits"
short_description: "Roman x Gaia DR4 multiples NIR direct imaging: 4 Tier 2 faint tertiary candidates and 1,440-trial contrast limits"
claim: "A pre-registered direct NIR imaging search correlating ESA Gaia DR4 dynamical companion and multiple-star catalogs (nss_multiple_orbits + _supp, resolved_pair_orbit, nearest_stars_dynamics, and nss_acceleration_astro at d < 200 pc) against all 53 Nancy Grace Roman Space Telescope public commissioning programs (216.85 deg^2; 12,830 WFI_IMAGE exposures) identifies 399 unique Gaia DR4 dynamical hosts on active Roman WFI detectors with >= 2 dithered exposures (366 Gaia-unresolved discovery hosts + 33 Gaia-resolved blind positive controls). Combining a full 1,431-catalog multi-exposure L4 screen (calibrated with 73,642 20x displaced-sky controls; recovering 24/33 blind Gaia-resolved pairs) with zero-disk L2 pixel-level empirical PSF subtraction across 112 unsaturated/mildly-saturated hosts, 1-to-1 matched-magnitude same-detector single-star PSF controls, and 1,440 synthetic companion injection-recovery trials (achieving 5-sigma 50% completeness contrasts of 2.4 mag at 0.15\", 4.4 mag at 0.33\", 5.6 mag at 0.50\", 7.2 mag at 0.75\", and 7.5-7.6 mag at 1.8\"-3.0\") yields four novel, persistence-clean Tier 2 faint NIR companion candidates (0.999\"-2.944\", P_chance = 0.0041-0.0341), led by Gaia DR4 1075587083685415680 B (Program 1009; rho = 2.944\", PA = 296.5 deg, a_proj = 561 AU; detected across all 5 Roman NIR bands F106/F129/F158/F184/F213 in 15 exposures at SNR = 45.5-141.7, M_J(Vega) = 12.41, J-K = +0.79, consistent with an M9V-L1V substellar-boundary dwarf or cool white dwarf). Dynamical acceleration analysis shows that all four resolved companions (154-561 AU) are wide hierarchical tertiary candidates rather than the inner (< 20 AU, < 0.15\") companions driving the Gaia DR4 astrometric accelerations; second-epoch Roman/JWST/AO astrometry is required to confirm common proper motion."
claim_type: new discovery
status: candidate
kind: substellar-or-tertiary-companion-candidate
batch_count: 4
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  figure: "findings/assets/roman-gaia-dr4-multiples-orbits-companions/fig2_gdr4_1075587083685415680_5band.webp"
  figure_caption: "Flagship 5-band Roman Space Telescope NIR discovery candidate Gaia DR4 1075587083685415680 B (Program 1009, rho = 2.944\", PA = 296.5 deg, a_proj = 561 AU at d = 190.7 pc). Panels 1-5 show North-up, East-left empirical PSF-subtracted L2 median stacks in F106, F129, F158, F184, and F213 (n = 3 exposures per filter; SNR = 45.5-141.7; cyan cross marks the 45.8-sigma Gaia DR4 accelerating M-dwarf host, green circle marks the companion). Panel 6 shows the 5-band absolute NIR SED (M_AB = 13.27-13.44) matching an M9V-L1V ultra-cool dwarf (~0.075-0.085 M_sun) or cool white dwarf."
  cutouts:
    - src: "findings/assets/roman-gaia-dr4-multiples-orbits-companions/fig1_contrast_and_injections.webp"
      label: "Empirical Roman L2 PSF-subtracted contrast sensitivity (left) and 5-sigma recovery completeness heatmap (right) calibrated from 1,440 synthetic companion injection-recovery trials across 20 matched single-star controls (8 radii 0.15\"-3.00\" x 9 contrasts 1-9 mag), overlaid with the 112-host analytical 5-sigma IQR and the four Tier 2 candidates."
    - src: "findings/assets/roman-gaia-dr4-multiples-orbits-companions/fig3_other_tier2_candidates_and_controls.webp"
      label: "PSF-subtracted Roman L2 stacks for the remaining three Tier 2 companion candidates (top: Gaia DR4 2126561870169807744 B at 1.117\", Gaia DR4 2052057313011944960 B at 1.456\" and d = 105.7 pc, and Gaia DR4 6857813318482913024 B at 0.999\") compared against a blind Gaia-resolved positive control (Gaia DR4 1429485791805793664, F213 SNR = 329.3), a matched same-detector single-star PSF control (clean null), and a multi-band-vetoed single-filter ghost (Gaia DR4 4764601083393501696: F158 SNR = 50 -> F146 SNR = 1.3)."
    - src: "findings/assets/roman-gaia-dr4-multiples-orbits-companions/fig4_dynamical_and_cmd_summary.webp"
      label: "Astrophysical interpretation: (left) Gaia DR4 astrometric acceleration a_obs vs projected separation a_proj showing that 0.08-1.0 M_sun companions driving the observed accelerations must lie inside ~20 AU (inside Roman's 0.15\" inner working angle), identifying our 154-561 AU detections as wide hierarchical tertiary candidates; (right) companion absolute NIR magnitudes placing all four Tier 2 candidates in the late-M / L / T dwarf or cool white dwarf regime."
coords:
  ra_deg: 165.485145
  dec_deg: 72.100846
  epoch_mjd: 61350.0
identifiers:
  - "Gaia DR4 1075587083685415680"
  - "Gaia DR4 2126561870169807744"
  - "Gaia DR4 2052057313011944960"
  - "Gaia DR4 6857813318482913024"
known_check:
  date: "2026-12-13"
  sources:
    - "Skydex live index (0 matches within 15\" on all 13 vetted candidates)"
    - "ESA Gaia DR4 gaia_source and nss_resolved_pair (all 4 Tier 2 companions absent from Gaia DR4; 24/33 blind positive controls recovered in L4)"
    - "Washington Double Star Catalog (VizieR B/wds/wds), SIMBAD TAP, Pan-STARRS1 DR2 (II/349/ps1), Legacy Surveys DR10, and 58-source crossval_registry (NSC DR2, DESI DR1, SkyMapper DR4, SDSS DR18, 2MASS, CatWISE, VSX, ANTARES, Fink TNS mirror)"
summary_rows:
  - label: survey scope
    value: "399 Gaia DR4 dynamical hosts on Roman WFI (>=2 exps)"
    dim: "Cross-matched 17,834 nss_multiple_orbits(+supp), 480 resolved_pair_orbit, 1,077 nearest_stars_dynamics & plx>5 mas accelerators vs 53 Roman programs"
  - label: contrast sensitivity
    value: "5sig: 2.4m (0.15\"), 5.6m (0.50\"), 7.5m (1.8-3.0\")"
    dim: "Calibrated via 1,440 synthetic companion injections across 20 same-detector single-star controls; 112 hosts PSF-subtracted in L2"
  - label: controls & vetoes
    value: "24/33 blind Gaia pairs | 73,642 sky ctrls | 9 vetoes"
    dim: "Multi-band L2 photometry + predecessor persistence checks rejected 9 of 13 initial Stage A/B finalists (ghosts, latents, blends)"
  - label: flagship 5-band cand
    value: "Gaia DR4 1075587083685415680 B (2.944\", 561 AU)"
    dim: "P1009 F106-F213 (15 exps, SNR 45.5-141.7), M_J=12.41, J-K=+0.79 (M9V-L1V / cool WD), P_chance=0.0132, 0/25 persistence fails"
  - label: 3 additional Tier 2
    value: "2126561870... (1.12\"), 2052057313... (1.46\"), 6857813318... (1.00\")"
    dim: "P1087 F146 & P1086 F106 (SNR 18.2-60.7, P_chance 0.0041-0.0341, 0 persistence fails); require 2nd-epoch CPM confirmation"
credit:
  observed_by: "Nancy Grace Roman Space Telescope public commissioning release (Programs 1009, 1086, 1087, and all 53 public WFI programs; STScI/MAST public S3 bucket) and ESA Gaia Data Release 4 (ESA/DPAC)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with agy (AI agents)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by agy (AI agents) on the public products"
reproduce:
  command: "bash findings/code/roman-gaia-dr4-multiples-orbits-companions/run_all.sh"
  files:
    - "findings/code/roman-gaia-dr4-multiples-orbits-companions/run_all.sh"
    - "findings/code/roman-gaia-dr4-multiples-orbits-companions/RULES.md"
    - "findings/code/roman-gaia-dr4-multiples-orbits-companions/tier2_candidates.csv"
    - "findings/code/roman-gaia-dr4-multiples-orbits-companions/tables_bundle.txt"
---

## Overview & Pre-Registered Methodology

We conducted a systematic, pre-registered near-infrared (NIR) direct-imaging search for previously unresolved faint companions (brown dwarfs, ultra-cool M/L/T dwarfs, cool white dwarfs, and hierarchical tertiary stars) at angular separations `0.15"–3.50"` around ESA Gaia DR4 dynamical multiple-star and nearby astrometric-accelerator hosts across all 53 public Nancy Grace Roman Space Telescope commissioning programs (`12,830` `WFI_IMAGE` exposures with L2 and L4 products).

All selection cuts, control designs, persistence gates, and candidate tier definitions were frozen in `RULES.md` (`2026-12-13T06:45:00Z`) **before** inspecting any Roman source catalogs or L2 pixels of target stars:

1. **Gaia DR4 Host Catalogs**:
   - `gaiadr4.nss_multiple_orbits` (16,681 rows) + `gaiadr4.nss_multiple_orbits_supp` (1,153 rows): 148 in Roman 0.45 deg pre-filter footprints; **93** on active WFI detectors (`>= 2` exposures, `>= 2"` from chip edge).
   - `gaiadr4.resolved_pair_orbit` (480 rows): 2 in pre-filter footprints; **1** on active WFI detectors (`>= 2` exposures).
   - `gaiadr4.nearest_stars_dynamics` (1,077 rows): **0** in Roman commissioning footprints.
   - `gaiadr4.nss_acceleration_astro` (`parallax > 5.0 mas`, `d < 200 pc`): 531 in pre-filter footprints; **320** on active WFI detectors (`>= 2` exposures).
   - **Total Unique Detector-Covered Hosts (`>= 2` exposures)**: **399** (**366** novel Gaia-unresolved discovery hosts not in `gaiadr4.nss_resolved_pair`, plus **33** known Gaia-resolved pairs serving as blind positive controls). All Gaia DR4 J2017.5 coordinates were propagated to Roman epoch 2026.75 using Gaia DR4 proper motions before matching.

2. **Two-Stage Detection & Empirical Control Architecture**:
   - **Stage A (Multi-Exposure L4 Catalog Screen + Displaced-Sky Controls)**: Across all 399 hosts (`1,431/1,431` L4 `_cat.parquet` catalogs fetched with zero misses), we searched `0.15"–3.50"` for sources detected in `>= 2` independent dithered exposures (`<= 0.18"` sky scatter) and measured **73,642 displaced-sky control detections** across 20 random `20"–60"` offsets per host-exposure on the exact same detectors to empirically compute local background surface density `Sigma_bg(<= m_comp + 0.5)` and chance-alignment probability `P_chance = 1 - exp(-pi * rho^2 * Sigma_bg)`.
   - **Stage B (Zero-Disk L2 Pixel-Level Empirical PSF Subtraction + Injections)**: Using HTTP byte-range LZ4 reads directly from calibrated Roman L2 `_cal.asdf` exposures (writing zero 207 MB `_cal.asdf` files to disk), we built detector- and exposure-specific empirical PSF templates from `N = 6` isolated unsaturated stars on the same detector, subtracted the fitted PSF from **112 unique hosts** (`133` host-filter stacks, covering unsaturated/mildly-saturated `G >= 13.5` novel hosts and Gaia-resolved blind positive controls) and from **1-to-1 matched-magnitude held-out single-star PSF controls**, warped residuals to North-up East-left sky coordinates via local L4 astrometric plate solutions, and required `SNR_med >= 7.0` plus `SNR >= 5.0` in `>= 2` individual exposures, point-source morphology (`0.55 <= FWHM_ratio <= 2.1`), and diffraction-spike veto (`±8 deg` of the 6 WFI spider spikes unless `SNR >= 12`).

## Controls, Positive Recovery, and 1,440-Trial Contrast Sensitivity

- **Blind Positive Controls**: Stage A recovered **24 / 33 (72.7%)** known `gaiadr4.nss_resolved_pair` binaries blindly in L4 catalogs (the remainder lie outside `3.50"` or are deeply saturated). Stage B L2 pixel PSF subtraction cleanly recovered bright Gaia-resolved pairs (e.g., Gaia DR4 1429485791805793664 at `1.91"`, `F213 SNR = 329.3`, shown in `fig3`).
- **Synthetic Companion Injections (1,440 Trials)**: Injecting empirical single-star PSFs into 20 clean held-out single-star controls across 8 separations (`0.15"–3.00"`) and 9 contrasts (`Delta mag = 1–9`) yields empirical **5-sigma (50% completeness)** contrasts of:
  - `0.15"`: **2.4 mag** (`75%` recovery at `Delta mag = 1`, `65%` at `Delta mag = 2`)
  - `0.22"`: **3.6 mag** (`95%` at `Delta mag = 1–2`, `75%` at `Delta mag = 3`)
  - `0.33"`: **4.4 mag** (`80%` at `Delta mag = 3`, `65%` at `Delta mag = 4`)
  - `0.50"`: **5.6 mag** (`95%` at `Delta mag = 4`, `70%` at `Delta mag = 5`)
  - `0.75"`: **7.2 mag** (`100%` at `Delta mag = 5`, `70%` at `Delta mag = 6`, `60%` at `Delta mag = 7`)
  - `1.10"–3.00"`: **7.3–7.6 mag** (`90–95%` at `Delta mag = 6`, `60–75%` at `Delta mag = 7`)
- **Multi-Band & Persistence Vetoes (9/13 Finalists Rejected)**: Deep multi-band L2 forced photometry and mandatory predecessor-exposure persistence checks (`latent_check_agy.py`) demonstrated critical vetting power by rejecting 9 of 13 initial Stage A/B finalists:
  - *Single-filter optical ghosts*: Gaia DR4 4764601083393501696 (`F158 SNR = 49.8`, absent in all 7 other Roman bands `F062–F213`, `SNR <= 2.3`) and Gaia DR4 1621426677673444992 (`F129 SNR = 48.4`, absent in `F062/F087/F106`).
  - *Predecessor-exposure persistence / slew latents*: Gaia DR4 4735701554128351104 (`PARTIAL_LATENT` on 3/9 exposures and absent in `F062/F106/F158`) and Gaia DR4 2125848287124442368 (`PARTIAL_LATENT` on 1/2 exposures, `FWHM_ratio = 2.24`).
  - *L4 catalog blends not surviving pixel PSF subtraction*: Gaia DR4 4681031705691536000 (`SNR = 2.79`) and Gaia DR4 3209538011292983168 (`SNR = 1.62`).

## Four Tier 2 Faint NIR Companion Candidates

All four surviving candidates are absent from `gaiadr4.gaia_source`, `gaiadr4.nss_resolved_pair`, WDS, SIMBAD, Pan-STARRS1 DR2, Legacy Surveys DR10, SkyMapper DR4, NSC DR2, DESI DR1, 2MASS, CatWISE, Fink TNS mirror, ANTARES, and the live Skydex index (`0` matches within `15"`). Because archival optical surveys are too shallow (`AB > 21` optically) to detect them for a first-epoch astrometric baseline, all four are classified conservatively as **Tier 2 candidates requiring a second-epoch Roman/JWST/AO observation to confirm common proper motion (CPM)**:

| Candidate ID | Prog | Comp RA, Dec (ICRS 2026.75) | Sep (`"`) / PA (`deg`) | Host `d` (pc) / `a_proj` (AU) | Roman Photometry (AB) | `M_AB` at Host `d` | `P_chance` | Persistence Verdict |
|---|---|---|---|---|---|---|---|---|
| **Gaia DR4 1075587083685415680 B** | 1009 | `165.485145, +72.100846` | `2.944" / 296.5°` | `190.7 pc / 561 AU` | `F106=19.79, F129=19.72, F158=19.67, F184=19.73, F213=19.84` (`15 exps, SNR 45.5–141.7`) | `13.27–13.44` (`M_J=12.41, J-K=+0.79`) | `0.0132` | `PASS` (`0/25` fails; clean on exp `_0001` in all 5 bands) |
| **Gaia DR4 2052057313011944960 B** | 1087 | `293.487350, +38.191573` | `1.456" / 312.1°` | `105.7 pc / 154 AU` | `F146=18.70` (`2 exps, SNR 30.4`) | `13.58` | `0.0341` | `PASS_CLEAN` (`0/6` fails) |
| **Gaia DR4 6857813318482913024 B** | 1086 | `313.279932, -18.748901` | `0.999" / 238.5°` | `168.3 pc / 168 AU` | `F106=21.39` (`2 exps, SNR 18.2`) | `15.26` | `0.0041` | `PASS` (`0/4` fails; exp `_0001` 3/3 PASS) |
| **Gaia DR4 2126561870169807744 B** | 1087 | `291.827969, +44.482315` | `1.117" / 299.6°` | `152.0 pc / 170 AU` | `F146=19.16` (`2 exps, SNR 60.7`) | `13.25` | `0.0051` | `PASS_CLEAN` (`0/6` fails; mild inner PSF residual) |

### Astrophysical Interpretation: Inner Accelerators vs. Wide Hierarchical Tertiaries

- **Flagship 5-Band Candidate (`Gaia DR4 1075587083685415680 B`)**: Converting the 5-band Roman AB magnitudes (`F129=19.72, F158=19.67, F213=19.84`) at `d = 190.7 pc` (`DM = 6.40`) to Vega yields `M_J = 12.41`, `M_H = 11.89`, `M_K = 11.62` (`J-H = +0.52`, `H-K = +0.27`, `J-K = +0.79`). Both the absolute NIR luminosity and colors match a **late-M / early-L dwarf (`M9V–L1V`, `M ~ 0.075–0.085 M_sun`, straddling the hydrogen-burning limit)** or a **cool (~5,000 K) white dwarf**.
- **Dynamical Acceleration Constraint (`fig4`)**: Comparing the Gaia DR4 astrometric accelerations (`a_obs = 0.085–0.61 mas/yr^2`) against `G M_comp / a_proj^2` shows that a companion at `154–561 AU` would require `13.7–904 M_sun` to produce the observed Gaia acceleration. Thus, the Gaia DR4 accelerations in all four hosts must be driven by **unresolved inner companions at `< 20 AU` (`< 0.15"`, inside Roman's inner working angle)**, while our four resolved NIR detections—if confirmed co-moving—are **wide hierarchical tertiary companions** (note that host `Gaia DR4 2052057313011944960` is independently listed in `gaiadr4.nss_two_body_orbit`, directly supporting a hierarchical triple architecture).

## Caveats & What Was Not Checked

- **Common Proper Motion (CPM) Pending**: All four companions are undetected in PS1 DR2, Legacy DR10, SkyMapper DR4, and Gaia DR4; a 2nd-epoch NIR observation separated by `>= 1–2 yr` (giving `0.03"–0.12"` proper-motion displacement relative to stationary background stars) is required to promote any candidate from Tier 2 to confirmed physical companionship.
- **58-Source Archive Timeouts**: During the `2026-12-13` automated cross-validation run, IRSA NEOWISE (`irsa.ipac.caltech.edu`) and MAST GALEX (`mast.stsci.edu`) timed out on 5–6 queries and are recorded as not checked for those specific sub-queries; all primary optical/NIR/astrometric archives (Gaia DR4, PS1, Legacy DR10, NSC DR2, DESI DR1, SkyMapper DR4, 2MASS, CatWISE, WDS, SIMBAD, VSX, Fink TNS mirror, ANTARES, Skydex) completed cleanly.
- **Reproducibility**: All scripts, pre-registered cuts (`RULES.md`), candidate tables (`tier2_candidates.csv`), injection-recovery matrices, persistence reports, and 58-source cross-validation summaries are bundled in `findings/code/roman-gaia-dr4-multiples-orbits-companions/`; bulky intermediate parquet files are omitted to stay well under repository limits and are rebuilt deterministically by `run_all.sh`.
