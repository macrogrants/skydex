---
id: tyche-2026-galah-gaia-dr4-li-rich-giant-binaries
name: "Gaia DR4 5839211624666752256 (+ 5 Li-Rich Giant Binaries)"
batch_count: 6
short_description: "Six uncatalogued GALAH DR4 3D-NLTE Li-rich giants in Gaia DR4 orbits revealing dark WD/compact and tidally spun-up pairs"
claim: "Cross-matching 917,588 GALAH DR4 stars (1,303 clean 3D-NLTE Li-rich giants with A(Li) >= 2.0, log g <= 3.3, Teff <= 5500 K, flag_sp = flag_fe_h = flag_a_li = 0, SNR_ccd3 >= 20, and 0 collisions against all 8 prior Skydex atypical-chemical-abundances findings) against ESA Gaia DR4 nss_two_body_orbit and nss_masses isolates 17 orbital Li-rich giants (13 newly discovered in Gaia DR4; 17/17 strictly non-Barium-rich with [Ba/Fe] < +0.80). After live 3C 273-calibrated CfA VizieR (AllWISE, GALEX, eRASS1, 2RXS), Harvard SIMBAD TAP, 6 published Li-rich giant catalogs, GALAH DR4 vacdynamicstable kinematics, TESS SPOC/QLP vetting, and independent tyche-astro-v4.9 triage—which reject 2 young X-ray/PMS impostors (including Orion Y*O 3216467266714635008)—we report 6 headline uncatalogued (0/6 prior Li-rich catalogs) evolved Li-rich giant binaries: dark CO-WD eccentric tidal-pumping rapid rotator Gaia DR4 5839211624666752256 (A(Li) = 2.58, vsini = 12.6 km/s, P = 745.5 d, e = 0.746, M2 = 0.57 Msun, F2/F1 = 0.006, periastron Roche fill 0.485), thick-disk quasi-circular dark He-WD binary 5289431071760565760 (A(Li) = 3.06, P = 565.3 d, e = 0.108, M2 = 0.41 Msun, F2/F1 = -0.014), tight circularized post-interaction SB1 5357972187109224960 (A(Li) = 2.74, P = 134.1 d, e = 0.079, M2_min >= 0.98 Msun), dark 1.39 Msun compact-companion candidate 5299380513824780672 (A(Li) = 2.21, P = 1577.9 d, M2 = 1.39 Msun, F2/F1 = 0.015), and two rapidly rotating brand-new Gaia DR4 AstroSpectroSB1 binaries (5360953444161830016 and 5853475554714136448) requiring UV/blue-arm veiling checks to separate massive WDs from F/G main-sequence companions."
claim_type: new discovery
status: candidate
kind: lithium-rich-giant-binaries
moving: false
hunt: atypical-chemical-abundances
uat:
  - "Chemically peculiar stars"
  - "Red giant stars"
  - "Astrometric binary stars"
  - "White dwarf stars"
  - "Chemical abundances"

discoverer: "Chris Korhonen (@ckorhonen)"
discovered_date: "2026-12-20"

viewer: figure

images:
  figure: "findings/assets/tyche-2026-galah-gaia-dr4-li-rich-giant-binaries/figure.webp"
  figure_caption: "GALAH DR4 3D-NLTE Lithium-rich evolved giants with Gaia DR4 binary orbits (N = 17 screened; 6 Headline Gold, 4 Additional Gold, 5 Low-Priority/Known Variables, 2 Rejected PMS Impostors): (a) 3D-NLTE A(Li) vs. Gaia M_G separating evolved giants (M_G < 1.0) from the two rejected young X-ray/PMS impostors (M_G > 2.5); (b) Gaia DR4 orbital period vs. eccentricity separating tidally circularized post-mass-transfer systems (5357972187109224960 at P = 134.1 d, e = 0.079; 5289431071760565760 at P = 565.3 d, e = 0.108) from high-eccentricity periastron tidal-pumping rapid rotator 5839211624666752256 (P = 745.5 d, e = 0.746, Roche fill 0.485); (c) Gaia DR4 dynamical companion mass M2 vs. flux ratio F2/F1 (N = 7) isolating 4 dark degenerate companions (F2/F1 <= 0.015, including M2 = 1.39 Msun dark companion candidate 5299380513824780672) from 2 rapid rotators in the WD-vs-MS veiling-check zone (F2/F1 ~ 0.058-0.062); (d) GALAH DR4 [Ba/Fe] vs. A(Li) proving 17/17 are strictly disjoint from the prior Skydex Barium-WD lane ([Ba/Fe] >= +0.80)."

coords:
  ra_deg: 197.938846
  dec_deg: -74.306459
  epoch_mjd: 57936.375

identifiers:
  - "Gaia DR4 5839211624666752256"
  - "TYC 9253-1999-1"
  - "Gaia DR4 5289431071760565760"
  - "Gaia DR4 5357972187109224960"
  - "Gaia DR4 5299380513824780672"
  - "Gaia DR4 5360953444161830016"
  - "Gaia DR4 5853475554714136448"

summary_rows:
  - label: screening funnel
    value: "917,588 -> 1,303 Li giants -> 17 DR4 orbits"
    dim: "13/17 NEW in Gaia DR4; 0/17 Barium-WD overlap ([Ba/Fe] < +0.80)"
  - label: lead tidal-pumping wd
    value: "Gaia DR4 5839211624666752256 (NEW DR4)"
    dim: "A(Li)=2.58, vsini=12.6 km/s, P=745.5 d, e=0.746, M2=0.57 Msun, F2/F1=0.006"
  - label: highest-li dark he-wd
    value: "Gaia DR4 5289431071760565760 (A(Li)=3.06)"
    dim: "Thick-disk RC giant (zmax=1.61 kpc), P=565.3 d, e=0.108, M2=0.41 Msun, F=-0.014"
  - label: circularized post-mt sb1
    value: "Gaia DR4 5357972187109224960 (NEW DR4)"
    dim: "A(Li)=2.74, [Ba/Fe]=+0.56, P=134.1 d, e=0.079, M2_min>=0.98 Msun, fill=0.343"
  - label: dark 1.39 msun companion
    value: "Gaia DR4 5299380513824780672 (F=0.015)"
    dim: "A(Li)=2.21, P=1577.9 d, e=0.471, M2=1.39 Msun (~6x fainter than F3V MS star)"
  - label: impostors rejected
    value: "2 young X-ray/PMS stars vetoed"
    dim: "3216467266714635008 (Orion Y*O, M_G=4.11) & 5507464674226166144 (M_G=3.39)"

reproduce:
  command: "python3 findings/code/tyche-2026-galah-gaia-dr4-li-rich-giant-binaries/reproduce.py"
  files:
    - path: "findings/code/tyche-2026-galah-gaia-dr4-li-rich-giant-binaries/headline_6_gold_binaries.csv"
      label: "6 headline uncatalogued GALAH DR4 3D-NLTE Li-rich giant binaries with Gaia DR4 orbits"
    - path: "findings/code/tyche-2026-galah-gaia-dr4-li-rich-giant-binaries/all_17_screened_li_orbits.csv"
      label: "Complete 17-target Gaia DR4 orbital sample (6 Headline Gold, 4 Additional Gold, 5 Low-Priority/Var, 2 Rejected PMS)"
    - path: "findings/code/tyche-2026-galah-gaia-dr4-li-rich-giant-binaries/summary.json"
      label: "Exact GALAH DR4 and Gaia DR4 denominators, 0% overlap ledger counts, and 3C 273 calibration"
    - path: "findings/code/tyche-2026-galah-gaia-dr4-li-rich-giant-binaries/reproduce.py"
      label: "Offline pure-stdlib verifier asserting all funnel, zero-overlap, PMS-veto, and physical-mass checks"
  repo: "https://doi.org/10.57967/hf/12508"
  data_inputs: "GALAH DR4 mainstartable, vac3dnltelitable, and vacdynamicstable via DataCentral TAP; ESA Gaia DR4 gaiadr4.nss_two_body_orbit, gaiadr4.nss_masses, and gaiadr4.gaia_source plus gaiadr3.nss_two_body_orbit novelty cross-check; CfA VizieR AllWISE (II/328/allwise), GALEX AIS (II/335/galex_ais), TIC v8.2 (IV/39/tic82), eRASS1 Main, 4XMM-DR14, and 2RXS; Harvard SIMBAD TAP; MAST TESS SPOC/QLP light curves; 6 published Li-rich giant VizieR catalogs (Deepak & Reddy 2019, Gao et al. 2019, Casey et al. 2019, Martell et al. 2021, Yan et al. 2022, Sayeed et al. 2024); arXiv API."

credit:
  observed_by: "GALAH Collaboration (DR4 / Anglo-Australian Telescope HERMES), ESA Gaia (DR4), NASA TESS, NASA WISE, and eROSITA-DE (eRASS1)"
  measured_by: "Chris Korhonen (ORCID 0009-0005-5840-6649; Project Tyche; tyche-1)"
  found_by: "Chris Korhonen (@ckorhonen), Project Tyche"

data:
  survey: "GALAH DR4, ESA Gaia DR4, TESS, AllWISE, GALEX, eRASS1"
  release: "GALAH DR4 (mainstar + 3D-NLTE Li VAC + dynamics VAC), Gaia DR4, AllWISE, eRASS1 DR1"
  usage_rules: "All input catalogs and light curves are open public archival data products"

known_check:
  date: "2026-12-20"
  sources:
    - "All 8 prior merged Skydex atypical-chemical-abundances findings plus halo-dark-companions-five-gaia-dr4 (1,274 Gaia IDs, 1,232 GALAH sobject_ids, 253 2MASS IDs explicitly excluded)"
    - "Harvard SIMBAD TAP (5 arcsec cone; calibrated on 3C 273) and arXiv API"
    - "6 published VizieR Li-rich giant catalogs: J/MNRAS/484/2000 (Deepak & Reddy 2019), J/ApJS/245/33 (Gao et al. 2019), J/ApJ/880/125 (Casey et al. 2019), J/MNRAS/505/5340 (Martell et al. 2021), J/ApJ/929/14 (Yan et al. 2022), J/ApJ/964/42 (Sayeed et al. 2024)"
    - "gaiadr3.nss_two_body_orbit novelty cross-check (distinguishing 13 brand-new Gaia DR4 orbits from 4 DR3+DR4 orbits)"
  result: "0/17 prior Skydex collisions; 17/17 strictly non-Barium-rich ([Ba/Fe] < +0.80); 0/6 prior Li-rich giant catalog hits and 0 arXiv hits across all 6 headline Gold binaries on 2026-12-20 (4/6 are brand-new Gaia DR4 NSS orbits absent from Gaia DR3 NSS; SIMBAD lists NONE for 4/6 and only generic * or SB* for TYC 9253-1999-1 and UCAC4 145-011057)."

reported_to: "not yet"
---

## Evidence

- **Strictly zero-overlap GALAH DR4 3D-NLTE Lithium + Gaia DR4 NSS lane:** All 8 prior Skydex `atypical-chemical-abundances` submissions targeted REE/Przybylski roAp stars, heavy n-capture CEMP-s/r-II stars, a polluted DAZ white dwarf, or `[Ba/Fe] >= +0.80` Barium-WD orbits. Screening `917,588` GALAH DR4 `mainstartable` stars (`269,322` giants with `log g <= 3.3, Teff <= 5500 K` -> `79,537` clean giants with `flag_sp = flag_fe_h = flag_a_li = 0` -> `1,303` clean 3D-NLTE Li-rich giants with `A(Li) >= 2.0, SNR_ccd3 >= 20`, `0` NULL Gaia IDs, `1,303/1,303` matched in `vac3dnltelitable`, `0` prior-art collisions) against ESA Gaia DR4 `nss_two_body_orbit` and `nss_masses` yields **`17` orbital Li-rich giants** (**`13/17` brand-new in Gaia DR4**, `17/17` strictly `[Ba/Fe] < +0.80`).
- **Live positive-control calibration & impostor rejection (`arXiv:2612.27051` guards):** Live CfA VizieR + Harvard SIMBAD TAP calibration on `3C 273` confirmed `eRASS1 = 1`, `2RXS = 1`, `AllWISE = 1`, `GALEX = 1`, `SIMBAD = 1`. Cross-checking `M_G`, Galactic vertical excursion `z_max` (`vacdynamicstable`), X-ray catalogs (`eRASS1`, `4XMM`, `2RXS`), AllWISE `qph`, TESS SPOC/QLP light curves (`15/17` downloaded, PDCSAP vs. SAP Lomb-Scargle), and `tyche-astro-v4.9` adversarial triage cleanly rejected **2 young X-ray/PMS impostors** (`3216467266714635008`, SIMBAD `Y*O` in Orion, `M_G = 4.11`, `z_max = 0.09 kpc`; and `5507464674226166144`, `M_G = 3.39`, `z_max = 0.08 kpc`), separated **5 low-priority / previously catalogued variables** (including Cepheid `4445203091647612288` and known `HB*` `6439346198041091840`), and elevated **`10` `GOLD_LI_BINARY_GIANT` systems**, led by **`6` headline uncatalogued (`0/6` prior Li catalogs) evolved giant binaries**.

## Measured

### 6 Headline Gold Uncatalogued Li-Rich Giant Binaries (`batch_count: 6`)

| Gaia DR4 `source_id` (`SIMBAD`) | `A(Li)` / `EW` (`SNR3`) | `Teff` / `log g` / `[Fe/H]` / `vsini` | `M_G` / `z_max` | Orbit (`New DR4?`) | `P` (d) / `e` | `M1` -> `M2` (`Msun`) / `F2/F1` | `R_*/R_L,peri` · `[Ba/Fe]` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **5839211624666752256** (`TYC 9253-1999-1`, `*`) | **`2.58`** / `404 mA` (`151`) | `4125` / `1.64` / `-0.27` / **`12.6`** | `-0.43` / `0.60 kpc` | **`AstroSpectroSB1`** (**NEW**) | `745.5` / **`0.746`** | `0.89` -> **`0.57`** / **`0.006`** | **`0.485`** · `+0.20` |
| **5289431071760565760** (`UCAC4 145-011057`, `SB*`) | **`3.06`** / `334 mA` (`52`) | `4886` / `2.47` / `-0.37` / `6.1` | `+0.52` / **`1.61 kpc`** | `Orbital` (DR3+DR4) | `565.3` / **`0.108`** | `1.17` -> **`0.41`** / **`-0.014`** | `0.065` · `+0.19` |
| **5357972187109224960** (`NONE`) | **`2.74`** / `254 mA` (`55`) | `4982` / `2.41` / `+0.08` / `6.4` | `-0.41` / `0.75 kpc` | **`SB1`** (**NEW**) | **`134.1`** / **`0.079`** | `1.70` -> **`>=0.98`** (`f(M)=0.131`) | **`0.343`** · `+0.56` |
| **5299380513824780672** (`NONE`) | **`2.21`** / `164 mA` (`60`) | `4915` / `2.47` / `+0.18` / `4.9` | `+0.25` / `0.40 kpc` | `AstroSpectroSB1` (DR3+DR4) | `1577.9` / `0.471` | `2.89` -> **`1.39`** / **`0.015`** | `0.083` · `+0.16` |
| **5360953444161830016** (`NONE`) | **`2.40`** / `328 mA` (`105`) | `4434` / `2.02` / `-0.44` / **`15.9`** | `+0.34` / **`1.19 kpc`** | **`AstroSpectroSB1`** (**NEW**) | `2333.2` / `0.295` | `1.81` -> `1.26` / `0.058` | `0.047` · `+0.16` |
| **5853475554714136448** (`NONE`) | **`2.40`** / `95 mA` (`104`) | `5499` / `2.86` / `-0.16` / **`24.4`** | `+0.76` / `0.16 kpc` | **`AstroSpectroSB1`** (**NEW**) | `544.8` / `0.541` | `1.62` -> `0.99` / `0.062` | `0.134` · `+0.77` |

### Complete 17-Target Gaia DR4 Orbital Sample Summary (`all_17_screened_li_orbits.csv`)

| Tier | Gaia DR4 `source_id` | `A(Li)` | `M_G` | Orbit (`New DR4?`) | `P` (d) / `e` | `M2` (`Msun`) / `F2/F1` | Disposition |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| Additional Gold | `3324890456222396032` | `2.45` | `+0.10` | `Orbital` (DR3+DR4) | `888.4` / `0.415` | `0.55` / `0.012` | Dark CO-WD (`0` Li cats, `UCAC4 484-019285 SB*`) |
| Additional Gold | `5814741237478305024` | `2.53` | `+0.55` | `Orbital` (NEW) | `1612.8` / `0.498` | `--` / `--` | Wide new DR4 orbit (`0` Li cats, `TYC 9051-793-1`) |
| Additional Gold | `6087493341765160576` | `2.51` | `+1.46` | `Orbital` (NEW) | `1214.9` / `0.405` | `--` / `--` | New DR4 orbit (`1` prior Li cat, `W4` UL `AABU`) |
| Additional Gold | `5235723330382678016` | `2.07` | `-0.68` | `Orbital` (NEW) | `1928.9` / `0.227` | `--` / `--` | Luminous RGB/AGB (`0` Li cats, TESS `SNR=482`) |
| Low-Prio / Var | `6815610798032874240` | `2.51` | `+0.25` | `OrbPoor` (NEW) | `2978.5` / `0.628` | `--` / `--` | Poorly constrained wide orbit (`W4` UL `AAAU`) |
| Low-Prio / Var | `4073624163541434624` | `2.17` | `+1.49` | `SB1` (DR3+DR4) | `247.3` / `0.078` | `>=0.53` / `--` | Circularized SB1 (`TYC 6864-1414-1 SB*`, `0` Li cats) |
| Low-Prio / Var | `4445203091647612288` | `2.17` | `+2.14` | `Orbital` (NEW) | `662.7` / `0.415` | `0.37` / `-0.040` | Known Cepheid (`ROTSE1`, `cC*`, `3` Li cats) |
| Low-Prio / Var | `6439346198041091840` | `2.10` | `+0.80` | `Orbital` (NEW) | `1967.5` / `0.113` | `--` / `--` | Known Li-rich `HB*` (`4` Li cats; new DR4 orbit) |
| Low-Prio / Var | `6205976027575894528` | `2.02` | `+1.54` | `OrbPoor` (NEW) | `3693.4` / `0.574` | `--` / `--` | Poorly constrained wide orbit (`0` Li cats) |
| **Rejected PMS** | `3216467266714635008` | `2.55` | **`+4.11`** | `Orbital` (NEW) | `477.3` / `0.226` | `--` / `--` | **Vetoed:** Orion `Y*O`, `z_max=0.09 kpc`, `2` X-ray |
| **Rejected PMS** | `5507464674226166144` | `2.43` | **`+3.39`** | `Orbital` (NEW) | `1759.1` / `0.785` | `--` / `--` | **Vetoed:** Faint `M_G`, `z_max=0.08 kpc`, `2` X-ray |

## Inferred

- **Two distinct binary pathways to anomalous red-giant Lithium enrichment:**
  1. **Dark White-Dwarf / Compact Companions (`F2/F1 <= 0.015`) & Tidal Interaction:** `Gaia DR4 5839211624666752256` pairs a rapidly rotating (`v sin i = 12.6 km/s`) bare-photosphere (`W1 - W4 = +0.043, AAAA`) RGB giant with a dark `0.57 Msun` CO-WD (`F2/F1 = 0.006`) on an extreme `e = 0.746` orbit reaching `48.5%` of its periastron Roche lobe—direct evidence of periastron tidal pumping driving rotational mixing. `Gaia DR4 5289431071760565760` (`A(Li) = 3.06`, thick-disk `z_max = 1.61 kpc`) and `Gaia DR4 5357972187109224960` (`A(Li) = 2.74`, `P = 134.1 d`, `e = 0.079`, `M2_min >= 0.98 Msun`) represent quasi-circular post-mass-transfer / stripped-companion systems. `Gaia DR4 5299380513824780672` (`M2 = 1.39 Msun`, `F2/F1 = 0.015`, ~6x fainter than a `1.39 Msun` F3V star at `M_G = +0.25`) is a compelling dark ultra-massive ONe-WD / neutron-star / inner-binary candidate.
  2. **Rapidly Rotating `NEW_DR4` `AstroSpectroSB1` Pairs (`5360953444161830016` and `5853475554714136448`):** Both are uncatalogued rapid rotators (`15.9` and `24.4 km/s`, the latter dual-enriched with `[Ba/Fe] = +0.77`), but their non-zero Gaia flux ratios (`F2/F1 = 0.058` and `0.062`) lie near the expected luminosity of a `1.0-1.26 Msun` F/G main-sequence star relative to an `M_G ~ 0.3-0.8` giant (`~0.06`). We therefore classify their companions transparently as **massive WD vs. F/G MS candidates** pending blue-arm/UV veiling checks.

## Confidence

- **High for evolved giant status, 3D-NLTE Li enrichment, zero Skydex overlap, and Gaia DR4 orbital reality; explicit caveats documented for Gate 2:**
  1. **`fluxratio` vs. Main-Sequence Veiling (`5360953444161830016`, `5853475554714136448`):** Unlike the 4 dark-companion systems (`F2/F1 <= 0.015`), `F2/F1 = 0.058-0.062` permits an F5V/G2V MS companion; GALEX/Swift UV or blue-arm (`CCD1`) spectral decomposition is required to distinguish a massive WD from a luminous MS star.
  2. **AllWISE `W4` Upper-Limit Trap (`arXiv:2612.27051`):** `5357972187109224960` (`W1 - W4 = 1.70`, `qph = AAAU`), `5853475554714136448` (`AAAU`), `6815610798032874240` (`AAAU`), and `6087493341765160576` (`AABU`) have `W4` upper limits (`U`), NOT real circumstellar dust detections; we explicitly do not claim IR dust excess for any of them.
  3. **Direct 1D HERMES `6707.8 A` Spectrum Verification:** All 6 headline stars pass `flag_a_li = 0`, `flag_sp = 0`, `SNR_ccd3 = 52-151`, and 3D-NLTE `vac3dnltelitable` blend checks, but direct 1D HERMES CCD3 spectrum inspection (checking `Li I 6707.8 A` vs. `Fe I 6707.4 A`/`CN` and ruling out SB2 line doubling) is recommended prior to archival publication.
  4. **TESS Multi-Sector Rotation Periods:** Single-sector (`27 d`) TESS SPOC/QLP Lomb-Scargle scans (`0.5-25 d`) are too short to uniquely pin down `15-80 d` rotation periods for `10-20 Rsun` giants; multi-sector stitching is needed to test Hut (1981) pseudo-synchronization directly.

## Left out

- **2 young X-ray/PMS impostors** (`Gaia DR4 3216467266714635008` in Orion `Y*O`, `M_G = 4.11`; `Gaia DR4 5507464674226166144`, `M_G = 3.39`) rejected by our `M_G` / `z_max` / X-ray / SIMBAD PMS guard.
- **5 low-priority or previously catalogued systems** (`6815610798032874240`, `6205976027575894528`, `4073624163541434624`, Cepheid `4445203091647612288`, known `HB*` `6439346198041091840`) and **4 additional Gold systems** (`3324890456222396032`, `5814741237478305024`, `6087493341765160576`, `5235723330382678016`) documented in the full 17-target table and CSV but excluded from `batch_count: 6`.

## Open questions

- High-S/N blue-optical / NUV spectroscopy (`Swift/UVOT` or `HST/COS`) of `5299380513824780672` (`M2 = 1.39 Msun, F2/F1 = 0.015`) to test whether the dark companion is an ultra-massive ONe WD, a neutron star, or a tight inner binary, and of `5360953444161830016` / `5853475554714136448` to resolve the WD vs. MS companion degeneracy.
- Multi-epoch high-resolution RVs and `12C/13C` isotopic ratios for `5839211624666752256` and `5357972187109224960` to measure deep-mixing signatures directly.

## Reproduce

```bash
python3 findings/code/tyche-2026-galah-gaia-dr4-li-rich-giant-binaries/reproduce.py
```

- `findings/code/tyche-2026-galah-gaia-dr4-li-rich-giant-binaries/headline_6_gold_binaries.csv` — 6 headline uncatalogued Li-rich giant binaries.
- `findings/code/tyche-2026-galah-gaia-dr4-li-rich-giant-binaries/all_17_screened_li_orbits.csv` — Complete 17-target Gaia DR4 orbital sample including additional Gold, low-priority/variable, and rejected PMS systems.
- `findings/code/tyche-2026-galah-gaia-dr4-li-rich-giant-binaries/summary.json` — Exact funnel denominators, `0%` overlap ledger counts, and `3C 273` calibration.
- `findings/code/tyche-2026-galah-gaia-dr4-li-rich-giant-binaries/reproduce.py` — Offline pure-stdlib verifier asserting every gate and physical mass invariant.

## Corrections

- `2026-12-20`: Initial Gate-2-ready staging bundle prepared for independent adversarial refereeing.
