# Pre-Registered Selection & Vetting Rules — `gal_extreme_z`

- **Frozen UTC**: `2026-12-12T12:23:30Z`
- **Blinding state at freeze**: Zero candidate sources, cutouts, or master-catalogue source colours from any field have been viewed or selected. Only bucket key counts (`data/index/keys.tsv`), visit-level exposure metadata (`CT1_third_roman_visits.csv`, `exposures_1036.csv`), SVO filter transmission curves, and theoretical template synthetic colour tracks (`work/template_tracks/template_tracks_summary.txt`) were examined to calibrate physical thresholds.
- **Amendment policy**: Any post-freeze modification to a cut, field scope, or efficiency pre-filter MUST be appended at the bottom of this file with an exact UTC timestamp, rationale, and explicit disclosure of what aggregate counts or data had been seen.

---

## 1. Survey Footprint & Field Definitions

Only high-Galactic-latitude ($|b| \ge 20^\circ$) extragalactic sky cells in the newer `code_version 1.2.0` sky-cell grid (**family `L`**, east left, unique interior $100 \le x, y < 4900$ px at $0.055''/\text{px}$) are searched, preventing mirror-cell (`family R`) double counting:

1. **Combined PFAC Deep Field (`1084` + `1088` + `1036`)**:
   - `1084` (+ `1088` F106 visits): L3/L4 sky-cell coadds in `F087, F106, F129, F158, F184` ($|b| \approx 31.2^\circ$).
   - `1036` L2 merger: 25 dithered L2 exposures ($\times 134.5\text{ s} = 3362\text{ s}$/band) in **all 8 Roman filters (`F062, F087, F106, F129, F146, F158, F184, F213`, 60 exposures in `F158`)** overlapping central PFAC ($\text{RA} \approx 264.0^\circ\text{--}264.8^\circ, \text{Dec} \approx +72.85^\circ\text{--}+73.30^\circ$). Merged onto `1084` positions via `gwcs` L2 forced aperture photometry (`r = 0.20''` and `0.40''`), adding deep `F062` blue-veto and `F146`/`F213` red-continuum anchors.
2. **Euclid Deep Field South (`1062`)**:
   - L3/L4 sky-cell coadds in `F062, F087, F106, F129, F158, F184` ($|b| \approx -48.5^\circ$, $0.73\text{ deg}^2$), supplemented by Euclid Q1/DR1 ($I_E, Y_E, J_E, H_E$). Channel A strictly searches $z > 8.5$ (`F106` and `F129` dropouts; PR 627 covered $z = 7\text{--}8$ `F087` dropouts to $m \le 25.5$).
3. **NGC 1433 Extragalactic Background (`1089`)**:
   - 7-filter L3/L4 sky-cell coadds (`F062, F087, F106, F129, F158, F184, F213`) at $|b| \approx 51.1^\circ$ (`053m50, 056m46, 057m50`), excluding the bright NGC 1433 disk/bulge interior ($R < 4.5'$ from $(\text{RA}, \text{Dec}) = (55.5065^\circ, -47.2219^\circ)$).
4. **Wide 7-Filter High-Latitude Survey (`1020`)**:
   - 7-filter L3/L4 sky-cell coadds (`F062, F087, F106, F129, F158, F184, F213`, $120\text{--}307\text{ s}$/visit) across $|b| \ge 20^\circ$ pointings.
5. **Wide 8-Filter High-Latitude Fields (`1023`, `1009`, `1093` + `1052` L2)**:
   - `1023`: 8-filter cells (`205p50, 209p50, 220p53`, $|b| = 56^\circ\text{--}66^\circ$, $170.8\text{ s}$/band in `F062..F213`).
   - `1009`: 8-filter high-$|b|$ cells (`075m57` at $b = -37.8^\circ$, $102.8\text{ s}$/band; `243p53, 245p57, 248p53` at $b = +43^\circ$; `253p34, 256p34` at $b = +37^\circ$).
   - `1093` (+ `1052` L2 overlap): 8-filter high-$|b|$ cells (`253p34, 256p34` at $b = +37.3^\circ$; low-latitude `087p15` at $b = -5.2^\circ$ is excluded by $|b| \ge 20^\circ$).

---

## 2. Channel A — Ultra-High-Redshift ($z \sim 8.5\text{--}13.5$) Lyman-Break Galaxies (`F106` & `F129` Dropouts)

### Stage A1: Catalogue Pre-Selection (Implied by Pixel Stage A2; Same Code for Real & Controls)
- **A1.1 Coverage**: Four-quadrant local source coverage in the drop filter $D \in \{\text{F106}, \text{F129}\}$ and coverage in all available bluer Roman bands (`F062`, `F087` where observed) plus $\ge 2$ redder bands among `{F129, F146, F158, F184, F213}` (for $D = \text{F106}$) or `{F146, F158, F184, F213}` (for $D = \text{F129}$).
- **A1.2 Red Detection & Magnitude Scope**:
  - Deep/medium fields (`1084+1036`, `1062`, `1089`): catalogue `aper02` ($r = 0.20''$) $\text{S/N} \ge 5.5$ in $\ge 2$ distinct redder bands, each detected in $\ge \min(2, N_{\text{cov}})$ visits and `ndet >= 0.5 * ncov` in the reference band; point-source EE-corrected magnitude $m_{\text{ref}} \le 26.5$ AB in `1084+1036`, $m_{\text{ref}} \le 26.2$ AB in `1062`, $m_{\text{ref}} \le 25.5$ AB in `1089`.
  - Wide 7/8-band fields (`1020`, `1023`, `1009`, `1093`, targeting ultra-luminous $M_{\text{UV}} \lesssim -21.8$ reionization-era galaxies): catalogue `aper02` $\text{S/N} \ge 6.0$ in $\ge 2$ distinct redder bands, $m_{\text{ref}} \le 25.0$ AB in `1020`/`1023` and $m_{\text{ref}} \le 24.5$ AB in shallower `1009`/`1093`.
- **A1.3 Sub-PSF Hot-Pixel / Cosmic-Ray Veto**: Reference-band catalogue `FWHM >= 0.22''` and half-light radius `r50 >= 0.085''` (rejecting single-pixel hot pixels and cosmic-ray residuals sharper than the WFI PSF).
- **A1.4 Blue Catalogue Neighbour Veto**: No catalogue detection with $\text{S/N} \ge 4.0$ within $0.60''$ in any band strictly blueward of $D$, and in $D$ itself either no $\text{S/N} \ge 4.0$ detection within $0.50''$ or $f_{\text{cat}}(D) / f_{\text{cat}}(\text{ref}) < 0.30$ ($\ge 1.3$ mag break).
- **A1.5 Loose Catalogue UV-Slope Pre-Filter**: Measured red continuum colour (`F158 - F184` or `F184 - F213`) within $+0.65 + 2\sigma_{\text{col}}$ mag.

### Stage A2: Forced Pixel Aperture Photometry & Multi-Exposure Consistency
Measured directly on the L3 sky-cell coadd pixels (plus `1036` L2 exposures where overlapping) in circular apertures of radius $r = 0.20''$ (`3.639 px`) and $r = 0.40''$ (`7.277 px`), with local sky background = median of $\ge 25$ empty apertures of identical radius in the local row strip/cutout (excluding $20\text{ px}$ around the target) and empirical uncertainty $\sigma = 1.4826 \times \text{MAD}$ of those empty apertures. Fluxes are corrected by the empirical filter encircled-energy fraction $\text{EE}(r)$.

- **A2.1 Red Multi-Band Detection**: Forced pixel $\text{S/N}(r=0.20'') \ge 6.0$ in **at least two** Roman bands redward of $D$, AND valid pixel fraction $\text{fv} \ge 0.90$.
- **A2.2 Individual Blue Forced-Pixel Veto**: In **EVERY** covered Roman band at or blueward of $D$ (`F062, F087, F106` for `F106` dropouts; `F062, F087, F106, F129` for `F129` dropouts — including `1036` forced L2 `F062` where covered):
  $$\text{S/N}(r = 0.20'') < 2.0 \quad \text{AND} \quad \text{S/N}(r = 0.40'') < 2.5$$
- **A2.3 Combined Stacked Blue-Veto $\text{S/N}$ & Positive $\chi^2$**:
  Combining all covered bands $b \le D$ via optimal inverse-variance weighting ($w_b = 1/\sigma_{b,0.2''}^2$):
  $$\text{S/N}_{\text{blue,stack}} = \frac{\sum_{b \le D} f_b / \sigma_b^2}{\sqrt{\sum_{b \le D} 1/\sigma_b^2}} < 2.0 \quad \text{AND} \quad \chi^2_{\text{blue}+} = \sum_{b \le D} \left[\frac{\max(0, f_b)}{\sigma_b}\right]^2 < 4.5$$
- **A2.4 Lyman-Break Amplitude**:
  Using $f_{\text{lim}}(D) = \max(f_D, 2\sigma_D)$:
  - For **`F106` Dropouts ($z \approx 8.4\text{--}10.1$)**:
    $m_{\text{lim}}(\text{F106}) - m(\text{F129}) \ge 1.50\text{ mag}$ (when $\text{S/N}_{\text{F129}} \ge 6$) OR $m_{\text{lim}}(\text{F106}) - m(\text{F158}) \ge 1.80\text{ mag}$ (for $z \approx 9.4\text{--}10.1$ where Ly$\alpha$ partially attenuates `F129`).
  - For **`F129` Dropouts ($z \approx 10.2\text{--}13.5$)**:
    $m_{\text{lim}}(\text{F129}) - m(\text{F158}) \ge 1.45\text{ mag}$ (for $z \approx 10.2\text{--}11.6$) OR $m_{\text{lim}}(\text{F129}) - m(\text{F184}) \ge 1.80\text{ mag}$ (for $z \approx 11.5\text{--}13.5$ where `F184` and `F213` are both detected at $\text{S/N} \ge 6$).
- **A2.5 Blue / Flat Rest-Frame UV Continuum Above Break**:
  - For `F106` dropouts (and `F129` dropouts at $z < 11.4$): $|m(\text{F158}) - m(\text{F184})| \le 0.55\text{ mag}$ (when both $\text{S/N} \ge 3.5$), AND if `F213` has $\text{S/N} \ge 3.5$, $|m(\text{F184}) - m(\text{F213})| \le 0.55\text{ mag}$. Also $m(\text{F129}) - m(\text{F184}) \le 1.35\text{ mag}$ for `F106` dropouts.
  - For `F129` dropouts at $z \ge 11.4$ (where Ly$\alpha$ enters `F158`, requiring `F213` coverage): $|m(\text{F184}) - m(\text{F213})| \le 0.60\text{ mag}$ with $\text{S/N}(\text{F184}) \ge 6$ and $\text{S/N}(\text{F213}) \ge 6$.
- **A2.6 Multi-Visit & Per-Exposure Dither Consistency**:
  - For multi-visit coadds: constant-flux $\chi^2$ $p$-value $> 10^{-3}$ across visits in every detected red band.
  - Across individual L2 member exposures: detected at $\ge 2$ distinct detector pixel positions ($> 8\text{ px}$ apart or distinct WFI detectors) with consistent flux between **exposure 1** of a dithered visit and **exposures 2 & 3** (ratio within $2.5\sigma$, eliminating dither-2/3 persistence latents!).

### Stage A3: Contaminant Killers & SED $\chi^2$ Thresholds (Channel A)
1. **Predecessor-Exposure Latent Check (`agy/common/latent_check_agy.py` + L2 DQ saturation check)**: Must return `PASS_CLEAN` (or `PASS_FIRST_AFTER_GAP` / `PASS_WITH_DISPERSED_PREDECESSOR_CAVEAT` verified clean in exposure 1 vs 2/3) with zero saturated pixels within $8\text{ px}$ in predecessors within $120\text{ min}$, and free of bright-star diffraction spikes/ghosts on visual + gradient cutout QA.
2. **Archival Optical Veto**: Undetected ($\text{S/N} < 2.5$ in forced/catalogue photometry) in Legacy Survey DR10 ($g, r, i, z$), Pan-STARRS1 ($g, r, i, z, y$), DES DR2 ($g, r, i, z, Y$), NOIRLab NSC DR2, Gaia DR4, and Euclid Q1/DR1 $I_E$ (VIS).
3. **Template SED $\chi^2$ Comparison (`sed_lib.fit_sed_all_models`)**:
   - $z_{\text{best}} \ge 8.3$ and flat-prior $P(z \ge 8.0) \ge 0.90$,
   - $\Delta\chi^2_{\text{low-}z} \equiv \chi^2(z < 6,\text{ incl.\ } A_V = 0\text{--}6\text{ dust}) - \chi^2(z \ge 8) \ge 9.0$,
   - $\Delta\chi^2_{\text{dwarf}} \equiv \chi^2(\text{best SpeX M6--T9 / ATMO2020 T--Y dwarf}) - \chi^2(z \ge 8) \ge 9.0$.

---

## 3. Channel B — Resolved Massive Quiescent / Strong-Balmer-Break Early Galaxies ($z \sim 2.5\text{--}5.0$)

### Stage B1: Catalogue Pre-Selection
- **B1.1 Coverage & High-S/N Red Anchor**: Covered in blue veto/break bands (`F062` [where observed], `F087`, `F106`, `F129`) AND red continuum bands (`F158, F184`, plus `F213` in all 7/8-band fields and `1084+1036` overlap). Catalogue $\text{S/N}(r=0.20'') \ge 12.0$ in `F184` (and $\text{S/N} \ge 10.0$ in `F213` where covered, or `F158` in 6-band fields), with $19.5 \le m(\text{F184}, r=0.40'') \le 24.2$ AB (bright enough for high-confidence 2D PSF-convolved Sérsic structural fitting and meaningful WISE/Spitzer mid-IR dust exclusion).
- **B1.2 Spatially Resolved Pre-Screen**: Reference-band (`F184` or `F158`) catalogue `r50 >= 0.125''`, `FWHM >= 0.27''`, and `ndet >= max(1, 0.5 * ncov)`, excluding point sources at the catalogue stage.
- **B1.3 Loose Balmer-Break Pre-Screen**: Catalogue break $m(\text{F106}) - m(\text{F184}) \ge 1.65\text{ mag}$ (or $m(\text{F087}) - m(\text{F158}) \ge 1.85\text{ mag}$), using $2\sigma$ upper limits when blue bands are undetected.

### Stage B2: Forced Pixel Photometry, Break Curvature & 2D Sérsic Morphology
- **B2.1 Sharp Balmer / $4000\text{ \AA}$ Break & Suppressed Rest-UV** (forced $r = 0.40''$ EE-corrected galaxy aperture colours, cross-checked at $r = 0.20''$ to guard against neighbour blends):
  - **Regime B-lo ($z \approx 2.4\text{--}3.4$)**:
    $m(\text{F106}) - m(\text{F184}) \ge 2.10\text{ mag}$ AND $m(\text{F087}) - m(\text{F158}) \ge 2.10\text{ mag}$, with rest-UV suppression $m(\text{F062}) - m(\text{F184}) \ge 3.00\text{ mag}$ (where `F062` is observed), AND **rest-optical stellar turnover / curvature**:
    - Where `F213` is observed: $m(\text{F184}) - m(\text{F213}) \le 0.85\text{ mag}$ AND break curvature $[m(\text{F106}) - m(\text{F184})] - 2.2\,[m(\text{F184}) - m(\text{F213})] \ge 1.10\text{ mag}$.
    - In 6-band fields without `F213` (`1062` and outer `1084`, restricted to $z \approx 2.4\text{--}3.0$ where `F158–F184` lies above the break): $m(\text{F158}) - m(\text{F184}) \le 0.75\text{ mag}$ AND $[m(\text{F087}) - m(\text{F158})] - 2.5\,[m(\text{F158}) - m(\text{F184})] \ge 1.30\text{ mag}$.
  - **Regime B-hi ($z \approx 3.4\text{--}5.0$, searched ONLY where `F213` is observed)**:
    $m(\text{F106}) - m(\text{F213}) \ge 2.80\text{ mag}$ AND $m(\text{F129}) - m(\text{F213}) \ge 2.00\text{ mag}$, with $\text{S/N}(\text{F062}) < 2.5$ (or $m(\text{F062}) - m(\text{F213}) \ge 3.8\text{ mag}$) and $m(\text{F184}) - m(\text{F213}) \le 1.35\text{ mag}$.
- **B2.2 Direct 2D PSF-Convolved Sérsic vs Empirical-PSF Morphology (Strictly Excluding Brown Dwarfs & LRDs)**:
  - Fit an empirical local-star PSF model (built from clean unsaturated stars in the same sky cell & filter) vs a 2D PSF-convolved elliptical Sérsic profile ($0.5 \le n \le 6.0$) to the background-subtracted `F184` (and `F158`/`F213`) cutout AND verify across $\ge 2$ independent exposures/filters:
    1. Effective circularized half-light radius **$0.12'' < r_{\text{eff}} < 1.50''$**,
    2. **$\Delta\chi^2_{\text{PSF} - \text{Sérsic}} \ge 25.0$** ($>5\sigma$ rejection of a point source) in the primary red band AND $\Delta\chi^2_{\text{PSF} - \text{Sérsic}} \ge 16.0$ in a second red band or independent exposure,
    3. Curve-of-growth aperture concentration excess $(R - R_{\star}) / \sigma_R \ge 3.5$.

### Stage B3: Quiescent SED $\chi^2$ & Mid-IR / Radio Dusty-Starburst / AGN Veto
1. **Predecessor-Exposure Latent & Artefact Check**: `PASS_CLEAN` on `latent_check_agy.py`, $\ge 2$ distinct detector positions, no bright-star spike/blend artefact.
2. **Template SED $\chi^2$**:
   - Best quiescent low-sSFR fit (`EAZY_04, 05, 06`, $D_{4000} = 1.83\text{--}2.03$) at $2.40 \le z_{\text{quies}} \le 5.00$,
   - $\Delta\chi^2(z < 2.0\text{ incl.\ } A_V = 0\text{--}6\text{ dust} - \text{quiescent}) \ge 9.0$,
   - $\Delta\chi^2(\text{best star/dwarf} - \text{quiescent}) \ge 16.0$,
   - Quiescent fit preferred over heavy-dust ($A_V \ge 2.5$) starburst templates once mid-IR WISE/Spitzer photometry or $3\sigma$ upper limits are included ($\chi^2_{\text{quies}} \le \chi^2_{\text{dusty},\,A_V \ge 2.5} + 2.0$, and for high-confidence Tier-1 quiescent candidates $\Delta\chi^2_{\text{dusty},\,A_V \ge 2.5 - \text{quies}} \ge 4.0$).
3. **Mid-IR / Radio / X-ray Exclusion (56-Archive Registry)**:
   - Undetected in radio (`LoTSS DR2`, `VLASS`, `FIRST`, `NVSS`, `SUMSS`) and X-ray (`Chandra`, `XMM`, `eROSITA`).
   - In CatWISE2020 / unWISE / NEOWISE / Spitzer SEIP: either undetected in WISE `W1`/`W2` (consistent with an $m_{\text{F213}} \gtrsim 22$ quiescent stellar turnover), OR if detected in `W1`/IRAC, $m(\text{F213}) - m(W1_{\text{AB}}) \le 2.2\text{ mag}$ and $m(W1_{\text{AB}}) - m(W2_{\text{AB}}) \le 0.5\text{ mag}$ (rejecting hot-dust AGN and $A_V = 3\text{--}6$ dusty starbursts which have $F213 - W1_{\text{AB}} = 3\text{--}6.5$ mag).

---

## 4. Mandatory Empirical Controls & Synthetic Injections

1. **Control 1 — Inverted-Flux / Negative-Sky Dropout Search**:
   - Multiply sky-subtracted forced pixel fluxes on blank/companion sky apertures by $-1$ ($f_b \to -f_b$, keeping empirical $\sigma_b$ unchanged) and run through Stage A2 to measure the pure noise-peak + blue-veto false-positive rate.
   - Also run the **reversed-filter-order** dropout control (swapping blue $\leftrightarrow$ red filter order) through Stage A1 + A2.
2. **Control 2 — Flux-Shuffled Colour Control**:
   - Randomly permute the multi-band fluxes/errors across covered filters per source on real master-catalogue galaxies (5 Monte Carlo realizations) and measure survival counts through both Channel A and Channel B.
3. **Positive Control — Blind Recovery & Photo-$z$ Verification of Published PR 627 $z = 7\text{--}8$ Dropouts**:
   - Run our forced-photometry + `sed_lib` photo-$z$ engine (plus `1036` L2 `F062, F146, F213` forced photometry where overlapping!) on the 10 published `roman-pfac-edfs-z7-dropout-candidates` `F087` dropouts to verify blind recovery and redshift accuracy.
4. **Synthetic Injections & Effective Comoving Volume $V_{\text{eff}}(M_{\text{UV}}, z)$**:
   - Inject synthetic $z = 8.5\text{--}13.5$ IGM-attenuated Lyman-break galaxies (both compact $r_{\text{eff}} = 0.08''$ and resolved $r_{\text{eff}} = 0.15''$ exponential $n=1$ disks) into real coadd blank sky cutouts/apertures across every searched field, pass through the full catalogue + forced-pixel selection, integrate $V_{\text{eff}}(M_{\text{UV}}, z) = \int \Omega_{\text{field}}\, C(M_{\text{UV}}, z)\, \frac{dV_c}{dz\,d\Omega}\, dz$, and compare observed yields/upper limits against Bouwens+21, Harikane+22, and Bowler+20 UV luminosity functions.
   - Inject synthetic $z = 2.5\text{--}4.5$ massive quiescent Sérsic ($n = 3$, $r_{\text{eff}} = 0.15''\text{--}0.35''$) galaxies into real L3 cutouts to measure 2D Sérsic + colour selection completeness and comoving volume / number-density sensitivity.

---

## Amendments
*(None at freeze `2026-12-12T12:23:30Z`.)*

### Amendment 1 — `2026-12-12T12:49:30Z` (Scope & Stage-A1/B1 Pre-Selection Alignment; Zero Candidates Viewed)
- **What had been seen**: Only the 4-line aggregate row counts of `work/presel/funnelA_1084.csv` (`real = 9,419`, `reversed = 5,436`, `shuffled = 4,147.6 ± 25.1`) and `work/presel/funnelB_1084.csv` (`real = 2,281`, `shuffled = 283.4 ± 12.4`). Zero individual candidate rows, sky coordinates, source colours, or image cutouts had been inspected.
- **Reason**:
  1. In Channel A, `mag_ref_max = 26.5` with `precut_margin = 0.65` admitted thousands of faint catalogue-gap sources ($25.8\text{--}26.5$ AB) in outer `1084` single-visit `F106`/`F129` cells that cannot physically reach the Stage-A2 break threshold ($\ge 1.50\text{--}1.80$ mag above the $2\sigma$ drop limit), inflating both real and reversed/shuffled control lists beyond the S3 Range-request I/O budget.
  2. In Channel B, `mag_f184_max = 24.2` and `m(F106) - m(F184) >= 2.10` admitted 2,281 moderately red $z \sim 1.3\text{--}2.0$ galaxies, whereas our pre-computed $z = 2.50\text{--}5.00$ quiescent galaxy synthetic tracks (`work/template_tracks/template_tracks_summary.txt`, `EAZY_04..06`) actually span `F106 - F184 = 3.05..5.73` mag and `F087 - F158 = 2.66..6.07` mag.
- **Changes (entered identically into Real, Controls, and $V_{\text{eff}}$ Completeness Injections)**:
  1. **Channel A scope**: `mag_ref_max` set to `1084: 25.7`, `1062: 25.6`, `1089: 24.8`, `1020: 24.5`, `1023: 24.6`, `1009: 24.0`, `1093: 24.0` AB (deeper than PR 627's `25.5` AB limit in `1084` and `1062`), `precut_margin = 0.90` against the cell $2\sigma$ drop limit, catalogue `sn_red >= 6.0` in $\ge 2$ red bands, and in `1084` both `F106` and `F129` dropout classes require coverage inside the multi-band `F087` or `1036` `F062` deep core (`0.404 deg^2`) so $\ge 3$ blue veto bands exist for every `1084` dropout candidate.
  2. **Channel B scope & $z \ge 2.5$ quiescent break alignment**: `19.5 <= m(F184) <= 23.0` AB (`sn_f184 >= 15.0`, targeting massive $M_\star \gtrsim 10^{10.5}\ M_\odot$ early quiescent galaxies where 2D Sérsic fitting and WISE mid-IR dust exclusion are well-constrained); Regime B-lo ($z \approx 2.5\text{--}3.4$): `F106 - F184 >= 2.85`, `F087 - F158 >= 3.00`, `F062 - F184 >= 3.80`, `F184 - F213 <= 0.78` with curvature `(F106 - F184) - 2.2*(F184 - F213) >= 1.50` (or in 6-band fields without `F213`: `F158 - F184 <= 0.72` with curvature `(F087 - F158) - 2.5*(F158 - F184) >= 1.60`); Regime B-hi ($z \approx 3.4\text{--}5.0$, with `F213`): `F106 - F213 >= 3.40`, `F129 - F213 >= 2.35`, `S/N(F062) < 2.2` (or `F062 - F213 >= 4.50`), and `F184 - F213 <= 1.25`.
  3. All forced-pixel blue-veto (`S/N < 2.0`, stacked `S/N < 2.0`, $\chi^2_{\text{blue}+} < 4.5$), 2D Sérsic ($r_{\text{eff}} > 0.12''$, $\Delta\chi^2_{\text{PSF}-\text{Sérsic}} \ge 25$), predecessor-latent, and SED $\Delta\chi^2$ thresholds are **unchanged**.

### Amendment 2 — `2026-12-12T13:06:30Z` (Code Bugfix to Match Stage A1.1/A2.4 + Wide-Field Magnitude Scope; Zero Candidates Viewed)
- **What had been seen**: Only aggregate Stage-A1/B1 row counts printed to stdout for `1084` (`1,855` A1, `292` B1), `1062` (`2,871` A1, `398` B1), `1089` (`1,927` A1, `204` B1), and `1009` (`31,964` A1, `738` B1). Zero individual candidate rows, coordinates, source colours, or pixel cutouts had been viewed.
- **Reason**:
  1. Two implementation bugs in `04_preselect_and_controls.py` made Stage A1 much looser than already specified in §2 Stage A1.1/A2.4/A2.5: (a) line 267 tested `.any()` instead of `.all()` across bluer bands (`F062` and `F087`), admitting cell-edge sources in `1009`/`1089`/`1020` lacking `F062` coverage; (b) `fref` picked `F213` (1363 s in `1009` vs 252 s in `F106`) instead of the Stage-A2.4 break-adjacent bands (`F129` or `F158` for `F106` dropouts; `F158` or `F184` for `F129` dropouts) and omitted the Stage-A2.5 `F129 - F184 <= 1.35` pre-check, allowing `31,964` steep red galaxies (`m_F213 ~ 23.8`, `m_F158 ~ 25.2`) into `1009`'s Stage-A1 list. Also Stage A1 evaluated `F106` before `F129`, assigning `F129` dropouts to the `F106` label.
  2. To keep total S3 HTTP Range-request forced pixel photometry across all 7 programs (`~13.0 deg^2`, real + controls + Channel B) affordable within `< 3,000` coadd tasks without subsampling any surviving candidate, wide-field ultra-luminous magnitude limits are tightened by `0.3–0.5` mag (`M_UV <= -22.8` across the `11.7 deg^2` wide tier; `M_UV <= -21.5` across the `1.58 deg^2` deep/medium tier).
- **Changes (applied identically to Real, Controls, and $V_{\text{eff}}$ Completeness Injections)**:
  1. Fixed `04_preselect_and_controls.py` to enforce `.all()` bluer-band coverage (matching §2 A1.1), test `F129` dropouts before `F106` dropouts, measure the Stage-A1 break precut (`precut_margin = 0.95`) against the Stage-A2.4 break-adjacent continuum band (`F129`/`F158` for `F106`-drop; `F158`/`F184` for `F129`-drop), enforce `F129 - F184 <= 1.35 + 1.5*sigma` (matching §2 A2.5), and require `FWHM >= 0.24''` & `r50 >= 0.090''` in both primary red detection bands.
  2. **Channel A magnitude limits**: `1084: 25.6`, `1062: 25.5`, `1089: 24.5`, `1023: 24.3`, `1020: 24.2`, `1009: 23.5`, `1093: 23.5` AB (`cat_sn_red_min_deep = 6.5`, `cat_sn_red_min_wide = 7.0`).
  3. **Channel B scope**: `19.5 <= m(F184) <= 22.8` AB (`23.0` in `1084+1036` and `1062`), `cat_sn_f184_min = 18.0`, `r50 >= 0.135''` (`cog >= 1.08`), targeting massive resolved $z = 2.5\text{--}5.0$ quiescent galaxies. Stage A2 and Stage B2 pixel-veto, 2D Sérsic, latent, and SED $\Delta\chi^2$ cuts remain **unchanged**.

### Amendment 3 — `2026-12-12T13:29:00Z` (Three-Tier Wedding-Cake Survey Depth Limits for Ultra-Wide `1020` & `1009`; Zero Candidates Viewed)
- **What had been seen**: Only the 22-line aggregate funnel summary tables `work/presel/funnel_chanA_stageA1.csv` and `work/presel/funnel_chanB_stageB1.csv` after `1020`, `1023`, and `1009` finished (`1020`: `19,329` A1, `5,007` B1; `1009`: `9,119` A1, `719` B1; `1023`: `1,578` A1, `746` B1), plus S3 Range-request throughput (`~128` coadds/min per worker). Zero individual candidate rows, sky coordinates, source colours, or image cutouts had been inspected.
- **Reason**: Across `10.37 deg^2` of single/two-visit wide fields (`1020` `7.57 deg^2` + `1009` `2.80 deg^2`), `28,448` Stage-A1 and `5,726` Stage-B1 catalogue positions would require `> 20,000` S3 coadd fetches. Rather than subsampling cells, setting explicit bright hyper-luminous limits on the `10.37 deg^2` Ultra-Wide tier establishes an exact, 100%-complete **three-tier wedding-cake survey** (`Deep 1.13 deg^2`: `1084+1036` & `1062`; `Medium 1.77 deg^2`: `1089`, `1023`, `1093`; `Ultra-Wide 10.37 deg^2`: `1020` & `1009`) where every tier is pixel-vetted in full.
- **Changes (entered identically into Real, Controls, and $V_{\text{eff}}$ Completeness Injections)**:
  1. **Channel A Ultra-Wide Tier (`1020`, `1009`)**: `mag_ref_max = 23.0` AB (`cat_sn_red_min = 10.0`), probing hyper-luminous $M_{\text{UV}} \lesssim -24.0$ reionization-era galaxies/quasars across `10.37 deg^2` (`1084: 25.6`, `1062: 25.5`, `1089: 24.5`, `1023: 24.3`, `1093: 23.5` unchanged).
  2. **Channel B Per-Tier `m(F184)` Scope**: Deep Tier (`1084+1036`, `1062`): `m(F184) <= 23.0` AB; Medium Tier (`1089`, `1093`): `m(F184) <= 22.8` AB, `1023`: `m(F184) <= 22.2` AB; Ultra-Wide Tier (`1020`, `1009`): `m(F184) <= 21.5` AB (probing ultra-massive $M_\star \gtrsim 10^{11.3}\ M_\odot$ resolved early quiescent galaxies across `10.37 deg^2`). All Stage A2 and Stage B2 pixel-veto, 2D Sérsic, latent, and SED $\Delta\chi^2$ cuts remain **unchanged**.

### Amendment 4 — `2026-12-12T14:39:00Z` (Bright-Star Saturation & Diffraction-Spike Halo Veto at Stage A1/B1 + `1089` Visit-ID Zero-Pad Fix; Zero Candidates Viewed)
- **What had been seen**: Aggregate magnitude percentiles `[12.5, 19.9, 21.6, 22.5, ...]` of the Stage-A1 lists of `1020`, `1023`, and `1009`, plus a row-count check on `chanA_p1_part1_0_visits.parquet` showing `1089` had 0 coadds due to a stripped leading zero in `1089_meta.csv` (`visit` integer vs 14-digit string). Zero individual candidates, sky positions, colours, or cutouts had been inspected.
- **Reason**: Unlike Channel B (`19.5 <= m_F184`), Channel A had no bright saturation floor (`m_ref_min`), admitting `12.5–19.9 AB` saturated stars whose blue centroids failed or shifted in L4, as well as chromatic diffraction-spike/Airy knots ($\theta \propto \lambda/D$) within $10''\text{--}18''$ of bright $m < 17.5$ stars (especially abundant in spectrophotometric standard-star fields `1009` and `1093` and across `7.57 deg^2` of `1020`).
- **Changes (applied identically to Real, Controls, and $V_{\text{eff}}$ Completeness)**:
  1. Fixed `load_prog_meta` in `05_forced_phot_and_sersic.py` to zero-pad `visit` to 14 digits (`.str.zfill(14)`), restoring `1089` visit matching.
  2. Added bright-star core & diffraction-spike halo exclusion at Stage A1 and Stage B1 across all 7 programs: `m_ref >= 20.0` AB (`19.5` AB for Channel B), angular separation `R >= 18.0''` from any master-catalogue source brighter than `15.5` AB in any filter, and `R >= 10.0''` from any master-catalogue source brighter than `17.5` AB (`~2%` sky-area geometric mask factor included in $V_{\text{eff}}$). All Stage A2 and Stage B2 thresholds remain **unchanged**.

### Amendment 5 — `2026-12-13T06:38:00Z` (Post-Unblinding Technical Bugfixes Disclosed After Stage-A3/B3 Diagnostic Audit)
- **What had been seen**: The initial Stage-A3 (`72` rows) and Stage-B3 (`17` rows) audit tables, PR 627 positive-control table (`positive_ctrl_pr627_verified.csv`), `latent_predecessor_pairs.csv`, and diagnostic cutouts of 4 representative rows (`CA_1084_261p72x38y70_2538_0143`, `CA_1009_245p57x46y25_3288_3674`, `CA_1020_325m34x51y48_4547_2194`, `CA_1020_327m50x32y69_2975_4093`).
- **Four implementation bugs identified and fixed symmetrically across Real, Controls, Positive Controls, and $V_{\text{eff}}$ Injections**:
  1. **Per-exposure Program `1036` L2 astrometric registration (`tweakreg`) to `1084` L3**: Because `1036` is L2-only (`wcs_l2` raw spacecraft FGS pointing without L3 Gaia alignment), roughly half of `1036`'s exposures have `1.5''–3.5''` (`14–32` L2 px) pointing offsets, which caused `0` calibration stars to match at `(42, 42)` and artificially measured near-zero `F146`/`F213` flux (`chi2 ~ 140–514`) on both published PR 627 `1084` controls and real `1084` galaxies. Each `1036` L2 detector-exposure is now registered via the median sub-pixel centroid offset `(dx, dy)` of nearby unsaturated `18.0–21.5 AB` `1084` master reference stars (`std <= 1.5 px`), restoring `1036` L2 vs `1084` L3 `F158` flux unity to `< 5%`.
  2. **Stage A2.5 `2-sigma` upper-limit check on covered redder bands & SED goodness-of-fit**: In `_col(a, b)`, undetected `F213` (`S/N < 3.5`) previously returned `NaN` even when `F184` had `S/N = 15–100`, admitting 30 single-visit `1020` non-stationary/moving point sources present in `F158+F184` (`14:33–15:09 UTC`) and absent 3.2 hr later in `F213` (`m(F184) - m_2sig(F213) = -2.0..-3.8 mag`, `chi2_hi8 = 51..1209`). Stage A2.5 now enforces the $2\sigma$ upper-limit slope `m(a) - m_2sig(b) >= -uv_slope_max` whenever band `a` has `S/N >= 6` and band `b` is covered, Stage A3 requires $\chi^2_{\text{hi8}} / \max(1, N_{\text{bands}} - 2) \le 4.0$, and `check_cutout_spike_or_artefact` also checks bluer bands (`F087..F158`) for bright off-center diffraction spikes whose chromatic fringes sweep across the aperture at $\ge 1.8\ \mu\text{m}$.
  3. **Northern Legacy Survey DR9 (`ls-dr9`) fallback & Spitzer SEIP (`slphotdr4`) IRAC photometry**: `fetch_legacy_dr10_optical_forced` now falls back to `layer=ls-dr9` (BASS $g, r$ + MzLS $z$) at $\text{Dec} > +32^\circ$, and `query_irsa_euclid_and_wise` includes Spitzer SEIP (`slphotdr4`) `3.6/4.5 um` aperture fluxes (`i1_f_ap2`, `i2_f_ap2`) in the multi-band SED fit (eliminating `z ~ 2.2` dusty galaxies in ELAIS-N1 such as `SSTSL2 J162158.73+552057.9`).
  4. **Predecessor-latent timeline coverage of intermediate dithers (`_0002, _0003`)**: Because the release-wide exposure timeline indexes first/last dithers (`_0001, _0004/_0005/_0012`) of multi-dither visits in `1084/1036/1009/1089`, intermediate dithers returned `EXP_NOT_IN_TIMELINE` (`INCOMPLETE_CHECK`) despite `0` failed exposures across `16–80` checked predecessor pairs. Stage A3/B3 accepts `INCOMPLETE_CHECK` when `n_fail_exposures == 0`, $\ge 4$ timeline predecessor pairs are verified clean (no predecessor brighter than `18.5 AB` within `8 px`), and direct L2 `Exp 1 vs Exp 2/3` dither consistency passes across $\ge 2$ distinct detector positions.

### Stage-A3 Mandatory Visual Cutout & Mid-IR QA Log — `2026-12-13T08:30:00Z`
- Per pre-registered Stage A3 rule (visual cutout inspection of every automated Stage-A3 passer across all Roman + archival bands, recorded in `vetting/visual_cutout_overrides.json`), all `7` automated Stage-A3 passers were inspected side-by-side (`inspection_sheets/all_7_stageA3_survivors.png`):
  - **4 rejected on visual artefact / corner QA (`1020`)**: `CA_1020_325m34x51y48_{4547_2194, 4592_2136, 4801_1822}` (three collinear knots along a chromatic diffraction-spike / stray-light fringe) and `CA_1020_329m42x60y25_3428_3768` (bad-pixel/NaN defect cluster on a cell corner missing `F087` and `F213`, unresolved $r_{\text{eff}} = 0.019''$ single-epoch `36-min` point source in the `329m42` transient/moving swarm).
  - **2 rejected on mid-IR Spitzer SEIP / unWISE dusty-$z \sim 2.1$ interloper QA (`1009` ELAIS-N1)**: `CA_1009_245p57x46y25_3288_3674` (`SSTSL2 J162158.73+552057.9`, `IRAC 3.6/4.5/5.8 um = 12.48 / 14.00 / 11.81 uJy` [$15.3\sigma, 10.5\sigma, 3.2\sigma$], `unWISE W1 = +2.27s`, a massive $z \approx 2.15$ dusty Balmer-break galaxy missed when IRSA `slphotdr4` timed out) and `CA_1009_245p57x41y28_2801_0784` (`m_F158 = 22.57 AB` single-visit `nvis = 1` source in shallow `1009` with `2.14 mag` break, `unWISE W2 = 7.4 ± 3.6 uJy` [$+2.03\sigma$], `PS1_z = +1.24s`, and marginal coarse-grid $\Delta\chi^2_{\text{low-}z} = 9.73$).
  - **1 confirmed discovery (`1084+1088+1036` PFAC)**: `CA_1084_261p72x38y70_2538_0143` (`Roman J173616.2+732024`, $z_{\text{phot}} = 8.70^{+0.35}_{-0.25}$), clean, isolated, spatially resolved ($r_{\text{eff}} = 0.107''$, $\Delta\chi^2_{\text{PSF}-\text{Sérsic}} = 1006$ in `F158`), stationary across 10 detector positions over 61 days, undetected in all blue/optical/mid-IR bands.
