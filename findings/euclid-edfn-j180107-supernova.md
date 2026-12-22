---
id: euclid-edfn-j180107-supernova
name: EUCL J180107.92+662302.9
short_description: "Off-nuclear supernova candidate in an edge-on spiral (z ≈ 0.4-0.65) caught rising, peaking, and fading"
claim: "EUCL J180107.92+662302.9 (host Euclid DR1 2702829879663841334, z_phz ≈ 0.42-0.64) is an uncatalogued off-nuclear supernova candidate in Euclid Deep Field North caught across 9 flag-free visits (280 days): quiet on 2024-06-14 (VIS PSF 24.750 ± 0.028), rising +1.15 mag in 8 days to 2024-06-22, peaking on 2024-07-18 at VIS PSF 23.150 ± 0.011 (+1.630 mag / 4.5x above the 24.780 post-SN floor; +0.872 mag in 2-FWHM), decaying smoothly through August 2024, and settling onto a 4-visit flat host floor through March 2025—accompanied by a reversible 46.3 mas NE centroid shift and ellipticity dip (0.632 -> 0.532 -> 0.595) while the 1.42\" NE companion's PSF flux remains flat."
claim_type: new discovery
kind: extragalactic-supernova-candidate
moving: false
discoverer: "Pedro (@pedrosansons), with Antigravity (AI agent)"
discovered_date: "2026-12-21"
viewer: data-plot
coords:
  ra_deg: 270.28298798
  dec_deg: 66.38413344
identifiers:
  - "EUCL J180107.92+662302.9"
  - "Euclid DR1 2702829879663841334"
images:
  cutout: findings/assets/euclid-edfn-j180107-supernova/euclid_vis.webp
  cutout_label: "ESA Euclid Q1 VIS · 0.1\"/px edge-on spiral host (21.6\" FoV, N up E left)"
  fov_arcsec: 21.6
  scale_label: '5" (~28 kpc at z = 0.42)'
summary_rows:
  - label: VIS PSF rise → peak → floor
    value: "24.75 → 23.15 → 24.78"
    dim: "+1.630 mag (4.5x) peak on 2024-07-18; +1.15 mag in 8 d"
  - label: multi-band peak brightening
    value: "VIS +0.87 · Y +0.45 · J +0.18 · H +0.09"
    dim: "blue optical SN SED in red edge-on spiral (2-FWHM)"
  - label: host photo-z & peak M
    value: "z ≈ 0.42 (sys 0.40-0.65)"
    dim: "deep_survey 0.42 (mode2 0.53); M_rest ≈ -18.0 to -19.5"
  - label: reversible centroid & ell
    value: "46.3 mas NE · ell 0.63 → 0.53 → 0.60"
    dim: "+38.4 mas E, +25.9 mas N at peak (~450 pc off-center)"
  - label: 1.42" NE companion PSF
    value: "0.10-0.17 uJy (flat)"
    dim: "confirms explosion is in the spiral host, not companion"
  - label: 61-neighbor control (< 120")
    value: "Jul 18 med |Δ| = 0.022 mag"
    dim: "max 0.117 mag across 61 local 9-visit sources"
viewer_data:
  plot:
    mode: timeseries
    x_label: "MJD (2024-06-14 to 2025-03-22; 9 flag-free Euclid visits)"
    y_label: "AB Magnitude"
    invert_y: true
    series:
      - label: "Euclid VIS PSF (point-source flux, Δ = +1.63 mag)"
        color: "#38bdf8"
        points:
          - [60476.113, 24.750, 0.028]
          - [60483.755, 23.600, 0.027]
          - [60509.902, 23.150, 0.011]
          - [60526.674, 23.738, 0.016]
          - [60544.202, 24.167, 0.024]
          - [60643.242, 24.673, 0.031]
          - [60674.337, 25.020, 0.030]
          - [60707.152, 24.764, 0.029]
          - [60756.284, 24.796, 0.027]
      - label: "Euclid VIS 2-FWHM (host+SN, Δ = +0.87 mag)"
        color: "#a78bfa"
        points:
          - [60476.113, 23.570, 0.038]
          - [60483.755, 23.117, 0.037]
          - [60509.902, 22.777, 0.017]
          - [60526.674, 23.211, 0.025]
          - [60544.202, 23.337, 0.030]
          - [60643.242, 23.626, 0.043]
          - [60674.337, 23.619, 0.037]
          - [60707.152, 23.672, 0.039]
          - [60756.284, 23.679, 0.037]
      - label: "Euclid NISP Y (2-FWHM, Δ = +0.45 mag)"
        color: "#22c55e"
        points:
          - [60476.113, 22.874, 0.078]
          - [60483.755, 22.691, 0.075]
          - [60509.902, 22.519, 0.064]
          - [60526.674, 22.602, 0.057]
          - [60544.202, 22.599, 0.072]
          - [60643.242, 22.975, 0.088]
          - [60674.337, 23.011, 0.083]
          - [60707.152, 22.961, 0.098]
          - [60756.284, 22.932, 0.093]
      - label: "Euclid NISP H (2-FWHM, Δ = +0.09 mag)"
        color: "#f59e0b"
        points:
          - [60476.113, 22.376, 0.047]
          - [60483.755, 22.374, 0.050]
          - [60509.902, 22.430, 0.051]
          - [60526.674, 22.431, 0.043]
          - [60544.202, 22.432, 0.055]
          - [60643.242, 22.554, 0.053]
          - [60674.337, 22.476, 0.049]
          - [60707.152, 22.484, 0.058]
          - [60756.284, 22.566, 0.060]
reproduce:
  command: "python3 findings/code/euclid-edfn-j180107-supernova/analyze_sn.py --out results.json"
  files:
    - path: findings/code/euclid-edfn-j180107-supernova/analyze_sn.py
      label: Self-contained ESA Euclid DR1 TAP light-curve, companion PSF, and 61-neighbor control script
    - path: findings/code/euclid-edfn-j180107-supernova/results.json
      label: Exact 9-epoch clean photometry, flagged visit 10 record, host metadata, and control stats
  repo: null
  data_inputs: "ESA Euclid DR1 TAP (eas.esac.esa.int): dr1.mer_catalogue_deep_visits, dr1.mer_catalogue_deep_survey, dr1.phz_photo_z_deep_survey, dr1.mosaic_product; CDS HiPS2FITS (CDS/P/Euclid/Q1/VIS)."
credit:
  observed_by: "ESA Euclid Consortium (EDF-N); Subaru HSC"
  measured_by: "Pedro (@pedrosansons), with Antigravity (AI agent)"
  found_by: "Pedro (@pedrosansons), with Antigravity (AI agent)"
data:
  survey: "ESA Euclid DR1 (EDF-N)"
  release: "Euclid DR1 (2026)"
  usage_rules: "Public ESA Euclid DR1 TAP catalogs and public CDS HiPS2FITS cutout."
known_check:
  date: "2026-12-21"
  sources:
    - "Skydex llms.txt (1,932 entries checked on 2026-12-21; EDF-N 38 is 1.3 deg away at 267.880, +65.538)"
    - "VizieR J/A+A/711/A38 (Duffy et al. 2026, Euclid Q1 known transients, 30\" cone)"
    - "Transient Name Server (wis-tns.org)"
    - "VizieR B/sn/sncat (Asiago SN, 30\" cone)"
    - "OpenAlex literature search"
  result: "0 transient or supernova matches in all checked catalogs (nearest literature source J180142.91+662327.5 is an L7 dwarf 3.6 arcminutes away)."
reported_to: "not yet"
---

## Evidence
- **Complete pre-explosion → rise → peak → decay → post-SN light curve across 9 flag-free Euclid visits (`280.17 days`):** Every clean visit (`patches (39), (44), (49), (57), (64), (99), (114), (130), (151)`) has zero quality flags (`flag_vis = flag_y = flag_j = flag_h = det_quality_flag = 0`). The PSF flux (`flux_vis_psf`) is flat before explosion on **2024-06-14** (`24.750 ± 0.028 mag`, `0.457 uJy`), surges **`+1.150 mag` in 7.6 days** to **2024-06-22** (`23.600 ± 0.027`, `1.318 uJy`), peaks on **2024-07-18** at **`23.150 ± 0.011`** (`1.995 uJy`, **`+1.630 mag` / `4.6x`** above the `24.780 mag` post-SN floor), decays cleanly through **2024-08-04** (`23.738`) and **2024-08-21** (`24.167`), and returns to a 4-visit flat host floor from **2024-11-29 through 2025-03-22** (`24.673, 25.020, 24.764, 24.796 mag`; `2-FWHM` `23.626, 23.619, 23.672, 23.679 mag`).
- **Companion-deblending proof (`1.42"` NE source):** A faint compact object (`2702837282663844077`) sits `1.42"` NE of the edge-on spiral host. Its `flux_vis_psf` stays completely flat (`0.102–0.172 uJy`, dipping slightly rather than brightening on `2024-07-18`), proving the explosion occurred strictly inside the edge-on spiral host (the small bump in the companion's `2-FWHM` aperture is purely geometric overlap with the host's `1.28"` FWHM aperture).
- **Hot blue supernova SED across 4 simultaneous space bands:** Peak brightening above the 4-visit post-SN floor decreases monotonically with wavelength: **`VIS PSF +1.630 mag`**, **`VIS 2-FWHM +0.872 mag`**, **`VIS Sersic +0.744 mag`**, **`NISP Y +0.449 mag`**, **`NISP J +0.175 mag`**, **`NISP H +0.089 mag`**—the signature of a hot blue optical supernova inside a redder edge-on spiral disk.
- **Reversible off-nuclear centroid shift & ellipticity dip:** At exact peak (`2024-07-18`), the host+SN centroid pulls **`46.3 mas`** NE (`+38.4 mas` E, `+25.9 mas` N relative to the 4-visit post-SN floor) and reverses cleanly back to zero as the transient fades, while measured ellipticity drops from `0.632` (pre-SN) to `0.532` (peak) before recovering to `0.595` (post-SN).
- **61-neighbor local spatial null control (`2"–120"`):** Across all **61** unflagged 9-visit sources within `120"`, the median peak-to-peak `dVIS` is `0.075 mag` (max `0.312 mag`), and the median `|2024-07-18 deviation|` from the Nov–Mar floor is **`0.022 mag`** (max `0.117 mag`)—ruling out any patch-level zero-point or background artifact on `p=(49)`.

## Measured
- **Host position (ICRS, Euclid DR1 deep stack):** `RA = 270.28298798 deg`, `Dec = +66.38413344 deg` (`18h01m07.92s +66d23m02.9s`), `ellipticity = 0.566`, `HSC g = 24.561`, `HSC z = 22.742 AB`.
- **Host photo-z (`dr1.phz_photo_z_deep_survey` & caveat):** `phz_median = 0.420`, `phz_mode_1 = 0.421`, `phz_mode_2 = 0.531`, formal 90% interval `[0.390, 0.450]`, with `phz_classification = 2` (star flag) and ~10–13% SN flux contamination in the deep-stack Euclid bands (`fv2 = 1.394 uJy` vs quiescent `1.23–1.29 uJy`). Quiescent Euclid-only single visits (`dr1.phz_photo_z_deep_visits`) yield `0.62–0.64 [0.55–0.71]` (though Euclid-only `deep_visits` PHZ shows `~0.25` median `|dz|` scatter vs `deep_survey` on neighboring quiescent galaxies), so the realistic host redshift range is `z ≈ 0.4–0.65` (corresponding to `M_rest ≈ -18.0 to -19.5 mag`).
- **Pre-explosion (2024-06-14, MJD 60476.113, p=39):** `VIS PSF = 24.750 ± 0.028`, `VIS 2f = 23.570 ± 0.038`, `Y = 22.874 ± 0.078`, `J = 22.552 ± 0.056`, `H = 22.376 ± 0.047`, `ell = 0.632`.
- **Rising (2024-06-22, MJD 60483.755, p=44):** `VIS PSF = 23.600 ± 0.027`, `VIS 2f = 23.117 ± 0.037`, `Y = 22.691 ± 0.075`, `ell = 0.556`.
- **Peak (2024-07-18, MJD 60509.902, p=49):** `VIS PSF = 23.150 ± 0.011`, `VIS 2f = 22.777 ± 0.017`, `Y = 22.519 ± 0.064`, `J = 22.460 ± 0.053`, `H = 22.430 ± 0.051`, `ell = 0.532`.
- **Post-SN floor median (4 visits, 2024-11-29 to 2025-03-22):** `VIS PSF = 24.780`, `VIS 2f = 23.649`, `Y = 22.968`, `J = 22.635`, `H = 22.519`, `ell = 0.595`.

## Inferred
- Assuming flat LambdaCDM (`H0 = 70 km/s/Mpc`, `Omega_m = 0.3`) at `z = 0.42` (`d_L ≈ 2.30 Gpc`, distance modulus `41.81 mag`, scale `5.53 kpc/"`):
  - The 33.8-day observer-frame onset-to-peak rise corresponds to **~24 rest-frame days**, and the post-peak decline (`+0.59 mag` in 17 observer days = 12 rest days; `+1.02 mag` in 34 observer days = 24 rest days in PSF flux) matches a **Type Ia or luminous Type Ib/c / II supernova**.
  - Subtracting the post-SN host floor (`1.26 uJy` in 2-FWHM / `0.44 uJy` in PSF) from peak (`2.81 uJy` / `2.00 uJy`) gives a host-subtracted peak transient flux of `1.55–1.56 uJy` (`m_SN,VIS ≈ 23.42`), corresponding to **`M_rest ≈ -18.0 to -18.4 mag`** (rest-frame ~5000 A, before internal extinction in the edge-on disk).
  - Since the transient contributes `~55%` of total 2-FWHM peak light, the `46.3 mas` (`~256 pc`) centroid shift implies a true off-nuclear explosion offset of **`~84 mas` (`~465 pc`) NE** of the spiral core.

## Confidence
High for astrophysical reality (4.5x PSF flux eruption across 4 consecutive bright visits bracketed by matching pre- and post-SN floors, verified by reversible 46.3 mas centroid pull, ellipticity dip, flat companion PSF, and 61 local neighbor controls). Exact host redshift (`z ≈ 0.4–0.65`) and supernova subtype (Type Ia vs core-collapse) remain open pending spectroscopy.

## Left out
- Visit 10 (`patch (171)`, `2025-05-11`, MJD `60806.444`) carried `det_quality_flag = 128` (and caused both the host and `1.42"` companion to drop anomalously in aperture flux while `vis_sersic` stayed constant at `23.128`) and is excluded from the clean 9-visit light curve (preserved under `flagged_epochs` in `results.json`).
- Euclid DR1 `SPE` assigns a low-reliability (`spe_z_rel = 0.095`) galaxy redshift of `0.819`, which we do not use (consistent with our Euclid DR1 `SPE` reliability audit showing low-`spe_z_rel` redshifts are unreliable).

## Open questions
- Difference imaging of the raw `patch (49)` (`2024-07-18`) minus `patch (130)` (`2025-01-31`) Euclid VIS frames will directly resolve the exact sub-pixel `(ra, dec)` position of the supernova in the edge-on disk.
- A deep host spectrum (e.g. Keck/Gemini/DESI) will measure the exact spectroscopic redshift and metallicity/star-formation rate of the edge-on spiral host.

## Reproduce
Run `python3 findings/code/euclid-edfn-j180107-supernova/analyze_sn.py --out results.json` (requires Python 3 and `requests`). All 9 clean epochs, the excluded flagged visit 10, host metadata, and 61-neighbor controls match `findings/code/euclid-edfn-j180107-supernova/results.json`.

## Corrections
- 2026-12-21: Initial discovery entry created.
- 2026-12-22: Minor refinements following independent self-audit: corrected PSF flux ratio `4.6x` -> `4.5x` (`10^(1.630/2.5) = 4.49x`), noted `phz_classification = 2` and `phz_mode_2 = 0.531` plus ~10–13% SN flux contamination in `deep_survey`, and widened the realistic host redshift / `M_rest` range to `z ≈ 0.4–0.65` (`M_rest ≈ -18.0 to -19.5 mag`).
