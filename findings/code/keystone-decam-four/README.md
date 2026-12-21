# Four DECam asteroid candidates

Run `python3 check.py` from this folder with Python 3.9 or later. It uses only the standard library. It recomputes the comparisons from the published residuals. For new orbit fits, use the [study supplement](https://www.keystoneintelligence.ai/research/asteroid-linkages/supplement.zip) and its instructions for acquiring the external ephemerides.

## Reading the tables

- `catalog.csv` contains one reference trajectory per candidate at MJD 60790 TDB. These are heliocentric osculating elements in J2000 ecliptic axes. The semimajor axis is in au. Inclination, ascending node, argument of perihelion and mean anomaly are in degrees. Each sky position is a representative W84 measurement at its own UTC MJD. The SPICE IDs are local numeric codes. The reference fits use 146 constraints across multiple years. The viewer draws their shapes. Use the linked kernels for propagation and alternatives.
- `positions.csv` lists the 70 selected observations from the 2025 comparison. Coordinates are ICRS degrees. Times are UTC at mid-exposure. Exposure duration is in seconds. Sigma, east, north and radial errors are in arcseconds. Errors are measured minus predicted. Fit includes the night and held excludes it.
- `sequences.csv` gives the scores for 22 candidate-night pairs. Higher scores favor a path. Still and stellar are fixed sources with different profiles. Reverse and the two rotations test other directions. The absolute rank keeps the predicted coordinates while the recentered rank allows translation. These controls do not measure the false-positive rate of the whole search.
- `years.csv` reports one omitted year per fit. The columns n and nheld count fitted and withheld constraints. Held errors and the median formal major-axis uncertainty are in arcseconds.
- `two_nights.csv` is a separate ELQUI13 experiment. The 32 inputs were 17 positions from 2013–2022 and 15 from April 2025. The July 2007 CFHT and March 2025 DECam nights were both omitted. The two March points also appear in the 70-position comparison. Do not count them twice.
- `visits.csv` gives two proposed one-hour windows per candidate in 2027. The pointing and brightness refer to the midpoint from Cerro Tololo. Recalculate for your telescope. No telescope time is implied.

## Images and source checks

The six panels show ELQUI13 on March 26, 2025. The [six exposure records](https://www.keystoneintelligence.ai/research/asteroid-linkages/march.csv) give archive links and measured coordinates. The card's coordinates refer to the first exposure. Only exposures 1374173 and 1374176 enter the 70-position sample. The panels use the same derived 40 × 40 signal grids as the [Keystone viewer](https://www.keystoneintelligence.ai/space/asteroids). A Gaussian smoothing kernel of 1.3 detector pixels and a robust local background scale make faint light visible. Each map covers the same 5″ field. Display interpolation adds no independent resolution. Native crosshairs mark measured positions. The plotted pixels contain no markers or fitted sources.

The [paper](https://www.keystoneintelligence.ai/research/asteroid-linkages) describes the initial MPC and SkyDex checks through December 16, 2026. We screened the [December 20 SkyDex snapshot](https://github.com/macrogrants/skydex/tree/14dd0a98f55a229b0192f03fd45ead89363309d2) for names, two earlier Pan-STARRS tracklet IDs and dated coordinates. We compared all four reference paths against 67,055 parsed rows within the time range screened from 2007 onward. The sample includes repeated entries, predictions, controls and field centers. We used station or spacecraft geometry where available, otherwise the geocenter, and iterated light time. The nearest row was 823″ from CHOAPA16. Unparsed data, unmerged work and unpublished observations remain outside that screen.

`skybot.csv` gives the query URLs for the first and last retained 2025 exposures of each object. We queried IMCCE SkyBoT from W84 within approximately 10 arcminutes at each exposure midpoint. All eight returned tables on December 20. The closest result was 43.842″ from CHOAPA16. Catalog updates may change these results. This is a spot check. It cannot rule out an identification with a poorly determined orbit.

December 15 marks the first joint four-candidate report in our records. It is not a claim to priority over survey observers. See the [observing teams and archive credits](https://www.keystoneintelligence.ai/research/asteroid-linkages/sources.html).

## Using the orbit fits

Each name in the orbital elements table downloads a SPICE SPK from Keystone Intelligence. The four files contain nine paths. Use the row marked `primary=1` in [kernels.csv](kernels.csv) to reproduce the reference for each candidate. The other rows show how the prediction changes when we change which detections we accept. Each row gives the local target ID, observation count, fit RMS, coverage, URL, file size and SHA-256 digest. The two tables in the finding compare different errors. The withheld-night results test predictions. The fit errors describe the points used to estimate each orbit.

| Kernel | Reference target ID | Alternative target IDs |
| --- | --- | --- |
| [ELQUI13.bsp](https://www.keystoneintelligence.ai/research/asteroid-linkages/ELQUI13.bsp) | fit_ELQUI13 1950000440 | None |
| [LIMARI15.bsp](https://www.keystoneintelligence.ai/research/asteroid-linkages/LIMARI15.bsp) | refit 1950003680 | joint 1950003681, modern 1950003682, recent19 1950003683 |
| [CHOAPA16.bsp](https://www.keystoneintelligence.ai/research/asteroid-linkages/CHOAPA16.bsp) | nominal 1950000040 | no_first 1950000041 |
| [NANC1226.bsp](https://www.keystoneintelligence.ai/research/asteroid-linkages/NANC1226.bsp) | nominal 1950005480 | free5_full 1950005481 |

The [release checksums](https://www.keystoneintelligence.ai/research/asteroid-linkages/SHA256SUMS.txt) cover each complete file. Use an isolated SPICE kernel pool. The paths cover 2007-01-01 00:00 through 2030-01-01 00:00 TDB. The geometric states are relative to the Sun (10) in equatorial J2000 axes. The orbital elements use ecliptic J2000 axes. Target IDs are local to this study.

For example, with [SpiceyPy](https://spiceypy.readthedocs.io/) installed and ELQUI13.bsp downloaded to the current directory, read the position and velocity at the catalog epoch.

```python
import spiceypy as sp

et = (60790.0 - 51544.5) * 86400.0
with sp.KernelPool("ELQUI13.bsp"):
    state, _ = sp.spkgeo(1950000440, et, "ECLIPJ2000", 10)
    print(state[:3], state[3:])  # km, km/s
```

These vectors describe motion relative to the Sun. To aim a telescope, account for the observer's position, time scale and light travel time. The [supplement](https://www.keystoneintelligence.ai/research/asteroid-linkages/supplement.zip) includes the SPK tests and the observing prediction code. Use these fits for research and follow-up planning only.

## Planning a second night

[ephemeris.csv](ephemeris.csv) contains the 888 rows from the [nightly grid](https://www.keystoneintelligence.ai/research/asteroid-linkages/nightly.csv) with a 2027 UTC midpoint and `passes=1`. They represent 385 candidate and time pairs at W84. The four reference paths account for 104, 111, 82 and 88 windows in table order. Each hour meets the modeled altitude cuts at seven samples, with the target at least 40° up, the Sun at least 18° down and the Moon at least 5° down. This checks geometry only.

Select `primary=1` and `purpose=preferred` for the eight visits in the post. Compare all rows for the same target and midpoint to see the effect of alternate fits. Join to kernels.csv on both `target` and `model`. Coordinates refer to the observer at Cerro Tololo (W84). The two signed rates are east and north in arcseconds per hour. Approximate r magnitudes depend on the assumed brightness model.

The formal ellipse semiaxes and offsets are in arcseconds. The midpoint search radius takes the largest offset from the reference plus three formal major semiaxes and 15″ across the tested solutions, with a floor of 30″. Treat this as a planning margin. It has no assigned probability. Allow extra field for motion during the hour, pointing errors and detector gaps. Recompute with the actual station and exposure times. Keep both predictions before fitting either new night.

## Data, contributors and acknowledgments

Joshua Aurich of Keystone Intelligence LLC led the study and proposed the linkages. Astra 6.3 with Codex assisted with archive searches, analysis software, figures and writing. We thank the observers, instrument teams, archive staff and institutions that made these data public. The [full acknowledgments](https://www.keystoneintelligence.ai/research/asteroid-linkages/sources.html) list the observing programs, investigators, instrument partners, funding agencies, data terms and references.

### Images and measurements

- The six images in this finding and all 70 measurements in the 2025 comparison come from DECam program 2024A-755342 (Shen, SDSS-V). The Dark Energy Survey collaboration built DECam for the Víctor M. Blanco 4 m telescope at Cerro Tololo Inter-American Observatory, part of NSF NOIRLab, operated by AURA under a cooperative agreement with NSF. We used Community Pipeline images and masks from the NOIRLab Astro Data Archive. We also thank the earlier observing teams, including HiTS, DELVE and the Legacy Surveys.
- We used data from ESA’s Gaia mission, processed by the Gaia Data Processing and Analysis Consortium (DPAC) with support from national institutions participating in the Gaia Multilateral Agreement. The NOIRLab Source Catalog via Astro Data Lab at the Community Science and Data Center supplied earlier measurements. We thank DES/DECam, BASS and their partners.
- The Canada-France-Hawaii Telescope Legacy Survey (CFHTLS, 07AL02) supplied the July 2007 images used to test ELQUI13. We thank the CFHT observing teams, the MegaPrime/MegaCam partners at CFHT and CEA/DAPNIA, and the Canadian Astronomy Data Centre (CADC), operated by NRC Canada with Canadian Space Agency support. We acknowledge the cultural significance of Maunakea to Native Hawaiians.
- The Pan-STARRS1 observers at Haleakalā reported the P115Yf1 and P11puLf positions preserved by the IAU Minor Planet Center (MPC). We thank the Pan-STARRS1 Surveys, the University of Hawaiʻi Institute for Astronomy and MAST for DR2. The proposed connection to ELQUI13 is our interpretation.
- The Zwicky Transient Facility (ZTF) collaboration observed with Palomar’s Samuel Oschin telescope. NASA/IPAC’s Infrared Science Archive (IRSA) at Caltech provided the images. We derived the stacked offsets used for LIMARI15.

### Additional tests and archive coverage

- We thank Spacewatch (Brucker et al., 2024), the Catalina Sky Survey, NASA’s Planetary Data System Small Bodies Node and the University of Maryland’s CATCH service. Sander Schouws and colleagues waived exclusive access to NASA/ESA/CSA James Webb Space Telescope program 6480, archived at STScI’s Mikulski Archive for Space Telescopes (MAST). These tests do not add observations to the four reference fits.
- Image searches used CADC’s Solar System Object Image Search and ESA’s Near-Earth Object Coordination Centre archive, including the ESA Optical Ground Station, La Sagra and Cebreros. For additional coverage information we thank NASA/ESA Hubble, the Canadian Space Agency and Defence Research and Development Canada for NEOSSat, NEAT, and NAOJ’s Subaru and Hyper Suprime-Cam teams. Archive coverage alone does not establish a detection.

### Catalog comparisons and orbit calculations

- We thank the MPC and its reporting observers, SkyDex contributors, Mathur’s archive, Lowell Observatory (ASTORB), the DECam Asteroid Database, the HiTS team and the Paris Observatory SkyBoT service. Further comparisons and coverage checks used B612 extracts, SDSS and SkyMapper via CDS/VizieR, Gaia, Fink, ZTF and NSF–DOE Rubin Observatory data.
- NASA/JPL Solar System Dynamics provided Horizons, Small-Body Identification and the DE440s and SB441 ephemerides. We used SPICE from JPL’s Navigation and Ancillary Information Facility (NAIF) and Earth orientation data from the IERS Rapid Service and Prediction Center at USNO. Keystone Intelligence produced the candidate orbits, kernels and follow-up predictions.
