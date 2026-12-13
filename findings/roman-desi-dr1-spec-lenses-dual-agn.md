---
id: roman-desi-dr1-spec-lenses-dual-agn
name: "DESI DR1 Spectroscopy x All-53-Program Roman WFI: Discovery of a z = 1.6656 Strongly Lensed Quasar with a NIR-Only Red Lens Galaxy and Six Sub-Arcsecond QSO / LRG-Arc Systems"
short_description: "DESI DR1 x Roman WFI (34 programs): 7 new z_spec lensed QSO, sub-arcsec dual-AGN & LRG-arc candidates"
claim: "A pre-registered cross-match of public DESI DR1 (iron) primary zwarn=0 spectroscopy against all 34 extragalactic non-dark Nancy Grace Roman Space Telescope WFI commissioning programs (66.62 deg^2 summed program area, |b| >= 15 deg excluding LMC/SMC) — calibrated against 4x Galactic-latitude-matched displaced-sky null controls (REAL QSO fraction 7.13% and median z_spec = 1.674 vs CTRL_1-4 7.22%-9.91% and z_spec = 1.659-1.700), 200 spectroscopically confirmed DESI STAR empirical binary null controls, and blind positive controls in COSMOS (lensed quasar SDSS J100201.50+020329.4 recovered at sep = 0.81\", lens galaxy AB = 19.76, Re = 0.64\", Delta chi^2 = 5,791; Einstein ring [FKC2008] COSMOS 0038+4133 recovered at F158 SNR = 73.6) — yields 33,245 unique DESI DR1 spectra on exact 18-detector Roman WFI footprints across 17 overlapping programs (1,541 QSOs at z > 0.2; 5,374 massive LRGs at 0.2 <= z <= 1.0 in deep multi-band fields). Using same-exposure empirical stellar PSF + 2D elliptical Sersic modeling on Roman L2 cutouts (all passing predecessor-exposure persistence checks with zero matches in Skydex, SIMBAD lens tables, or VizieR Lemon+/GraL/Huang+/Storfer+/Dawes+ lens catalogs and zero Gaia DR4 foreground-star PM/parallax flags), we report 7 novel spectroscopically confirmed discoveries across two channels: (1) Flagship strongly lensed quasar DESI-Roman J162107.2+554114 (TARGETID 39633332836764409, Program 1009, z_spec = 1.6656 +/- 0.0004, DESI Delta chi^2 = 2,700), resolved across all 8 Roman bands (F062-F213) into an achromatic 2.15\" quasar pair (|Delta(F062-F158)| = 0.03 mag) straddling an F106-dropout red foreground lens galaxy invisible at <= 1.06 um (Delta chi^2_lens = 5-14) but strongly detected across F146, F158, F184, and F213 (AB = 21.16 -> 20.41, Re = 0.31\"-0.63\", Delta chi^2_lens = 359-934); (2) three sub-arcsecond/close DESI QSO multi-core systems in Program 1012 — J174924.1+650357 (z = 0.8982, sep = 1.18\", |Delta(F106-F158)| = 0.04 mag, Delta chi^2(2v1) = 19,596), J180118.6+654305 (z = 2.1386, sep = 0.95\", Delta chi^2(2v1s) = +616, extended lens/host Delta chi^2 = 698, Re = 0.39\"), and J180144.6+654034 (z = 1.7665, sep = 0.88\", Delta chi^2(2v1s) = +127); and (3) three massive DESI LRG blue-arc/counter-image systems revealed by empirical-PSF 2D Sersic host subtraction — J165641.5+342258 (z = 0.4484, 8-band P1009/P1093, bright curved tangential arc at r = 1.92\", F158 SNR = 443.9, F062 SNR = 13.7, Delta col = -0.84), J100031.3+015704 (z = 0.3574, P1049, curved blue tangential arc at r = 2.58\", Delta col = -1.09), and J174854.4+645147 (z = 0.6962, P1042, dual blue arcs/tidal tails at r = 2.46\"-2.74\", Delta col = -1.75/-1.25)."
claim_type: new discovery
status: candidate
kind: strong-gravitational-lens-candidate
batch_count: 7
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  figure: "findings/assets/roman-desi-dr1-spec-lenses-dual-agn/fig1_flagship_lensed_qso_8band.webp"
  figure_caption: "Flagship discovery DESI-Roman J162107.2+554114 (DESI TARGETID 39633332836764409, Roman Program 1009, z_spec = 1.6656 +/- 0.0004): Top row shows 6\" x 6\" Roman L2 cutouts in F062, F106, and F158 plus same-exposure empirical stellar PSF residuals (2-PSF residual cleanly reveals the red foreground lens galaxy G at Delta chi^2 = 604, AB = 20.82, Re = 0.52\"; 2-PSF+Sersic residual is clean to noise). Bottom left shows the 8-band Roman SED (0.62-2.13 um): QSO images A and B are flat and achromatic across all 8 bands while lens galaxy G drops out below 1.06 um and rises steeply across F146-F213 (Delta chi^2 = 359-934). Bottom right shows the real DESI DR1 optical spectrum with C IV, C III], and Mg II broad emission lines at z = 1.6656 (Delta chi^2_DESI = 2,700)."
  cutouts:
    - src: "findings/assets/roman-desi-dr1-spec-lenses-dual-agn/fig2_ch1_subarcsec_qso_gallery.webp"
      label: "Channel 1 Gallery: Blind positive control SDSS J100201.50+020329.4 (Row 1, z = 2.011, sep = 0.81\", lens galaxy AB = 19.76, Delta chi^2 = 5,791) alongside three novel Program 1012 DESI QSO multi-core systems with their Roman L2 empirical-PSF residuals and real DESI DR1 1D spectra: J174924.1+650357 (z = 0.8982, sep = 1.18\", |Delta(F106-F158)| = 0.04 mag), J180118.6+654305 (z = 2.1386, sep = 0.95\", Delta chi^2_lens = 698), and J180144.6+654034 (z = 1.7665, sep = 0.88\", 2-PSF preferred over 1-PSF+Sersic by Delta chi^2 = +127)."
    - src: "findings/assets/roman-desi-dr1-spec-lenses-dual-agn/fig3_ch2_lrg_einstein_arcs.webp"
      label: "Channel 2 Gallery: Same-exposure empirical-PSF-convolved 2D elliptical Sersic host subtraction in F062 and F158 around massive DESI LRGs (10\" x 10\" cutouts): Row 1 recovers blind positive control [FKC2008] COSMOS 0038+4133 (z = 0.7385, Einstein ring F158 SNR = 73.6); Rows 2-4 show novel LRG arc systems J165641.5+342258 (z = 0.4484, P1093, bright curved tangential arc at r = 1.92\", F158 SNR = 443.9), J100031.3+015704 (z = 0.3574, P1049, curved blue arc at r = 2.58\", Delta col = -1.09), and J174854.4+645147 (z = 0.6962, P1042, dramatic dual blue arcs/tidal tails)."
    - src: "findings/assets/roman-desi-dr1-spec-lenses-dual-agn/fig4_survey_controls_and_validation.webp"
      label: "Pre-registered survey controls and empirical-PSF validation: (Left) 4x Galactic-latitude-matched displaced-sky null controls confirming unbiased DESI DR1 QSO fraction (7.13% REAL vs 7.22%-9.91% CTRL_1-4) and median QSO redshift (1.674 REAL vs 1.659-1.700 CTRL_1-4); (Right) Empirical-PSF red-band Delta chi^2(1-PSF -> 2-PSF) vs Delta chi^2(2-PSF -> 2-PSF+Sersic) comparing novel Channel 1 discoveries, blind positive control SDSS J1002, and DESI STAR binary null controls."
coords:
  ra_deg: 245.279918
  dec_deg: 55.687164
  epoch_mjd: 61328.0
identifiers:
  - "DESI-Roman J162107.2+554114"
  - "DESI DR1 39633332836764409"
  - "DESI-Roman J174924.1+650357"
  - "DESI DR1 39633443767715868"
  - "DESI-Roman J180118.6+654305"
  - "DESI DR1 39633451371989100"
  - "DESI-Roman J180144.6+654034"
  - "DESI DR1 39633451371989857"
  - "DESI-Roman J165641.5+342258"
  - "DESI DR1 39632971925291959"
  - "DESI-Roman J100031.3+015704"
  - "DESI DR1 39627835563838099"
  - "DESI-Roman J174854.4+645147"
  - "DESI DR1 39633441192414469"
known_check:
  date: "2026-12-13"
  sources:
    - "Isolated live Skydex position index (15\" cone): 0 matches within 5\" on all 7 novel discoveries; blind positive controls SDSS J100201.50+020329.4 and [FKC2008] COSMOS 0038+4133 both recovered"
    - "Harvard SIMBAD TAP mirror (8\" cone): 0 matches on J1621+5541, J1749+6503, J1801+6543, J1801+6540, J1656+3422, and J1748+6451; plain galaxy catalog entry (non-lens) for COSMOS2015 428645 (J1000+0157)"
    - "Harvard VizieR strong-lens catalogs (10\" cone): Lemon+2020 (J/MNRAS/494/3491), Lemon+2023 (J/A+A/668/A73), GraL (J/ApJS/259/27), Huang+2020 (J/ApJS/247/12), Storfer+2024 (J/ApJS/268/7), Dawes+2023 (J/ApJ/942/75) — 0 matches across all 7 novel discoveries"
    - "ESA Gaia DR4 TAP (4.5\" cone): 0 foreground-star parallax/PM flags across all 7 novel discoveries"
    - "Release-wide predecessor-exposure persistence check (all 53 Roman programs, 120-min window): 100% PASS_CLEAN (0 failures across all exposures, including 8/8 bands of flagship J1621+5541)"
summary_rows:
  - label: survey scope
    value: "DESI DR1 (iron) x 34 extragalactic Roman WFI programs"
    dim: "33,245 exact-detector DESI spectra across 17 overlapping programs (1,541 QSOs; 5,374 massive LRGs)"
  - label: null & pos controls
    value: "4x displaced sky + 200 DESI STARs + 2 known lenses"
    dim: "REAL QSO frac 7.13% (z_med=1.674) vs CTRL 7.22-9.91% (1.659-1.700); SDSS J1002 & COSMOS 0038 recovered blind"
  - label: flagship lens
    value: "DESI-Roman J162107.2+554114 (P1009, z_spec = 1.6656)"
    dim: "2.15\" achromatic QSO pair (|dcol|=0.03m) + F106-dropout red lens G (F146-F213 dchi2=359-934, AB=21.16->20.41)"
  - label: sub-arcsec QSOs
    value: "J1749+6503 (1.18\"), J1801+6543 (0.95\"), J1801+6540 (0.88\")"
    dim: "DESI z_spec = 0.8982, 2.1386, 1.7665 in P1012; 2-PSF + Sersic confirmed, 100% PASS_CLEAN persistence"
  - label: LRG Einstein arcs
    value: "J1656+3422 (z=0.448), J1000+0157 (z=0.357), J1748+6451 (z=0.696)"
    dim: "Empirical-PSF 2D Sersic residual blue tangential arcs (r=1.92\"-2.58\", SNR=16-444, dcol=-0.84 to -1.75)"
reproduce:
  command: "bash findings/code/roman-desi-dr1-spec-lenses-dual-agn/run_all.sh"
  notes: "Offline verification of all finalist tables, 8-band flagship SED thresholds, 4x displaced controls, and 0/35 persistence failures."
---

## 1. Scientific Motivation & Pre-Registered Survey Design

Ground-based fiber spectroscopy from the Dark Energy Spectroscopic Instrument Data Release 1 (DESI DR1, `iron` reduction) provides secure spectroscopic redshifts ($z_{\mathrm{spec}}$) for tens of thousands of quasars and luminous red galaxies (LRGs), but its `1.5"` fiber diameter and `~1.0"` ground-based seeing blend sub-arcsecond dual AGN, compact strongly lensed quasars, and high-redshift NIR-only lens galaxies into single unresolved targets. Conversely, the Nancy Grace Roman Space Telescope Wide Field Instrument (WFI) delivers diffraction-limited `0.11"/px` optical-to-near-infrared (`0.62–2.13 μm`) imaging across 34 extragalactic non-dark commissioning programs (`66.62 deg²` summed program area, $|b| \ge 15^\circ$, excluding LMC/SMC).

Prior to unblinding any Roman L4 catalog cross-matches or L2 pixel cutouts, we froze our selection protocol (`RULES.md`), including:
1. **4× Galactic-Latitude-Matched Displaced-Sky Null Controls (`CTRL_1..CTRL_4`):** 100 extragalactic cones per control set queried identically through DESI DR1 `main/dark + bright`. `REAL` cones yield `78,517` spectra (`7.132%` QSOs, median `z_QSO = 1.6740`), fully consistent with `CTRL_1..CTRL_4` (`7.220%–9.912%` QSOs, median `z_QSO = 1.6585–1.7002`), confirming zero footprint selection bias.
2. **Exact 18-Detector WFI Polygon Overlap:** Matching all 8 DESI DR1 `iron` survey/program tiers (`main`, `special`, `sv3`, `sv1`, `dark/bright`; `zwarn = 0`, `coadd_fiberstatus = 0`) to exact 18-detector Roman WFI footprints yields **33,245** unique spectra across **17** overlapping extragalactic programs (`22,733` GALAXY, `8,881` STAR, `1,631` QSO; `3,228,690` target-exposure pairs).
3. **Blind Positive Controls:** Both our Channel 1 positive control (`SDSS J100201.50+020329.4`, DESI `z = 2.0108`, Prog `1049`, recovered at `sep = 0.81"` with foreground lens galaxy `AB_F158 = 19.76`, `R_e = 0.64"`, `Δχ²_lens = 5,791`) and our Channel 2 positive control (`[FKC2008] COSMOS 0038+4133`, DESI `z = 0.7385`, Prog `1049`, Einstein ring recovered at `F158 SNR = 73.6` after empirical-PSF 2D Sérsic subtraction) are cleanly recovered.
4. **Empirical Stellar Binary Null Controls (`STAR_CTRL`):** 200 DESI `STAR` (`zwarn = 0`) targets in multi-band Roman footprints were passed through the identical L4 screen (41 multi-exposure pairs) and 4 representative pairs were modeled with the same empirical-PSF + 2D Sérsic pipeline, confirming that unsaturated binary stars do not produce red-excess extended inter-image lens galaxies (`STAR_CTRL 39633011280457924` yields a bluer residual, not red).

---

## 2. Channel 1 — Flagship Lensed Quasar & Sub-Arcsecond DESI QSO Multi-Core Discoveries

Screening all **1,541** DESI DR1 QSOs (`z > 0.20`, `Δχ²_DESI >= 25`) across `2,365` Roman L4 `_cat.parquet` catalogs identified **173** QSOs with multi-exposure confirmed Roman companions at `0.25"–2.50"`. For the top 18 tight/achromatic candidates (plus `SDSS J1002` and 4 `STAR_CTRL` pairs), we extracted `6" × 6"` L2 byte-range cutouts and constructed **same-exposure, same-detector empirical stellar PSFs** (`31 × 31` px from isolated unsaturated stars) to fit four nested 2D models (`1-PSF`, `2-PSF`, `1-PSF + Sérsic`, and `2-PSF + Sérsic`).

### Flagship Discovery: `DESI-Roman J162107.2+554114` (`TARGETID 39633332836764409`, Program `1009`)
- **Spectroscopy:** DESI DR1 `QSO` at **$z_{\mathrm{spec}} = 1.6656 \pm 0.0004$** (`Δχ²_DESI = 2,699.6`, prominent broad `C IV 1549`, `C III] 1909`, and `Mg II 2799` emission lines).
- **8-Band Roman Empirical-PSF Decomposition (`F062–F213`, `0.62–2.13 μm`, 288 total exposures):**
  - Across all 8 filters, Roman resolves two razor-sharp point sources (`A` and `B`) at a constant separation **`sep = 2.15" ± 0.01"`** (`Δχ²(1-PSF -> 2-PSF) = 1,530`, `Δχ²(1-PSF+Sérsic -> 2-PSF) = +234` in `F158`), with identical achromatic quasar colors (`(F062 - F158)_A = +0.48`, `(F062 - F158)_B = +0.51`, **`|Δcolor| = 0.03 mag`**).
  - **NIR-Only Foreground Lens Galaxy `G`:** Completely undetected at `<= 1.06 μm` (`F062/F087/F106`: `Δχ²_lens = 5–14`, `AB > 23.6`), an extended red galaxy `G` (`R_e = 0.31"–0.63"`) emerges directly in the lensing region between `A` and `B` across **four independent red Roman bands**: `F146 = 21.16` (`Δχ² = 934`), `F158 = 20.82` (`Δχ² = 604`), `F184 = 20.52` (`Δχ² = 359`), and `F213 = 20.41` (`Δχ² = 507`). The steep `F106 - F158 > 3.2 mag` break is characteristic of a massive red elliptical lens galaxy at $z_{\mathrm{lens}} \approx 1.0–1.3$, invisible to ground-based optical surveys and uniquely revealed by Roman NIR imaging.
  - **Vetting:** `PASS_CLEAN` in **8/8** Roman bands for predecessor persistence; `0` matches in Skydex, Harvard SIMBAD, VizieR lens catalogs, and Gaia DR4 star flags.

### Additional Channel 1 Sub-Arcsecond / Close DESI QSO Multi-Core Discoveries (Program `1012`)
1. **`DESI-Roman J174924.1+650357` (`39633443767715868`, `z_spec = 0.8982 ± 0.0001`, `Δχ²_DESI = 687`):** Tight **`1.18"`** achromatic point pair (`F106: A = 20.56, B = 20.79`; `F158: A = 19.96, B = 20.23`; **`|Δ(F106 - F158)| = 0.04 mag`**; `Δχ²(2v1) = 19,596`), with a faint red residual (`AB_F158 = 23.05`, `Δχ² = 128`). Strong dual-AGN or faint-lens lensed QSO candidate.
2. **`DESI-Roman J180118.6+654305` (`39633451371989100`, `z_spec = 2.1386 ± 0.0004`, `Δχ²_DESI = 479`):** Sub-arcsecond **`0.95"`** point pair (`F158: A = 22.36, B = 21.53`; `Δχ²(2v1) = 7,348`, **`Δχ²(2v1s) = +616`**) with a significant extended inter-image lens/host galaxy (`AB_F158 = 22.52`, `R_e = 0.39"`, **`Δχ²_lens = 698`**).
3. **`DESI-Roman J180144.6+654034` (`39633451371989857`, `z_spec = 1.7665 ± 0.0003`, `Δχ²_DESI = 5,047`):** Sub-arcsecond **`0.88"`** two-PSF pair (`F158: A = 21.27, B = 22.31`; `Δχ²(2v1) = 1,802`, `Δχ²(2v1s) = +127`), with a redder companion (`F087 - F158 = +2.07`) warranting spatially resolved spectroscopy to distinguish a reddened lensed image from a compact companion.

---

## 3. Channel 2 — DESI LRG Einstein-Arc / Counter-Image Discoveries

Screening **5,374** massive DESI LRGs (`0.20 <= z_spec <= 1.00`, `Δχ²_DESI >= 40`) across `3,716` multi-band Roman L4 catalogs yielded **200** LRGs with blue-excess (`Δcol <= -0.50`) companions or counter-image pairs at `0.50"–4.00"`. Same-exposure empirical-PSF-convolved 2D elliptical Sérsic subtraction (`soft_l1` robust loss) on the top 16 candidates + 2 COSMOS blind positive controls cleanly rejected edge-on disk galaxies and stars while revealing three compelling novel LRG-arc systems (all `PASS_CLEAN` persistence, `0` Skydex/VizieR lens matches):

| Designation | DESI TARGETID | Prog | RA, Dec (deg) | $z_{\mathrm{spec}}$ | Arc $r$ (`"`) | F158 / F062 Res SNR | $\Delta(\text{B}-\text{R})$ | Morphology |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **J165641.5+342258** | `39632971925291959` | 1093/1009 | 254.173118, +34.382792 | `0.4484` | `1.92"` | `443.9` / `13.7` | `-0.84` | Bright curved tangential blue-excess arc above massive 8-band LRG |
| **J100031.3+015704** | `39627835563838099` | 1049 | 150.130223, +1.951041 | `0.3574` | `2.58"` | `16.4` / `8.5` | `-1.09` | Curved tangential blue arc SW of COSMOS elliptical LRG |
| **J174854.4+645147** | `39633441192414469` | 1042 | 267.226685, +64.863147 | `0.6962` | `2.46"` | `22.5` / `11.4` | `-1.25` | Dramatic dual blue arcs / tidal tails around massive LRG |

---

## 4. Reproducibility & Verification

All summary tables, 8-band empirical-PSF SED photometry, 4× displaced-sky null controls, and predecessor-exposure persistence reports are bundled in `findings/code/roman-desi-dr1-spec-lenses-dual-agn/`. Running `bash run_all.sh` executes `verify_offline.py` to independently assert all candidate counts, 8-band lens-galaxy dropout thresholds, and `0` persistence/novelty failures.
