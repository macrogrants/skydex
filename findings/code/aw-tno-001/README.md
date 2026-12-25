# AW-TNO-001 • checking the proposed identification

Andy Ward, 25 December 2026. This label is local. The MPC identification proposal concerns the nine existing 2019 Subaru tracklets only. The early HSC peaks, DECam predictions and contrast maps must not be reported as new astrometry without independent measurement.

## Check the four reported contrasts offline

Run from this directory with Python 3.10 or later. No network access or additional packages are required for this step.

    python verify.py

Each row of the dated control tables describes one offset east and north, in arcseconds, applied to the whole predicted path. The first row tests zero offset. Remaining rows form a one-arcsecond grid at radii of 7–19 arcsec. Values are nightly aperture residuals divided by their local scatter. Blanks indicate inadequate coverage. The larger tables are split by date across two files. The labels s16, s17, j18 and s18 denote Aug–Dec 2016, Aug–Dec 2017, Jan 2018 and Aug–Nov 2018 respectively. January continues the 2017 season.

The script combines the nightly samples using the weights in nights.csv, clips at six units and requires at least 65% of squared weight. It checks the target and the strongest valid translated path against scores.csv. The August 2017 date without a valid target is excluded from the target night count. Control paths and reference images are correlated. None of these counts gives a calibrated false alarm probability.

## Refit the positions

The 36 lines in subaru-2019.txt retain the original [MPC ITF](https://data.minorplanetcenter.net/iau/ITF/itf.txt.gz) records. Download [JPL DE440s](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp) into a scratch directory. Replace the last argument below with the path to that file.

    python -m pip install numpy scipy pandas pyerfa jplephem
    python fit.py de440s.bsp

The script uses a barycentric numerical integration, observatory parallax and light time. The displayed elements are heliocentric, referred to the J2000 ecliptic, with a TDB epoch and angles in degrees. The 2019-only solution supplies the orbit viewer. Its elements are illustrative because 66 days constrain a small fraction of a distant orbit. The assumed 0.16 arcsec per-coordinate scale gives equal weights. See residuals.csv and heldout.csv for residuals and predictions with one night omitted.

The optional second solution adds six provisional peaks selected in [HSC PDR3 Wide](https://hsc-release.mtk.nao.ac.jp/das_cutout/pdr3/) warps using the visit IDs, bands, sky positions and UTC midpoints in early-peaks.csv. That solution spans 1,832 days only if the associations are correct. Its small residuals are conditional on that selection.

## Remeasure the DECam exposures

The exposure table decam.csv includes all 310 selected intensity images, original URLs, reference URLs, detector coordinates, trial positions, timing, aperture values and exclusions. The public products are from [NOIRLab](https://astroarchive.noirlab.edu/) and [Legacy Surveys DR10 South](https://www.legacysurvey.org/dr10/). Programme IDs include 2012B-0001 (DES), 2018B-0108 and 2018B-0907. The W84 trial positions are predictions. For an optional large download, use a fresh scratch directory with several GB free.

    python -m pip install numpy scipy pandas astropy
    python photometry.py scratch --groups s16 --fetch

Omit the groups option for all periods. Omit the fetch option when the generated stamps are already present. The script will flag changed source bytes. Check any differences before interpreting them. The local replay was tested from the retained detector stamps. Remote archive products and service availability can change.

Each stamp contains 199 by 199 native science pixels and a resampled same-filter reference. Aperture radius is 0.7 seeing FWHM, bounded to 2.15–6 pixels. The sky annulus spans 1.5–2.3 FWHM. A robust reference scale is fitted outside 6 arcsec. Weights use the expected flux for g, r, i, z magnitudes of 26.28, 25.53, 25.05 and 24.81 and the measured noise. Samples within a night are clipped at four local scatter units. Eight images failed the detector-edge cut and one lacked calibration. Another 14 lacked a valid aperture at the target.

The 71 by 71 maps are aperture responses sampled at 0.15 arcsec intervals, displayed north up and east left. All four use the same linear display limits of −2.65 to +7.35. The central path was used even where a nearby point looked brighter. The maps do not show a resolved diameter.

## Selection and cross-checks

The reference track combined the six possible earlier peaks with the 2019 positions. The displacement selected in 2017 was propagated to the other epochs before inspecting the 2016 target flux. The off_e and off_n columns give the actual applied offsets at each exposure. The 2016 criterion was recorded locally before measuring the target, without an external timestamp. The 2017 score reuses the data that selected the path.

A retrospective search selected a trajectory using 2019 positions and 2017 pixels, without the earlier Subaru astrometry. This trajectory predicted a 2016 score of 8.47. The original image windows had already been selected. At the extrapolated 2014–15 location the score was only 0.04. Allowing a 2 arcsec search gave a peak 1.26 arcsec west and 0.36 arcsec south. The supplementary early-search and second-orbit-test tables record these checks. The compact scripts start with fixed paths and the six candidate peak positions. They do not repeat the original discovery search.

On 25 December 2026 the ITF snapshot at 16:28 UTC contained all 36 observations. The nominal orbit screen used 9,711 MPCORB elliptic solutions reaching at least 22 au and 9,525 JPL SBDB asteroids with semimajor axis above 22 au. A separate search of the June 2026 unnumbered archive had no optical match within 10 arcsec after date and sky cuts. The same search recovered 30 observations within 1 arcsec of 2015 TN363. We also checked [Giorgi, Table S5](https://doi.org/10.5281/zenodo.25157200).

A SkyBoT query at Subaru (T09), JD 2458816.84, RA 36.1431 deg and Dec −4.5117 deg, radius 0.35 deg, returned 12 objects. The closest was 2012 KR2 at 350.8 arcsec. The known TNO 2015 TN363 appeared at 1001.5 arcsec. These are separations from the query centre. The initial Skydex repository scan and later text updates through c06320926abe yielded no exact tracklet match. This is a bounded search. Inaccurate orbits, different labels, unpublished submissions and new designations remain possible.

Skydex also flagged 16 entries because their reference coordinates are within two degrees of the November 2019 position. The report in proximity.csv gives the reference coordinates and the angular distance to both nominal geocentric paths at each entry's own MJD. The epochs range from 2014 to 2026. The closest of the 15 dated comparisons was 1.44 degrees away. The remaining entry is a list of high-redshift galaxy pairs with no reference epoch. This check compares the featured point in each entry and does not exclude every member of every batch. It was run locally with the Skydex checker in offline mode. The checker's online catalogue suite remains outstanding.

Credit goes to the original MPC submitters, the Subaru Telescope operated by NAOJ, the HSC collaboration, the DECam teams and CTIO, NOIRLab, the Dark Energy Survey, the Legacy Surveys, IMCCE, the MPC and NASA/JPL. Analysis and packaging used OpenAI Codex.
