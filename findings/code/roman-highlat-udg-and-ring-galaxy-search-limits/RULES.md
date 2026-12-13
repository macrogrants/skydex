# Pre-Registered Selection Rules & Controls — `gal_lsb_ring`
**Frozen UTC Timestamp**: `2026-12-12T12:20:00Z` (written and frozen BEFORE streaming any Roman L3 pixel arrays or inspecting any candidate detections)

## 1. Scope & Target Fields
Two complementary extragalactic low-surface-brightness and morphological discovery channels across high-Galactic-latitude (`|b| > 30°`) multi-band Roman Space Telescope WFI commissioning L3 sky-cell mosaics (`0.055"/px`, current pipeline scheme `vparity = -1`):
- **Channel A — Uncatalogued Ultra-Diffuse Galaxies (UDGs) & Low-Surface-Brightness (LSB) Dwarf Galaxies** across untouched / unsearched multi-band high-latitude Roman L3 mosaics:
  - `1060` (`F1060_Fornax`, RA 50.82°, Dec -37.24°, `b = -56.6°`, Fornax cluster / NGC 1316 outskirts; F062, F146, F158, F213 — note earlier `dwarfgal` only vetted $r_{\text{eff}} \ge 3.0''$; we search down to $r_{\text{eff}} \ge 1.5''$ and exclude any object already reported in Skydex or known catalogues),
  - `1009` high-latitude multi-band mosaics (`F1009_075m57` `b = -38°`, `F1009_165p72` `b = +43°`, `F1009_239p55` `b = +46°`, `F1009_245p55` `b = +43°`, `F1009_255p34` `b = +37°`),
  - `1093` high-latitude 8-filter mosaic (`F1093_255p34`, RA 254.55°, Dec +34.20°, `b = +37.3°`, F062..F213),
  - `1023` high-latitude 8-filter mosaics (`F1023_207p50` `b = +65.3°` and `F1023_220p54` `b = +56.7°`, F062..F213; southern single-filter F146-only pointings cannot satisfy multi-band confirmation and are documented in inventory),
  - `1062` (`F1062_EDFS`, RA 58.88°, Dec -49.24°, `b = -48.5°`, 6 filters F062..F184, never completed by `dwarfgal`),
  - `1084` (`F1084_NEP`, RA 264.50°, Dec +73.05°, `b = +31.2°`, 5 filters F087..F184, covering the exact sky footprint of L2-only WFSC program `1036`).
  - *Audit note on `1052` and `1036`*: Both are `WFI_WFSC` (wavefront sensing & control) programs with 0 L3 coadds and 0 L4 catalogues in the public release (`data/index/keys.tsv`); `1036` is covered directly in L3 by `1084`.
- **Channel B — Collisional Ring / Polar-Ring / Hoag-Type Ring Galaxies** ($0.8'' \le R_{\text{ring}} \le 8.0''$) across all multi-band high-latitude L3 mosaics above PLUS `1049` (`F1049_COSMOS`, F062 + F158).

---

## 2. Frozen Cuts — Channel A (UDGs & LSB Dwarf Galaxies)

### Preprocessing & Compact-Source Masking (Fixed Before Detection)
1. **Unique Sky-Cell Tiling**: Stream `data` arrays (`MJy/sr`, `0.055"/px`, `5000 x 5000`) of current-scheme (`vparity = -1`) L3 coadds via HTTP Range requests (stacking up to the 3 deepest visits per `(cell, filter)` weighted by inverse background variance). Use unique non-overlapping cell cores `px 96..4896` (`4800 x 4800` px = `264.0" x 264.0"`).
2. **Compact High-SB Mask**: Smooth full-resolution image with $\sigma = 1.2\text{ px}$ (`0.066"`), subtract local `4.4"` median background, compute robust scatter $\sigma_{\text{pix}} = 1.4826\,\text{MAD}$, and mask:
   - pixels $> 3.5\,\sigma_{\text{pix}}$ dilated by 3 iterations (`0.165"`),
   - medium cores $> 40\,\sigma_{\text{pix}}$ grown to a `25 x 25` px (`1.38"`) box,
   - bright cores $> 400\,\sigma_{\text{pix}}$ grown to an `81 x 81` px (`4.46"`) box.
3. **Block Binning & Large-Scale Sky Subtraction**: Average unmasked pixels in `8 x 8` blocks (`0.44"/px`, `600 x 600` blocks per cell core; blocks with unmasked fraction $g_8 < 0.30$ set to `NaN`). Tile contiguous projection mosaics and subtract a `77.4"` large-scale median background (`16 x 16` super-blocks of `0.44"`, `11 x 11` median filtered and bilinearly zoomed).

### Quantitative Candidate Selection Cuts (Rules A1–A8)
- **Rule A1 (Matched-Filter S/N Trigger)**: Convolve background-subtracted masked `0.44"/px` primary NIR detection mosaic (`F158`, or `F146` where `F158` is absent) with three Gaussian kernels $\sigma_k \in \{1.0'', 2.2'', 4.5''\}$. Normalize by local `3'`-tile robust MAD noise. Primary peak trigger at $\text{S/N}_{\text{det}} \ge 6.0$ (de-blended within $8.0''$); final candidate threshold **$\text{S/N}_{\text{det}} \ge 7.5$** with connected area $\ge 6$ blocks above $3\sigma$.
- **Rule A2 (Multi-Filter Roman Confirmation)**: At the detection position and matched kernel (within $2.2''$), require **$\text{S/N} \ge 3.0$ in at least 2 additional independent Roman filters** ($\ge 3$ Roman bands total; in 2-filter-only mosaics require $\text{S/N} \ge 3.5$ in the second filter).
- **Rule A3 (Coverage & Mosaic-Edge Mask)**: Kernel-weighted unmasked fraction `cov >= 0.50` AND distance to nearest uncovered mosaic/cell boundary **`edge_arcsec >= 15.0"`** (and $\ge 2.5\,r_{\text{eff}}$).
- **Rule A4 (Bright-Star Halo, Diffraction-Spike & Bright-Galaxy Wing Mask)**:
  - Reject any source inside Gaia bright-star halo exclusion radius $R_{\text{star}}(G) = 180''\,(G<8)$, $100''\,(8\le G<10)$, $50''\,(10\le G<12)$, $25''\,(12\le G<14)$, $12''\,(14\le G<16.5)$.
  - Reject any source along the 6 Roman WFI diffraction-spike axes (measured per visit roll angle or within $\pm 4^\circ$ corridors around any $G < 13.0$ star out to $2.0\,R_{\text{star}}(G)$).
  - Reject detections overlapping the $6.0''$-dilated $\mu < 24.0\text{ mag arcsec}^{-2}$ isophote of any bright compact source whose unmasked core exceeds $\mu_{\text{peak}} < 20.5\text{ mag arcsec}^{-2}$, or lying within $0.6\,D_{25}$ of any catalogued large nearby galaxy ($D_{25} > 1.0'$).
- **Rule A5 (2D Sérsic UDG/LSB Morphology Cut)**: Weighted 2D Sérsic fit on the masked background-subtracted `0.44"/px` primary detection mosaic must converge strictly off parameter bounds (`n in [0.25, 4.0]`, `q in [0.25, 1.0]`, `r_eff in [0.4", 45"]`) and satisfy:
  - Semi-major effective radius **$r_{\text{eff}} \ge 1.50''$** (and $r_{\text{eff}} \le 25.0''$),
  - Mean surface brightness within the effective ellipse **$\langle\mu_{\text{eff}}\rangle_{\text{F158}} \ge 24.00\text{ AB mag arcsec}^{-2}$** (or $\langle\mu_{\text{eff}}\rangle_{\text{F146}} \ge 24.05$ where F146 is primary),
  - Axis ratio **$b/a = q > 0.35$**,
  - Sérsic index **$0.30 \le n \le 2.20$**, reduced $\chi^2_\nu \le 3.0$.
- **Rule A6 (Galactic Cirrus & Multi-Band Colour Cut)**:
  - Surrounding diffuse-excess ratio in annulus $[3\,r_{\text{eff}}, 5\,r_{\text{eff}}]$ relative to mean effective intensity must satisfy $|I_{3\text{--}5\,r_e}| / \langle I_e \rangle \le 0.30$ (rejecting continuous Galactic cirrus filaments and flat-field troughs).
  - Elliptical aperture photometry within $2\,r_{\text{eff}}$ (compact contaminants masked, local sky in $[3\,r_{\text{eff}}, 5\,r_{\text{eff}}]$) must yield $\text{S/N}_{2r_e} \ge 5.0$ in primary NIR band, $\text{S/N}_{2r_e} \ge 3.0$ in $\ge 2$ confirmation bands, and stellar-population colours within $-0.20 \le (\text{F062}-\text{F158}) \le +1.80$ AB (or $-0.20 \le (\text{F087}-\text{F158}) \le +1.40$ AB where F062 is absent).
- **Rule A7 (Predecessor-Exposure Persistence / Latent Image Test)**:
  - Every candidate surviving A1–A6 must be tested with `agy/common/latent_check_agy.py` across all constituent WFI detector exposures against the preceding 3 exposures within 120 minutes across all 53 Roman programs (`PASS_CLEAN` required for any single-visit source lacking an independent archival optical/NIR detection at $\text{S/N} \ge 4.5$).
- **Rule A8 (56-Source Archive & Skydex Cross-Validation)**:
  - Cross-match against `agy/common/skydex_agy.py` (30" radius) and all 56 sources in `agy/common/crossval_registry.py` plus dedicated LSB/UDG catalogs (SMUDGes `J/ApJS/267/27`, DES Y3 LSBGs `J/ApJS/252/18`, Fornax FDS `J/A+A/620/A165`, 50 Mpc Galaxy Catalog, UNGC, MATLAS, ELVES, 2MASS XSC, NED, SIMBAD):
    - Known galaxies within $6.0''$ are tallied as **blind positive-control recoveries**.
    - An **uncatalogued discovery candidate** requires zero galaxy/LSB catalog entry within $10.0''$ in Skydex, NED, SIMBAD, 2MASS XSC, and VizieR galaxy/UDG catalogs, PLUS clean visual inspection on full-res/`0.22"` Roman multi-band + archival Legacy DR10 / PS1 cutouts confirming a smooth coherent galaxy (not blended background compact galaxies).

---

## 3. Frozen Cuts — Channel B (Collisional / Polar-Ring / Hoag-Type Ring Galaxies)

### Full-Resolution 2D Trigger & Ring Morphology Pipeline (Rules B1–B6)
- **Rule B1 (Parent Extended + Difference-of-Annuli Ring Trigger)**:
  - On full-resolution `0.055"/px` primary NIR sky-cell stacks (unique core `96..4896`, background-subtracted on `27.5"` blocks), trigger candidate centres via the union of:
    1. *Nucleated galaxy peaks*: extended sources ($C_{0.3''/1.5''} = f(<0.3'')/f(<1.5'') < 0.68$, aperture magnitude $m_{\text{AB}}(<3.0'') \le 22.0$, $\text{S/N} \ge 20$), AND
    2. *Empty-interior ring matched filter*: local peaks ($\ge 8\sigma$) of Difference-of-Annuli maps $\overline{I}(0.8R..1.2R) - \overline{I}(0..0.55R)$ evaluated at $R \in \{0.9'', 1.4'', 2.2'', 3.5'', 5.5''\}$.
  - Require complete coverage (`cov >= 0.95` inside $1.5\,R_{\text{ring}}$, cell-edge distance $\ge 12.0''$) and outside Gaia bright-star/spike masks (`Rule A4`).
- **Rule B2 (Deprojected Elliptical Radial Trough-to-Ring Prominence)**:
  - Fit ring ellipse $(x_0, y_0, q_{\text{ring}}, \text{PA}_{\text{ring}})$ to the outer ring isophotes (requiring **$q_{\text{ring}} = b/a \ge 0.30$** to reject edge-on disk ansae/spikes), masking isolated $>5\sigma$ point-like sources ($\text{FWHM} < 0.22''$) outside $0.35''$.
  - Construct deprojected elliptical radial profile $I(r)$ in $0.11''$ (`2 px`) steps. Require a radial ring maximum at **$0.80'' \le R_{\text{ring}} \le 8.00''$** and an interior local trough at $R_{\text{trough}} \in [0.0'', 0.72\,R_{\text{ring}}]$ satisfying:
    1. **Interior depression contrast**: $C_{\text{ring}} = \frac{I(R_{\text{ring}}) - I(R_{\text{trough}})}{I(R_{\text{ring}})} \ge 0.30$,
    2. **Ring-over-trough S/N**: $\frac{I(R_{\text{ring}}) - I(R_{\text{trough}})}{\sigma_{\text{prof}}(R_{\text{trough}})} \ge 5.0$,
    3. **Outer falloff**: $I(1.5\,R_{\text{ring}}) \le 0.50\,I(R_{\text{ring}})$.
- **Rule B3 (Azimuthal Closure & Anti-Clump / Anti-Spiral Cut)**:
  - Partition the elliptical ring annulus $[0.80\,R_{\text{ring}}, 1.20\,R_{\text{ring}}]$ into **8 equal $45^\circ$ sectors** (in deprojected elliptical azimuth):
    1. **Closure**: At least **6 of 8 sectors** ($\ge 270^\circ$) must individually have sector mean surface brightness $\ge 2.5\,\sigma_{\text{sec}}$ above sky AND $\ge I(R_{\text{trough}}) + 0.25\,[I(R_{\text{ring}}) - I(R_{\text{trough}})]$.
    2. **Anti-clump / Anti-star-cluster projection**: Brightest single $45^\circ$ sector flux fraction **$f_{\max,8} \le 0.32$** of total positive ring-annulus flux, AND minimum-to-median quadrant flux ratio $Q_{\min}/\text{med}(Q) \ge 0.35$.
    3. **Anti-open-spiral pitch test**: Cross-correlating azimuthally unwrapped $I(r, \theta)$ between $[0..180^\circ]$ and $[180..360^\circ]$ must show radial ring peak drift $|\Delta R_{\text{ring}}| / R_{\text{ring}} \le 0.22$ (rejecting open $m=1,2$ spiral arms winding outward in radius).
- **Rule B4 (Multi-Filter Roman Confirmation)**:
  - Ring peak ($0.80 \le R_{\text{ring,filt}}/R_{\text{ring,det}} \le 1.20$), interior trough ($C_{\text{ring,filt}} \ge 0.20$), and azimuthal closure ($\ge 5/8$ sectors $>2\sigma$) confirmed independently in **$\ge 2$ additional Roman filters** ($\ge 3$ bands total; in 2-band COSMOS `1049`, confirmed in both `F062` and `F158` plus split visits).
- **Rule B5 (Physical Stellar Ring vs Gravitational Einstein Lens Discrimination)**:
  - Cross-match against `agy/common/skydex_agy.py` and NED/SIMBAD/VizieR strong-lens catalogs (`SLACS`, `BELLS`, `SuGOHI`, `DES/Legacy lenses`) — any known or previously claimed Roman lens candidate is excluded from discovery claims.
  - Measure multi-band (`F062..F213`) core ($r < 0.4\,R_{\text{ring}}$) vs ring ($[0.8\,R_{\text{ring}}, 1.2\,R_{\text{ring}}]$) SED and test lens vs physical-ring criteria:
    1. If $R_{\text{ring}} \ge 2.2''$ without an intervening galaxy cluster/massive BCG core ($m_{\text{core,F158}} < 18.5$), single-galaxy strong lensing is excluded by mass budget ($\theta_E > 2.2''$ requires $\sigma_v > 380\text{ km s}^{-1}$).
    2. For nucleated systems with $0.8'' \le R_{\text{ring}} < 2.2''$, compute required Einstein mass $M_E(<R_{\text{ring}})$ vs core stellar luminosity across `F062..F213`, check for an interacting intruder companion within $30''$, check azimuthal knot/arc parity (smooth continuous ring / star-forming beads vs opposite-parity lensed fold/cusp double/quad images), and compare ring vs core optical-to-2.1 µm SED continuity.
- **Rule B6 (Persistence & 56-Source Archive Cross-Validation)**:
  - Run `agy/common/latent_check_agy.py` on constituent exposures (`PASS_CLEAN`) and query all 56 sources in `agy/common/crossval_registry.py` (including DESI DR1 / SDSS DR18 spectroscopic redshifts, Legacy DR10, Euclid, GALEX UV star-formation, WISE mid-IR, NED, SIMBAD, HyperLEDA/2MASS XSC). Distinguish **uncatalogued galaxies** vs **first resolved identification of ring morphology in a previously unclassified compact/faint archival source**.

---

## 4. Mandatory Empirical Controls & 2D Pixel Injections
1. **Channel A Negative-Image Control**: Run the exact Channel A detection + multi-band confirmation + mask pipeline on sign-flipped background-subtracted mosaics `-(b8 - bg)` in every field, reporting real vs negative counts at every cut stage.
2. **Channel A 2D Synthetic Pixel Injections**: Inject 2D Sérsic UDG profiles ($n = 1.0$, $b/a = 0.70$, realistic dwarf colours) across grid $r_{\text{eff}} \in \{1.5'', 2.5'', 4.0'', 7.0''\} \times \langle\mu_{\text{eff}}\rangle_{\text{F158}} \in \{24.0, 24.75, 25.5, 26.25, 27.0\}\text{ mag arcsec}^{-2}$ directly into full-resolution `0.055"/px` L3 pixels *before* compact masking and background subtraction, measuring end-to-end recovery efficiency $C(r_{\text{eff}}, \langle\mu_{\text{eff}}\rangle)$.
3. **Channel A Blind Positive-Control Recovery**: Measure blind recovery rate of known catalogued SMUDGes / DES Y3 LSBG / Fornax FDS / 50Mpc galaxies falling inside the searched L3 sky cells.
4. **Channel B Azimuthal Phase-Scrambled & Star-Cluster Projection Controls**:
   - *Phase-Scrambled Control*: Randomize azimuthal Fourier phases ($m \ge 1$) of real non-ring parent galaxies in each field and pass through Rules B2–B4.
   - *Star-Cluster Superposition Control*: Inject random Poisson clusters of 3–6 PSF-convolved compact sources within $R \in [0.8'', 6.0'']$ into real L3 cells and pass through Rules B1–B4.
5. **Channel B 2D Synthetic Ring+Core Pixel Injections**: Inject PSF-convolved 2D collisional/Hoag ring galaxies across $R_{\text{ring}} \in \{1.0'', 2.0'', 3.5'', 6.0''\} \times m_{\text{ring,F158}} \in \{18.5, 19.5, 20.5, 21.5, 22.5\} \times f_{\text{core/tot}} \in \{0.0, 0.35\}$ into real `0.055"/px` L3 cells and measure end-to-end completeness.

## 5. Dated Amendments Log
- **Amendment `B-A1` (`2026-12-12T12:53:00Z`, recorded prior to unblinding or inspecting any candidate cutouts, triggered by 2-cell control calibration check)**:
  1. *External-neighbor isolation & half-Gaussian noise-clip elimination*: In single-cell control calibration (`052m38x67y57`, `057m50x36y50`), localized external neighbor galaxies (`<= 4` azimuthal sectors at $r \ge 0.70''$) smeared across $360^\circ$ under Fourier phase-scrambling, and positive-clipped sums (`clip(I, 0, None).sum()`) over large outer annuli accumulated half-Gaussian positive sky noise (`0/4` phase-scrambled controls and `0/2` star-cluster controls pass once fixed).
  2. *Calibrated Rules B1–B3 & Control B-1a*: Extended-peak trigger `B1(1)` targets bright resolved galaxies (`m(<2.5") <= 20.8`) while Annulus-minus-Trough matched filter `B1(2)` (`[0.80R, 1.20R] - [0.35R, 0.68R]`) covers all rings down to `m <= 22.5`. Disconnected external blobs at $r \ge 0.70''$ spanning $\le 4$ of 8 sectors are masked (`NaN`) prior to ring evaluation and phase-scrambling. Ring flux prominence uses **unclipped net flux** $\sum_{\text{ring}} I / \sum_{<1.5 R_{\text{ring}}} I \ge 0.22$ with integrated net ring $\text{S/N} \ge 14.0$. Interior trough contrast requires $C_{\text{ring}} \ge 0.35$ and trough $\text{S/N} \ge 6.5$, with $\ge 6/8$ closed sectors for high-contrast rings ($C_{\text{ring}} \ge 0.45$) and $\ge 7/8$ closed sectors for moderate-contrast rings ($0.35 \le C_{\text{ring}} < 0.45$), each closed sector having **median surface brightness $\ge \max(1.8\,\sigma_{\text{pix}},\; I(R_{\text{trough}}) + 0.38\,[I(R_{\text{ring}}) - I(R_{\text{trough}})])$** and sector $\text{S/N} \ge 3.5$. Triggers inside $0.6\,D_{25}$ of catalogued $D_{25} \ge 1.0'$ large nearby galaxies are excluded under `Rule B1`.
  3. *Tier-1 visit stacking & contiguous interior multi-band core tiling*: Tier-1 cell streaming uses the deepest single visit coadd (`MAX_VISITS = 1`) per `(cell, filter)` across the contiguous interior high-coverage sky-cell core closest to each field's multi-band mosaic centre (`80` cells in `F1060_Fornax`, `32+28` in `F1023`, `28` in `F1093`, `32+20+20+20+16` across the 5 `F1009` high-lat fields, `36` in `F1062_EDFS`, `36` in `F1084_NEP` centered on `1036` `(264.45, +73.08)`, and `24` in `F1049_COSMOS` = `372` contiguous multi-band sky cells across all 12 fields); Stage-2 survivor measurements stack all available visits across all 4–8 Roman filters.
- **Amendment `A-A1` (`2026-12-12T13:34:00Z`, recorded prior to inspecting any uncatalogued candidate cutouts, triggered by blind positive-control audit on known Fornax SMUDGes/DES-Y3 LSBGs)**:
  - *Exact matched-filter variance weighting (`sqrt(den)`)*: In `04_channel_a_udg.py`, dividing `num / den` down to `den = 0.35` without scaling noise by $1/\sqrt{\text{den}}$ inflated `S/N` by $1/\sqrt{0.35} = 1.69\times$ on blocks adjacent to masked compact stars/globular clusters, pulling `maximum_position` of every known Fornax SMUDGes UDG and DES Y3 LSBG onto a single `cov = 0.36..0.49` mask-boundary block (`1,016 -> 16` at `A3`, versus `57 -> 51` on `neg`!). Multiplying the S/N map by $\sqrt{\text{den}}$ (`S/N = (num / sqrt(den)) / sig_tile`, exact inverse-variance matched-filter normalization) prevents mask-edge noise inflation and keeps peak centroids on the true unmasked galaxy body (`cov >= 0.50`).
- **Code Bugfix Note `A-A2` (`2026-12-12T13:47:00Z`, triggered by `0.000` injection efficiency in `F1023_207p50` `A6`)**:
  - In `ellip_aper_phot`, a misplaced parenthesis `max(1.0, 4.0 / n_eff)` evaluated to `1.0` for all `n_eff >= 4` instead of `4.0 / max(n_eff, 4.0)`, omitting the $1/\sqrt{N_{\text{blocks}}}$ aperture-averaging factor and rejecting 34/34 injected UDGs (`S/N ~ 45` reported as `~2.8`). Corrected to `4.0 / max(n_eff, 4.0)`; rule thresholds unchanged.
- **Amendment `B-A2` (`2026-12-12T13:57:00Z`, recorded prior to unblinding any real ring galaxy candidate, triggered by `ctrl_phasescram` false-positive & diffraction-spike audit on `F1060_Fornax` / `F1023_207p50`)**:
  - *Diagnosis*: In `F1060_Fornax` and `F1023_207p50`, `ctrl_phasescram` yielded `18/156` (`11.5%`) and `4/64` (`6.2%`) false positives and `doa` triggered hundreds of times along Roman WFI double-spider parallel diffraction-spike rails and monotonic bright-star / NGC 1316 halo gradients, because requiring only the $360^\circ$ *median* of $[1.4\,R_{\text{ring}}, 1.6\,R_{\text{ring}}]$ to fall below $0.50\,I(R_{\text{ring}})$ allowed infinite linear parallel rails (exiting through 2 outer sectors) and off-center bright stars/galaxies (occupying 2–3 outer sectors) to pass while the remaining empty-sky sectors kept the $360^\circ$ median low.
  - *Rule B2/B3 Outer Azimuthal Radial Boundedness & Enclosure*: A closed/nearly-closed physical ring galaxy (`q_ring >= 0.38`) must be radially bounded in azimuth and enclose its light centroid:
    1. **2D Centroid Enclosure**: Within $r_{\text{ell}} \le 1.50\,R_{\text{ring}}$, the positive-flux-weighted deprojected centroid $(u_c, v_c)$ must lie inside the ring ($\sqrt{u_c^2 + v_c^2} \le 0.34\,R_{\text{ring}}$).
    2. **Azimuthal Outer-Annulus Falloff**: Across the 8 azimuthal sectors of $[1.42\,R_{\text{ring}}, 1.95\,R_{\text{ring}}]$, no outer sector median may exceed $0.68\,I(R_{\text{ring}})$, and at least $7/8$ outer sectors must drop to $\le \max(1.6\,\sigma_{\text{pix}},\; 0.50\,\max(\text{med}_{\text{ring,sec}}, I(R_{\text{ring}})))$ (allowing at most 1 sector for a connected companion bridge/spoke while rejecting 2-sided linear diffraction spikes and off-center bright-star/galaxy gradients).
    3. **4-Axis Cardinal Ring Intersection**: All 4 orthogonal $\pm 24^\circ$ wedges around the ellipse major and minor axes ($0^\circ, 90^\circ, 180^\circ, 270^\circ$) must have median ring intensity $\ge \max(1.6\,\sigma_{\text{pix}},\; I(R_{\text{trough}}) + 0.28\,[I(R_{\text{ring}}) - I(R_{\text{trough}})])$ (rejecting open parallel double-rail gaps).
    4. **Parent-sample saturated-star exclusion & uniform B1 mask**: `parent_df` requires $0.05 < C_{0.3/1.5} < 0.68$ (excluding zero-core saturated stars) and `Rule B1` Gaia bright-star / $0.6\,D_{25}$ large-galaxy masks are applied identically to `real` and `ctrl_phasescram` coordinates. Synthetic Ring+Core recovery verified at `14/15` (`93.3%`) across $R_{\text{ring}} \in [0.9'', 5.5'']$, while `F1023_207p50` diffraction-spike false positives drop from `227 -> 0`.
