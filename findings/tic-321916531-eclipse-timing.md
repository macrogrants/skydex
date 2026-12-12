---
id: tic-321916531-eclipse-timing
name: TIC 321916531
short_description: "Two alternating dips may be closer in depth in infrared light than in visible light."
claim: "In the unresolved light of TIC 321916531, a candidate 1.90177-day eclipse cycle predicts alternating dips in 13 TESS sectors. The secondary-to-primary depth ratio appears larger in NEOWISE W1 than in ZTF red and green."
claim_type: refinement
kind: "Eclipsing binary timing"
moving: false
discoverer: "Eric Zhong (@zhongeric)"
discovered_date: "2026-12-12"
viewer: data-plot
coords:
  ra_deg: 323.515163
  dec_deg: 66.270952
identifiers: ["ZTF19abqpgtr", "AllWISE J213403.63+661615.4", "Gaia DR4 2220973050996092928", "Gaia DR4 2220973050996093059"]
images:
  survey: ps1
  fov_arcsec: 72
summary_rows:
  - {label: "Candidate period", value: "1.90177 d", dim: "Alternating minima"}
  - {label: "Deep windows", value: "157 / 157", dim: "TESS dimmings"}
  - {label: "Shallow windows", value: "152 / 157", dim: "TESS dimmings"}
viewer_data:
  plot:
    mode: scatter
    x_label: "Phase since deeper eclipse"
    y_label: "TESS light lost (electrons/s)"
    y_ref: 0
    series:
      - {"label": "Median of 13 TESS sectors", "color": "#157a70", "points": [[-0.245, -0.5040207], [-0.235, -0.4994812], [-0.225, -0.3002357], [-0.215, -0.318409], [-0.205, 0.0265274], [-0.195, 0.3558331], [-0.185, -0.6836548], [-0.175, -0.2225571], [-0.165, -0.4579697], [-0.155, -0.2479324], [-0.145, -0.2628994], [-0.135, -0.2684097], [-0.125, -0.5128555], [-0.115, -0.3591728], [-0.105, -0.3436394], [-0.095, -0.5298595], [-0.085, -0.489151], [-0.075, -0.2234478], [-0.065, -0.0029488], [-0.055, -0.0437107], [-0.045, -0.4790268], [-0.035, 0.2691879], [-0.025, 1.8747101], [-0.015, 4.5389328], [-0.005, 5.7671471], [0.005, 5.7456322], [0.015, 4.2876854], [0.025, 1.8680382], [0.035, 0.6431236], [0.045, -0.5266762], [0.055, -0.3660049], [0.065, -1.0316277], [0.075, -0.1963463], [0.085, 0.3508263], [0.095, -0.1716957], [0.105, -0.6179123], [0.115, -0.395462], [0.125, -0.6730576], [0.135, -0.9527931], [0.145, -0.4524231], [0.155, -0.1313477], [0.165, -0.3846626], [0.175, -0.6413231], [0.185, -0.6429291], [0.195, -0.7824135], [0.205, -0.8357582], [0.215, -0.0836334], [0.225, -0.6745453], [0.235, -0.6121292], [0.245, -0.6593552], [0.255, -0.7907276], [0.265, -1.3180828], [0.275, -0.5270996], [0.285, -0.9168167], [0.295, -0.7411499], [0.305, -0.2994041], [0.315, -0.8813496], [0.325, -1.2438583], [0.335, -0.5130749], [0.345, -0.0375404], [0.355, -0.2968197], [0.365, -0.0323105], [0.375, -0.5006332], [0.385, -0.5102196], [0.395, -0.3438644], [0.405, -0.592308], [0.415, -0.6244354], [0.425, -0.5683632], [0.435, -0.8403549], [0.445, -0.4165878], [0.455, 0.064312], [0.465, -0.0965958], [0.475, 0.8007812], [0.485, 1.9483337], [0.495, 2.9043903], [0.505, 2.358427], [0.515, 2.4054031], [0.525, 1.058712], [0.535, -0.0606461], [0.545, -0.2494793], [0.555, 0.3209419], [0.565, -0.1075439], [0.575, 0.2700157], [0.585, -0.0842247], [0.595, 0.3658581], [0.605, -0.0314846], [0.615, -0.1010208], [0.625, 0.5285873], [0.635, -0.538681], [0.645, -0.6213074], [0.655, -0.568058], [0.665, -0.4633484], [0.675, -0.2710991], [0.685, -0.5721779], [0.695, -0.2086296], [0.705, -0.3366547], [0.715, -0.1700153], [0.725, -0.4534035], [0.735, -0.9949188], [0.745, -0.5927048]]}
reproduce:
  command: "python3 findings/code/tic-321916531-eclipse-timing/audit.py"
  files:
    - path: findings/code/tic-321916531-eclipse-timing/sensitivity.py
      label: "Compare baseline models, apertures and near-date sampling"
    - path: findings/code/tic-321916531-eclipse-timing/apertures.csv
      label: "Mean event losses for 1 and 2 pixel radii in electrons per second"
    - path: findings/code/tic-321916531-eclipse-timing/color.py
      label: "Resample the W1 and ZTF depth ratios"
    - path: findings/code/tic-321916531-eclipse-timing/w1.csv
      label: "NEOWISE W1 profile photometry in magnitudes and visit numbers"
    - path: findings/code/tic-321916531-eclipse-timing/ztf.csv
      label: "ZTF red and green time series, BJD TDB"
    - path: findings/code/tic-321916531-eclipse-timing/audit.py
      label: "Replay eclipse and control windows with NumPy and pandas"
    - path: findings/code/tic-321916531-eclipse-timing/fits.csv
      label: "Sector centers from Gaussian fits, offsets from the trial ephemeris in days"
    - path: findings/code/tic-321916531-eclipse-timing/alerts.csv
      label: "ALeRCE alerts and barycentric times"
    - path: findings/code/tic-321916531-eclipse-timing/inputs.csv
      label: "Source addresses and archived hashes"
    - path: findings/code/tic-321916531-eclipse-timing/centroids.csv
      label: "TESS aperture centroid offsets in arcseconds"
    - path: findings/code/tic-321916531-eclipse-timing/sector16.csv
      label: "TESS 16, BJD TDB and aperture electrons per second"
    - path: findings/code/tic-321916531-eclipse-timing/sector17.csv
      label: "TESS 17, BJD TDB and aperture electrons per second"
    - path: findings/code/tic-321916531-eclipse-timing/sector18.csv
      label: "TESS 18, BJD TDB and aperture electrons per second"
    - path: findings/code/tic-321916531-eclipse-timing/sector24.csv
      label: "TESS 24, BJD TDB and aperture electrons per second"
    - path: findings/code/tic-321916531-eclipse-timing/sector56.csv
      label: "TESS 56, BJD TDB and aperture electrons per second"
    - path: findings/code/tic-321916531-eclipse-timing/sector57.csv
      label: "TESS 57, BJD TDB and aperture electrons per second"
    - path: findings/code/tic-321916531-eclipse-timing/sector58.csv
      label: "TESS 58, BJD TDB and aperture electrons per second"
    - path: findings/code/tic-321916531-eclipse-timing/sector76.csv
      label: "TESS 76, BJD TDB and aperture electrons per second"
    - path: findings/code/tic-321916531-eclipse-timing/sector77.csv
      label: "TESS 77, BJD TDB and aperture electrons per second"
    - path: findings/code/tic-321916531-eclipse-timing/sector78.csv
      label: "TESS 78, BJD TDB and aperture electrons per second"
    - path: findings/code/tic-321916531-eclipse-timing/sector83.csv
      label: "TESS 83, BJD TDB and aperture electrons per second"
    - path: findings/code/tic-321916531-eclipse-timing/sector84.csv
      label: "TESS 84, BJD TDB and aperture electrons per second"
    - path: findings/code/tic-321916531-eclipse-timing/sector85.csv
      label: "TESS 85, BJD TDB and aperture electrons per second"
  data_inputs: "MAST TESSCut, ZTF DR24, IRSA NEOWISE single exposures and ALeRCE. Public links in inputs.csv."
credit:
  observed_by: "NASA TESS, MAST, ZTF, NASA NEOWISE, JPL/Caltech and IPAC/IRSA. Gaia and DPAC for source positions."
  measured_by: "Survey teams produced the data. Eric Zhong used Sophon, Droplet and OpenAI Codex for this reanalysis."
  found_by: "ALeRCE already lists the variable and suggests eclipses. This contribution concerns the repeating cycle and wavelength dependence of the alternating depths."
data:
  survey: "ZTF, TESS, NEOWISE and Gaia"
  release: "ZTF DR24, public TESS full-frame images, NEOWISE-R single exposures and Gaia DR4"
  usage_rules: "Public archive data with attribution. Derived measurements."
known_check:
  date: "2026-12-12"
  sources: ["ALeRCE", "Gaia DR4 vari_eclipsing_binary", "AAVSO VSX", "SIMBAD", "Villanova TESS EBs", "Chen et al. 2020", "Skydex"]
  result: "Prior variable alerts and automated EA suggestion. No corresponding 1.90177-day solution identified in the checks performed. Priority remains provisional."
reported_to: "not yet"
---

## Evidence

An exploratory box search in ZTF red found 0.950893 days. A narrower search returned twice the period, about 1.90177 days. Only the doubled cycle separates the deep and shallow events. The phase and period were fixed from ZTF before testing TESS. Both ZTF bands contributed to selection. The archived [ALeRCE model](https://api.alerce.online/ztf/v1/objects/ZTF19abqpgtr/probabilities) already suggested EA among other labels. Its [multiband period features](https://api.alerce.online/ztf/v1/objects/ZTF19abqpgtr/features) include 0.30367 and 1.0 days. All 17 negative alerts coincide with our deeper windows and use the same ZTF observations.

## Measured

The primary schedule is BJD TDB 2459501.194311181 + 1.9017693969745546 times integer cycle. The shallow dip follows half a cycle later. All 13 TESS sectors have a larger median loss at primary. The mean paired difference is 2.57 electrons/s (95% sector resampling interval 2.29–2.94). Of 157 usable windows for each eclipse, 157 and 152 dim. At quarter and three-quarter phase the counts are 72/156 and 77/162. ZTF red shows 28/28 and 31/31 dimmings. The two green counts are 24/24 and 26/29.

The same times predict infrared dimming. In 755 usable NEOWISE 3.4 micron measurements across 22 visits from 2014 to 2024, the primary and secondary windows dim in 18/20 and 21/21 visits. Mean fractional light losses are 9.68% and 8.90%. The two controls give −0.61% and −0.17%. Secondary divided by primary is 0.92 (95% resampling interval 0.62–1.38). ZTF red gives 0.40 (0.34–0.47) and green 0.40 (0.29–0.52). The W1 minus red difference is +0.52 (0.21–0.98).

In the broader red TESS band the ratio is 0.52 (0.46–0.56) from all 13 sectors. The mean losses are 5.23 and 2.70 electrons per second. The two quarter-phase means are −0.05 and −0.40. Small and large aperture checks give ratios of 0.52 and 0.53. This measurement reuses the same TESS events as the timing result.

## Inferred

A candidate eclipsing binary in this blended light would explain the alternating depths. The proposed schedule distinguishes the two minima for color and spectroscopic studies. It does not establish an orbit for the close visual pair.

With stable additive contamination the ratio within each band cancels constant extra light. This exploratory color difference is consistent with differently colored eclipsed regions. Absolute temperatures and the source of each dip remain unknown.

## Confidence

The evidence for the repeating pattern is strong. Local Gaussian fits to TESS primary centers give 1.9017731 days with a 95% sector resampling interval of 1.9017686–1.9017797. Shape and systematics add uncertainty. The strongest loss pixels in the median difference images fall within 1.7 TESS pixels of the target for both dips in every sector. Two Gaia entries are 0.178 arcsec apart, far too close to identify the eclipsing source securely.

Timing and windows were fixed before checking NEOWISE. The ratio comparison was chosen after seeing the infrared magnitudes. Adjusting W1 by the median visit residual of at least four comparison stars per frame gives a ratio of 0.86. Restricting to late visits weakens the evidence. Only four visits sample both minima in W1 and ZTF red within 30 days of the W1 visit center. That comparison alone is inconclusive. When the same eclipse profiles and background models are applied across bands, W1 still has a larger ratio than visible red. The smaller difference between TESS and visible red is sensitive to the method. The intervals condition on the adopted schedule and omit survey systematics and selection. We infer neither changing eclipses nor equal infrared depths.

## Left out

TESS uses finite quality-zero cutouts. The 1.5-pixel aperture subtracts the cadence median beyond 2.5 pixels. Three sectors have negative median background-subtracted flux and two have small positive medians. All are retained in absolute units. Windows with fewer than two samples in the center or either comparison interval are excluded. ZTF uses the DR24 bad flag mask 32768. ExoFOP returned a general page and a broad catalog lookup reported a partial service failure. No exhaustive priority claim. W2 is too noisy to determine the ordering and the separate AllWISE data cover only two visits per phase. NEOWISE is a detection catalog, so missed faint exposures could bias the ratio.

## Open questions

Which source dims, and how do the intrinsic eclipse colors differ? A prior solution at the same period would change the priority assessment.

## Reproduce

Run audit.py with Python 3, NumPy and pandas from the attachment directory. Compare ±0.04 days at each phase with the mean of two TESS sidebands from 0.10 to 0.20 days away, or annual ZTF band medians outside ±0.10 days of both dips. Fit a line to the supplied TESS center offsets in days versus cycle. The plot takes the median loss relative to each sector median in 0.01-cycle bins, then the median across sectors.

Use W1 detections within 2 arcsec with positive frame quality, qi_fact and saa_sep, clear W1 artifact and Moon flags, and positive uncertainty below 0.15 mag. Group visits by gaps over 10 days and convert MJD UTC to approximate geocentric BJD TDB. Use each visit median with at least four reference points more than 0.10 days from all four trial phases. Calculate 1 minus 10 raised to −0.4 times the magnitude excess, average by visit or ZTF UTC date, and resample whole groups 20,000 times per band. The supplied W1 table includes the optional frame correction. The core ratio uses the unadjusted measurements.

For the TESS ratio, average event losses at each phase within each sector. Average the resulting values over sectors, divide secondary by primary, then resample the 13 sectors jointly 30,000 times. This uses differences in count rates, so a poorly determined total source flux need not enter the denominator.

For a common-profile check, form 0.005-day median TESS profiles per eclipse and sector, then take the median over sectors. Fit both within ±0.10 days of center with a free intercept per sector, visit or optical year. Repeat with one and two orbital harmonics. For the near-date test assign each ZTF date to the nearest W1 visit with measurements at both minima. Keep visits with both optical minima inside the time limit and weight those visits equally.

## Corrections

Initial version.
