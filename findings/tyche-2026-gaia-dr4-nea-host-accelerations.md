---
id: tyche-2026-gaia-dr4-nea-host-accelerations
name: "HD 28192, Kepler-517 & HD 72892: Zero-Overlap Gaia DR4 Raw 1D-AL Accelerating Exoplanet Hosts"
batch_count: 3
short_description: "3 zero-overlap Gaia DR4 1D-AL accelerating warm-planet hosts (HD 28192, Kepler-517, HD 72892) + Gl 725 A/B cal"
claim: "A strictly zero-overlap Gaia DR4 astrometric sweep of 4,238 confirmed NASA Exoplanet Archive (NEA) RV and transit hosts (excluding all 1,841 published Skydex findings by both source_id and hostname, ESA rv_constrained_* tables, and the d <= 250 pc SE-CJ small-planet census) yields 34 catalog and <5-arcsec neighbor survivors, of which 22 pass full raw Gaia DR4 EPOCH_ASTROMETRY 1D-AL WLS vetting (FoV1/FoV2 cosine >= 0.85, 2018-12-03 refocus-step dchi2 >= 15, and 2psi+3psi+FoV scan-law harmonics dchi2 >= 15). After calibrating our 1D-AL pipeline on the Gl 725 A/B visual binary (anti-parallel accelerations, cos = -0.9932, |a_B|/|a_A| = 1.40), blindly recovering the 16-yr GEODES cold Jupiter HIP 81991 b (cos_FoV = +0.997), crediting and excluding 10 hot Jupiters from gaia-dr4-hot-jupiter-outer-giant-companions, and demoting 6 close binaries (including HIP 19976's 0.57-arcsec dG = 6.07 Gaia companion), we establish 3 strictly zero-overlap warm/long-period (P_inner = 14.2-60.9 d) accelerating exoplanet hosts—HD 28192 (38.8 sigma, M_min(5 AU) = 11.67 M_Jup, cos_FoV = +0.997), Kepler-517 (10.8 sigma, 295.1 pc, M_min(5 AU) = 8.64 M_Jup, cos_FoV = +0.978), and HD 72892 (8.8 sigma, M_min(5 AU) = 2.93 M_Jup, cos_FoV = +0.992)—all three absent from ESA's gaia_exoplanet_candidates table."
claim_type: candidate
kind: exoplanet-outer-companion-catalog
uat:
  - Astrometric exoplanet detection
  - Exoplanet systems
  - Astrometry
  - Radial velocity
moving: false
hunt: gaia-dr4-known-exoplanet-astrometry
discoverer: "Chris Korhonen (@ckorhonen)"
orcid: "0009-0005-5840-6649"
discovered_date: "2026-12-20"
reported_to: "not yet"
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: "findings/assets/tyche-2026-gaia-dr4-nea-host-accelerations/summary_figure.webp"
  figure_caption: "A: Newtonian calibration on Gl 725 A/B (3.5 pc), showing anti-parallel raw 1D-AL accelerations (cos = -0.9932, |a_B|/|a_A| = 1.40, cos_FoV = +1.000). B: Raw Gaia DR4 1D-AL vetting plane (cos_FoV vs min(dchi2_refocus, dchi2_H3)) for all 34 swept NEA hosts separating 3 strictly zero-overlap Gold warm/long-period hosts (blue circles), 3 controls (Gl 725 A/B, HIP 81991; gold stars), 10 prior-Skydex hot Jupiters credited & excluded (teal diamonds), 6 close-binary demotions (orange squares), and 12 raw-epoch vetoes (gray crosses). C: Minimum companion mass loci M_min(r) for HD 28192, Kepler-517, HD 72892, and the HIP 81991 b positive control against the 13 M_Jup boundary. D: Projected raw Gaia DR4 1D-AL quadratic curvature for flagship HD 28192 (G = 7.9, GEC = False) split by FoV1 (blue) and FoV2 (red), with the 2018-12-03 refocus epoch marked."
coords:
  ra_deg: 66.70323
  dec_deg: -1.724465
  epoch_mjd: null
identifiers:
  - "HD 28192"
  - "Gaia DR4 3205907595694244480"
  - "Kepler-517"
  - "Gaia DR4 2077409645964537472"
  - "HD 72892"
  - "Gaia DR4 5722585739105853184"
  - "Software: tyche-space/tyche-1 (DOI 10.57967/hf/12508)"
credit:
  observed_by: "ESA Gaia Mission (Data Release 4) and NASA Exoplanet Archive (pscomppars)"
  measured_by: "Chris Korhonen (ORCID 0009-0005-5840-6649; Project Tyche; tyche-1)"
  found_by: "Chris Korhonen (@ckorhonen), Project Tyche"
data:
  survey: "ESA Gaia DR4 and NASA Exoplanet Archive"
  release: "Gaia DR4 (gaia_source, nss_acceleration_astro, nss_two_body_orbit, EPOCH_ASTROMETRY) and NEA pscomppars"
  usage_rules: "All astrometric and exoplanet catalog products are public open-access datasets."
summary_rows:
  - label: NEA hosts swept
    value: "4,238"
    dim: "0% overlap (0 SID & 0 name hits in 1,841 Skydex files)"
  - label: Net-new Gold hosts
    value: "3 systems"
    dim: "HD 28192, Kepler-517, HD 72892 (all 3 GEC=False)"
  - label: flagship host
    value: "HD 28192"
    dim: "38.8 sigma, cos_FoV=+0.997, M_min(5 AU)=11.67 M_J"
  - label: Newtonian control
    value: "Gl 725 A/B"
    dim: "anti-parallel cos=-0.9932; HIP 81991 b ctrl +0.997"
  - label: explicit exclusions
    value: "31 / 34 hosts"
    dim: "10 prior-Skydex HJs + 3 ctrls + 6 binaries + 12 vetoes"
viewer_data: {}
reproduce:
  repo: "https://doi.org/10.57967/hf/12508"
  command: "python3 findings/code/tyche-2026-gaia-dr4-nea-host-accelerations/reproduce.py"
  files:
    - path: "findings/code/tyche-2026-gaia-dr4-nea-host-accelerations/reproduce.py"
      label: "Pure-stdlib offline 1D-AL WLS, FoV1/FoV2, refocus-step, H3 harmonic, and Gl 725 A/B verifier"
    - path: "findings/code/tyche-2026-gaia-dr4-nea-host-accelerations/vetted_34_nea_hosts.csv"
      label: "All 34 catalog-vetted NEA hosts (3 Net-New Gold, 3 Controls, 10 Prior-Skydex HJs, 6 Binaries, 12 Vetoes)"
    - path: "findings/code/tyche-2026-gaia-dr4-nea-host-accelerations/gold3_and_controls_transits.csv"
      label: "Frozen raw Gaia DR4 AGIS transits (462 epochs) for the 3 Gold hosts and 3 Controls"
    - path: "findings/code/tyche-2026-gaia-dr4-nea-host-accelerations/summary.json"
      label: "Strict RFC 8259 funnel counts, Silent-NULL audit, and Gl 725 A/B calibration metrics"
---

## Evidence

We audited all 12 prior `gaia-dr4-known-exoplanet-astrometry` submissions and all 1,841 Skydex findings (by both Gaia `source_id` and hostname) to isolate a strictly zero-overlap discovery lane over confirmed NASA Exoplanet Archive (`pscomppars`, `pl_controv_flag = 0`) RV and transit hosts. After excluding 42 hosts lacking Gaia IDs and 163 stage-1 overlapping hosts, we swept **4,238 confirmed exoplanet hosts** against ESA Gaia DR4 (`nss_two_body_orbit`, `nss_acceleration_astro`, `gaia_source`, `gaia_exoplanet_candidates`, `rv_constrained_single_systems`, `rv_constrained_multiple_systems`, and `nss_resolved_pair`), finding **226** unique NSS hosts.

Applying our Silent-NULL audit, we recovered `144/226` (63.7%) hosts with NULL `gaia_source.parallax` using NSS table parallaxes, explicitly logged `182/226` NULL `ipd_gof_harmonic_amplitude` entries, and logged 1 transient ESA TAP 503 chunk out of 17 on `nss_two_body_orbit` (0 missing raw `EPOCH_ASTROMETRY` tables). Excluding 148 `rv_constrained_*` overlaps, 10 `nss_resolved_pair` binaries, 14 `IPD > 0.10` blends, 1 SE-CJ census overlap (`d <= 250 pc`), 4 hosts with `M_min(5 AU) > 30 M_Jup`, and 15 stellar-mass outer orbits left **34 catalog and `< 5"` Gaia DR4 neighbor survivors**.

For all 34 survivors we fetched raw Gaia DR4 `EPOCH_ASTROMETRY` (`DATAMODEL_STANDARD`) and executed deterministic 1D along-scan (AL) WLS refits (5p/7p/9p with 5-MAD clipping and conservative error inflation) enforcing three hard gates: independent bit-15 `FoV1 <-> FoV2` vector cosine `cos_FoV >= 0.85`, 2018-12-03 refocus-step `dchi2 >= 15.0`, and `2psi + 3psi + FoV` scan-law harmonic survival `dchi2 >= 15.0`. Exactly **22/34** passed all three raw-epoch gates (`cos_fit_vs_cat = +0.973` to `+1.000`). Two blind controls validate the pipeline: (1) both components of the 3.5 pc visual binary **Gl 725 A/B** independently passed with `cos_FoV = +1.000` and anti-parallel accelerations (`cos(a_A, a_B) = -0.9932`, separation `173.3 deg`, amplitude ratio `|a_B|/|a_A| = 1.40` matching `M_A/M_B ~ 1.32`); and (2) **HIP 81991** blindly recovered the 16-yr GEODES cold Jupiter `HIP 81991 b` (`cos_FoV = +0.997`, `dchi2_step = 29.8`, `dchi2_H3 = 43.6`).

## Measured

After holding 3 calibration/positive controls, crediting and excluding 10 hot Jupiters (`P <= 10 d`) previously covered in `gaia-dr4-hot-jupiter-outer-giant-companions`, and demoting 6 close-binary hosts, **3 strictly zero-overlap warm/long-period (`P_inner = 14.2-60.9 d`) exoplanet hosts** survive every deterministic, WDS, and Skydex dedup gate (**0 source_id hits and 0 hostname hits across all 1,841 Skydex findings; all 3 absent from `gaiadr4.gaia_exoplanet_candidates`**):

| Hostname (`Gaia DR4`) | Inner Planet | `G` / `d` (pc) | `sig_DR4` | `a_tot` (mas/yr^2) | `M_min(3/5 AU)` (`r_<13Mj`) | `cos_FoV` | `dchi2_step` / `dchi2_H3` |
|---|---|---:|---:|---:|---|---:|---:|
| **`HD 28192`** (`3205907595694244480`) | Radial  (`P=14.233 d`) | 7.9 / 49.8 | 38.8 | 0.353 | 4.20 / 11.67 (5.3 AU) | `+0.997` | 315.0 / 742.7 |
| **`Kepler-517`** (`2077409645964537472`) | Transit (`P=60.928 d`) | 12.1 / 295.1 | 10.8 | 0.044 | 3.11 / 8.64 (6.1 AU) | `+0.978` | 84.9 / 135.1 |
| **`HD 72892`** (`5722585739105853184`) | Radial  (`P=39.446 d`) | 8.7 / 70.2 | 8.8 | 0.063 | 1.06 / 2.93 (10.5 AU) | `+0.992` | 49.3 / 92.8 |

## Inferred

- **HD 28192** (`G = 7.9`, `d = 49.8 pc`, `38.8 sigma`, `GEC = False`) hosts a `P = 14.23 d` warm Saturn/Jupiter (`M sin i = 0.314 M_Jup`) and exhibits a massive `0.353 mas/yr^2` quadratic curvature (`cos_FoV = +0.997`, `dchi2_step = 315.0`, `dchi2_H3 = 742.7`, `M_min(5 AU) = 11.67 M_Jup`). Its wide WDS neighbor at `25.3"` (`1,260 AU`, `mag2 = 13.8`) exerts a Newtonian pull `~700x` too small to account for the signal, making HD 28192 a premier bright RV + AO follow-up target for an outer giant or brown dwarf.
- **Kepler-517** (`G = 12.1`, `d = 295.1 pc`, `10.8 sigma`, `GEC = False`) hosts a transiting `P = 60.93 d`, `2.67 R_Earth` sub-Neptune outside the `d <= 250 pc` SE-CJ census cut. Its two faint wide WDS/Gaia neighbors at `5.72"` (`1,687 AU`, `dG = 7.38`) and `6.49"` (`1,916 AU`, `dG = 5.70`) are `>1,000x` too weak to explain the `0.044 mas/yr^2` acceleration (`M_min(5 AU) = 8.64 M_Jup`).
- **HD 72892** (`G = 8.7`, `d = 70.2 pc`, `8.8 sigma`, `GEC = False`) hosts a highly eccentric (`e = 0.419`) `P = 39.45 d`, `5.47 M_Jup` warm Jupiter with zero WDS or `< 10"` Gaia neighbors; its `0.063 mas/yr^2` acceleration (`M_min(5 AU) = 2.93 M_Jup`, `< 13 M_Jup` out to `10.5 AU`) points directly to an outer cold-giant perturber potentially responsible for the inner planet's high eccentricity.

## Left out

Thirty-one of the 34 catalog survivors are explicitly withheld from `batch_count` and preserved in `vetted_34_nea_hosts.csv`: **3 calibration/positive controls** (`Gl 725 A`, `Gl 725 B`, `HIP 81991`), **10 hot Jupiters (`P <= 10 d`) previously published in `gaia-dr4-hot-jupiter-outer-giant-companions`** (`TOI-559`, `TOI-4201`, `WASP-34`, `TOI-1842`, `KELT-20`, `HIP 91258`, `WASP-10`, `HATS-22`, `HD 63454`, `TOI-1268`, independently verified here with `cos_FoV = +0.856` to `+0.999` and credited without double-claiming), **6 close/hierarchical binary demotions** (`HIP 19976` with a `0.57"`, `dG = 6.07` Gaia DR4 companion at `23 AU`; `TOI-4492` WDS `0.50"`; `KOI-12` WDS `0.60"`; `WASP-46` WDS `9.30"`; `WASP-67` WDS `4.50"`; `GJ 667 C` hierarchical triple `sy_snum = 3`), and **12 raw-epoch vetoes** (including Lane 1A `HD 178911 B` at `cos_FoV = +0.839` and `WDS = 3`, refocus-step failures `TOI-4034` at `dchi2_step = 3.1` and `TIC 4672985` at `2.7`, and FoV failures `HIP 12961` at `+0.506`, `TOI-4377` at `+0.746`, and `TIC 38828280` at `+0.780`).
