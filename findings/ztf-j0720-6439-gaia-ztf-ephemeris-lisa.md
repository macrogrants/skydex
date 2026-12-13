---
id: ztf-j0720-6439-gaia-ztf-ephemeris-lisa
name: A 45-minute eclipsing white-dwarf pair in Gaia DR4 (ZTF J0720+6439)
short_description: 'Gaia DR4 and ZTF eclipse times bound the decay of a 45-min white-dwarf pair; LISA should see it only at SNR ~1.7'
subtitle: ZTF J0720+6439 = Gaia DR4 1101298609049180672 · eclipse timing 2014.7-2025.8 (Gaia DR4 + ZTF) · LISA forecast with the DR4 parallax
claim: 'The 45.23-minute eclipsing double white dwarf ZTF J0720+6439 (Gaia DR4 1101298609049180672), discovered by van Roestel et al. (2025), will be measured to decay by eclipse timing, not by LISA. Its expected LISA signal-to-noise ratio is only 1.7 (1.4-2.1) in 10 yr, because the orbit is edge-on and the bias-corrected DR4 parallax (0.999 +- 0.145 mas) places it at about 1 kpc; without Galactic confusion noise it would be 3.5. The gravitational-wave decay computed from the published masses, Pdot_GR = -(7.0 +- 1.1) x 10^-13, makes the eclipses arrive 13 s early after ten years relative to a constant period, 21 times the shift implied by the tabulated rate (as first noted by Mathur 2026). The eclipses are present in the Gaia DR4 epoch photometry, and with ZTF they give an ephemeris over 2014.7-2025.8 that does not use the discoverers'' high-speed photometry: P = 0.0314116872(5) d, within 1.1 sigma of their period. A quadratic fit to 8 eclipse times gives Pdot = (+1.2 +- 1.2) x 10^-12, 1.7 sigma from GR, and excludes decay faster than 1.6 times GR at one-sided 95% confidence; this bound relies on the 2014-2017 Gaia block. The masses and inclination are those of van Roestel et al. (2025). Paper and code: doi:10.5281/zenodo.25165359.'
claim_type: measurement (independent ephemeris, period-derivative limit and LISA forecast for a known binary)
kind: double-white-dwarf-orbital-decay
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 110.0125
  dec_deg: 64.66317
identifiers:
- ZTF J0720+6439
- Gaia DR4 1101298609049180672
- doi:10.5281/zenodo.25165359
images:
  figure: findings/assets/ztf-j0720-6439-gaia-ztf-ephemeris-lisa/figure.webp
  figure_caption: '(a) Primary eclipse of ZTF J0720+6439 folded on the linear ephemeris: ZTF g and r photometry in 10-s bins and the Gaia DR4 G epochs within 200 s of mid-eclipse, with the fitted trapezoid. (b) O-C of the 8 eclipse-timing blocks relative to the linear ephemeris, with the fitted quadratic and its 1-sigma range and the GR decay predicted from the published masses (dashed). (c) Effective strain amplitude against the sky-averaged LISA sensitivity of Robson et al. (2019) with and without Galactic confusion noise; filled symbols use the DR4 parallax and the edge-on orientation, the open diamond the orientation average at the 752-pc distance of van Roestel et al. (2025).'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Ephemeris (Gaia DR4 + ZTF, 2014.7-2025.8)
  value: P = 0.0314116872(5) d, T0 = BJD_TDB 2459006.344582(13)
  dim: 117 Gaia DR4 transits and 1667 ZTF points; 1.1 sigma from the discoverers' period; independent of their high-speed photometry, not of the ZTF data they also used
- label: Period derivative
  value: Pdot = (+1.2 +- 1.2) x 10^-12; decay faster than 1.6 x GR excluded (one-sided 95%)
  dim: quadratic fit to 8 blocks, 1.7 sigma from GR; without the 2014-2017 Gaia block the 2 sigma bound weakens to 4.8 x GR
- label: GR decay from the published masses
  value: Pdot_GR = -(7.0 +- 1.1) x 10^-13; eclipses 13 (11-15) s early after 10 yr
  dim: 21 times the tabulated rate, as first noted by Mathur (2026)
- label: LISA
  value: SNR 1.7 (1.4-2.1) in 10 yr; 3.5 without confusion noise
  dim: edge-on (i = 87.6 deg) and bias-corrected DR4 parallax 0.999 +- 0.145 mas (about 1 kpc); a monochromatic source, so LISA cannot measure its decay
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 gaia_source row and epoch photometry of source 1101298609049180672; ZTF light curves from the NASA/IPAC Infrared Science Archive; masses, inclination and distance of van Roestel et al. (2025). Code (fetch, eclipse model, ephemeris, GR and LISA scripts) and seasonal eclipse times: lisa_45min_white_dwarf_pair_code.zip at doi:10.5281/zenodo.25165359.'
credit:
  observed_by: ESA Gaia (DPAC); Zwicky Transient Facility (via IRSA)
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'Discovery, masses, inclination and distance: van Roestel et al. (2025, arXiv:2505.15580). The factor-21 error in the tabulated decay rate and a first Gaia+ZTF Pdot limit: Mathur (2026, doi:10.5281/zenodo.25104028). Ephemeris, Pdot limit and LISA forecast here: Varun Mathur.'
data:
  survey: Gaia DR4 + ZTF
  release: Gaia DR4 (Dec 2026); ZTF public light curves (IRSA)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - van Roestel et al. 2025, arXiv:2505.15580 (discovery, ephemeris from high-speed photometry, LISA estimate near SNR 4 with orientation averaging)
  - Skydex white-dwarf-pairs-gw-decay-factor-21-correction (Mathur 2026, the factor-21 correction and first Pdot limit; this paper supersedes its Pdot value)
  - Skydex three-gaia-white-dwarf-dipper-lookalikes-are-eclipsing-binaries (Mathur; identifies the DR4 dimming of this source as its eclipses)
  result: 'The binary and its parameters are van Roestel et al.''s. New here are the Gaia DR4 + ZTF ephemeris, the Pdot limit with its robustness and injection tests, and the LISA forecast with the DR4 parallax and the eclipse inclination.'
---
