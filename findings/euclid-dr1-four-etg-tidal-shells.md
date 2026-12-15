---
id: euclid-dr1-four-etg-tidal-shells
name: "LEDA 128640 + 3 Euclid DR1 Early-Type Tidal Shell & Stream Galaxies"
batch_count: 4
short_description: "Four novel early-type tidal shell and stream systems confirmed across Euclid DR1 VIS/NIR and Legacy DR10"
claim: >-
  Multi-instrument discovery and calibrated low-surface-brightness characterization of four
  previously uncatalogued early-type (E/S0) tidal shell and stellar stream systems—LEDA 128640
  (z = 0.02752), LEDA 135161 (Sy2, z = 0.03052), FRL 1099 (z = 0.05947), and LEDA 133161
  (z = 0.03456)—independently confirmed across five space and ground bands (ESA Euclid DR1 VIS,
  NIR_Y, NIR_H and DESI Legacy Survey DR10 g, r, z) after free-harmonic m = 0, 2, 4 host
  subtraction (r_VL = +0.920 to +0.978; r_VH = +0.918 to +0.978) and pure sub-pixel 180-degree
  odd-asymmetry verification (r_VL(odd) = +0.942 to +0.980; p99 odd SNR = 10.2 to 43.7 sigma),
  spanning 55.9 to 112.6 kpc in old stellar tidal debris ((g-r)_0 = 0.65-0.72).
claim_type: "new discovery"
kind: extragalactic-tidal-features
moving: false
hunt: extragalactic-tidal-features
discoverer: "Nikhil Vinay Sharma (@nnnvs)"
discovered_date: "2026-12-15"

viewer: figure
images:
  cutout: null
  fov_arcsec: 144
  survey: legacy
  blink_surveys: ["legacy", "dss2"]
  scale_label: '30" (~16.6 kpc at 120.3 Mpc)'
  figure: "findings/assets/euclid-dr1-four-etg-tidal-shells/figure.webp"
  figure_caption: >-
    Four novel early-type tidal shell and stream galaxies (144" x 144", North up, East left):
    LEDA 128640 (z = 0.02752, 360-deg concentric outer tidal shell), LEDA 135161 (E/Sy2,
    z = 0.03052, western umbrella + eastern/southern shells), FRL 1099 (z = 0.05947, 112.6 kpc
    interleaved multi-shell system), and LEDA 133161 (z = 0.03456, 71.3 kpc eastern curved
    stream/hook-loop + western counter-fan). Columns show (1) Euclid DR1 VIS deep asinh stretch
    with 30" kpc scalebars, (2) Legacy DR10 g,r,z color composite, (3) Euclid VIS free-harmonic
    m = 0, 2, 4 residual with matched-aperture surface brightnesses, and (4) sub-pixel 180-deg
    odd-asymmetry SNR map overlaid with Legacy DR10 g+r (solid green) and Euclid NIR_H (dashed
    gold) contours.

coords:
  ra_deg: 49.462755
  dec_deg: -55.858458

identifiers:
  - "LEDA 128640"
  - "PGC 128640"
  - "SGA 986211"
  - "2MASX J03175104-5551306"
  - "LEDA 135161"
  - "PGC 135161"
  - "SGA 863766"
  - "2MASX J04321345-1914328"
  - "FRL 1099"
  - "Fairall 1099"
  - "PGC 011942"
  - "SGA 511813"
  - "2MASX J03122875-3535165"
  - "LEDA 133161"
  - "PGC 133161"
  - "SGA 229921"
  - "2MASX J04393071-2918105"

summary_rows:
  - label: lead 360° shell
    value: "LEDA 128640 (S0-a · z = 0.02752 · 120.3 Mpc)"
    dim: "55.9 kpc 360° outer shell + ripples · r_VL(odd) = +0.980 · r_VH(m024) = +0.928 · (g-r)_0 = 0.65"
  - label: giant multi-shells
    value: "LEDA 135161 (61.8 kpc) · FRL 1099 (112.6 kpc)"
    dim: "E/Sy2 (z = 0.03052) & luminous S0 (z = 0.05947, M_Ks = -25.63) · r_VH(m024) = +0.918 / +0.958"
  - label: curved hook-loop
    value: "LEDA 133161 (S0 · z = 0.03456 · 151.9 Mpc)"
    dim: "71.3 kpc eastern stream + W fan · p99(odd) = 43.7σ · r_VL(odd) = +0.980 · r_VH(m024) = +0.978"
  - label: vetting & controls
    value: "5-band Euclid+LS lock · 3/3 pos + 19 blank-sky"
    dim: "Free m=0,2,4 + 180° odd test · 0 prior tidal-catalog hits · 2 initial finalists vetted out"

reproduce:
  command: "python3 -I findings/code/euclid-dr1-four-etg-tidal-shells/verify.py"
  files:
    - path: findings/code/euclid-dr1-four-etg-tidal-shells/verify.py
      label: Pure Python 3 stdlib verifier recomputing cosmology, M_Ks, kpc spans, r_VL(m024/odd), r_VH(m024/odd), matched-aperture mu_VIS/mu_r/mu_H, dereddened colors, East-of-North PAs, and full cross-file parity
    - path: findings/code/euclid-dr1-four-etg-tidal-shells/residual_bundle.json
      label: Compact WCS-aligned binned residual and matched-aperture pixel arrays (Euclid VIS, NIR_H, Legacy DR10 g/r/z) for all 4 galaxies
    - path: findings/code/euclid-dr1-four-etg-tidal-shells/catalog.csv
      label: Machine-readable catalog of the 4 audited Gold early-type tidal shell and stream systems
    - path: findings/code/euclid-dr1-four-etg-tidal-shells/results.json
      label: Full remediated metrics, body calibration checks, search funnel, control calibration, redshift audit, and vetted exclusions
  repo: null
  data_inputs: >-
    ESA Euclid DR1 MER background-subtracted mosaics (VIS 0.1"/px rebinned stride-4 to 0.4"/px,
    NIR_Y and NIR_H 0.1"/px rebinned stride-6 to 0.6"/px) and dr1.phz_photo_z_wide; DESI Legacy
    Imaging Surveys DR10 g, r, z cutouts (native 0.262"/px nanomaggy flux unit at ZP = 22.5);
    AllWISE W3 (12 um) cirrus maps; IRSA Dust (SFD98/SandF11); IRSA 2MASS XSC (fp_xsc); 6dFGS DR3
    (VII/259/spectra); 2MRS (J/ApJS/199/26); SGA-2020 (J/ApJS/269/3); Galaxy Zoo DESI
    (J/MNRAS/526/4768); Gaia DR3; SIMBAD; and NED.

credit:
  observed_by: "ESA Euclid Consortium (Euclid DR1 VIS/NISP); DESI Legacy Imaging Surveys (DR10); WISE (NASA/JPL/IPAC); 2MASS; 6dFGS"
  measured_by: "Nikhil Vinay Sharma (@nnnvs, Independent Researcher, ORCID 0009-0007-9457-0096, https://x.com/nnnnvs)"
  found_by: "Nikhil Vinay Sharma (@nnnvs, Independent Researcher, ORCID 0009-0007-9457-0096, https://x.com/nnnnvs), in response to Skydex hunt extragalactic-tidal-features"

data:
  survey: "ESA Euclid DR1 (VIS, NIR_Y, NIR_H); DESI Legacy Imaging Surveys DR10 (g, r, z); AllWISE W3; 2MASS XSC"
  release: "Euclid DR1; Legacy Surveys DR10; AllWISE; 2MASS XSC; 6dFGS DR3; 2MRS; SGA-2020"
  usage_rules: "Public archival data; no proprietary data used."

known_check:
  date: "2026-12-15"
  sources:
    - "SIMBAD TAP (all cross-IDs/aliases and full bibliographic title keyword audit)"
    - "NED live ObjectLookup (primary names and 2MASX aliases)"
    - "VizieR 120\" cone searches across 11 tidal/peculiar catalogs: VII/170 (Arp-Madore), VII/74A (Arp), J/A+A/671/A141 (SSLS Martinez-Delgado+23), J/A+A/691/A196 (Miro-Carretero+24), J/MNRAS/498/2138 (MATLAS Bilek+20), J/A+A/662/A124 (Sola+22), J/ApJ/866/103, J/ApJ/765/28, J/A+A/614/A143, J/ApJ/857/144, J/MNRAS/527/9925"
    - "Malin & Carter (1983) elliptical shell catalog"
    - "Galaxy Zoo DESI (J/MNRAS/526/4768)"
    - "arXiv and Zenodo API searches across all primary aliases"
    - "Existing Skydex findings/ (exact ID and 180\" coordinate deduplication against upstream/main)"
  result: >-
    Zero prior tidal-shell, tidal-stream, umbrella, or peculiar-morphology publications or catalog
    entries for any of the 4 hosts across SIMBAD (0/54 combined references with tidal keywords),
    NED, all 11 VizieR tidal/peculiar catalogs, Malin & Carter (1983), arXiv, Zenodo, and Skydex
    findings/. In Galaxy Zoo DESI (J/MNRAS/526/4768), automated morphological classification assigns
    high non-merger probabilities across all 4 hosts (MNo = 0.59-0.74: LEDA 128640 dr8Id 57463_152
    MNo = 0.71, LEDA 135161 MNo = 0.74, FRL 1099 MNo = 0.59, LEDA 133161 MNo = 0.65; full vote
    fractions persisted in results.json), confirming that automated ML pipelines missed these
    low-surface-brightness shells and streams. Nearby cataloged sources [MDS99] F357-009 (68.4" NE
    of FRL 1099, detached blue dwarf outside the shell envelope) and LEDA 730933 (17.1" W of
    LEDA 133161 at PA = 268 deg, compact source opposite the eastern stream) are disclosed and
    masked/excluded from all measurements.

reported_to: "not yet"
---

## Evidence

- **Independent five-band, two-telescope confirmation:** Every one of the four early-type (`E`/`S0`) galaxies is independently detected in **ESA Euclid DR1** (`VIS`, `NIR_Y`, and `NIR_H`) and **DESI Legacy Imaging Surveys DR10** (`g`, `r`, and `z`) in the outer halo ($r_{\rm ell} \ge \max(2.2 R_e, 14^{\prime\prime})$, strictly excluding the host core). Across all four systems, WCS-aligned spatial cross-correlation after free-harmonic host subtraction yields **`r_VL(m024) = +0.920 to +0.978`**, **`r_VH(m024) = +0.918 to +0.978`**, and **`r_VY(m024) = +0.890 to +0.979`**, with consistent East-of-North position angles (`dPA(VIS, LS) = 9.6°–18.1°`).
- **Model-independent 180° odd-asymmetry & free-harmonic $m = 0, 2, 4$ verification:** To rule out fixed-ellipticity/PA twists, bars, and boxy/disky $m = 4$ butterfly artifacts, every image is analyzed with TWO independent methods:
  1. A **free radial $m = 0, 2, 4$ even-harmonic host model** ($a_0(r) + a_2(r)\cos 2\phi + b_2(r)\sin 2\phi + a_4(r)\cos 4\phi + b_4(r)\sin 4\phi$) capturing arbitrary smooth radial $q(r)$, $\mathrm{PA}(r)$ twists, and boxy/disky isophotes while masking raw `0.0`/NaN Euclid `NIR_H` core-saturation pixels (`278–1,034` pixels per galaxy) *before* sky subtraction and anchoring `NIR_H`/`NIR_Y` centroids to the unsaturated Euclid `VIS` nucleus via WCS.
  2. A **zero-free-parameter sub-pixel 180° odd-asymmetry map**, $I_{\rm odd}(x,y) = \tfrac{1}{2}[I(x,y) - I(2x_c - x, 2y_c - y)]$, in which *every* 180°-symmetric component ($q(r)$, $\mathrm{PA}(r)$, bars, outer rings, centered PSF wings, and all even harmonics $m = 2, 4, 6\dots$) cancels identically to zero. All four galaxies survive cleanly with **`r_VL(odd) = +0.942 to +0.980`**, **`r_VH(odd) = +0.883 to +0.979`**, and **`p99(odd SNR) = 10.2σ to 43.7σ`** (`10.4σ–43.8σ` at $r > 22^{\prime\prime}$).
- **Locked-geometry matched-aperture photometry & calibration sanity checks:** Legacy DR10 `g`, `r`, and `z` residuals lock their 2D angular host shape $(q(r), \mathrm{PA}(r), m=4)$ to the Legacy `r` fit and measure exact signed-mean fluxes over the *identical* WCS sky pixels as Euclid `VIS` and `NIR_H`, converted using exact native pixel areas (`0.10"/px` Euclid with per-tile FITS header `MAGZERO` = `24.5` VIS / `30.0` `NIR_H`; `0.262"/px` Legacy DR10 at `ZP = 22.5`). Smooth galaxy-body calibration checks ($r = 8^{\prime\prime}\text{–}14^{\prime\prime}$) verify $r - \mathrm{VIS} = +0.10\text{ to }+0.12\,\mathrm{mag}$, $g - r = 0.75\text{–}0.80\,\mathrm{mag}$, and $\mathrm{VIS} - H = 0.94\text{–}1.06\,\mathrm{mag}$ across all four hosts (zero pixel-scale offset; sub-pixel VIS–Legacy WCS offsets `0.067"–0.155"`). Galactic extinction uses $A_b = C_b \, E(B-V)_{\rm SFD}$ directly (`C_g = 3.214, C_r = 2.165, C_z = 1.211, C_VIS = 1.850, C_H = 0.450`, Schlafly & Finkbeiner 2011; no double-`0.86` scaling).
- **Resolution of two archival redshift conflicts (verified live via 6dFGS DR3, 2MRS, NED, 2MASS XSC, and Euclid DR1 PHZ):**
  - **`FRL 1099` (`PGC 011942`, `2MASX J03122875-3535165`):** Fairall (1988) listed `z = 0.01124 ± 0.00066` (retained on an offset NED entry), whereas two independent `Q = 4` 6dFGS DR3 spectra (`SpecID 17576`, `z = 0.05945`, `Rcor = 8.47`; `SpecID 20277`, `z = 0.05951`, `Rcor = 11.19` on `6dFGS g0312288-353517`), 2MRS, and NED `WISEA J031228.77-353517.0` firmly establish **`z = 0.059474`** ($D_L = 266.2\,\mathrm{Mpc}$, $D_A = 237.2\,\mathrm{Mpc}$, $1.150\,\mathrm{kpc}/^{\prime\prime}$ under flat $\Lambda$CDM $H_0 = 70, \Omega_m = 0.3, \Omega_\Lambda = 0.7$). Euclid DR1 PHZ (`dr1.phz_photo_z_wide`: `phz_median = 0.080`) and 2MASS XSC (`K_ext = 11.495 ± 0.068`) independently confirm this: at `z = 0.05947`, $M_{K_s} = -25.63$ (a luminous giant S0/elliptical hosting a `~59 kpc`-radius, `112.6 kpc`-span multi-shell system), whereas `z = 0.01124` would imply an unphysically faint $M_{K_s} = -21.94$ dwarf.
  - **`LEDA 133161` (`PGC 133161`, `2MASX J04393071-2918105`):** 6dFGS DR3 `SpecID 27323` (`z = 0.01855`) is explicitly quality-downgraded (`q_z = 3`, comment `"Def Gal + sta"` — foreground star contamination). 2MRS (Huchra et al. 2012, `2012ApJS..199...26H`), SGA-2020, and NED establish **`z = 0.034557 ± 0.000123`** ($D_L = 151.9\,\mathrm{Mpc}$, $D_A = 141.9\,\mathrm{Mpc}$, $0.688\,\mathrm{kpc}/^{\prime\prime}$), independently supported by Euclid DR1 PHZ (`phz_median = 0.050`) and 2MASS XSC (`K_ext = 11.442 ± 0.063` → $M_{K_s} = -24.47$, a normal massive $L^*$ S0 vs $-23.09$ at `0.01855`).
- **Controls, cirrus rejection, and blind rediscovery:** All four fields have low Galactic extinction ($E(B-V)_{\rm SFD} = 0.0207\text{–}0.0319$), flat AllWISE W3 `12 µm` diffuse cirrus RMS (`0.143–0.243 DN`), low IRAS `100 µm` intensity (`0.97–1.65 MJy/sr`), and `0` Gaia DR3 $G < 13$ stars within `3'`. The screening pipeline recovered 3/3 positive controls (`NGC 1549` in Euclid VIS + Legacy DR10 with `r_VL = +0.919`, `NGC 474`, `NGC 4651`), blindly rediscovered known tidal S0 `NGC 128` at Rank #2 (excluded from novel discoveries), and cleared `19/19` blank-sky Legacy DR10 negative controls (`score_median = 0.0`, `p95 = 5.84`, `max = 15.66`).

## Measured

| # | Host Galaxy (`PGC` / `SGA`) | Catalog RA, Dec (ICRS deg) | $z$ / $D_L$ (Mpc) / $M_{K_s}$ | Morph / Tile | $r_{\rm VL}$ (`m024` / `odd`) | $r_{\rm VH}$ (`m024` / `odd`) | `p99` Odd SNR | Matched $\mu_{\rm VIS}$ / $\mu_r$ / $\mu_H$ | $(g{-}r)_0$ / $(r{-}z)_0$ / $(\mathrm{VIS}{-}H)_0$ | Span / $r_{98}$ (kpc) | PA (E of N) / $E(B{-}V)_{\rm SFD}$ / W3 RMS |
|---:|---|---|---:|---|---|---|---:|---|---|---|---|
| 1 | **LEDA 128640** (`PGC 128640`, `SGA 986211`) | `49.462755, -55.858458` | `0.02752` / `120.3` / `-24.11` | `S0-a` / `102014335` | `+0.964` / `+0.980` | `+0.928` / `+0.932` | `25.5σ` | `26.79` / `27.09` / `25.96` | `0.65` / `0.51` / `0.79` | `101.1"` (`55.86 kpc`) / `53.3"` (`29.45 kpc`) | `310°` top (`336°` net) / `0.0245` / `0.186 DN` |
| 2 | **LEDA 135161** (`PGC 135161`, `SGA 863766`) | `68.056047, -19.242373` | `0.03052` / `133.8` / `-24.09` | `E` (`Sy2`) / `102056124` | `+0.927` / `+0.942` | `+0.918` / `+0.883` | `10.2σ` | `26.41` / `26.84` / `25.61` | `0.72` / `0.57` / `0.75` | `101.2"` (`61.81 kpc`) / `51.6"` (`31.52 kpc`) | `289°` WNW umbrella (`268°` net) / `0.0319` / `0.172 DN` |
| 3 | **FRL 1099** (`PGC 011942`, `SGA 511813`) | `48.119890, -35.588092` | `0.05947` / `266.2` / `-25.63` | `S0` / `102034962` | `+0.920` / `+0.972` | `+0.958` / `+0.967` | `19.9σ` | `26.43` / `27.16` / `25.64` | `0.66` / `0.56` / `0.76` | `97.9"` (`112.56 kpc`) / `51.0"` (`58.64 kpc`) | `48°` NE + `210°` SSW (`50°` net) / `0.0207` / `0.143 DN` |
| 4 | **LEDA 133161** (`PGC 133161`, `SGA 229921`) | `69.877929, -29.302890` | `0.03456` / `151.9` / `-24.47` | `S0` / `102042314` | `+0.978` / `+0.980` | `+0.978` / `+0.979` | `43.7σ` | `26.27` / `26.54` / `25.43` | `0.66` / `0.45` / `0.80` | `103.6"` (`71.29 kpc`) / `51.4"` (`35.37 kpc`) | `325°` top (`321°` net; W fan + E hook `~90°`) / `0.0292` / `0.243 DN` |

- **Coordinate convention:** Table coordinates are catalog ICRS positions (`catalog_ra_deg, catalog_dec_deg`); both `catalog.csv` and `results.json` additionally report the sub-arcsecond flux-weighted Euclid VIS nucleus centroids (`vis_centroid_ra_deg, vis_centroid_dec_deg`, offset `< 0.5"` from catalog coordinates). Physical extents (`union_span_kpc`, `r98_feat_kpc`) and $M_{K_s}$ are computed from unrounded flat-$\Lambda$CDM scale factors and distance moduli.

- **Search funnel:** `28,889` SIMBAD nearby galaxies queried → `19,071` high-latitude ($|b| > 30^\circ$) clean morphologies → `1,015` inside edge-safe Euclid DR1 tiles → `5` excluded within `180"` of existing Skydex entries and `125` excluded within `120"` of published VizieR tidal/peculiar catalogs → `885` clean surviving pool → `85` top-priority southern early-type (`E`/`S0`) hosts screened in Legacy DR10 and visually inspected on contact sheets → `20` visually shortlisted for the live prior-claim gate → `15` verified in Euclid DR1 `VIS`/`NIR_Y`/`NIR_H` and cirrus/star kill tests → `2` killed by Euclid VIS as butterfly impostors, `7` capped at Silver, `2` additional initial finalists removed during independent forensic audit (see `## Left out`), leaving **`4` ironclad Gold early-type tidal shell/stream discoveries**.
- **Position-angle & masking disclosures:** All position angles follow the standard astronomical East-of-North convention ($\mathrm{PA} = \mathrm{atan2}(-\Delta x, \Delta y) \bmod 360^\circ$ on North-up, East-left WCS where $\mathrm{CD}_{1,1} < 0, \mathrm{CD}_{2,2} > 0$). In `LEDA 128640`, a `VIS ~ 17.0` foreground star `20.0"` W of the nucleus is masked with a `6.8"` circular aperture and excluded from all correlations and photometry. In `FRL 1099`, the blue dwarf `[MDS99] F357-009` lies `68.4"` NE outside the shell envelope and is excluded from the `r <= 52"` detection annulus. In `LEDA 133161`, the compact cataloged source `LEDA 730933` (`WISEA J043929.46-291812.5`) sits `17.1"` W (`PA = 268°`, opposite the eastern stream) and is masked.

## Inferred

- **Dry/intermediate minor-merger origin:** Across all four early-type hosts, both the locked-geometry residual colors ($(g-r)_0 = 0.65\text{–}0.72$, $(r-z)_0 = 0.45\text{–}0.57$, $(\mathrm{VIS}-H)_0 = 0.75\text{–}0.80$) and total-light aperture colors ($(g-r)_{\mathrm{tot},0} = 0.69\text{–}0.75$) match old, gas-poor stellar populations with no blue star-forming knots or H II regions, ruling out late-type spiral arms or Galactic cirrus and pointing to dry or intermediate minor mergers accreting low-to-moderate-mass satellites.
- **LEDA 128640 (`55.9 kpc` 360° concentric shell):** The sharp-edged 360° outer caustic at $r \approx 43^{\prime\prime}\text{–}53^{\prime\prime}$ ($24\text{–}29\,\mathrm{kpc}$ radius) with nested inner ripples and strong NW/NE/SW azimuthal asymmetry (`p99 odd SNR = 25.5σ`) is characteristic of a low-angular-momentum (near-radial) minor merger viewed nearly face-on to the shell envelope.
- **LEDA 135161 (`61.8 kpc` western umbrella + interleaved shells in a Seyfert 2 elliptical):** The razor-sharp WNW umbrella arc (`PA = 289°`, $r \approx 43^{\prime\prime}\text{–}52^{\prime\prime}$, `~31 kpc` radius) paired with an inner eastern shell and detached southern shell around a pure `E` Seyfert 2 host suggests a phase-wrapped minor merger potentially linked to nuclear fueling.
- **FRL 1099 (`112.6 kpc` giant interleaved multi-shell envelope):** At its verified spectroscopic redshift `z = 0.059474` ($M_{K_s} = -25.63$), FRL 1099's three interleaved shells (NE `PA = 48°`, W/NW heart edge, and SSW/SE `PA = 210°`, extending to $r_{98} = 58.6\,\mathrm{kpc}$) rank among the physically largest uncatalogued shell envelopes in Euclid DR1.
- **LEDA 133161 (`71.3 kpc` eastern curved hook-loop + western counter-fan):** The sweeping curved eastern stellar stream looping back toward the `S0` host (`p99 odd SNR = 43.7σ`) paired with a diffuse western fan indicates a higher-angular-momentum (grazing/oblique) satellite disruption compared to the radial shell systems.
- All physical scales assume flat $\Lambda$CDM ($H_0 = 70\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$, $\Omega_m = 0.3$, $\Omega_\Lambda = 0.7$) at the host spectroscopic redshifts; no independent spectroscopic redshifts exist for the faint tidal debris itself.

## Confidence

- **High confidence across all 4 Gold systems:** Every system is independently confirmed across five filters on two separate telescopes (space-based Euclid DR1 `VIS`/`NIR_Y`/`NIR_H` and ground-based DECam Legacy DR10 `g`/`r`/`z`), survives both free-harmonic $m = 0, 2, 4$ host subtraction (`r_VL = +0.920 to +0.978`, `r_VH = +0.918 to +0.978`) and zero-free-parameter 180° odd-asymmetry verification (`r_VL(odd) = +0.942 to +0.980`, `p99 = 10.2σ–43.7σ`), exhibits clean Galactic foregrounds (`E(B-V)_SFD <= 0.0319`, `W3 RMS <= 0.243 DN`), and shows `0` prior tidal-feature claims across 11 specialized catalogs and SIMBAD/NED/arXiv/Zenodo.
- This confidence rating is a judgment call grounded in dual-instrument cross-correlation, blank-sky negative controls (`19/19` cleared), positive-control recovery (`3/3` + blind `NGC 128` rediscovery), and independent adversarial code/pixel auditing.

## Left out

- **Two initial Gold finalists were removed after independent forensic auditing** (retained in `results.json` under `vetted_exclusions` for full transparency, excluded from the 4-galaxy discovery sample):
  - **`LEDA 135176` (`Sy1`, `S0/a`, `z = 0.0310`) — KILLED as a modeling artifact:** Bright Seyfert 1 AGN core (`WISE W3` nuclear peak) biased initial circular-annulus host fitting toward `q = 0.964`, turning an inclined barred/spiral-armed disk into a spurious bipolar butterfly residual; outer $r > 22^{\prime\prime}$ contours are smooth elliptical isophotes with no coherent Euclid VIS shell.
  - **`LEDA 130406` (`AX J0440.0-4534`, Georgantopoulos et al. 2006; `E`, `Sy2`, `z = 0.03902`) — DEMOTED to Silver:** Initial fixed-PA fit suffered a `70°` PA error that fabricated a non-existent southern counter-fan; furthermore, both Euclid `NIR_H` and `NIR_Y` cutouts contain `100%` zeros (`57,600/57,600` pixels). The remaining faint amorphous northern bridge toward `z`-less neighbor `LEDA 525511` (`60.3"` N) lacks sharp shell/stream caustics.
- **Seven Silver-tier systems** (`ESO 252-6`, `LEDA 131122`, `LEDA 130223`, `MCG-05-12-002`, and three additional lower-S/N or pair-bridge candidates) and **two Euclid-killed butterfly impostors** from the `15`-galaxy Euclid verification batch are excluded from this Gold batch.
- Only the top `85` southern early-type hosts out of the `885`-galaxy clean Euclid DR1 pool were screened in Legacy DR10; the remaining `800` hosts have not yet been audited.

## Open questions

- **Deep IFU or long-slit spectroscopy (MUSE / GMOS / RSS)** targeting the bright caustics of `LEDA 128640`, `LEDA 135161`, `FRL 1099`, and `LEDA 133161` to measure shell/stream radial velocities, confirm physical association with the hosts, and derive stellar metallicities and merger ages.
- **HI 21 cm observations (MeerKAT / ASKAP WALLABY)** to test whether the red stellar streams and shells are completely gas-poor (dry minor mergers) or retain displaced neutral-gas counterparts, especially around the Seyfert 2 elliptical `LEDA 135161`.
- **Full native `0.1"/px` Euclid VIS + NISP multi-band decomposition** to measure shell radial sharpness, globular-cluster overdensities along the streams, and subtle shell-to-host color gradients (`VIS - Y - J - H`) free of ground-based PSF mismatch.

## Reproduce

- **Self-contained verification (no downloads, Python 3 standard library only):**
  ```bash
  python3 -I findings/code/euclid-dr1-four-etg-tidal-shells/verify.py
  ```
  Independently recomputes from `residual_bundle.json` (and asserts full column-by-column parity across `catalog.csv`, `results.json`, and `residual_bundle.json`): flat $\Lambda$CDM distances, $M_{K_s}$, and physical kpc extents at the resolved redshifts (unrounded intermediate cosmology), cross-instrument correlations `r_VL(m024)`, `r_VL(odd)`, `r_VH(m024)`, and `r_VH(odd)`, matched-aperture `mu_VIS`, `mu_r`, `mu_g`, `mu_z`, and `mu_H` using exact native pixel scales (`0.10"/px` Euclid, `0.262"/px` Legacy DR10), extinction-corrected colors `(g-r)_0`, `(r-z)_0`, and `(VIS-H)_0` using $E(B-V)_{\rm SFD}$ directly, and East-of-North position angles (`PA_matched`, `PA_vis_union`, and `PA_top_comp`).
- **Archival reproduction from raw FITS:** All raw inputs are public ESA Euclid DR1 MER mosaics (`TILE102014335`, `TILE102056124`, `TILE102034962`, `TILE102042314`), DESI Legacy Survey DR10 `grz` cutouts, AllWISE W3 maps, IRSA Dust / 2MASS XSC, 6dFGS DR3, 2MRS, SGA-2020, SIMBAD, and NED listed under `reproduce.data_inputs`.

## Corrections

- 2026-12-15: initial submission to Skydex featuring the four independently audited Gold early-type Euclid DR1 × Legacy DR10 tidal shell/stream discoveries (`LEDA 128640`, `LEDA 135161`, `FRL 1099`, `LEDA 133161`) with resolved spectroscopic redshifts (`FRL 1099` `z = 0.059474`, `LEDA 133161` `z = 0.034557`), free-harmonic `m = 0, 2, 4` and sub-pixel 180° odd-asymmetry verification, matched-aperture photometry, and raw-zero `NIR_H` masking.
