---
id: roman-gaia-dr4-exoplanet-companion-imaging
name: "All-53-Program Roman WFI Direct Imaging and PSF-Subtraction Vetting of 158 ESA Gaia DR4 Exoplanet and Substellar Companion Candidates"
short_description: "Roman WFI direct imaging & PSF-subtraction vetting of 158 Gaia DR4 exoplanet hosts: new companions & 5σ NIR contrast"
claim: "An all-53-program cross-match of the Nancy Grace Roman Space Telescope Wide Field Instrument public commissioning release (15,307 pointings, 216.85 deg^2) against ESA Gaia DR4 exoplanet and transit catalogs (gaia_exoplanet_candidates: 9,586 rows / 9,572 unique sources; vari_planetary_transit: 1,007 rows, 100% subset; excluding Solar System minor-planet satellite tables astrometric_satellite_detections and astrometric_satellite_phys_model after schema audit) identifies 158 verified on-detector Gaia DR4 exoplanet and substellar companion candidates across 15 Roman programs and 4,089 imaging exposures (69 newly reported Gaia DR4 candidates with no known_system, 89 known exoplanet hosts, 25 vari_planetary_transit targets, and 8 multi-band F158/F213 targets). Using pre-registered cuts (RULES.md, frozen 2026-12-13T05:30:00Z before unblinding), empirical same-detector Gaia DR4 single-star PSF subtraction (RUWE < 1.1), synthetic empirical-PSF companion injections (achieving 5-sigma 50%-completeness contrasts of 5.09/7.06/7.86 mag at 0.5/1.0/2.0 arcsec in F146 and 3.17/6.70/7.83/8.36 mag at 0.5/1.0/2.0/3.0 arcsec in F213), 15/15 (100%) blind positive-control recoveries of known Gaia DR4 close visual binaries (median |Delta rho| = 0.047 arcsec), and mandatory predecessor-exposure persistence vetting, we: (1) resolve a previously uncataloged faint NIR companion candidate around nearby M-dwarf astrometric substellar candidate Gaia-ASOI-03106 (Gaia DR4 2077060241785507456, d = 63.1 pc, G = 17.10, M1 = 0.122 M_sun) at rho = 2.234 arcsec (~141 AU projected), PA = 129.1 deg, Delta F146 = 5.16 mag, S/N = 10.5 across 2/2 exposures (PASS_CLEAN persistence, absent from Gaia DR4, WDS, and Skydex); (2) resolve a 5-filter (F106-F213) uncataloged neighbor at rho = 2.415 arcsec (S/N = 37.4 in F184, PASS_CLEAN in F106/F129) plus two additional Galactic Bulge neighbors around Gaia-ASOI-00486 (d = 166 pc, G = 11.22); (3) blindly recover four known WDS visual companions around Kepler-324/KOI-1831, Kepler-228, and Kepler-118 to < 0.11 arcsec; and (4) falsify a background non-common-motion star around Gaia-ASOI-06997 (Delta pm = 131.7 mas/yr), a single-detector artifact on Gaia-ASOI-00044 (P2 cut), and diffraction-spike knots on Gaia-ASOI-02869 and Gaia-ASOI-06703 (C3 cut)."
claim_type: new discovery
status: candidate
kind: exoplanet-companion-imaging
batch_count: 2
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  figure: "findings/assets/roman-gaia-dr4-exoplanet-companion-imaging/fig1_contrast_curves.webp"
  figure_caption: "Left: Empirical 5-sigma (50%-completeness) synthetic-injection contrast curves (Delta mag vs separation 0.15-3.0 arcsec) measured on unsaturated Gaia DR4 single stars (RUWE < 1.1) across Roman WFI F146, F213, F184, and F158, with Gaia's 0.7-2.0 arcsec blend window shaded and our pixel-confirmed newly resolved Gaia-ASOI companion candidates and blind WDS Kepler recoveries overlaid. Right: Blind positive-control validation on 15 known Gaia DR4 close visual binaries on the same Roman detectors showing 15/15 (100%) blind recovery with median separation error |Delta rho| = 0.047 arcsec (0.43 px)."
  cutouts:
    - src: "findings/assets/roman-gaia-dr4-exoplanet-companion-imaging/fig2_new_asoi_companions.webp"
      label: "North-up, East-left Roman WFI direct-imaging and empirical single-star PSF-subtraction gallery (Raw asinh, PSF residual, Azimuthal-MAD S/N map) for: (top) newly resolved faint companion candidate around nearby M-dwarf Gaia-ASOI-03106 (d = 63.1 pc, F146 2/2 exposures, PASS_CLEAN, rho = 2.234 arcsec, Delta F146 = 5.16 mag, S/N = 10.5); (middle) 5-filter neighbor at rho = 2.415 arcsec plus crowded Bulge neighbors around Gaia-ASOI-00486 (F184, d = 166 pc); and (bottom) Gaia-ASOI-02869 demonstrating empirical PSF-subtraction suppression (< 5 sigma) of an L4 diffraction-spike knot at rho = 1.23 arcsec."
    - src: "findings/assets/roman-gaia-dr4-exoplanet-companion-imaging/fig3_wds_blind_recoveries_and_controls.webp"
      label: "Top row: Blind Roman F146 PSF-subtraction recoveries of four known WDS visual companions around Kepler-324/KOI-1831 (WDS 19059+4939 AB & AD at 1.97 and 2.77 arcsec), Kepler-228 (WDS 19451+4813 at 2.80 arcsec), and Kepler-118 (WDS 19569+4125 AB at 1.91 arcsec), all PASS_CLEAN. Bottom row: Negative and rejection controls showing Gaia-ASOI-00044 (wfi04 single-exposure 0.85 arcsec artifact absent on wfi08, rejected by P2), Gaia-ASOI-06703 (6-fold hexagonal diffraction spikes rejected by C3), and a clean F213 single-star residual (Gaia-ASOI-01963, 0 peaks >= 5.5 sigma)."
    - src: "findings/assets/roman-gaia-dr4-exoplanet-companion-imaging/fig4_sample_overview.webp"
      label: "Left: Filter coverage of all 158 verified on-detector Gaia DR4 exoplanet and substellar companion candidates across 15 Roman commissioning programs (4,089 imaging exposures). Right: Gaia G magnitude versus distance (d = 1000 / parallax) distinguishing 69 newly reported Gaia DR4 candidates from 89 known exoplanet hosts and highlighting the two pixel-confirmed newly resolved companion-bearing Gaia-ASOI systems."
coords:
  ra_deg: 296.234062
  dec_deg: 41.811238
  epoch_mjd: 61322.6
identifiers:
  - "Gaia DR4 2077060241785507456"
  - "Gaia-ASOI-03106"
  - "Gaia DR4 4057563292254490752"
  - "Gaia-ASOI-00486"
  - "Gaia DR4 2132078120004385152"
  - "Kepler-324"
  - "Gaia DR4 2086660283961964416"
  - "Kepler-228"
  - "Gaia DR4 2075162656527684864"
  - "Kepler-118"
known_check:
  date: "2026-12-13"
  sources:
    - "Skydex live index (0 matches within 15 arcsec on all 9 vetted companion-bearing systems; 1 unrelated technosignature match among the 158 full sample)"
    - "Washington Double Star Catalog (VizieR B/wds/wds via Harvard ASU mirror; positive control Albireo WDS 19307+2758 confirmed; WDS = none for Gaia-ASOI-03106, Gaia-ASOI-00486, Gaia-ASOI-02869, Gaia-ASOI-06997, Gaia-ASOI-00044; blind matches confirmed for Kepler-324, Kepler-228, Kepler-118)"
    - "NASA Exoplanet Archive (pscomppars TAP), ESA Gaia DR4 (gaia_source, gaia_exoplanet_candidates, vari_planetary_transit, nss_masses), and 58-source multi-archive cross-validator (2MASS, WISE/NEOWISE, PS1, Legacy, Euclid, HST, JWST, SIMBAD, Fink TNS mirror)"
summary_rows:
  - label: sample verified
    value: "158 Gaia DR4 exoplanet hosts on-detector"
    dim: "All 53 Roman programs (216.85 deg^2, 4,089 imaging exps across 15 programs; 69 new Gaia DR4, 89 known, 25 transits)"
  - label: 5-sigma contrast
    value: "F146: 7.06m @ 1.0\" | F213: 8.36m @ 3.0\""
    dim: "Synthetic empirical-PSF injections (50% completeness): F146 5.09/7.06/7.86m (0.5/1/2\"), F213 3.17/6.70/7.83/8.36m"
  - label: positive controls
    value: "15/15 (100%) Gaia binaries + 4/4 WDS Kepler"
    dim: "Blind recovery median |Delta rho| = 0.047 arcsec (0.43 px); WDS Kepler-324, Kepler-228, Kepler-118 matched to < 0.11\""
  - label: flagship new comp
    value: "Gaia-ASOI-03106 (d = 63.1 pc M-dwarf)"
    dim: "rho = 2.234\" (~141 AU), PA = 129.1 deg, Delta F146 = 5.16 mag, S/N = 10.5 (2/2 exps, PASS_CLEAN, WDS/Gaia=none)"
  - label: 5-filter neighbor
    value: "Gaia-ASOI-00486 (d = 166 pc, Prog 1054)"
    dim: "rho = 2.415\" in F106-F213 (S/N = 37.4 F184, PASS_CLEAN F106/F129) + 2 Bulge neighbors (crowded-field caveat)"
  - label: artifact & bg vet
    value: "3 impostor/artifact classes cleanly rejected"
    dim: "Gaia-ASOI-06997 bg star (dpm=131.7 mas/yr); ASOI-00044 1-exp artifact (P2); ASOI-02869 & ASOI-06703 spikes (C3)"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument (all 53 public commissioning programs, L2/L4 products served by STScI/MAST); ESA Gaia Data Release 4 (TAP server); Washington Double Star Catalog (VizieR); NASA Exoplanet Archive; 58 public astronomical archives."
  found_by: "@pmcao, Anna Cao and Alex Cao, with agy (AI agents)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by agy (AI agents) on the public products"
data:
  survey: "Nancy Grace Roman Space Telescope WFI public commissioning release (all 53 programs) x ESA Gaia DR4"
  release: "Roman public S3 release (2026-12) and ESA Gaia Data Release 4 (2026-12)"
reproduce:
  command: "bash findings/code/roman-gaia-dr4-exoplanet-companion-imaging/run_all.sh --offline-verify"
  data_inputs: "Anonymous read-only public Roman S3 bucket (L2 _wcs.asdf, L2 _cal.asdf deleted immediately after 65x65 stamp extraction, L4 _cat.parquet), ESA Gaia DR4 TAP, Harvard VizieR WDS, NASA Exoplanet Archive, and 58-source cross-validation registry."
  files:
    - "findings/code/roman-gaia-dr4-exoplanet-companion-imaging/run_all.sh"
    - "findings/code/roman-gaia-dr4-exoplanet-companion-imaging/verify_offline.py"
    - "findings/code/roman-gaia-dr4-exoplanet-companion-imaging/RULES.md"
    - "findings/code/roman-gaia-dr4-exoplanet-companion-imaging/on_detector_targets_158.csv"
    - "findings/code/roman-gaia-dr4-exoplanet-companion-imaging/resolved_companions_vetted.csv"
    - "findings/code/roman-gaia-dr4-exoplanet-companion-imaging/contrast_curves_5sig.csv"
    - "findings/code/roman-gaia-dr4-exoplanet-companion-imaging/blind_positive_controls_15.csv"
    - "findings/code/roman-gaia-dr4-exoplanet-companion-imaging/null_controls_single_star.csv"
    - "findings/code/roman-gaia-dr4-exoplanet-companion-imaging/persistence_check_summary.csv"
    - "findings/code/roman-gaia-dr4-exoplanet-companion-imaging/transit_ephemeris_25.csv"
    - "findings/code/roman-gaia-dr4-exoplanet-companion-imaging/archive_vetting_top9.csv"
    - "findings/code/roman-gaia-dr4-exoplanet-companion-imaging/wds_asu_check.csv"
    - "findings/code/roman-gaia-dr4-exoplanet-companion-imaging/crossval_58_top3.csv"
---

## Overview and Scope

We cross-matched ESA Gaia Data Release 4 (DR4) exoplanet and substellar companion catalogs against all 53 public Nancy Grace Roman Space Telescope Wide Field Instrument (WFI) commissioning programs (`15,307` pointings; `216.85 deg^2`) to perform high-resolution near-infrared direct imaging, empirical single-star PSF subtraction (`0.15"–3.0"`), sub-arcsecond companion vetting, blend-impostor falsification, and transit-ephemeris recovery.

Schema inspection on the ESA Gaia DR4 TAP server (`2026-12-13`) established the exact catalog scope before any cross-matching:
- `gaiadr4.gaia_exoplanet_candidates`: `9,586` rows (`9,572` unique `source_id`s joined with `gaiadr4.gaia_source`).
- `gaiadr4.vari_planetary_transit`: `1,007` rows (`1,007` unique `source_id`s, `100%` subset of `gaia_exoplanet_candidates`).
- `gaiadr4.astrometric_satellite_detections` (`1,200` rows) and `gaiadr4.astrometric_satellite_phys_model` (`719` rows): verified at the schema level to be Solar System minor-planet (binary asteroid) satellite tables (`number_mp`, negative `source_id`), and therefore excluded from stellar exoplanet host vetting.

After propagating Gaia DR4 J2017.5 astrometry to Roman epoch `~2026.9` and verifying exact detector bounds (`0 <= x, y <= 4087`) via L2 `_wcs.asdf`, **158 unique Gaia DR4 exoplanet and substellar companion candidates** fall on active Roman WFI detectors across **15 programs** (`1087, 1086, 1007, 1043, 1042, 1019, 1023, 1085, 1028, 1024, 1054, 1084, 1055, 1089, 1096`) and **4,089 imaging exposures** (`69` newly reported Gaia DR4 candidates with no `known_system`; `89` known exoplanet systems; `25` `vari_planetary_transit` targets; `8` targets with `F158` and/or `F213` imaging).

## Pre-Registered Methodology and Controls

All selection cuts, PSF-subtraction thresholds, synthetic injection grids, positive controls, persistence checks, and transit-recovery criteria were frozen in `RULES.md` on `2026-12-13T05:30:00Z` prior to inspecting any Roman L4 source catalogs or L2 pixel data.

### Track A (L4 Multi-Exposure Companion Search) and Track B (L2 Empirical PSF Subtraction)
- **Track A:** Scanned `810` unique Roman L4 `_cat.parquet` catalogs covering all `158` on-detector targets (`0.15" <= rho <= 3.00"`), requiring multi-exposure persistence (`n_exps >= 2`, sky RMS `<= 0.12"`, `S/N >= 10` in `>= 2` exposures), diffraction-spike rejection (`C3`), and predecessor-exposure persistence clearance (`C5`).
- **Track B:** Extracted `65 x 65` px (`7.15" x 7.15"`) L2 calibrated cutouts for `20` priority targets (all `8` `F158/F213` targets, all Track A companion-bearing targets, and `4` unsaturated nearby new `Gaia-ASOI-*` M-dwarf hosts), deleting each temporary `_cal.asdf` file immediately after stamp extraction. For each exposure, an empirical PSF model was constructed from up to `5` best-matching isolated Gaia DR4 single stars (`RUWE < 1.10`, `ipd_frac_multi_peak == 0`) on the **same Roman WFI detector**, sub-pixel registered, scaled, subtracted, rotated North-up, and evaluated with Mawet et al. (2014) small-sample-corrected azimuthal-MAD S/N maps (`P1: S/N >= 5.5`, `P2: >= 2` independent exposures).

### Empirical Controls, Synthetic Injections, and Blind Positive Controls
1. **Empirical Single-Star Null Controls (`RUWE < 1.1`):** Leave-one-out PSF subtraction on unsaturated Gaia DR4 single stars yielded `0` false positives in `F213` (`med max S/N = 3.02` in `0.16"–1.21"`) and `2` single-exposure residuals across `12` hosts in `F146` (`med max S/N = 3.38`), confirming low false-alarm rates before multi-exposure `P2` filtering.
2. **Synthetic Companion Injections (5σ, 50%-Completeness Contrast Curves):** Injecting scaled unsaturated empirical PSFs across `rho = 0.15"–3.00"` and 6 position angles yields:
   - **F146 (Prog 1087, unsaturated):** `2.65` (`0.25"`), `3.81` (`0.35"`), `5.09` (`0.50"`), `6.69` (`0.75"`), `7.06` (`1.00"`), `7.76` (`1.50"`), `7.86` (`2.00"`), `7.69 mag` (`3.00"`).
   - **F213 (Prog 1055, unsaturated):** `1.21` (`0.35"`), `3.17` (`0.50"`), `6.00` (`0.75"`), `6.70` (`1.00"`), `7.36` (`1.50"`), `7.83` (`2.00"`), `8.36 mag` (`3.00"`).
   - **F184 (Prog 1019):** `1.50` (`0.50"`), `4.41` (`1.00"`), `5.17` (`2.00"`), `5.79 mag` (`3.00"`).
   - **F158 (Prog 1019/1055, brighter `G ~ 12` reference cores):** `1.88` (`1.50"`), `2.12` (`2.00"`), `3.17 mag` (`3.00"`).
3. **Blind Positive Controls:**
   - **15/15 (100.0%)** known Gaia DR4 close visual binaries (`0.85" <= rho <= 2.40"`, `Delta G = 0.83–4.31 mag`) on the same Roman detectors were blindly recovered by the identical PSF-subtraction pipeline with median separation error `|Delta rho| = 0.047"` (`0.43 px`).
   - **4/4** known WDS visual companions around Kepler exoplanet hosts (`Kepler-324/KOI-1831` AB & AD, `Kepler-228`, `Kepler-118`) were blindly recovered to `< 0.11"` of their cataloged WDS separations.

## Key Findings (Measured vs. Inferred)

| System | Gaia DR4 `source_id` | Distance (pc) | Roman Filter | Measured `ρ` (") | PA (°) | `Δmag` | S/N (`N_exp`) | Persistence | WDS / Gaia / Skydex | Classification |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Gaia-ASOI-03106** | `2077060241785507456` | `63.1` | `F146` | `2.234` | `129.1` | `5.16` | `10.5` (`2/2`) | `PASS_CLEAN` | `none / none / none` | **New companion candidate** (`~141 AU` proj.) |
| **Gaia-ASOI-00486** | `4057563292254490752` | `165.9` | `F106–F213` | `2.415` | `101.9` | `5.60` | `37.4` (`5` filt) | `PASS_CLEAN` (`F106/129`) | `none / none / none` | **New 5-filter neighbor candidate** (Bulge crowding caveat) |
| **Kepler-324** (`KOI-1831`) | `2132078120004385152` | `514.1` | `F146` | `1.972`, `2.771` | `20.5`, `90.9` | `6.07`, `6.49` | `31.1`, `95.7` (`2/2`) | `PASS_CLEAN` | `WDS 19059+4939 AB,AD` | Blind WDS recovery (`0.07"` match) |
| **Kepler-228** | `2086660283961964416` | `1686.3` | `F146` | `2.796` | `264.8` | `4.77` | `334.4` (`2/2`) | `PASS_CLEAN` | `WDS 19451+4813` | Blind WDS recovery (`0.10"` match) |
| **Kepler-118** | `2075162656527684864` | `586.2` | `F146` | `1.907` | `356.7` | `3.99` | `120.7` (`2/2`) | `PASS_CLEAN` | `WDS 19569+4125 AB` | Blind WDS recovery (`0.11"` match) |
| **Gaia-ASOI-06997** | `2073565650248046848` | `70.4` | `F146` | `2.970` | `276.3` | `3.84` | `240.0` (`2/2`) | `PASS_CLEAN` | Gaia `2073565645936528256` | **Falsified background star** (`Δμ = 131.7 mas/yr`) |
| **Gaia-ASOI-00044** | `2104920835634141696` | `46.3` | `F146` | `0.851` | `219.8` | `1.03` | `13.4` (`1/2`) | `PASS_CLEAN` | `none / none / none` | **Rejected `P2` artifact** (absent on 2nd det `wfi08`) |
| **Gaia-ASOI-02869** | `2073613822602300672` | `604.2` | `F146` | `1.230` | `8.2` | `7.24` | `174.6` (L4) | `PASS_CLEAN` | `none / none / none` | **Rejected `C3` spike knot** (`< 5σ` in L2 PSF-sub) |

### Interpretation & Physical Caveats (Inferred vs. Measured)
- **Gaia-ASOI-03106 (`2077060241785507456`):** Measured as a crisp `S/N = 10.5` point source in `2/2` independent Roman `F146` exposures (`PASS_CLEAN` persistence; absent from Gaia DR4, WDS, and Skydex). At the host's Gaia DR4 parallax (`15.844 mas`, `d = 63.1 pc`, `M1 = 0.122 M_sun`, Gaia astrometric companion mass `m2 = 0.026–0.093 M_sun`), `rho = 2.234"` corresponds to a projected separation of `~141 AU`. Because Roman provides only a single epoch (`2026-10`) in one filter (`F146`), common proper motion is not yet established; a second-epoch Roman or ground-based AO observation (`~1–2 yr` baseline) is required to distinguish a bound wide brown-dwarf/late-M tertiary companion from a faint background star.
- **Gaia-ASOI-00486 (`4057563292254490752`):** Measured across 5 Roman filters (`F106–F213`) at `rho = 2.415"` (`sky_rms = 0.0075"`, `PASS_CLEAN` in `F106/F129`; note `PARTIAL_LATENT` on `1/2` `F184/F213` exposures due to the bright `G = 11.22` primary itself in a short-dither Bulge sequence). Because Program 1054 targets the high-density Galactic Bulge (`l ~ 0.1°, b ~ 0.4°`), chance alignment with unrelated Bulge field stars is substantial (`2` additional neighbors appear at `2.78"` and `2.98"`), so multi-epoch proper-motion follow-up is required before claiming physical association.
- **Track C (`vari_planetary_transit` Ephemeris Recovery — Updated 2026-12-22 per #2980):** Across all `25` on-detector `vari_planetary_transit` targets, re-phasing with external ephemerides (NASA Exoplanet Archive `pscomppars` and `toi`, plus TESS period revisions from Novoa 2026, `10.5281/zenodo.25530884`) shows that `4` of `6` targets originally listed with `n_in_transit > 0` under raw Gaia DR4 periods actually fall out of transit (`n_in_transit -> 0`): `Gaia-TROI-00950` (`2 -> 0`, `5:2` alias `1.48516` vs. `3.712801 d`, resolved on-target in ZTF `zg +4.5σ` / `zr +6.0σ` with `3` of `4` frames on-detector and `0` in transit, and a `+2.64σ` stratified odd/even hint keeping `2P = 7.42561 d` EB open), `TOI-4055` (`3 -> 0`, `5.24576` vs. `4.567925 d`), `Kepler-125` (`2 -> 0`, `1.93487` vs. `4.16439 / 5.77446 d`), and `Kepler-222` (`2 -> 0`, `0.70791` vs. `3.93698 / 10.08881 / 28.08191 d`). Only `Kepler-41 b` (`4 -> 4`, exact period) survives alongside Gaia-rejected eclipsing binary `Gaia-TROI-00954`; original Gaia DR4 counts are preserved in `n_in_transit_gaia` inside `transit_ephemeris_25.csv`.

### Archive Cross-Validation & What Was Not Checked
- **Checked & verified:** ESA Gaia DR4 (`gaia_source`, `gaia_exoplanet_candidates`, `vari_planetary_transit`, `nss_masses`), Harvard VizieR WDS (`B/wds/wds`, positive control `Albireo WDS 19307+2758` passed), NASA Exoplanet Archive (`pscomppars`), live Skydex index (`0` matches on all `9` vetted systems), and the 58-source archive cross-validator (`crossval_58_top3.csv`, queried `2026-12-13`).
- **Timeouts / not checked:** CDS Strasbourg TAP mirror (`tapvizier.cds.unistra.fr`) timed out during initial WDS queries and was replaced by the verified Harvard VizieR ASU mirror (`vizier.cfa.harvard.edu`); NASA IRSA TAP (`irsa.ipac.caltech.edu`) timed out on `Gaia-ASOI-00486` and `Gaia-ASOI-02869` (recorded as failed in `crossval_58_top3.csv`); ESA `gaiadr4.nss_two_body_orbit` returned transient HTTP 503 during bulk query, while `gaiadr4.nss_masses` succeeded (`63/158` targets).
