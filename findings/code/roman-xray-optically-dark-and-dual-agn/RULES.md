# Pre-Registered Protocol: Wave A2 (`xray_roman_agn`)
**Frozen UTC:** `2026-12-13T20:40:00Z` (BEFORE any Roman pixel unblinding)

## 1. Scientific Objective
Systematic multi-wavelength cross-match of three public X-ray source catalogs—**eROSITA eRASS1** (`J/A+A/682/A34/erass1-m`), **Chandra CSC 2.1** (`IX/70` / CXC TAP `csc21tap`), and **XMM-Newton 4XMM-DR14** (`IX/69/xmm4d14s`)—against all Roman Space Telescope WFI imaging programs (`|b| >= 15°` for extragalactic Channels 1 & 2, plus Galactic fields for compact-binary context) to discover:
- **Channel 1 — Roman-Resolved Sub-Arcsecond Dual-Nucleus / Offset X-Ray AGN**: Extragalactic X-ray sources resolved by Roman WFI (`0.055"–0.11"/px`) into sub-arcsecond (`0.25"–2.0"`) dual nuclei or significantly offset nuclear/off-nuclear (`ULX`/recoil AGN) sources.
- **Channel 2 — Optically Dark / Heavily Obscured (Compton-Thick Candidate) X-Ray AGN**: Extragalactic X-ray sources with small positional uncertainty (`pos_err <= 3.0"`) and **zero Gaia DR3/DR4 optical counterpart** (`F062` faint or undetected) that emerge brightly in Roman near-infrared bands (`F158/F184/F213`).

## 2. X-Ray Input Catalogs & Deduplication
1. **eROSITA eRASS1 Main Catalog**: VizieR `J/A+A/682/A34/erass1-m` (Western Galactic Hemisphere: covers EDFS `1062`, NGC 1433 `1089`, Fornax/Horologium `1060/1061`, COSMOS `1049`, LMC/SMC `1006/1008/1014/1017/1018/1047`, Carina `1059`). Selection: `DET_LIKE_0 >= 10` (high-reliability detections).
2. **Chandra Source Catalog 2.1 (CSC 2.1)**: CXC TAP `https://cda.cfa.harvard.edu/csc21tap/sync` (`csc21.master_source`) or VizieR `IX/70`. Selection: `significance >= 5.0` (or `flux_aper_b > 0`), `pos_err <= 3.5"` (1σ semi-major error radius).
3. **XMM-Newton 4XMM-DR14**: VizieR `IX/69/xmm4d14s`. Selection: `sc_det_ml >= 15` (`~5σ`), `sc_sum_flag <= 1` (clean), `sc_poserr <= 3.5"`.
4. **Cross-Mission Deduplication**: Sources from multiple X-ray catalogs within `max(5.0", 3 * sqrt(err1^2 + err2^2))` are merged into a single unique X-ray source, retaining the **smallest positional error** (Chandra > XMM > eROSITA) while preserving all mission fluxes and hardness ratios.

## 3. Selection & Discovery Criteria (Frozen Pre-Unblinding)

### Channel 1: Sub-Arcsecond Dual-Nucleus / Offset X-Ray AGN
- **Galactic latitude**: `|b| >= 15°`.
- **X-ray astrometric precision**: `pos_err_1sig <= 3.5"` (preferentially Chandra `<= 1.5"` or XMM `<= 2.5"`).
- **Roman imaging coverage**: Multi-band (`>= 2` imaging filters, at least one in `F106–F213` and one in `F062–F129`, or `>= 2` independent exposures/dithers).
- **Sub-arcsecond dual-nucleus criterion**:
  - Within `r_match = max(2.0", 2.5 * pos_err_1sig)` of the X-ray position, Roman resolves two distinct compact peaks separated by `0.25" <= sep <= 2.0"` (above the ~0.11"–0.16" WFI diffraction limit, below typical ground-based seeing / Chandra PSF core).
  - Empirical same-detector PSF modeling (built from `>= 5` isolated unsaturated stars on the same detector/skycell): a 2-PSF (or 2-component) model must outperform a 1-PSF model by **`ΔBIC >= 30`** in **at least two Roman bands** (or >= 2 independent exposures), with secondary-to-primary flux ratio `f2 / f1 >= 0.05` (`Δm <= 3.25 mag`), and consistent separation (`|Δsep| <= 0.10"`) and position angle (`|ΔPA| <= 15°`) across bands.
  - **Offset X-ray AGN / ULX criterion**: For Chandra sources (`pos_err_1sig <= 1.0"`), an X-ray position offset by `0.5" <= offset <= 5.0"` (`>= 3σ` astrometric offset) from the primary galaxy nucleus that coincides (`< 2σ`) with a distinct Roman NIR knot/nucleus (`SNR >= 10`).
- **False-alarm probability gate**: Empirical `P_chance < 0.02` from the 4× displaced-sky null control.

### Channel 2: Optically Dark / Heavily Obscured X-Ray AGN
- **Galactic latitude**: `|b| >= 15°`.
- **X-ray astrometric precision**: `pos_err_1sig <= 3.0"` (preferentially Chandra `<= 1.5"` or XMM `<= 2.0"`).
- **Optical darkness**:
  - **ZERO Gaia DR3/DR4 source** within `2.5"` of the X-ray position.
  - In Roman `F062` (0.62 μm, optical R-band equivalent): either undetected (`SNR < 5`) or faint (`F062 > 24.5 AB mag`), yielding an extreme optical-to-NIR color **`F062 - F213 > 2.5 mag`** (or **`F062 - F158 > 2.2 mag`** if F213 is unavailable; lower limit if F062 is a 5σ upper limit).
- **Bright Roman NIR emergence**:
  - Detected in Roman `F158`, `F184`, and/or `F213` at **`SNR >= 10`** (and `m_AB <= 24.0` in the reddest available band) within `r_match = max(1.5", 2.5 * pos_err_1sig)` of the X-ray position, verified across `>= 2` bands or `>= 2` independent exposures (ruling out cosmic rays, hot pixels, and persistence).
- **X-ray hardness / obscuration context**: Compute X-ray-to-optical/NIR flux ratio `log(f_X / f_NIR)` and X-ray hardness ratio (`HR = (H - S)/(H + S)` where available) to distinguish heavily obscured / high-z AGN (`log(f_X/f_opt) > 1`, hard X-ray spectrum) from foreground M/L/T dwarfs (`log(f_X/f_NIR) < -2.5`, soft X-rays).
- **False-alarm probability gate**: Empirical `P_chance < 0.02` from the 4× displaced-sky null control.

## 4. Controls & Null Calibration (Mandatory)
1. **4× Displaced-Sky Null Controls**: For every candidate X-ray position `(RA, Dec)` unblinded on Roman pixels, measure the exact same detection, color, and dual-nucleus PSF-splitting pipeline at **4 displaced sky positions**: `(+30", 0")`, `(-30", 0")`, `(0", +30")`, `(0", -30")` in `(ΔRA cos δ, ΔDec)` on the same Roman image/coadd.
   - `P_chance` for a source of brightness `<= m` and color `>= C` within separation `r` is calibrated directly from the empirical surface density `Σ(<= m, >= C)` measured across all displaced-sky control apertures (`P_chance = 1 - exp(-π r^2 Σ)`), AND the empirical fraction of displaced-sky apertures passing the exact selection criteria.
2. **Blind Positive Controls**: Include `>= 5` known Chandra/XMM/eROSITA AGN (from Milliquas/SIMBAD/NED/COSMOS/EDFS) overlapping Roman multi-band fields to verify:
   - Roman astrometric alignment relative to X-ray catalogs (`< 0.5"` median offset for Chandra),
   - Single-AGN PSF baseline (`ΔBIC` distribution for unresolved single-nucleus AGN),
   - Photometric zero-point consistency against Legacy Survey / 2MASS / WISE / COSMOS2020.
3. **Single-Star PSF Controls**: On each detector/skycell, test the 2-PSF vs 1-PSF fitter on `>= 5` isolated Gaia stars (`RUWE < 1.2`) to verify `ΔBIC` stays below threshold (0% false-positive dual-nucleus rate).

## 5. Anti-Artifact & Novelty Gates
- Every surviving candidate MUST pass:
  1. Multi-band or multi-exposure persistence/CR check (present at identical sky coordinates across `>= 2` bands or `>= 2` dithered exposures).
  2. `agy/common/latent_check_agy.py` (no persistence/latent ghost from a bright star in a prior exposure).
  3. `agy/common/skydex_agy.py` (zero duplicate claim in existing Skydex findings).
  4. `agy/common/crossval_registry.py` (full multi-archive check: Gaia DR4, Legacy Survey DR10, Pan-STARRS1, CatWISE/AllWISE, 2MASS, DESI DR1, NED, SIMBAD, VLASS/FIRST, Euclid/HST/JWST).
  5. Disk budget strictly `< 1.5 GB` (temporary `_cal.asdf` / `_coadd.asdf` files deleted immediately after cutout & photometry extraction).
