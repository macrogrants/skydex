# Pre-Registered Search Rules — `bh_agn_offset` (Frozen Before Unblinding)

- **Frozen timestamp (UTC)**: `2026-12-12T12:18:00Z`
- **Workspace**: `agy/bh_agn_offset/` (`code/`, `work/`, `skydex/`)
- **Author / Wave**: Subagent 2 (`bh_agn_offset`), `agy` discovery wave

---

## 1. Scientific Scope & Novelty Separation

This search conducts an original two-channel investigation of supermassive black hole (SMBH) phenomena in public Nancy Grace Roman Space Telescope Wide Field Instrument (WFI) commissioning data (`stpubdata/roman/public/`, 2026-12-09 release):

1. **Channel A — Sub-Arcsecond Spatially Offset / Recoiling / Wandering Active SMBHs & Dual Sub-Arcsecond Galactic Nuclei ($0.10''\text{--}1.50''$)**:
   - **Fields searched**: High-latitude Roman extragalactic imaging fields with in-focus WFI coverage:
     `1049` (COSMOS), `1062` (EDFS/HLTDS), `1084+1036` (PFAC), `1009`, `1093+1052`, `1023`, `1028`, `1042` (EDF-N), `1043`, `1061` (Abell 3128), `1089` (NGC 1433 / background extragalactic field).
   - **Separation from prior searches**:
     - `qsopair` (`roman-commissioning-close-quasar-pair-search-null`, PR 618) searched only for binary unobscured point-source quasars ($0.27''\text{--}5.0''$) requiring *both* components to have blue quasar colours agreeing within $0.5$ mag and *both* to carry independent AGN labels, restricted to $|b| \ge 30^\circ$. It explicitly excluded dual nuclei where one component is a stellar galaxy bulge or obscured nucleus (rejecting even CID-42 on colour difference) and did not test AGN-to-host-isophote astrometric offsets.
     - `muse_lensedqso` (`roman-lensed-quasar-image-search-limits`) searched only for wide opposite blue point-source pairs ($0.5''\text{--}3.0''$, opening angle $\ge 140^\circ$) straddling red elliptical deflectors in 3 fields.
     - `muse_mergers` (`roman-commissioning-merging-galaxy-candidates`) visually inspected only the top-20 catalog morphology outliers in 3 fields without AGN selection, Gaia DR4 astrometric tie, or 2D PSF+Sérsic decomposition.

2. **Channel B — Unsearched Long-Baseline Multi-Epoch Nuclear SMBH / Blazar Outbursts**:
   - **Programs searched** (none searched by `tde`, PR 612, which covered only `1020`, `1049`, `1062`, `1084`):
     - `1028`: $84.6$ d baseline (`2026-09-15` to `2026-12-08`), F129 & F146, 156 in-focus `WFI_IMAGE` exposures;
     - `1043`: $77.2$ d baseline (`2026-09-20` to `2026-12-06`), all 8 WFI filters (F062–F213), 719 in-focus `WFI_IMAGE` exposures (`1043_42467` at RA `294.79814`, Dec `+46.38084` treated strictly as a **blind positive control** and excluded from new-discovery claims);
     - `1013 + 1016`: $30.8$ d baseline (`2026-11-01` to `2026-12-01`), F158 direct imaging;
     - `1031 + 1035 + 1036 + 1037` (coupled with `1084` F158 reference epoch): $84.0$ d baseline (`2026-09-14` to `2026-12-07`) in the PFAC extragalactic field using strictly in-focus (`ma == IM_135_8`) L2 exposures from `1031/1035/1036/1037` that have no public L3/L4 catalogues and extend PFAC time-domain coverage 17–20 days prior to `1084`.

---

## 2. Multi-Wavelength Active SMBH Parent Selection

Active black hole parents inside the Roman WFI footprints above are compiled from live/cached public multi-wavelength archives (deduplicated within $1.5''$ while retaining per-survey sub-arcsecond coordinates):
1. **Gaia DR4** (`https://gea.esac.esa.int/tap-server/tap/sync`):
   - `gaiadr4.qso_candidates` (`classprob_dsc_combmod_quasar >= 0.50` OR `gaia_crf_source = 'true'` OR `vari_agn_membership_score >= 0.50`),
   - `gaiadr4.vari_agn` (variability-selected AGN),
   - `gaiadr4.gaia_crf4` (Celestial Reference Frame 4 extragalactic AGN).
2. **Radio AGN**:
   - CIRADA VLASS 3 GHz (`J/ApJS/255/30/comp`),
   - VLA FIRST 1.4 GHz (`VIII/92/first14`),
   - LOFAR LoTSS DR2 144 MHz (`lotss_dr2.main_sources` via ASTRON VO TAP),
   - ASKAP RACS-low 888 MHz & RACS-mid 1.37 GHz (`AS110.racs_dr1_sources_galacticcut_v2021_08_v02`, `AS110.racs_mid_sources_v01` via CASDA TAP).
3. **X-ray AGN**:
   - Chandra Source Catalog CSC 2.1 (`IX/70/csc21mas`) + COSMOS Chandra Legacy (`J/ApJ/819/62/table5`),
   - XMM-Newton 4XMM (`IX/69/xmm4d13s`),
   - eROSITA-DE eRASS1 (`J/A+A/682/A34/erass1-m`).
4. **Optical / Mid-IR Spectroscopic & Photometric QSO/AGN Catalogs**:
   - Milliquas v8 (`VII/294/catalog`), Roma-BZCAT v5 (`VII/274/bzcat5`), Quaia (`J/ApJ/964/69/quaiag200`),
   - DESI DR1 spectroscopic QSOs/AGN (`desi_dr1.zpix`, `zwarn = 0`, `spectype = 'QSO'` or AGN subtype),
   - SDSS DR18 / DR16Q spectroscopic QSOs/AGN (`VII/289/dr16q` & SkyServer DR18),
   - WISE R90 high-purity mid-IR AGN (`J/ApJS/234/23/r90cat`).

---

## 3. Pre-Registered Selection Cuts — Channel A (`0.10"`–`1.50"`)

### A0. Local Roman-to-Gaia DR4 Astrometric Registration & Host Eligibility
- **A0.1 Local Gaia DR4 tie**: For every Roman L3 sky-cell or L2 detector frame analysed, match isolated unsaturated Gaia DR4 stars ($16.0 \le G \le 20.8$, $\text{RUWE} < 1.4$, proper-motion propagated to epoch `2026.82` using Gaia DR4 `pmra, pmdec`) within $0.40''$ of Roman sources ($\text{S/N} \ge 25$). Fit local affine (if $N_{\rm tie} \ge 8$) or translation ($4 \le N_{\rm tie} < 8$) offset; reject frames with $N_{\rm tie} < 4$ or robust 2D tie scatter $\sigma_{\rm tie} = 1.4826\,\text{MAD}(\Delta r) > 0.035''$ for astrometric-offset claims.
- **A0.2 Foreground Galactic star veto**: Any compact core matched within $0.25''$ to a Gaia DR4 source with parallax significance $\varpi/\sigma_\varpi \ge 4.0$ OR proper-motion significance $\mu/\sigma_\mu \ge 4.0$ is rejected as a foreground Galactic star.
- **A0.3 Resolved host galaxy requirement**: In the deepest clean NIR band ($\lambda \ge 1.29\,\mu\text{m}$: F158, F184, F213, F146, or F129), total $r = 0.8''$ aperture $\text{S/N} \ge 20$, $\text{AB} \le 23.5$ mag, no saturated/bad core pixels within $0.25''$, and resolved outer host envelope ($0.30'' < r < 1.10''$ annular flux exceeds pure CRDS ePSF wing expectation by $\ge 8\sigma$ with outer host flux fraction $f_{\rm outer} \ge 0.20$).

### A1. Dual Sub-Arcsecond Galactic Nuclei ($0.11'' \le \Delta\theta \le 1.20''$)
On $65 \times 65$ px ($3.58'' \times 3.58''$) L3/L2 stamps using the local CRDS 4x-oversampled ePSF + 2D elliptical Sérsic/exponential host decomposition:
- **A1.1 Separation & contrast**: Two fitted compact cores separated by $0.11'' \le \Delta\theta \le 1.20''$ with flux ratio $f_2/f_1 \ge 0.08$ and secondary core $\text{S/N}_2 \ge 10$ in the primary NIR band.
- **A1.2 2D decomposition improvement**: Dual-core + host model ($\mathcal{M}_2$) improves over single-core + host model ($\mathcal{M}_1$) by $\Delta\chi^2 = \chi^2_1 - \chi^2_2 \ge 80$ AND fractional variance reduction $(\chi^2_1 - \chi^2_2)/\chi^2_1 \ge 0.20$ inside $r \le 1.3''$.
- **A1.3 Multi-exposure & multi-filter repeatability**: Independently recovered in $\ge 2$ exposures (and $\ge 2$ filters where multi-filter imaging exists) with $\Delta\theta$ consistent within $0.04''$ and PA within $12^\circ$.
- **A1.4 Star-forming clump / dust-lane / foreground-star veto**:
  - Secondary core must be compact (intrinsic half-light radius $r_{1/2} \le 0.16''$, $\le 3$ px);
  - Distinct local peak or inflection in the 1D inter-nuclear profile persists at $\lambda \ge 1.5\,\mu\text{m}$ (F158/F184/F213), excluding optical dust-lane bisections;
  - Secondary core passes A0.2 (no Gaia DR4 star parallax/PM) and either carries independent AGN evidence or has red stellar-bulge / QSO-consistent multi-band colour (not an isolated blue off-nuclear H II spiral-arm knot).
- **A1.5 Persistence check**: `agy/common/latent_check_agy.py` returns clean (`PASS_CLEAN` or non-latent across distinct dither/roll exposures).
- **A1.6 Novelty**: Zero match to previously claimed Skydex mergers/lenses or literature dual AGN (known literature dual/recoiling system **CID-42** in P1049 is tracked strictly as a **blind positive control**).

### A2. Astrometrically Offset / Recoiling / Wandering Active SMBHs ($0.12'' \le \Delta r_{\rm AGN-host} \le 1.50''$)
- **A2.1 High-accuracy AGN pin**:
  - *Tier-1 (Gaia DR4 optical AGN)*: `gaiadr4.qso_candidates`, `vari_agn`, or `gaia_crf4` source with $\sigma_{\rm Gaia} \le 0.025''$, $\varpi/\sigma_\varpi < 3$, $\mu/\sigma_\mu < 3$, and a confirmed compact Roman peak within $0.08''$ of the Gaia DR4 coordinate (preventing Gaia pseudo-offsets from pure clumpy galaxies lacking a point core), seeking $0.12'' \le \Delta r_{\rm AGN-host} \le 1.50''$.
  - *Tier-2 (VLASS 3 GHz / Chandra CSC 2.1 core)*: Clean compact VLASS core (`QualFlag == 0`, $\text{S/N} \ge 8$, $\text{DCMaj} < 1.5''$, $\sigma_{\rm pos} \le 0.20''$) or Chandra CSC 2.1 point source ($r_0 \le 0.6''$, $\sigma_{\rm pos} \le 0.25''$), seeking $0.45'' \le \Delta r_{\rm AGN-host} \le 1.50''$.
- **A2.2 Offset significance**: Core-masked outer host NIR stellar isophotal centroid ($0.35'' \le r \le 1.40''$, neighbor-clipped) offset from the local-Gaia-tied AGN position by:
  $$S_{\rm off} = \frac{\Delta r_{\rm AGN-host}}{\sqrt{\sigma_{\rm AGN}^2 + \sigma_{\rm tie}^2 + \sigma_{\rm host}^2}} \ge 5.0$$
  where $\sigma_{\rm host}$ combines bootstrap pixel noise and inner-vs-outer annular centroid drift ($0.35''\text{--}0.80''$ vs $0.60''\text{--}1.40''$).
- **A2.3 Outer-isophote symmetry & wavelength invariance**: Inner ($0.35''\text{--}0.80''$) and outer ($0.60''\text{--}1.40''$) core-masked host centroids agree within $\le 0.35\,\Delta r_{\rm AGN-host}$ (ruling out outer tidal tails or unmasked companions pulling the outer centroid), and $\Delta r_{\rm AGN-host}$ agrees within $25\%$ across $\ge 2$ NIR bands where available.
- **A2.4 Repeatability & persistence**: Confirmed across $\ge 2$ exposures and clean in `latent_check_agy.py`.

---

## 4. Pre-Registered Selection Cuts — Channel B (Long-Baseline Multi-Epoch Nuclear Outbursts)

Searched across `1028` (84.6 d), `1043` (77.2 d), `1013+1016` (30.8 d), and `1031+1035+1036+1037` (+ `1084` F158, 84.0 d):
- **B.1 Eligibility**: Multi-wavelength AGN parents and compact/resolved galaxy nuclei ($17.0 \le \text{AB} \le 24.0$) observed in $\ge 3$ in-focus exposures spanning $\ge 15$ days ($\ge 2$ dates separated by $\ge 20$ d for `1013+1016`), differentially calibrated per detector-exposure against non-variable field stars in a fixed $r = 0.38''$ (`aper04` / 7.0 px) nuclear aperture.
- **B.2 Outburst amplitude**: Peak-to-trough nuclear magnitude change $|\Delta m_{\rm nuc}| \ge 0.25$ mag in at least one filter.
- **B.3 Statistical significance**: $|\Delta m_{\rm nuc}| / \sqrt{\sigma_{\rm phot,high}^2 + \sigma_{\rm phot,low}^2 + 2\sigma_{\rm sys}(m)^2} \ge 6.0$, where $\sigma_{\rm sys}(m)$ is the empirical per-magnitude inter-epoch scatter floor of quiet field objects.
- **B.4 Multi-exposure / multi-filter confirmation**: Supported by $\ge 2$ exposures (or $\ge 2$ simultaneous filters) in both high and low states (where $\ge 2$ exposures/visit exist), with intra-visit RMS $< 0.30\,|\Delta m_{\rm nuc}|$.
- **B.5 Foreground variable-star veto**: Exclude Galactic stars (Gaia DR4 $\varpi/\sigma_\varpi \ge 3$ or $\mu/\sigma_\mu \ge 3$, catalogued VSX/ASAS-SN/Gaia variable stars, or unresolved stellar locus sources with $W1-W2 < 0.2$ and zero host extension unless independently confirmed as QSO/AGN/radio/X-ray source).
- **B.6 Pixel difference-image & persistence verification**: Direct L2 high/low/difference pixel stamps verify a clean nuclear point-source residual free of saturation, bad-pixel jumps, trails, or predecessor-exposure persistence (`latent_check_agy.py` = `PASS_CLEAN`).
- **B.7 Known-object separation**: Hendrik's `1043_42467` (`roman-wfi-blazar-1043-hendrik`) and any TNS/Skydex previously reported transients are evaluated blindly as positive controls and excluded from novel candidate claims.

---

## 5. Required Controls, Injections & Cross-Validation

1. **Gaia DR4 isolated single-star control**: Quantify Roman-to-Gaia DR4 tie accuracy $\sigma_{\rm tie}$ per field and measure false-positive rates of A1 (dual-core) and A2 (offset) on genuine single stars.
2. **Shifted-coordinate & azimuthally-mirrored galaxy controls**: Quantify chance star/galaxy superposition rate ($0.11''\text{--}1.50''$) around displaced AGN positions ($\pm 30'', \pm 45''$) and non-AGN galaxies.
3. **Epoch-scrambled & quiet-object controls**: Permute epoch timestamps per source in Channel B (`1028`, `1043`, `1013+1016`, `1031+1035+1037`) and report real vs scrambled survivor counts at every cut.
4. **Synthetic pixel injections**: Inject synthetic dual nuclei and offset AGN point cores ($0.08''\text{--}1.50''$, flux ratios $0.05\text{--}1.0$) into real Roman galaxy stamps with CRDS ePSFs, and synthetic nuclear flares ($\Delta m = 0.15\text{--}1.0$ mag) into Channel B light curves.
5. **56-source cross-validation**: Run `agy/common/crossval_registry.py`, `agy/common/skydex_agy.py`, and `agy/common/latent_check_agy.py` on every surviving candidate.

---

## Amendments Log

- **Amendment A1 (`2026-12-12T13:21:00Z` — recorded after aggregate Channel B scrambled-control diagnostic, BEFORE inspecting any Channel B candidate coordinates, tables, or cutouts)**:
  - *Reason*: In the first aggregate Channel B cut-flow printout, `P1043` ($b = +11.9^\circ$) yielded `3,781` real B5 rows against `7,034` and `7,146` in the two epoch-scrambled controls, and `P1028` yielded `51` real against `45` and `34` scrambled. Aggregate diagnosis showed two purely instrumental causes: (1) `aper08_flux / psf_flux >= 1.18` in the crowded $b = +12^\circ$ `P1043` field admitted tens of thousands of blended Galactic stars whose $r = 0.8''$ aperture included neighbor-star light (while Gaia DR4 star queries capped at `TOP 25000` brightest stars missed $G > 18$ stars in `P1043`); and (2) grouping `aper04` detections across changes in WFI detector / roll angle introduced step-function aperture-deblending offsets. Furthermore, in `P1013+1016` (1 exposure per date across 2 dates), permuting two single-exposure dates is an identity operation on $|\Delta m|$.
  - *Rule refinement*:
    1. In Channel B.1, non-catalogued galaxy-nucleus eligibility requires `is_extended` (`ext_frac >= 0.75`) with no distinct secondary L4 blend neighbor in $0.40'' < r < 1.30''$ (all catalogued multi-wavelength AGN parents remain eligible regardless of morphology).
    2. In Channel B.4, variability amplitude ($|\Delta m| \ge 0.25$ mag, $\text{SNR} \ge 6.0$, `n_exp >= 2` per high/low visit) must be established **within a consistent WFI detector (`det`) series** so cross-detector/roll aperture steps cannot masquerade as flares; in `P1043` (where all 8 filters are observed simultaneously per visit), `F087` and `F158` must show simultaneous co-directional brightening/fading ($\ge 0.18$ mag, $\ge 4.5\sigma$ in the second band) on the same visit date (`|\Delta\text{MJD}| < 0.25$ d).
    3. In `P1013+1016` (single-exposure visits), clean `psf_flags == 0` is required to reject single-frame cosmic-ray core hits, and a matched-magnitude Gaussian-noise control supplements the epoch-permutation control.

- **Amendment A2 (`2026-12-13T01:11:00Z` — recorded after aggregate Channel A cut-flow diagnostic, BEFORE inspecting any Channel A2 candidate coordinates, tables, or cutouts)**:
  - *Reason*: In the first aggregate Channel A cut-flow summary, `125` `real_agn` and `15` `ctrl_matched_nonagn_gal` objects passed `A2.1b` ($0.12'' \le \Delta r_{\rm AGN-host} \le 1.50''$), yet `0 / 125` and `0 / 15` passed `A2.2` ($S_{\rm off} \ge 5.0$), including blind positive control `CID-42` (`off_pin_host = 0.3073'', 0.3160'', 0.3151''` across three independent F158 exposures — empirical scatter `4.7 mas` — yet `err_host_arcsec = 0.69''`). Aggregate inspection of `err_host_arcsec` across all `9,879` resolved hosts revealed `median(err_host_arcsec) = 0.705''` (`40x` larger than the empirical multi-exposure offset repeatability median of `0.0176''` across `2,802` multi-exposure hosts). Mathematical inspection of `measure_outer_host_centroid` in `roman_pixlib.py` identified an implementation bug in the quadrant-asymmetry error term (`q_rms`): dropping a single quadrant (`ang in [lo, lo + pi/2)`) breaks inversion symmetry and deterministically shifts the centroid of a noiseless symmetric circular annulus of radius $\bar{r}$ by $\frac{4\sqrt{2}}{9\pi}\bar{r} \approx 0.20\,\bar{r}$ (`~0.70''` after $\sqrt{3}$ jackknife scaling).
  - *Fix*: Replace the non-centrosymmetric 3-quadrant drop in `measure_outer_host_centroid` with **inversion-symmetric opposite-sector halves** ($\cos[2(\theta - \phi)] \ge 0$ vs $< 0$ for $\phi \in \{0, \pi/4\}$, $\sigma_{\rm asym} = \frac{1}{2}\max_\phi \|C_+(\phi) - C_-(\phi)\|$), which has zero geometric bias on any symmetric elliptical galaxy of arbitrary axis ratio and PA while capturing true lopsided asymmetry (tidal arms, dust lanes, or unmasked neighbors), and re-evaluate Stage 3 A2 cut-flow and A2 synthetic injections identically on real AGN and controls.
