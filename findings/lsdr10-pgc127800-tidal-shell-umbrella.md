---
id: lsdr10-pgc127800-tidal-shell-umbrella
name: PGC 127800 (WISEA J004827.18-590726.7)
short_description: "Candidate ~44 kpc W/SW stellar shell and southern tidal feature around S0 galaxy PGC 127800."
claim: "A 400-galaxy Tier-1 isolated nearby-galaxy sweep of DESI Legacy Imaging Surveys DR10 (SGA-2020 hosts, E(B-V) < 0.04, no SGA neighbor within 5 R26; 192-trial synthetic injection-recovery completeness 100% at mu_r = 29 and 84.4% at mu_r = 30 mag/arcsec^2) finds candidate concentric W/SW stellar shell caustic (R ~ 78 arcsec = 43.6 kpc) and southern umbrella/outer shell (R = 52-88 arcsec = 29-49 kpc) around the spectroscopic S0 galaxy PGC 127800 (WISEA J004827.18-590726.7, 2MASX J00482717-5907269, z_spec = 0.027859 +/- 0.000097 from 2MRS, D_L = 121.9 Mpc). Across three independent host-subtraction models (including two symmetric full-360-deg models: elliptical isophote median and 2D Sersic+exponential, plus an E-hemisphere baseline), the W/SW outer caustic rim (mu_r,0 = 26.76 +/- 0.07_sky +/- 0.25_model mag/arcsec^2, (g-r)_0 = 0.80 +/- 0.13) is detected at +11.0 to +17.0 sigma in DR10 r (24 empirical blank-sky apertures; +6.9 to +11.3 sigma in g) and +6.0/+8.6/+8.0 sigma (g/r/z) in the independent DES DR1 DECam reduction, while the southern umbrella (mu_r,0 = 26.66 +/- 0.05_sky +/- 0.06_model mag/arcsec^2, (g-r)_0 = 0.78 +/- 0.09) is detected at +19.3 to +21.4 sigma in DR10 r and +8.8/+13.0/+8.8 sigma in DES DR1. In the unsubtracted total DR10 r-band radial profile, the W/SW wedge exhibits an outward surface-brightness inversion peaking at R ~ 77.5 arcsec (mu_r,0 ~ 25.8) followed by a sharp cutoff d(ln I)/d(ln r) = -16.1 (vs -0.3 in the E control). Same-frame twin G = 14.48 star PSF profiling, aggressive star-mask growth (15 to 60 arcsec around the G = 14.49 star 32 arcsec WSW), and an unWISE W3 12 um cirrus null (Delta/MAD = -0.11, E(B-V) = 0.017) disfavor a stellar-wing or cirrus explanation but do not exclude all systematic effects."
claim_type: new discovery
kind: extragalactic-tidal-features
status: candidate
moving: false
known_host: true
hunt: extragalactic-tidal-features
uat:
  - Lenticular galaxies
  - Galaxy tides
  - Galaxy mergers
  - Stellar streams
  - Galaxy stellar halos
discoverer: "Rishabh Rai (@ronniecurious)"
discovered_date: "2026-12-26"
reported_to: not yet
viewer: figure
images:
  figure: findings/assets/lsdr10-pgc127800-tidal-shell-umbrella/figure.webp
  figure_caption: "Six-panel discovery and verification figure for PGC 127800 (WISEA J004827.18-590726.7, z_spec = 0.027859, D_L = 121.9 Mpc). (A) Full-resolution 0.262 arcsec/px LS DR10 g/r/z RGB cutout (4.5 arcmin FOV, 25 kpc scale bar, N up, E left). (B) Deep asinh-stretched LS DR10 g+r image with photometry wedges (Shell 1 W/SW, Shell 2 S umbrella, E control) and the masked G = 14.49 foreground star (magenta circle). (C) Host-subtracted LS DR10 g+r smoothed residual SNR map. (D) Independent DES DR1 DECam reduction g+r residual SNR map at identical scale and stretch. (E) Unsubtracted total-light extinction-corrected radial r-band profiles comparing Shell 1, Shell 2, and the undisturbed E control, showing the outward caustic inversion peaking at R ~ 77.5 arcsec (43.3 kpc) before plunging at d(ln I)/d(ln r) = -16.1. (F) Empirical 24-aperture blank-sky SNR across LS DR10 (g,r,i,z) and DES DR1 (g,r,z)."
coords:
  ra_deg: 12.113283
  dec_deg: -59.124091
identifiers:
  - PGC 127800
  - WISEA J004827.18-590726.7
  - 2MASX J00482717-5907269
  - LEDA 127800
  - SGA 674281
summary_rows:
  - label: Host galaxy
    value: "PGC 127800 (S0-a, z_spec = 0.027859 +/- 0.000097 from 2MRS; D_L = 121.9 Mpc, 0.559 kpc/arcsec)"
    dim: "SGA-2020 R26 = 48.9 arcsec (27.3 kpc), (g-r)_0 = 0.806, log10(M*/Msun) ~ 11.11 +/- 0.15"
  - label: Shell 1 (W/SW caustic)
    value: "R = 46-83 arcsec (25.7-46.4 kpc), rim mu_r,0 = 26.76 +/- 0.07 (sky) +/- 0.25 (model), (g-r)_0 = 0.80"
    dim: "DR10 r SNR +11.0 to +17.0 sigma across 3 host models; DES DR1 g/r/z +6.0/+8.6/+8.0 sigma; d(ln I)/d(ln r) = -16.1"
  - label: Shell 2 (S umbrella)
    value: "R = 52-88 arcsec (29.1-49.2 kpc), mu_r,0 = 26.66 +/- 0.05 (sky) +/- 0.06 (model), (g-r)_0 = 0.78"
    dim: "DR10 r SNR +19.3 to +21.4 sigma across 3 host models; DES DR1 g/r/z +8.8/+13.0/+8.8 sigma"
  - label: Artifact & cirrus vetoes
    value: "Twin G = 14.48 star PSF null at 30-45 arcsec; star-mask growth to 45-60 arcsec retains +7.9 to +20.2 sigma"
    dim: "E(B-V) = 0.017, b = -58.0 deg; unWISE W3 12 um Delta/MAD = -0.11"
  - label: Parent sweep & completeness
    value: "400 isolated SGA-2020 hosts (4 known tidal rediscoveries; 3 other finalists dropped on audit)"
    dim: "192 synthetic injection trials: 100% recovery at mu_r = 29, 84.4% at mu_r = 30 mag/arcsec^2"
reproduce:
  command: python3 findings/code/lsdr10-pgc127800-tidal-shell-umbrella/reproduce.py --offline
  files:
    - path: findings/code/lsdr10-pgc127800-tidal-shell-umbrella/reproduce.py
      label: Standalone verification and live LS DR10 / DES DR1 FITS recomputation script
    - path: findings/code/lsdr10-pgc127800-tidal-shell-umbrella/results_summary.json
      label: Frozen photometry, 3-model host comparison, twin-star PSF wings, mask-growth test, and injection-recovery bundle
    - path: findings/code/lsdr10-pgc127800-tidal-shell-umbrella/followup/reproduce_followup.py
      label: Independent disjoint exposures, disjoint aperture check, and SkyMapper sensitivity check
credit:
  observed_by: "DESI Legacy Imaging Surveys DR10 (CTIO Blanco/DECam), Dark Energy Survey DR1 (DECam), 2MASS Redshift Survey (2MRS), Siena Galaxy Atlas 2020, ESA Gaia DR3, unWISE"
  measured_by: "Rishabh Rai (@ronniecurious)"
  found_by: "Rishabh Rai (@ronniecurious)"
data:
  survey: "DESI Legacy Imaging Surveys DR10; Dark Energy Survey DR1; unWISE W3; Gaia DR3"
  release: "Public archival releases (LS DR10 South, DES DR1, SGA-2020, 2MRS, Gaia DR3, unWISE)"
  usage_rules: "Public archival data only; no proprietary observations used."
known_check:
  checked_date: "2026-12-26"
  sources:
    - "All merged findings and open PRs in macrogrants/skydex (0 matches)"
    - "ESO/Uppsala (VII/34C), RC3 (VII/155/rc3), Arp-Madore (VII/170), Malin & Carter (1983)"
    - "Martinez-Delgado et al. (2023 A&A 669 A103, NGC 922); Miro-Carretero et al. (2023 A&A 669 L13; 2024 A&A 691 A196, DES streams) and Tanoglidis et al. (2021 J/ApJS/254/28)"
    - "MATLAS (Bilek+2020), Kado-Fong+2018, Sola+2022, Desmons+2023, 6dFGS DR3, HyperLEDA (VII/237/pgc)"
    - "Crossref, OpenAlex, and arXiv across PGC 127800, LEDA 127800, 2MASX 00482717-5907269, and WISEA J004827.18-590726.7"
  result: "No matching tidal-shell or peculiar-galaxy entry was identified in the checked sources. This is a bounded novelty screen, not a proof of priority. Several modern samples exclude the target in redshift or distance."
---

## Summary

From a systematic 400-galaxy Tier-1 sweep of isolated, low-extinction nearby galaxies in the Siena Galaxy Atlas 2020 (SGA-2020) imaged by the DESI Legacy Imaging Surveys DR10, we report a candidate low-surface-brightness concentric stellar shell caustic and southern umbrella not found in the checked catalogs around the lenticular galaxy **PGC 127800** (`WISEA J004827.18-590726.7`, `2MASX J00482717-5907269`, `z_spec = 0.027859 +/- 0.000097` from 2MRS; `D_L = 121.9 Mpc`, `0.559 kpc/arcsec` for `H0 = 70, Om0 = 0.30`).

The debris comprises two prominent features extending to `~44-49 kpc` (`1.6-1.8 R26`):
1. **Shell 1 (W/SW Concentric Shell Caustic, `R = 46-83 arcsec = 25.7-46.4 kpc`, `PA = 210-285 deg`):** A sharp-edged arc peaking at `R ~ 77.5 arcsec` (`43.3 kpc`). In the **unsubtracted total-light** DR10 `r`-band radial profile, the W/SW wedge exhibits an outward surface-brightness inversion (brightening from `mu_r,0 ~ 26.3` at `R = 60 arcsec` to `mu_r,0 ~ 25.8` at `R = 77.5 arcsec`) before plunging by `~3 mag` over `10 arcsec` (`d(ln I)/d(ln r) = -16.1` across `72-87 arcsec`, vs `-0.3` in the undisturbed East control).
2. **Shell 2 (Southern Umbrella / Outer Shell, `R = 52-88 arcsec = 29.1-49.2 kpc`, `PA = 155-210 deg`):** A broad, curved southern shell with `mu_r,0 = 26.66 +/- 0.05 (sky) +/- 0.06 (model) mag/arcsec^2` and old stellar halo color `(g-r)_0 = 0.78 +/- 0.09`, closely matching the host S0 color (`(g-r)_0 = 0.806`).

## Parent Sweep, Completeness, & Triage Context

- **Sweep & controls:** All 400 isolated Tier-1 SGA-2020 targets (`E(B-V) < 0.04`, no SGA neighbor within `5 R26`) completed cleanly. Without being in our Phase 1 exclusion tables, the detector blindly rediscovered four published tidal systems (`NGC 1210`, `ESO 415-026`, `ESO 362-018`, `ESO 159-003`).
- **Injection-recovery completeness:** Across 192 synthetic concentric-shell and looping-stream injections into four clean control galaxies, recovery at `tidal_score >= 6.5` reaches **100%** at `mu_r = 29 mag/arcsec^2`, **84.4%** at `mu_r = 30` (100% shells, 68.8% streams), and **59.4%** at `mu_r = 31`.
- **Nulls & dropped finalists:** Three other high-scoring Phase 2 finalists were explicitly dropped during Phase 3 vetting: `NGC 0857` (0.262 arcsec/px zoom revealed an isolated elongated diffuse patch / discrete LSB or UDG candidate ~2.2 arcmin SE rather than an unambiguous concentric shell), `ESO 416-009` (previously flagged `"Disturbed, in cl"` in ESO/Uppsala `VII/34C` and `S0? pec` in RC3), and `NGC 0655` (previously flagged `S0 pec` in RC3).

## Multi-Model Photometry & Systematic Stress Tests

To ensure the detections are not artifacts of one-sided host subtraction, we evaluated three independent host models on `0.262 arcsec/px` LS DR10 FITS cutouts using 24 empirical blank-sky apertures (some overlap; see the independent validation below) at `R = 148 arcsec`:

| Feature | Model A: Full-360° Isophote (`mu_r,0`, SNR) | Model B: Full-360° 2D Sersic+Exp (`mu_r,0`, SNR) | Model C: E-Hemisphere (`mu_r,0`, SNR) | DES DR1 (`g / r / z` SNR) | `(g-r)_0` |
|---|---|---|---|---|---|
| **Shell 1 Outer Rim** (`64-82"`, `PA 215-280°`) | 27.20 (+11.0σ) | 26.71 (+17.0σ) | 26.76 (+16.4σ) | +6.0 / +8.6 / +8.0σ | 0.80 ± 0.13 |
| **Shell 1 Full** (`46-83"`, `PA 210-285°`) | 27.77 (+7.7σ) | 27.43 (+10.5σ) | 27.28 (+12.0σ) | +4.3 / +4.3 / +7.1σ | 0.82 ± 0.16 |
| **Shell 2 S Umbrella** (`52-88"`, `PA 155-210°`) | 26.74 (+19.3σ) | 26.63 (+21.1σ) | 26.62 (+21.4σ) | +8.8 / +13.0 / +8.8σ | 0.78 ± 0.09 |
| **E Control** (`46-83"`, `PA 45-120°`) | -4.4σ (over-sub) | -2.3σ | +0.1σ | -0.3 / -0.0 / +0.3σ | — |

- **Foreground star (`G = 14.49`, `32"` WSW) PSF-wing refutation:** On the exact same LS DR10 `r`-band coadd, an in-frame twin Gaia DR3 star of identical brightness (`G = 14.48`, `120"` NW) drops to `mu_r = 29.89` at `15-20"` and null (`-0.000006 nMgy/px`) at `30-45"`. Expanding the circular mask around the `G = 14.49` star aggressively from `15"` to `35"`, `45"`, and `55"` on the conservative Full-360° Isophote model leaves Shell 1 Rim at `+11.6σ`, `+7.9σ`, and `+7.1σ`, and Shell 2 at `+19.3σ`, `+20.2σ`, `+13.2σ`, and `+8.5σ` even at `r_mask = 60"`. Stellar-wing contamination is empirically negligible beyond `~15"` and is disfavored as the origin of the galaxy-centered caustic morphology.
- **DECam reduction consistency & DES DR1 sky-mesh offset:** Both LS DR10 and DES DR1 are independent reductions of CTIO Blanco/DECam imaging (no adequately deep independent optical confirmation has yet been established; quantitative DSS2-Red plate photometry yields only `+1.0 to +1.5σ` and is not claimed as confirmation). Measuring the mid-halo sky (`90-115"`) minus outer sky (`130-175"`) reveals a negative local sky-mesh trough in DES DR1 `r` (`-0.000100 nMgy/px` vs `+0.000148` in LS DR10), consistent with DES DR1's `BACK_SIZE = 256 px` (`67"`) SExtractor mesh over-subtracting extended halos around bright galaxies; despite this trough, DES DR1 independently recovers both Shell 1 Rim (`+8.6σ`) and Shell 2 (`+13.0σ`).
- **Galactic cirrus null:** `E(B-V) = 0.017`, `b = -58.0°`, and unWISE W3 `12 um` (`unwise-0115m591-w3-img-m.fits`) shows `Delta/MAD = -0.11` across the shell zone.
- **Physical interpretation:** Combined debris photometry across the three host models gives an approximate luminosity `M_r ~ -17.5 to -17.9` and stellar mass `log10(M*/M_sun) ~ 9.2-9.5` (`+/- 0.25 dex` systematic uncertainty from host-model and `M/L` calibration), representing shell/umbrella-like tidal debris consistent with a dry/old minor-merger accretion event onto the `log10(M*/M_sun) ~ 11.1` S0 host.

## Independent validation and correction (2026-12-26)

Three public 90-second individual DECam r CCD images were separated into disjoint groups: 2017-10-17 exposure 687877/S9 plus 2017-11-20 exposure 697936/S27, and 2018-11-28 exposure 797090/N8. Relative stellar calibration, common foreground mask and independent sky planes were used; no galaxy-model subtraction. The W/SW profile rose 30.8% and 29.1% from 60 to 75 arcsec and then fell 80.1% and 92.9% by 87.5 arcsec, respectively. A sharp arc and southern excess appeared in both groups; the contrast survived a 45 arcsec mask around the foreground star. These are disjoint exposures but share a telescope and reduction infrastructure.

The original 24-aperture implementation has overlapping controls: radii 21.19 and 26.57 arcsec exceed half the adjacent-center spacing of 38.64 arcsec. Using geometrically disjoint 20 and 16 apertures, same primary image, mask, and symmetric Model A, the DR10 r residual-to-blank-scatter ratios are 10.23 and 19.32; the corresponding DES DR1 ratios are 5.18 and 11.10. Original values are retained as historical descriptive measurements, not Gaussian false-alarm probabilities. The 400-target look-elsewhere effect and background/model covariance are not calibrated by this test.

Coordinate queries at 120 arcsec matched the 2MASS host but returned no entries in Arp–Madore VII/170, ESO/Uppsala VII/34C, RC3 VII/155 or Arp VII/192. The main modern STRRINGS and DES stream samples exclude this redshift. A SkyMapper DR4 100-second r-band image is inconclusive; no suitable Euclid DR1/Q1 MER mosaic returned by the public IRSA position search. No independent-instrument confirmation, exclusive merger interpretation, or exhaustive priority claim is made. See the [reproducible independent validation](code/lsdr10-pgc127800-tidal-shell-umbrella/followup/AUDIT.md), [catalog and aperture audit](code/lsdr10-pgc127800-tidal-shell-umbrella/followup/novelty/NOVELTY.md), and [disjoint exposure plot](assets/lsdr10-pgc127800-tidal-shell-umbrella/independent-epoch-split.webp).

AI assistance: OpenAI ChatGPT assisted with independent image reprocessing, coordinate catalog queries, statistical checks, and drafting this dated validation note.
