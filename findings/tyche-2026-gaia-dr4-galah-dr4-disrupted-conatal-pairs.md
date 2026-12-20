---
id: tyche-2026-gaia-dr4-galah-dr4-disrupted-conatal-pairs
name: "Gaia DR4 4777801407679079424 + 4777794157774283392 (+ 2 Unbound Co-Natal Pairs)"
batch_count: 3
short_description: "Three uncatalogued disrupted & ultra-wide unbound co-natal field pairs in Gaia DR4 6D and GALAH DR4 11-element tagging"
claim: "A zero-overlap Gaia DR4 6D x GALAH DR4 (R = 28,000, 11-element) search across 96,762 isolated solar-neighborhood field stars (d <= 500 pc, after excluding 84 prior Skydex common-origins stars and separating 30 dense >=4-star cluster controls = 433 stars) detects 17 true-wide chemodynamical pairs (0.50 <= s_proj <= 15.0 pc, s_3D <= 20 pc, dv_3D <= 2.0 km/s, >=9 shared clean elements, |d[Fe/H]| <= 0.10, chi2_red <= 0.90) versus 1.62 +/- 1.41 in 50 stratified velocity-shuffled Monte Carlo skies (10.49x enrichment, 10.9 sigma), alongside a clean metal-poor field null (0/20,018 stars at [Fe/H] <= -0.50, d <= 2 kpc). Upgrading 33/33 stars directly to official 66-month ESA Gaia DR4 (gaiadr4.gaia_source, nss_two_body_orbit, vari_rotation_modulation), running dual-potential (-50/+50 Myr MWPotential2014 & McMillan2017) tracebacks, 500-draw MC, anti-confounding (Teff, log g, SNR, [Fe/H])-matched chemical nulls, and 6-catalog CfA VizieR prior-art vetting (Hunt & Reffert 2024, El-Badry+2021, Kounkel+2020 Theia, Oh+2017, Cantat-Gaudin+2020, BANYAN) recovers 11/16 pairs as blind catalog controls, vetoes 1/16 hidden SB1 binary (|RV_DR4 - RV_GALAH| = 4.98 km/s), holds 1/16 radial-parallax-dominated pair with explicit caveats, and isolates 3 headline zero-prior-art (0/6 catalogs) unbound true-3D co-natal field pairs: (1) high-z disrupted wide binary Gaia DR4 4777801407679079424 + 4777794157774283392 (s_3D = 0.671 pc, s_proj = 0.659 pc, dv = 1.56 km/s = 10.2x v_esc, rewinding to 0.063 pc at -0.40 Myr in both potentials, 10.65x contraction, 11-element chi2_red = 0.648, p_Kiel = 0.018, zmax = 0.63 kpc); (2) ultra-wide diverging pair 6372216207099226240 + 6396442777586085120 (s_3D = 14.60 pc, s_proj = 12.30 pc = 1.89 deg, 8.65x r_J, dv = 1.44 km/s, 100% MC diverging from 5.73 pc at -8.40 Myr, 10-element chi2_red = 0.662, p_Kiel = 0.042, Teff-consistent A(Li) = 2.37/1.98); and (3) unbound G8V twin pair 6369386201608151808 + 6369389942522535936 (s_3D = 0.620 pc, s_proj = 0.607 pc, dv = 0.288 km/s, 11-element chi2_red = 0.775, p_Kiel = 0.0060 across 15,370 field twins, A(Li) = 1.67/1.54)."
claim_type: new discovery
status: candidate
kind: disrupted-conatal-field-pairs
moving: false
hunt: gaia-stellar-common-origins
uat:
  - "Wide binary stars"
  - "Stellar kinematics"
  - "Chemical abundances"
  - "Galactic archaeology"
  - "Moving clusters"

discoverer: "Chris Korhonen (@ckorhonen)"
discovered_date: "2026-12-20"

viewer: figure

images:
  figure: "findings/assets/tyche-2026-gaia-dr4-galah-dr4-disrupted-conatal-pairs/figure.webp"
  figure_caption: "ESA Gaia DR4 x GALAH DR4 disrupted and ultra-wide chemically-tagged co-natal field pairs (N = 16 vetted; 3 Headline Gold, 1 Caveated Radial-Parallax Pair, 1 Vetoed SB1 Impostor, 11 Blind Catalog Controls): (a) Dual-potential Gaia DR4 3D orbit traceback d(t) over -15 to +5 Myr in MWPotential2014 (solid) and McMillan2017 (dashed), showing Pair 1 (4777...) contracting 10.7x to 0.063 pc at -0.40 Myr and Pair 2 (6372+6396) contracting 2.55x from 14.60 to 5.73 pc at -8.40 Myr; (b) GALAH DR4 (R=28,000) 11-element abundance differences d[X/Fe] across Fe-peak, alpha, light, and s-process (Y, Ba) species; (c) Gaia DR4 projected separation s_proj vs. dv_3D against the 2 Msun escape velocity v_esc(s) and Jacobi radius r_J ~ 1.7 pc, cleanly separating the 3 Gold pairs from the vetoed SB1 impostor (pure DR4 dv = 4.25 km/s) and 11 blind catalog controls; (d) 50-trial stratified velocity-shuffled MC FAR (17 observed vs. 1.62 +/- 1.41 null, 10.5x / 10.9 sigma) and anti-confounding Kiel-matched (Teff, log g, SNR, [Fe/H]) chemical nulls (p_Kiel = 0.006-0.042)."

coords:
  ra_deg: 71.422295
  dec_deg: -53.700474
  epoch_mjd: 57936.375

identifiers:
  - "Gaia DR4 4777801407679079424"
  - "Gaia DR4 4777794157774283392"
  - "Gaia DR4 6372216207099226240"
  - "Gaia DR4 6396442777586085120"
  - "Gaia DR4 6369386201608151808"
  - "Gaia DR4 6369389942522535936"

summary_rows:
  - label: field sweep & mc far
    value: "96,762 field -> 17 vs 1.62 +/- 1.41 null"
    dim: "10.49x (10.9 sigma) over 50-trial stratified MC; 30 cluster controls separated"
  - label: pair 1 (disrupted binary)
    value: "4777801407679079424 + 4777794157774283392"
    dim: "0.67 -> 0.063 pc @ -0.40 Myr (10.7x); dv=1.56 km/s (10.2x v_esc); p_Kiel=0.018"
  - label: pair 2 (14.6 pc diverging)
    value: "6372216207099226240 + 6396442777586085120"
    dim: "s_proj=12.3 pc (1.89 deg, 8.7x r_J); 14.6 -> 5.73 pc @ -8.4 Myr; p_Kiel=0.042"
  - label: pair 3 (unbound g8v twins)
    value: "6369386201608151808 + 6369389942522535936"
    dim: "s_proj=0.61 pc, dv=0.29 km/s; 11 el chi2=0.77, p_Kiel=0.0060; A(Li)=1.67/1.54"
  - label: blind controls & sb1 veto
    value: "11/16 catalog controls + 1/16 SB1 vetoed"
    dim: "HR24/Theia/El-Badry+2021 blindly recovered; SB1 caught via |dRV|=4.98 km/s"

reproduce:
  command: "python3 findings/code/tyche-2026-gaia-dr4-galah-dr4-disrupted-conatal-pairs/reproduce.py"
  files:
    - path: "findings/code/tyche-2026-gaia-dr4-galah-dr4-disrupted-conatal-pairs/headline_3_gold_pairs.csv"
      label: "Frozen Gaia DR4 6D astrometry, GALAH DR4 11-element chemistry, and dual-potential metrics for 3 headline Gold pairs"
    - path: "findings/code/tyche-2026-gaia-dr4-galah-dr4-disrupted-conatal-pairs/all_16_vetted_pairs.csv"
      label: "Complete 16-pair Gaia DR4 vetted ledger (3 Headline Gold, 1 Caveated Radial-Parallax, 1 Vetoed SB1, 11 Blind Controls)"
    - path: "findings/code/tyche-2026-gaia-dr4-galah-dr4-disrupted-conatal-pairs/summary.json"
      label: "Silent-NULL denominators, zero-overlap ledger counts, 50-trial MC FAR, and Gaia DR4 join audit"
    - path: "findings/code/tyche-2026-gaia-dr4-galah-dr4-disrupted-conatal-pairs/reproduce.py"
      label: "Pure-stdlib offline verifier re-integrating all 3 Gold orbits in MWPotential2014 and McMillan2017"
  repo: "https://doi.org/10.57967/hf/12508"
  data_inputs: "GALAH DR4 mainstartable and vacdynamicstable via DataCentral TAP; ESA Gaia DR4 gaiadr4.gaia_source, gaiadr4.nss_two_body_orbit, and gaiadr4.vari_rotation_modulation via ESA TAP; 6 CfA VizieR catalogs (Hunt & Reffert 2024 J/A+A/686/A42/members, El-Badry+2021 J/MNRAS/506/2269/catalog, Kounkel+2020 J/AJ/160/279/table1, Oh+2017 J/AJ/153/257/table1, Cantat-Gaudin+2020 J/A+A/640/A1/nodup, Gagne+2018 J/ApJ/856/23/table5); OpenAlex API."

credit:
  observed_by: "ESA Gaia Mission (Data Release 4) and GALAH Collaboration (Data Release 4 / AAT HERMES)"
  measured_by: "Chris Korhonen (ORCID 0009-0005-5840-6649; Project Tyche; tyche-1)"
  found_by: "Chris Korhonen (@ckorhonen), Project Tyche"

data:
  survey: "ESA Gaia DR4 and GALAH DR4"
  release: "Gaia DR4 (gaia_source + nss_two_body_orbit + vari_rotation_modulation) and GALAH DR4 (mainstar + vacdynamics)"
  usage_rules: "All astrometric, spectroscopic, and archival catalog datasets are public open-access products."

known_check:
  date: "2026-12-20"
  sources:
    - "All 6 prior merged Skydex gaia-stellar-common-origins submissions (122 Gaia IDs, 31 GALAH sobject_ids explicitly excluded)"
    - "6 live CfA VizieR cluster, binary, and comoving catalogs: Hunt & Reffert (2024), El-Badry et al. (2021), Kounkel et al. (2020), Oh et al. (2017), Cantat-Gaudin et al. (2020), Gagne et al. (2018 BANYAN)"
    - "OpenAlex API literature check (SIMBAD TAP timed out during the run and was transparently logged and compensated by the 6 live VizieR catalogs)"
  result: "0% overlap with all 6 prior Skydex gaia-stellar-common-origins submissions; 0/6 VizieR catalog hits across all 3 headline Gold pairs (while 11/16 vetted pairs were cleanly recovered as blind positive controls in HR24, Theia, and El-Badry+2021)."

reported_to: "not yet"
---

## Evidence

- **Zero-overlap isolated field sweep (`96,762` solar-neighborhood + `20,018` metal-poor field stars):** Excluding all `122` Gaia IDs (`84` overlapping the `d <= 500 pc` GALAH DR4 footprint) from the `6` prior Skydex `gaia-stellar-common-origins` submissions and separating dense `>=4`-star comoving connected components (`30` open clusters/associations = `433` stars in `d <= 500 pc`; `4` metal-poor clusters = `80` stars in `[Fe/H] <= -0.50, d <= 2 kpc`) as blind positive controls isolates a clean field population (`flag_sp = 0`, `flag_fe_h = 0`, `RUWE < 1.25`, `SNR_ccd3 >= 35`, `plx/e_plx >= 15`). Requiring true sky-projected separation `0.50 <= s_proj <= 15.0 pc` (eliminating parallax-inflated close binaries), `s_3D <= 20 pc`, `dv_3D <= 2.0 km/s`, `>=9` shared unflagged elements across `11` nucleosynthetic species (`Fe, Mg, Si, Ca, Ti, Na, Al, Mn, Ni, Y, Ba`), `|d[Fe/H]| <= 0.10`, and `chi2_red <= 0.90` yields **`17` pairs vs. `1.62 +/- 1.41`** across `50` stratified `([Fe/H], |Z|)` velocity-shuffled Monte Carlo skies (**`10.49x` enrichment, `10.9 sigma`**; kinematic-only: `152` vs. `60.62 +/- 7.39`, `2.51x`). The complementary metal-poor field sweep (`[Fe/H] <= -0.50`, `d <= 2 kpc`) yields a clean null (`0` pairs vs. `0.00 +/- 0.00` null).
- **Official 66-month ESA Gaia DR4 6D upgrade, dual-potential tracebacks & anti-confounding chemical null:** All `33/33` stars in the `17` pairs match directly in `gaiadr4.gaia_source` (`33/33` with Gaia DR4 RVs; `1` pair dropped for incomplete astrometry on one component -> `16` fully vetted pairs). For every pair, we evaluate `gaiadr4.nss_two_body_orbit`, `|RV_DR4 - RV_GALAH| <= 2.5 km/s`, `E_bind = 0.5*dv^2 - G*M_tot/s > 0`, `500`-draw Gaia DR4 astrometry+RV Monte Carlo, `-50/+50 Myr` Velocity-Verlet orbit integration in both `MWPotential2014`-form and `McMillan2017`-form potentials, and a `500`-draw `(Teff, log g, SNR, [Fe/H])`-matched Kiel chemical null (`p_Kiel`, eliminating stellar-parameter Simpson's paradox).
- **Blind positive controls & SB1 impostor veto:** Live 6-catalog CfA VizieR vetting cleanly recovers **`11/16`** pairs as known cluster, Theia, or El-Badry+2021 controls, while our Gaia DR4 RVS vs. GALAH DR4 RV guard catches **`1/16`** hidden SB1 binary (`4486606228486660608 + 4488229799143990144`, `|RV_DR4 - RV_GALAH| = 4.98 km/s`, pure DR4 `dv = 4.25 km/s`, fast `P_rot = 1.49 d` vs. `24.55 d`). Three zero-prior-art (`0/6` VizieR) true-3D pairs survive all gates and independent `tyche-astro-v4.9` adversarial triage as headline `GOLD_CONATAL_PAIR` discoveries; a fourth zero-prior-art pair (`5350061059199600512 + 5350062369169455488`) is held out of `batch_count` with explicit caveats below.

## Measured

| Headline Pair (`Gaia DR4 ID 1 + ID 2`) | `s_3D` / `s_proj` (pc) | `dv_3D` GALAH / DR4 (km/s) | `E_bind` (`km^2/s^2`) | `d_min(-t)` MW14 / McM17 (`t_min`) | `n_el` / `chi2_red` / `d[Fe/H]` | `p_Kiel` | `zmax` (kpc) & `A(Li)` | Prior Art |
| --- | :---: | :---: | ---: | :---: | :---: | ---: | :---: | :---: |
| **Pair 1:** `4777801407679079424` + `4777794157774283392` | `0.671` / **`0.659`** | `1.560` / `1.507` | `+1.206` (`10.2x v_esc`) | **`0.063 / 0.063 pc`** (`-0.40 Myr`, `10.7x`) | `11` / `0.648` / `+0.080` | `0.0180` | `0.63 / 0.63` · `— / 1.69` | `0/6` |
| **Pair 2:** `6372216207099226240` + `6396442777586085120` | **`14.604`** / **`12.303`** | `1.438` / `1.537` | `+1.034` (`8.65x r_J`) | **`5.738 / 5.726 pc`** (`-8.40 Myr`, `2.55x`) | `10` / `0.662` / `+0.016` | `0.0419` | `0.24 / 0.26` · `2.37 / 1.98` | `0/6` |
| **Pair 3:** `6369386201608151808` + `6369389942522535936` | `0.620` / **`0.607`** | `0.288` / `0.370` | `+0.029` (unbound) | `0.620 / 0.620 pc` (`0.0 Myr`; `+2.0 Myr` `0.21 pc`) | `11` / `0.775` / `-0.019` | **`0.0060`** | `0.23 / 0.24` · `1.67 / 1.54` | `0/6` |

## Inferred

- **Pair 1 (`4777801407679079424 + 4777794157774283392`, Recently Disrupted High-z Disk Wide Binary):** Separated by `0.659 pc` (`136 kAU`, `4.89'`), yet moving apart at `1.56 km/s` (`10.2x` escape velocity), tracing back identically in `MWPotential2014` and `McMillan2017` to **`0.063 pc` just `-0.40 Myr` ago** (`10.65x` contraction vs. `0.671 pc` at `+t`). Its 11-element GALAH DR4 fingerprint agrees within `<=0.022 dex` across all four alpha species (`Mg, Si, Ca, Ti`) and both s-process species (`Y, Ba`), with identical `zmax = 0.63 kpc` and `RUWE = 1.009 / 0.985`; it was missed by El-Badry+2021 because its unbound kick exceeds bound-binary velocity cuts.
- **Pair 2 (`6372216207099226240 + 6396442777586085120`, Ultra-Wide 14.6 pc Diverging Pair):** Separated by `12.30 pc` on the sky (`1.89 deg`, `8.65x r_J`) with sub-0.07 km/s DR4-vs-GALAH RV stability on both stars, **100% (`500/500`) MC draws diverging from a tighter past** (`5.73 pc @ -8.40 Myr`, `2.55x` contraction), `10`-element `chi2_red = 0.662` (`d[Fe/H] = +0.016`, `d[Ba/Fe] = +0.022`, `p_Kiel = 0.042`), matching `zmax = 0.24/0.26 kpc`, and `Teff`-consistent lithium depletion (`A(Li) = 2.37` at `5913 K` vs. `1.98` at `5699 K`).
- **Pair 3 (`6369386201608151808 + 6369389942522535936`, Unbound G8V Solar-Type Twins):** Near-identical G8V dwarfs (`Teff = 5506 / 5494 K`, `log g = 4.47 / 4.52`, `A(Li) = 1.67 / 1.54`, `zmax = 0.235 / 0.238 kpc`, `RUWE = 0.992 / 0.991`) at `0.607 pc` (`125 kAU`) and `dv = 0.288 km/s` (`|dRV| <= 0.15 km/s`), achieving the strongest anti-confounding chemical rarity (`p_Kiel = 0.0060`, top `0.6%` of `15,370` Kiel-matched field twins).

## Confidence

- **High across all 3 headline pairs.** Caveats: (1) Live SIMBAD TAP timed out during the run and was compensated by 6 live CfA VizieR cluster/binary/comoving catalogs and OpenAlex; a follow-up SIMBAD check once online is recommended for completeness. (2) Pair 3 (`6369...`) shows nominal future contraction (`0.21 pc @ +2.0 Myr`) consistent with either an unbound marginally hyperbolic wide-binary passage or a low-velocity (`0.29 km/s`) dissolving pair whose radial separation is within `1 sigma` parallax uncertainty. (3) One additional zero-prior-art pair (`5350061059199600512 + 5350062369169455488`, `s_3D = 7.77 pc`, `s_proj = 0.60 pc`, `dv = 1.10 km/s`, `d_min(-t) = 5.17 pc @ -5.15 Myr`, `chi2_red = 0.578`, `p_Kiel = 0.078`, `0/6` VizieR, `0/0` OpenAlex) is **explicitly held out of `batch_count`** because its 3D separation is radial-parallax-dominated (`s_proj/s_3D = 0.077`) and its Gaia DR4 rotation periods diverge (`24.3 d` vs. `5.15 d`), suggesting a possible unresolved inner binary on the fast rotator.

## Left out

- `30` dense `>=4`-star open clusters/associations (`433` stars, `d <= 500 pc`) and `4` metal-poor clusters (`80` stars) separated as blind controls; `11/16` vetted pairs matched in Hunt & Reffert (2024), Kounkel+2020, or El-Badry+2021; `1/16` vetoed SB1 impostor (`4486606228486660608 + 4488229799143990144`); and `1/16` caveated radial-parallax-dominated pair (`5350061059199600512 + 5350062369169455488`).

## Reproduce

Run `python3 findings/code/tyche-2026-gaia-dr4-galah-dr4-disrupted-conatal-pairs/reproduce.py` (pure Python 3 stdlib, offline) to verify all funnel denominators, 50-trial MC FAR, blind controls, SB1 veto, and live dual-potential Velocity-Verlet orbit re-integration for all 3 headline Gold pairs.
