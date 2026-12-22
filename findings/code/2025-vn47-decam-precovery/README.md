# Reproducing the 2025 VN47 precovery

Wentao Li (@VictorLiwentao), with AI assistance from GPT-Astra 6.3.

The [Rubin discovery](https://minorplanetcenter.net/mpec/K26/K26Y51.html) is credited to the original survey. These measurements of older images are provisional. They have not been sent to the Minor Planet Center.

## Replay

Run the following from this directory, using Python 3.12 and requirements.txt. The default report needs NumPy and pandas only.

```sh
python3 replay.py
python3 figure.py
python3 replay.py --orbit --fetch
python3 replay.py --raw --fetch
```

The last two commands use the JPL DE440s kernel. The raw command also downloads roughly 170 MB of selected public DECam detector images, Gaia queries and PS1 cutouts. For offline use, extract the optional inputs archive here so that raw-vn47/de440s.bsp and its sibling folders exist and omit --fetch. Run on Linux with one BLAS thread for repeatability. Temporary calculations leave the supplied tables intact. VizieR places request times in its headers, so an online copy may have a different hash. Compare the measured positions in that case. The scripts check the frozen controls and orbit within numerical tolerances. The displayed cutouts in stamps.csv are four 45 by 45 native detector grids in sequence, normalized by local sky scatter, sampled about the prediction rather than the fitted center. The display smooths by 0.9 pixels. Times on the plate are UT rounded to minutes.

## Selection and validation

This was a targeted, exploratory follow-up to a larger search. We screened 12 cataloged objects using [CADC SSOIS](https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/en/ssois/) and selected 2025 VN47 because of its short two-season orbit and rich public archive. We did not sample every image or conduct a complete survey. Its catalog H of 4.59 is fainter than the original bright-search threshold of 4.2. Its diameter and dynamical class are outside this claim.

* The 18 X05 observations in 2025VN47.mpc came from the [MPC observations service](https://data.minorplanetcenter.net/api/get-obs) for 2025 VN47 in OBS80 format. outer.txt contains the Dec 21 MPCORB starting elements. The [JPL record](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2025%20VN47) also began on 2025 Nov 15 and ended on 2026 Nov 12 when checked. Search terms included 2025 VN47 and K25V47N. OpenAlex returned the MPC circular, and arXiv and Zenodo returned no exact-name match. Searches do not establish worldwide priority.
* For the positional search we adopted 0.08 arcsec per Rubin coordinate. On nine DECam frames in 2019–24 we varied the dominant angular error mode of the linearized solution from −4 to +4 standard errors in 1,601 steps. Narrow minus broad Gaussian filtered pixels were divided by the robust local scatter. At each step we summed the scores after clipping each to ±6. The maximum of 39.13 at −0.54 exceeded the 1,023 translated maxima (largest 23.28). Missing pixels off the detector scored zero in this step. Detector boundaries change coverage. This is a local comparison with correlated paths, not a global probability.
* Five later positions survived the profile and centroid checks in protocol-vn.md. We used their original WCS coordinates before Gaia correction to make the frozen early prediction in states.json. The initial nine early CCDs with coverage yielded seven good centroids. The supplemental five CCDs chosen using that same path yielded five more. Some frames in red.csv missed the source due to dithering. The suffix b denotes supplemental detector choices. Forced medians used every early image with coverage, even if the Gaussian fit failed. Among 1,023 displaced paths, none matched the pooled median on the initial images or on the expanded set. One control tied in 2015 alone. A point-source profile and a median displacement of 0.13 arcsec relative to the predicted track across 12 images support the identification.
* The NOIRLab InstCal astrometry was locally translated using Gaia DR3 reference stars propagated by proper motion to each date. We did not fit stellar parallax or color refraction. The local RMS measures registration only. red.csv includes rejected frames, centroid statistics and reference counts. precovery.psv is a working table in ADES column format. Check station permissions, catalog codes, duplicates, timing and systematics before any official submission.
* We integrated a massless body with the Sun and eight planet-system barycenters from JPL DE440s. The solver uses interpolated perturbing positions, the terrestrial observatory locations in sites.txt, iterative light time and TDB. It approximates UT1 by UTC and neglects polar motion. fit.csv lists observed minus computed offsets in arcsec. The final fit uses one night's weight per date, with per-coordinate scales 0.08 arcsec for Rubin and 0.15 for DECam multiplied by the square root of the nightly count. stats.json holds barycentric states at JD 2461200.5 TDB in ICRS au and au/day, then ecliptic elements ordered a, e, q, i. Formal spreads come from 2,000 draws from the linearized covariance, conditional on the weights. Gravitational model and calibration systematics are excluded. A fit to DECam alone predicts the 18 Rubin positions within 0.45 arcsec. Rubin guided the archival search, so this reciprocal fit is a consistency check.
* Pan-STARRS1 data were checked only after freezing the combined orbit. Of 100 distinct candidate g,r,i,z exposures, 52 supplied usable central coverage in the first retrieval and 46 passed the stricter pixel masks. We averaged locally normalized values clipped to ±4 at the fixed predictions in 46 images from 19 nights. The score of 1.18 exceeded all 1,023 coherent shifts by 4–12 arcsec (maximum 0.84). Equal night weighting also put the target first. Missing coverage and correlated backgrounds limit interpretation. Individual seasons vary in strength. We did not fit PS1 centroids or extend the quoted arc with these data.

## Attribution and inputs

Thanks to the NSF–DOE Vera C. Rubin Observatory and the original observers listed in MPEC 2026-Y51. The DECam data came from the Víctor M. Blanco 4 m at CTIO through the [NOIRLab Astro Data Archive](https://astroarchive.noirlab.edu/) under 2014A-0157, 2014B-0404, 2015B-0191, 2019A-0305 and 2019B-1014. This work uses ESA Gaia and DPAC via CDS VizieR, the Pan-STARRS1 Surveys and STScI MAST, CADC, the MPC and JPL. manifest.csv and psrecords.csv record archive URLs and hashes. No private images are distributed.

## Advisory cross-checks

The Skydex checker found one [ZTF detection](https://api.alerce.online/ztf/v1/objects/ZTF24abfcwzq) 3.6″ from the first DECam coordinate. The alert was on 2024 September 3 (MJD 60556.292153), ten years after that exposure. Propagating the combined orbit to Palomar (I41) at the alert time places VN47 at RA 354.0870°, Dec −19.1565°, about 5.99° away. SkyBoT's nearest returned asteroid lay 265.9″ from the reference position. SIMBAD and several automated Gaia checks were unavailable and the automated literature step skipped the designation. The manual object searches and the Gaia DR3 image registration described above were performed separately.
