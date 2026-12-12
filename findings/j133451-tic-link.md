---
id: j133451-tic-link
name: CatWISE J133451.10+363013.0
short_description: Two TESS catalog entries 4.33 arcseconds apart likely describe one star seen 17 years apart.
claim: A single proper-motion track links TIC 22817407 and TIC 1000775719 to the same red source across infrared and optical surveys.
claim_type: link
kind: Candidate catalog cross-identification
moving: false
discoverer: Eric Zhong (@zhongeric)
discovered_date: '2026-12-12'
viewer: data-plot
coords:
  ra_deg: 203.712795
  dec_deg: 36.503638
identifiers:
- TIC 22817407
- TIC 1000775719
- 2MASS J13345117+3630172
- Gaia DR2 1472060393862149888
- Gaia DR3 1472060393862149888
- Gaia DR4 1472060393864095360
- PS1 DR2 151802037129355498
- SDSS J133451.12+363015.7
- AllWISE J133451.12+363013.9
images:
  survey: ps1
  fov_arcsec: 45
summary_rows:
- label: TIC separation
  value: 4.330″
  dim: 1998 to 2015.5
- label: PS1 motion
  value: 247 mas/yr
  dim: Mostly south
- label: Optical checks
  value: 20 / 21
  dim: Nights within 0.08″
viewer_data:
  plot:
    mode: scatter
    x_label: "Julian year"
    y_label: "North offset (arcsec) relative to +36.50365 degrees"
    series:
      - {"label": "Catalog positions", "color": "#60459c", "points": [[1998.29375, 4.1076], [2004.1286886, 2.560896], [2015.5, -0.0447128], [2016.0, -0.1593714], [2017.5, -0.511689]]}
      - {"label": "Pan-STARRS nights", "color": "#12766e", "points": [[2009.4889344, 1.38609], [2010.0948834, 1.253124], [2010.4442556, 1.171854], [2011.0612818, 1.027674], [2011.0777863, 1.0143], [2011.2987276, 0.986652], [2011.3699647, 0.973692], [2011.5010989, 0.892908], [2012.0387776, 0.77652], [2012.3198921, 0.737694], [2012.4949405, 0.705798], [2012.5715422, 0.612072], [2013.0271216, 0.580392], [2013.0681343, 0.525618], [2013.256749, 0.508806], [2014.1086312, 0.620028], [2014.1441396, 0.254124], [2014.2068989, 0.227358], [2014.2095561, 0.300042], [2014.2723184, 0.247608], [2014.3431663, 0.294768]]}
      - {"label": "NEOWISE visits", "color": "#b55727", "points": [[2013.994146, 0.65376], [2014.4752064, 0.144], [2014.9918054, 0.01548], [2015.4577186, -0.17172], [2015.9823205, 0.04464], [2016.4396634, -0.4356], [2016.9872738, -0.76464], [2017.4348119, 0.1854], [2017.9849371, -0.7047], [2018.4216529, -1.07784], [2018.9816495, -1.27404], [2019.4183833, -1.09368], [2019.9868769, -1.65636], [2020.4233732, -1.6947], [2020.984333, -0.40896], [2021.4209011, -1.62378], [2021.9830274, -1.64664], [2022.4175888, -1.81512], [2022.9861907, -1.63008], [2023.4237056, -1.73808], [2023.9833854, -2.18304]]}
reproduce:
  command: python3 findings/code/j133451-tic-link/audit.py
  files:
  - path: findings/code/j133451-tic-link/audit.py
    label: Reconstruct tangent-plane tracks and stationary, reversed and shuffled-date comparisons
  - path: findings/code/j133451-tic-link/tic.csv
    label: Two TIC v8.2 rows and positional origins
  - path: findings/code/j133451-tic-link/catalog-track.csv
    label: Survey years and east/north tangent-plane positions and predictions, arcseconds
  - path: findings/code/j133451-tic-link/optical.csv
    label: Pan-STARRS i, z and y positions in mas from the reference position
  - path: findings/code/j133451-tic-link/visits.csv
    label: NEOWISE visits in mas from the reference position
  - path: findings/code/j133451-tic-link/ps1.csv
    label: PS1 DR2 optical fit, ICRS degrees, MJD and mas/yr
  - path: findings/code/j133451-tic-link/old-position.csv
    label: Aperture radii in arcseconds, relative flux, control scatter and injected-source response
  data_inputs: TIC v8.2 within 20 arcseconds of the field. Pan-STARRS DR2 mean object 151802037129355498 and detections, IRSA NEOWISE, Gaia, 2MASS, SDSS and Legacy Surveys DR10 z.
credit:
  observed_by: 2MASS, SDSS, Pan-STARRS, Gaia and DPAC, WISE and NEOWISE, Legacy Surveys, MAST and IRSA.
  measured_by: Eric Zhong used Sophon, Droplet and OpenAI Codex to analyze public survey measurements.
  found_by: The survey catalogs already contain the source and its motion. The proposed contribution is the link between two TIC rows.
data:
  survey: TIC, 2MASS, SDSS, Pan-STARRS, Gaia, NEOWISE, Legacy Surveys
  release: TIC v8.2, PS1 DR2, Gaia DR2/DR3/DR4, Legacy DR10
  usage_rules: Public archives. Survey teams retain credit for the observations and original data products.
known_check:
  date: '2026-12-12'
  sources:
  - MAST
  - VizieR
  - Gaia crossmatches
  - SIMBAD
  - Skydex
  - arXiv
  - DataCite
  result: No explicit previous report of this TIC pair found in the checks performed. Catalog crossmatches and literature coverage are incomplete.
reported_to: not yet
---

## Evidence

[TIC 22817407](https://exofop.ipac.caltech.edu/tess/target.php?id=22817407) uses the position of 2MASS J13345117+3630172 on 18 April 1998. [TIC 1000775719](https://exofop.ipac.caltech.edu/tess/target.php?id=1000775719) uses the Gaia DR2 position at epoch 2015.5. Both rows lack proper motions in [TIC v8.2](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=IV/39/tic82). The coordinates above refer to the later entry. The object continues to move south.

## Measured

The Pan-STARRS optical solution gives −58.5 ± 3.1 mas/yr east and −240.5 ± 3.1 mas/yr north. Propagated independently, it comes within 0.194″ of 2MASS, 0.157″ of SDSS and 0.027″ of Gaia DR2. The 2MASS error ellipse is 0.22″ by 0.16″.

In the reverse test, the straight line between the two TIC epochs misses SDSS by 0.243″ and predicts 20 of 21 Pan-STARRS nights to within 0.08″. A 0.606″ outlier from a single y exposure with 0.52 aperture fill fraction remains in the calculation. The plot shows the north component. The comparison uses both coordinates.

| Archive | Visits | TIC track RMS | Best fixed RMS | Reversed dates RMS |
|---|---:|---:|---:|---:|
| Pan-STARRS | 21 | 0.139″ | 0.364″ | 0.757″ |
| NEOWISE | 21 | 0.572″ | 0.885″ | 1.597″ |

## Inferred

Use one moving source and retain both IDs as aliases when modeling this field. The TIC brightness estimates differ by 3.17 mag. They come from different fallback estimates based on J and G. This comparison cannot establish variability. The effect on any particular TESS light curve is unknown.

## Confidence

At the old position a 1.35″ radius aperture in Legacy DR10 z gives −0.15% of the moving source flux. Robust scatter across 91 controls is 0.65%. Adding a copy at 10% flux raises the measurement by 10.03%. This disfavors a comparable stationary z source. A very red, variable or unresolved contributor could remain. Neither archive matched the track in 10,000 date shuffles. The motion-selected sample, shared calibration and reused observations prevent interpreting this as a survey-wide false-alarm probability.

## Open questions

What flux should be assigned to this source in TESS apertures? How often do surveys split moving stars into entries at different epochs? Distance, metallicity and Galactic population remain open.

## Reproduce

Run the audit with Python 3, NumPy and pandas. The 53 optical detections and 202 infrared measurements reduced to 21 visits per archive use offsets relative to (203.712915°, +36.503581°). The script transforms these to the common origin (203.7128°, +36.50365°), fits no parameters to the intermediate visits and includes the outlier. Aperture tests are supplied as derived results. This is a follow-up to the [Droplet N5 search](https://github.com/zhongeric/droplet/pull/73).
