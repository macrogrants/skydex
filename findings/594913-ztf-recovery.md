---
id: 594913-ztf-recovery
name: "(594913) ‘Ayló’chaxnim in the 2026 dawn sky"
short_description: "An asteroid inside Venus’s orbit reappears in 25 mornings of Palomar images"
claim: "Sixty-two ZTF positions recover the known asteroid 2020 AV2 through 28 August 2026, 270.66 days beyond the last observation in the MPC record retrieved on 21 December 2026 UTC."
claim_type: recovery
kind: "Vatira asteroid"
uat: ["Asteroids", "Near-Earth objects"]
moving: true
discoverer: "James Mifflin (@JM12344321)"
discovered_date: "2026-12-20"
viewer: solar-orbit
coords:
  ra_deg: 120.9677626
  dec_deg: 26.9960202
  epoch_mjd: 61274.51305551111
identifiers: ["594913", "2020 AV2", "K20A02V", "JPL 20594913", "'Aylo'chaxnim"]
images:
  fov_arcsec: 65
  cutouts:
    - src: findings/assets/594913-ztf-recovery/aug22a.png
      label: "22 Aug 2026 at 12:18:48 UTC · ZTF r · Fixed field, north up and east left"
      crosshair: [0.6754, 0.47841]
    - src: findings/assets/594913-ztf-recovery/aug22b.png
      label: "22 Aug 2026 at 12:20:50 UTC · ZTF r · Fixed field, north up and east left"
      crosshair: [0.57448, 0.48919]
    - src: findings/assets/594913-ztf-recovery/aug22c.png
      label: "22 Aug 2026 at 12:25:46 UTC · ZTF r · Fixed field, north up and east left"
      crosshair: [0.3246, 0.52159]
    - src: findings/assets/594913-ztf-recovery/aug28.png
      label: "28 Aug 2026 at 12:27:07 UTC · ZTF r · Last position, separate field"
      crosshair: [0.49764, 0.49948]
summary_rows:
  - label: "Recovered positions"
    value: "62 on 25 nights"
    dim: "19 July to 28 August 2026 UTC"
  - label: "Beyond last MPC epoch"
    value: "270.66 days"
    dim: "Compared with the 21 December 2026 UTC retrieval"
  - label: "Six positions withheld"
    value: "0.052″ to 0.211″"
    dim: "Prediction errors on 25, 26 and 28 August"
viewer_data:
  export_pill: "2020 AV2 · Palomar recovery · 2026"
  el: {a: 0.5552913383621794, e: 0.1773461889677603, i: 15.86822558810007, node: 6.678381631839548, peri: 187.4006557972202, M0: 61.02552902668404, n: 2.381895615765689, epoch: 2461200.5}
  obs_jd: [2461240.987442111, 2461240.992476811, 2461240.997013911, 2461244.994259211, 2461244.994722211, 2461244.996631911, 2461245.989791711, 2461245.994652811, 2461246.992083311, 2461246.996053211, 2461247.000567111, 2461248.996192111, 2461249.001088011, 2461251.995347211, 2461252.003750011, 2461254.995821711, 2461254.999664311, 2461255.004294011, 2461255.995960611, 2461255.999317111, 2461256.004247711, 2461257.000451411, 2461257.005844911, 2461257.996354211, 2461257.997777811, 2461258.000266211, 2461258.002175911, 2461259.999432911, 2461260.003877311, 2461261.000520811, 2461261.005474511, 2461261.010439811, 2461262.999745411, 2461263.002615711, 2461264.001250011, 2461264.005104211, 2461264.011041711, 2461265.001250011, 2461265.005590311, 2461265.010023111, 2461266.006180511, 2461266.010636611, 2461267.004143511, 2461267.008588011, 2461267.013611111, 2461268.004270811, 2461268.008692111, 2461271.009849511, 2461271.014699111, 2461274.010300911, 2461274.014861111, 2461275.013055511, 2461275.014467611, 2461275.017893511, 2461276.010219911, 2461276.011631911, 2461278.008819411, 2461278.013680511, 2461278.018564811, 2461279.011342611, 2461279.016215311, 2461281.018831011]
reproduce:
  command: "python3 findings/code/594913-ztf-recovery/verify.py"
  files:
    - path: findings/code/594913-ztf-recovery/positions.csv
      label: "62 ZTF exposure IDs, PSF positions, reference predictions and residuals"
    - path: findings/code/594913-ztf-recovery/verify.py
      label: "Offline orbit fit and withheld-night tests using NumPy, SciPy and Astropy"
  data_inputs: "IRSA ZTF science products. Retrieve each listed psfcat.fits and corresponding sciimg.fits. Match source_id in the PSF table and add the header MAGZP for r. Use OBSMJD plus half EXPTIME in days. Compare with Horizons 594913 at I41 for the listed UTC midpoints."
credit:
  observed_by: "Zwicky Transient Facility, Palomar 48-inch Samuel Oschin telescope, program 1 (PI T. Prince)"
  measured_by: "ZTF Science Data System at IPAC provided the PSF centroids. James Mifflin used AI-assisted analysis for the archival matches and orbit checks."
  found_by: "James Mifflin (archival recovery). ZTF discovered the asteroid in January 2020."
data:
  survey: "Zwicky Transient Facility (ZTF)"
  release: "Public ZTF-3 science images and PSF catalogs from NASA/IPAC IRSA"
  usage_rules: "Public survey products. ZTF and IPAC retain credit for observations and processing. https://www.ztf.caltech.edu/ztf-public-releases.html"
known_check:
  date: "2026-12-21"
  sources: ["MPC get-obs ADES_DF for 594913", "JPL SBDB orbit 46", "JPL Horizons I41", "Gaia DR3", "Skydex"]
  result: "Known object. The MPC response contained 407 observations through 30 November 2025 at 20:43:04 UTC. JPL solution 46 had the same last date. Later submissions may be pending or absent from these services."
reported_to: "not yet"
---

## Plain-language summary

On August 22, a dot crosses 23 arcseconds of sky in seven minutes while the stars stay put. It is the asteroid **‘Ayló’chaxnim**, whose entire orbit lies inside Venus’s. We traced it across 25 mornings in public Palomar images and followed it to within 29.85° of the Sun in the sky.

## Introduction

ZTF discovered [2020 AV2 on January 4, 2020](https://academic.oup.com/mnrasl/article/517/1/L49/6665933). The [MPC observation service](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/get-obs/) and [JPL’s orbit record](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=594913) both ended on November 30, 2025 when queried. Could the next apparition be measured in ZTF’s [public archive](https://irsa.ipac.caltech.edu/Missions/ztf.html)?

## Methods

We intersected the [Horizons](https://ssd.jpl.nasa.gov/horizons/) path for Palomar (I41) with ZTF detector footprints. For 69 exposures in July and August 2026 we checked the nearest catalog source against the science image at the predicted position. We required an offset ≤1″, zero source flags, catalog signal-to-noise ≥4 and a fitted image signal at least five times the local robust scatter. Both measurements use the same exposure.

We rejected sources within 2″ of a proper-motion-adjusted Gaia DR3 position or within 1″ of a source at the same sky position in another exposure that night. We kept the image quality bits in the table. A separate two-body fit used the measured positions, light travel time and Palomar’s motion. We withheld the last three nights from the prediction test.

## Results

Of 69 positions tested, 62 passed. The median separation from Horizons was 0.204″ and the largest was 0.639″. The fit through August 23 predicted the final six measurements to within 0.211″. The last exposure on August 28 was a single detection, 0.184″ from that prediction.

The full fit gave a radial RMS of 0.171″ and aphelion of 0.65377 au. Restricting the fit to 34 images with zero quality bits gave 0.176″ and the same aphelion to five decimal places. The viewer uses JPL solution 46.

## Discussion

The final position extends the measured span by 270.66 days relative to the retrieved record. The identification was guided by the known orbit. The fit omits planetary perturbations, and its displayed precision is for comparison. Independent remeasurement against Gaia and a fresh MPC duplicate check would be needed before reporting astrometry. This entry documents a recovery only. No MPC submission has been made.
