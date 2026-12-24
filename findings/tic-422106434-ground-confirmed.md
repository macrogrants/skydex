---
id: tic-422106434-ground-confirmed
name: TIC 422106434 (TYC 3986-02206-1)
short_description: "Solar-type star near V345 Lac whose 9.53-day eclipses were confirmed from the ground"
claim: "TIC 422106434 (TYC 3986-02206-1, BD+54 2753, V = 9.96) is a newly reported Algol-type eclipsing binary with P = 9.5336135 d, a 0.410 mag primary, and a 0.159 mag secondary at phase 0.523. Ground-based photometry from Setúbal, Portugal, on 2026 October 31 to November 1 recorded the primary at BJD(TDB) 2461345.5292, 0.416 mag deep and 3.8 min after the TESS prediction, confirming the eclipse on this star."
claim_type: new discovery
kind: eclipsing-binary
uat:
  - Eclipsing binary stars
  - Light curves
moving: false
discoverer: "Sean League, Alexandre Santana"
discovered_date: "2026-10-14"
viewer: data-plot
images:
  cutout: findings/assets/tic-422106434-ground-confirmed/finder_close.webp
  cutout_label: "Close finder chart, 8 × 8 arcmin, DSS2 red (N up, E left); TIC 422106434 marked in red"
  fov_arcsec: 480
  survey: auto
  blink_surveys:
    - dss2
    - ps1
  scale_label: "1 arcmin bar"
  figure: findings/assets/tic-422106434-ground-confirmed/ground_lightcurve.webp
  figure_caption: "Ground-based light curve of TIC 422106434 from Setúbal on 2026 October 31 to November 1; comparison stars stay level while the target fades to 0.682 of its opening light."
coords:
  ra_deg: 335.715958
  dec_deg: 55.613864
  epoch_mjd: null
identifiers:
  - TIC 422106434
  - TYC 3986-02206-1
  - BD+54 2753
  - Gaia DR3 2005947815437527808
  - 2MASS J22225190+5536497
summary_rows:
  - label: TESS ephemeris
    value: "P = 9.5336135 d"
    dim: "±0.00001 d; T0 = BJD(TDB) 2458742.850134; 16 primary minima, rms 4.8 min"
  - label: TESS sectors
    value: "16, 17, 56, 57, 83, 84"
    dim: "QLP light curves"
  - label: Primary eclipse
    value: "0.410 mag (TESS)"
    dim: "0.416 mag from the ground; 2.11 h below 80%; full fade about 4.4 h"
  - label: Secondary eclipse
    value: "0.159 mag at phase 0.523"
    dim: "not yet checked from the ground"
  - label: Ground minimum
    value: "BJD(TDB) 2461345.5292"
    dim: "2026-11-01 00:37 UTC; O−C +3.8 min (cycle 273)"
  - label: Distance
    value: "138.3 pc"
    dim: "±0.3 pc; Gaia parallax 7.230 ± 0.015 mas"
viewer_data:
  plot:
    mode: timeseries
    title: "Ground-based primary eclipse, Setúbal, 2026 October 31 to November 1"
    x_label: "Hours from predicted primary (BJD(TDB) 2461345.5266)"
    y_label: "Relative flux (opening light = 1)"
    series:
      - label: "TIC 422106434 (ground, 90 s)"
        color: '#163f62'
        style: points
        points:
        - [-2.391, 1.005, 0.0014]
        - [-2.366, 1.011, 0.0015]
        - [-2.341, 1, 0.0014]
        - [-2.316, 1, 0.0014]
        - [-2.291, 0.9983, 0.0014]
        - [-2.266, 0.9931, 0.0014]
        - [-2.241, 0.9964, 0.0014]
        - [-2.215, 0.9892, 0.0014]
        - [-2.19, 0.9959, 0.0014]
        - [-2.165, 0.9812, 0.0014]
        - [-2.14, 0.9793, 0.0014]
        - [-2.115, 0.9831, 0.0015]
        - [-2.09, 0.9793, 0.0014]
        - [-2.065, 0.9785, 0.0015]
        - [-2.04, 0.9717, 0.0014]
        - [-2.015, 0.9696, 0.0014]
        - [-1.99, 0.9613, 0.0014]
        - [-1.964, 0.967, 0.0014]
        - [-1.939, 0.9572, 0.0014]
        - [-1.914, 0.9546, 0.0014]
        - [-1.889, 0.9508, 0.0014]
        - [-1.864, 0.9486, 0.0014]
        - [-1.839, 0.9432, 0.0014]
        - [-1.814, 0.9421, 0.0015]
        - [-1.789, 0.9429, 0.0014]
        - [-1.764, 0.9325, 0.0015]
        - [-1.739, 0.9306, 0.0014]
        - [-1.713, 0.9231, 0.0014]
        - [-1.688, 0.9199, 0.0014]
        - [-1.663, 0.9159, 0.0014]
        - [-1.638, 0.9139, 0.0014]
        - [-1.613, 0.9062, 0.0014]
        - [-1.588, 0.9079, 0.0014]
        - [-1.563, 0.8981, 0.0014]
        - [-1.538, 0.9009, 0.0014]
        - [-1.513, 0.8887, 0.0014]
        - [-1.488, 0.8934, 0.0014]
        - [-1.462, 0.8828, 0.0014]
        - [-1.437, 0.8818, 0.0014]
        - [-1.412, 0.8752, 0.0014]
        - [-1.387, 0.873, 0.0014]
        - [-1.362, 0.8668, 0.0014]
        - [-1.337, 0.8602, 0.0014]
        - [-1.312, 0.8574, 0.0014]
        - [-1.287, 0.8468, 0.0014]
        - [-1.262, 0.8498, 0.0014]
        - [-1.237, 0.8411, 0.0014]
        - [-1.211, 0.8389, 0.0014]
        - [-1.186, 0.8311, 0.0014]
        - [-1.161, 0.8252, 0.0014]
        - [-1.136, 0.8214, 0.0014]
        - [-1.111, 0.8203, 0.0014]
        - [-1.086, 0.8127, 0.0014]
        - [-1.061, 0.8087, 0.0014]
        - [-1.036, 0.8052, 0.0014]
        - [-1.011, 0.7983, 0.0014]
        - [-0.986, 0.7973, 0.0014]
        - [-0.96, 0.7887, 0.0014]
        - [-0.935, 0.7846, 0.0014]
        - [-0.91, 0.7824, 0.0014]
        - [-0.885, 0.78, 0.0014]
        - [-0.86, 0.7697, 0.0014]
        - [-0.835, 0.7699, 0.0014]
        - [-0.81, 0.7666, 0.0014]
        - [-0.785, 0.7614, 0.0014]
        - [-0.76, 0.7607, 0.0014]
        - [-0.735, 0.7534, 0.0014]
        - [-0.709, 0.7452, 0.0014]
        - [-0.684, 0.7426, 0.0014]
        - [-0.659, 0.7402, 0.0014]
        - [-0.634, 0.7369, 0.0014]
        - [-0.609, 0.736, 0.0014]
        - [-0.584, 0.7286, 0.0014]
        - [-0.559, 0.7267, 0.0014]
        - [-0.534, 0.7206, 0.0014]
        - [-0.509, 0.7205, 0.0014]
        - [-0.483, 0.7183, 0.0014]
        - [-0.458, 0.7085, 0.0014]
        - [-0.433, 0.7077, 0.0014]
        - [-0.408, 0.7058, 0.0014]
        - [-0.383, 0.7061, 0.0014]
        - [-0.358, 0.6991, 0.0014]
        - [-0.333, 0.7003, 0.0014]
        - [-0.308, 0.6994, 0.0014]
        - [-0.283, 0.6926, 0.0014]
        - [-0.258, 0.6926, 0.0014]
        - [-0.232, 0.6909, 0.0014]
        - [-0.207, 0.6926, 0.0014]
        - [-0.182, 0.6836, 0.0014]
        - [-0.157, 0.6874, 0.0014]
        - [-0.132, 0.685, 0.0014]
        - [-0.107, 0.6873, 0.0014]
        - [-0.082, 0.6861, 0.0014]
        - [-0.057, 0.684, 0.0014]
        - [-0.032, 0.6806, 0.0014]
        - [-0.007, 0.6801, 0.0014]
        - [0.019, 0.6788, 0.0014]
        - [0.044, 0.6725, 0.0015]
        - [0.069, 0.6812, 0.0014]
        - [0.094, 0.6818, 0.0015]
        - [0.119, 0.6833, 0.0015]
        - [0.144, 0.6769, 0.0015]
        - [0.169, 0.6832, 0.0015]
        - [0.194, 0.6809, 0.0015]
        - [0.219, 0.6821, 0.0015]
        - [0.244, 0.6832, 0.0015]
        - [0.27, 0.6874, 0.0015]
        - [0.295, 0.6859, 0.0015]
        - [0.32, 0.6889, 0.0015]
        - [0.345, 0.6885, 0.0015]
        - [0.37, 0.6875, 0.0015]
        - [0.395, 0.6928, 0.0016]
        - [0.42, 0.7017, 0.0015]
        - [0.445, 0.696, 0.0016]
        - [0.47, 0.7016, 0.0016]
        - [0.495, 0.7078, 0.0016]
        - [0.521, 0.7024, 0.0015]
        - [0.546, 0.7015, 0.0016]
        - [0.571, 0.7154, 0.0016]
        - [0.596, 0.7146, 0.0016]
        - [0.621, 0.7169, 0.0016]
        - [0.646, 0.716, 0.0016]
        - [0.671, 0.7195, 0.0016]
        - [0.696, 0.7273, 0.0016]
        - [0.721, 0.7252, 0.0016]
        - [0.746, 0.7342, 0.0017]
        - [0.771, 0.7352, 0.0016]
        - [0.797, 0.747, 0.0017]
        - [0.822, 0.7421, 0.0017]
        - [0.847, 0.7464, 0.0017]
        - [0.872, 0.7509, 0.0017]
        - [0.897, 0.759, 0.0017]
        - [0.922, 0.764, 0.0017]
        - [0.947, 0.7644, 0.0017]
        - [0.972, 0.7698, 0.0017]
        - [0.997, 0.7799, 0.0018]
        - [1.023, 0.7769, 0.0018]
        - [1.048, 0.7853, 0.0018]
        - [1.073, 0.7937, 0.0018]
        - [1.098, 0.7929, 0.0018]
        - [1.123, 0.8063, 0.0018]
        - [1.148, 0.8096, 0.0019]
        - [1.173, 0.8062, 0.0018]
        - [1.198, 0.8116, 0.0019]
        - [1.223, 0.8112, 0.0019]
        - [1.248, 0.8146, 0.0019]
        - [1.274, 0.8251, 0.0019]
        - [1.299, 0.8349, 0.0019]
        - [1.324, 0.8405, 0.0019]
        - [1.349, 0.8448, 0.002]
        - [1.374, 0.8481, 0.0019]
        - [1.399, 0.8543, 0.002]
        - [1.424, 0.8587, 0.002]
        - [1.449, 0.8584, 0.002]
reproduce:
  command: null
  files:
    - path: findings/code/tic-422106434-ground-confirmed/TIC422106434_measurements.tsv
      label: "AstroImageJ ground-based measurement table, Setúbal, 31 October to 1 November 2026"
  repo: null
  data_inputs: "TESS QLP light curves from MAST (sectors 16, 17, 56, 57, 83, 84); ground-based series by A. Santana, STB Astro Observatory, Setúbal"
credit:
  observed_by: "NASA TESS (QLP); Alexandre Santana, STB Astro Observatory, Setúbal, Portugal (ground-based photometry, 8-inch Newtonian, IMX533, UV/IR cut filter)"
  measured_by: "Sean League (TESS minima, ephemeris, and ground-series timing and depth); Alexandre Santana (AstroImageJ measurements)"
  found_by: "Sean League (TESS eclipses, research note of 14 October 2026); ground confirmation by Sean League and Alexandre Santana"
data:
  survey: "TESS; ground-based photometry"
  release: "TESS Quick-Look Pipeline (QLP) light curves; Gaia DR3"
  usage_rules: "Public NASA MAST and ESA Gaia archive products; ground-based data from the authors."
known_check:
  date: "2026-12-24"
  sources:
    - "SIMBAD (IDIA mirror), by TIC ID and 60 arcsec cone: BD+54 2753, object type Star (G0V); no variable or eclipsing-binary classification"
    - "AAVSO VSX (VizieR B/vsx mirror at CfA), 90 arcsec cone: 3 entries, all different stars (Gaia DR3 2005947811125936512 ROT at 22 arcsec; Gaia DR3 2005947815441752320 S at 30 arcsec; ZTF J222259.62+553718.6 BY at 71 arcsec); none on TIC 422106434"
    - "ExoFOP-TESS: 0 TOIs, 0 CTOIs, 0 planet parameters, 0 files, 0 time-series observations"
    - "arXiv API, OpenAlex, Zenodo: 0 records matching TIC 422106434 or BD+54 2753"
    - "Skydex llms.txt index, findings/*.md, and findings/_aliases.json: 0 matches by TIC ID, Gaia DR3 ID, or position (within 10 arcmin)"
    - "Sean's earlier checks (21 November 2026): not in the Villanova TESS EB catalogue; no VSX or GCVS entry within 5 arcsec"
  result: "No catalog, literature, or Skydex entry describes TIC 422106434 as an eclipsing or variable star as of 2026-12-24."
reported_to: "not yet (a VSX draft was saved on 2026-10-15 but has not been submitted; not in the public VSX index)"
---

## Plain-language summary
TIC 422106434 is a nearby Sun-like star in Lacerta that fades by about a third every 9.53 days when a companion passes in front of it. A ground-based telescope in Portugal caught one of these eclipses at the predicted time, with the same depth and duration seen by TESS, confirming that this star is an eclipsing binary.

## Introduction
Sean League found primary and secondary eclipses on TIC 422106434 in public TESS QLP light curves of the 1.105–1.20 degree ring around V345 Lacertae (research note, 14 October 2026). The star had not been observed in eclipse from the ground and was not listed as a variable.

## Methods
Sixteen primary minima in TESS sectors 16, 17, 56, 57, 83, and 84 give BJD(TDB) = 2458742.850134 + 9.5336135 E. Alexandre Santana observed the predicted primary from STB Astro Observatory on the night of 2026 October 31 to November 1 with an 8-inch Newtonian, an IMX533 camera, and a UV/IR cut filter (154 exposures of 90 s). The 12 arcsec aperture excluded the G = 15.0 neighbor 22 arcsec away, and three comparison stars formed the ensemble.

## Results
The ground minimum is BJD(TDB) 2461345.5292, 3.8 min later than the prediction and inside the 4.8 min scatter of the TESS timings. The star fell to 0.682 of its opening light (0.416 mag) and stayed below 80% for 2.11 h, matching the TESS primary (0.410 mag, 2.11 h). The comparison stars stayed level. The secondary of about 0.16 mag falls at phase 0.523, giving e cos ω = 0.036, so the orbit is eccentric.

![Ground-based primary eclipse of TIC 422106434 from Setúbal](assets/tic-422106434-ground-confirmed/ground_lightcurve.webp)

## Discussion
One ground minimum does not revise the period, and the secondary eclipse has not yet been checked from the ground. The individual masses, radii, and spectral types are still open, and Gaia DR3 shows strong radial-velocity variability (amplitude about 97 km/s) but publishes no orbit. A ground light curve of the secondary eclipse and a radial-velocity orbit would measure the component masses and confirm the eccentricity.
