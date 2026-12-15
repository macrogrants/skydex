---
id: hh399-southern-arc
name: "The arc moving away from HH 399"
short_description: "Hubble catches a southern arc moving opposite the Trifid Nebula’s bright jet"
claim: "A southern emission arc shifted 0.70 arcsec southwest from 1997 to 2026. Its separation from a northern HH 399 knot grew at 54.5 mas/yr in [S II] and 54.4 mas/yr in H-alpha. These are pattern motions, not proof of a common launch."
claim_type: measurement
kind: "Herbig-Haro jet and possible counterjet in the Trifid Nebula"
moving: false
discoverer: "Luke Heitman (@lheitman0)"
discovered_date: "2026-12-15"
viewer: figure
images:
  cutout: findings/assets/hh399-southern-arc/cutout.webp
  cutout_label: "Hubble 2026 · [S II], H-alpha and [O III] · the small red hook at lower right"
  crosshair: false
  fov_arcsec: 70.133
  figure: findings/assets/hh399-southern-arc/pair.webp
  figure_caption: "The white ticks stay fixed on the sky. The northern knot climbs above them while the southern arc slips below them in two filters. Each panel is 3.32 arcsec wide, north up and east left. Contrast is local; compare positions, not brightness. NASA/ESA HST, WFPC2 and WFC3/UVIS via MAST."
coords: {ra_deg: 270.61629922, dec_deg: -23.07237133, epoch_mjd: 50699.38141}
identifiers:
  - "HH 399 (northern jet)"
  - "[CLC98] TC2 (host globule)"
  - "Messier 20"
summary_rows:
  - {label: "Baseline", value: "28.46 years", dim: "1997, 2008, 2026"}
  - {label: "Southern arc", value: "0.70 arcsec SW", dim: "24.5 mas/yr"}
  - {label: "Northern knot", value: "0.86 arcsec NE", dim: "same fields"}
  - {label: "Separation rate", value: "54.5 / 54.4 mas/yr", dim: "[S II] / H-alpha"}
  - {label: "2008 offset from line", value: "13 / 20 mas", dim: "southern arc"}
viewer_data: {}
reproduce:
  command: >-
    cd findings/code/hh399-southern-arc && python3 -m pip install numpy scipy astropy 'Pillow>=10.1' && python3 acquire.py && python3 motion.py
  repo: null
  files:
    - {path: findings/code/hh399-southern-arc/acquire.py, label: "Download, verify and crop Hubble images; rebuild the portrait"}
    - {path: findings/code/hh399-southern-arc/ranges.json, label: "MAST files, exact SCI ranges, SHA-256 checks and Gaia query"}
    - {path: findings/code/hh399-southern-arc/gaia.csv, label: "Gaia DR3 reference-star sample (epoch 2016.0)"}
    - {path: findings/code/hh399-southern-arc/motion.py, label: "Astrometry, displacements, controls and conditional traceback"}
    - {path: findings/code/hh399-southern-arc/plates.py, label: "Rebuild the fixed-coordinate comparison"}
    - {path: findings/code/hh399-southern-arc/results.json, label: "Three epochs, both features, extraction variants and null tests"}
    - {path: findings/code/hh399-southern-arc/stars.csv, label: "Individual plate residuals, including withheld stars and outliers"}
  data_inputs: "Public Hubble Advanced Products, 16 F673N and F656N images plus 7 F502N images from MAST; about 1.06 GB transferred. Gaia DR3 via ESA TAP. No credentials or private images."
credit:
  observed_by: "NASA/ESA Hubble Space Telescope: WFPC2 6857 (John Trauger), 11121 (Farhad Yusef-Zadeh), WFC3/UVIS 18209 (Christopher Britt); STScI/MAST. ESA Gaia and the Gaia Data Processing and Analysis Consortium."
  measured_by: "Luke Heitman with AI assistance for image analysis, controls, literature search and figures."
  found_by: "Luke Heitman (@lheitman0) with AI assistance. The jet, candidate counterjet and Hubble comparison were known; the contribution is the three-epoch measurement and paired test."
data:
  survey: "HST WFPC2 and WFC3/UVIS; Gaia DR3"
  release: "Public Hubble Advanced Products, single-visit mosaics; Gaia DR3 gaia_source"
  usage_rules: "Public archival observations with attribution. Original image processing and figures. https://archive.stsci.edu/publishing/mission-acknowledgements ; https://www.cosmos.esa.int/web/gaia-users/credits"
known_check:
  date: "2026-12-15"
  sources:
    - "SIMBAD TAP 90 arcsec cone (includes HH 399 and [CLC98] TC2), object bibliographies; Gaia DR3; Skydex findings and PR search"
    - "NASA/ESA heic2608c, HST proposals 6857, 11121 and 18209; Rosado et al., Yusef-Zadeh et al., Rho et al., Tapia et al., Block"
    - "OpenAlex, arXiv, Zenodo, DataCite and NASA NTRS; searches included HH 399, HH399, TC2 and Trifid. Coordinate and nearby Gaia-ID text queries are not sky-cone searches. NED timed out, ExoFOP returned invalid target, direct ADS API unavailable."
  result: "Known field and known possible counterjet. No prior numerical three-epoch motion located for this southern arc paired with the northern knot. This is a scoped literature check, not a priority guarantee."
reported_to: "not yet"
---

## Evidence

Look for the little red hook near the bottom of the portrait, just right of center. Across the dark pillar, a much brighter jet sticks out into the blue. Over 28 years the hook moves down and right while a knot in the bright jet moves up and left. The middle Hubble observation catches both partway there.

The [April 2026 Hubble annotation](https://esahubble.org/images/heic2608c/) already marks a possible counterjet. The hook is near the southwest end of that guide. It is **not** the molecular hydrogen knot in [Tapia et al. (2018), Table 6](https://doi.org/10.1093/mnras/sty048): it lies 16.7 arcsec beyond their southern tip z. [Yusef-Zadeh et al. (2005)](https://arxiv.org/abs/astro-ph/0501172) and [Block (2026)](https://doi.org/10.3847/2515-5172/ae8f4a) measured the exposed jet and features to the northeast. Both [11121](https://www.stsci.edu/hst/phase2-public/11121.pro) and [18209](https://www.stsci.edu/hst/phase2-public/18209.pro) explicitly targeted outflow motions. The question here is quantitative: **how quickly are these two particular patterns moving apart?**

## Measured

The 1997 extraction windows are centered at (270.6162992, −23.0723713) degrees for the southern arc and (270.6215243, −23.0570771) for the northern knot. These are box centers, not stellar centroids. Their separation is 57.715 arcsec at position angle 17.45° east of north. Neither the direction nor speed of a match was constrained to the jet axis.

| Hubble filter | South, 1997–2008 | South, 2008–2026 | South, 1997–2026 | Pair opening rate |
|---|---:|---:|---:|---:|
| F673N [S II] | 0.249″ | 0.442″ | 0.696″ | 54.47 mas/yr |
| F656N H-alpha | 0.254″ | 0.439″ | 0.697″ | 54.36 mas/yr |

The two-filter mean southern displacement is **0.151″ west, 0.680″ south**, versus **0.346″ east, 0.787″ north** at the northern knot. Subtract the displacement vectors and project onto the 1997 line joining the boxes. That cancels a shared plate translation and needs neither a distance nor a choice of driving star. Independently matching the shorter intervals gives 54.70 then 54.01 mas/yr in sulfur, 53.46 then 54.38 in hydrogen. Interpolating between the endpoints misses the 2008 southern position by 13 and 20 milliarcseconds respectively. This is a retrospective consistency test, not a blind prediction.

## Inferred

Opposed motions support the counterjet interpretation more strongly than alignment alone. They do not establish that these are two parcels of gas from one eruption. A shock or changing illumination can move a brightness pattern.

One way to test that distinction is to extend both measured vectors backward at fixed speed. They pass closest about **1,060 years before the 1997 image**, but miss by 0.50″ in sulfur and 2.07″ in hydrogen. This is an extrapolation over 37 times the observed baseline, **not an eruption date**.

As a further conditional check, adopt the approximate Trifid Main motion (+0.6, −1.7) mas/yr from [Kuhn et al. (2022)](https://doi.org/10.3847/1538-4357/ac6fe8). At closest approach the mean track midpoint is 2.3″ from [Rho et al. (2006), source 24](https://arxiv.org/abs/astro-ph/0601633) and 9.8″ from Tapia’s proposed Class I source TC2-6=A. This comparison assumes simultaneous ejection and no deflection or deceleration. An error of 1 mas/yr alone moves the midpoint 1.06″. The comparison cannot identify the engine or rule out different launch times.

## Confidence

- The same southern structure matches in both filters. On locally filtered patches the endpoint correlations rise from −0.29 and −0.31 at zero displacement to 0.97 and 0.96. On smoothed images without high-pass filtering, a stationary model allowing a background plane and spatially varying gain leaves fractional residual norms of 0.87 and 0.72; allowing translation lowers them to 0.21 and 0.23.
- Two nearby bright edge patches shift just 0.05–0.10″. Not everything nearby is stationary: the trailing patch shifts 0.61–0.70″ and a separate sulfur filament 0.57″. These are local comparisons, not a statistical null sample.
- Omit any one of the six 2026 visits per filter and the southern shift is 0.693–0.704″. The paired rate spans 54.24–54.65 mas/yr for those omissions. Changing both template radii to 16, 27 or 31 pixels gives 53.67–54.58. One three-visit hydrogen half-stack loses most of the westward component and gives 51.05 mas/yr. The direction is less secure than the southward motion.
- Median radial residuals of stars excluded from the extra translation fit are 20, 11 and 6 mas across the three epochs. The worst 1997 residual is 170 mas. The largest southern vector change across extraction and split-stack checks is 161 mas; adding the two endpoint 90th-percentile star residuals gives a conservative 219 mas sensitivity scale, not a confidence interval. Repeated star measurements, filters and visit splits are not independent trials.

## Left out

F502N [O III] shows no comparably identifiable southern arc. A header-only match gives correlation 0.31 at a different shift. It contributes to the portrait, **not** the rate. No radial velocity, material speed, significance level or new object is claimed. The archive images were searched visually before the boxes were fixed.

## Open questions

Do spectra show a receding component at the hook? Would another epoch preserve its shape and direction? The two filters’ different extrapolated misses are a reason to measure curvature, not to name a launch site.

## Reproduce

Run the command above in a fresh Python environment from a checkout. Tested with Python 3.14, NumPy 2.5.5, SciPy 1.18.1, Astropy 8.0.3 and Pillow 12.2.0. `acquire.py` checks the FITS headers and science byte ranges against `ranges.json` and stops if the archive reduction changes. `motion.py` produces `results.json`, `stars.csv` and the comparison plate. The archive dates are 1997 Sep 8, 2008 Mar 17 ([S II]) and Apr 3 (H-alpha), and 2026 Feb 20–22.

The code propagates Gaia DR3 positions from 2016.0, fits a median translation per frame, resamples to 0.045541″ per pixel and takes the pixel median of the six late visits per line. The main match uses a tapered 45 × 45 pixel template, approximate PSF matching, local background removal and a two-dimensional ±23 pixel search with subpixel refinement. Results store image shifts as west and north; sky vectors use east and north. The 2026 portrait uses the same fields with assigned colors, a chip-gap guard, median stacking and an asinh stretch. The portrait is never used for matching.

## Corrections

None at posting.
