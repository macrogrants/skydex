# HV17020 · checking the proposed linkage

HV17020 is a local tracking label for HSC17V01_020. The astrometry has been submitted to the Minor Planet Center (2026-12-21 UTC; archival verification pending). The candidature, designation and discovery credit remain open.

## Reproduce the fits

Run in a fresh Python 3.11 or newer environment from the repository root.

```bash
python3 -m pip install numpy scipy astropy jplephem
python3 findings/code/hv17020/verify_hv17020.py
```

The check uses NumPy, SciPy, Astropy and jplephem. The first run may download the JPL DE440s kernel via Astropy. For offline use, install the packages in advance and add `--kernel /path/to/de440s.bsp` using a local copy of [JPL DE440s](https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp). Astropy uses its packaged Earth orientation tables. The calculation was tested on Python 3.11.9 with NumPy 2.4.6, SciPy 1.17.1, Astropy 8.0.3 and jplephem 2.24.

The default command checks the 20 frame assignments and midpoints, refits the 17 positions from `positions.csv` three ways and compares the results with the derived tables. Run with `--write` in a scratch copy to regenerate those tables. Small numerical differences are possible across versions.

- `positions.csv` contains the 17 optical positions (15 single exposures and 2 May 2020 disjoint stacks carrying flag K), photometry, adopted uncertainties, and observed minus calculated offsets in arcseconds, positive east and north. The RA residual includes the cosine of declination.
- `input_exposures.csv` links the observations to all 20 archival frames. Times are UTC. The weight fractions refer to the effective times of the stacks.
- `orbit_summary.json` contains the solutions, state vectors, covariances, nightly displacement and omitted-position residuals.
- `may_tests.csv` records fixed-track measurements, omitted-frame tests, controls and injection results from the original image analysis.
- `catalogue_checks.json` gives dated comparison results and their scope.

The script starts from measured positions. It does not repeat the pixel extraction, injection experiment or catalogue searches. The released cutouts are display images. Use the original detector data for new measurements.

## Orbit and sensitivity to the stacks

The integrator uses the Sun, eight planets and Moon with DE440s positions, separate topocentric locations for T14 and T09, TDB dynamics, iterative light time and a six-component barycentric ICRS state. Elements refer to the J2000 ecliptic at the epoch recorded in the JSON. The two-body conversion uses the sum of the adopted gravitational parameters. The SkyDex orbit illustration uses the fitted elements and TDB Julian dates. Its Keplerian animation is illustrative.

Each axis uses the reported per-observation error in `positions.csv` plus a shared 0.025″ term per UTC night in quadrature. Formal errors come from the linearized fit without reducing them for low χ². Conservative errors, selection of high-quality frames and correlations can all affect this statistic. The formal uncertainties exclude identification errors and possible unmodelled calibration effects.

Fitting the 15 single images predicts the early and late May centroids with radial offsets of 0.036″ and 0.155″. Omitting all of 2006 from the fit gives offsets of 0.223″, 0.171″ and 0.081″ for its three positions. These are tests of the astrometric fit. The search used prior orbit information to locate the source.

## Image checks and exclusions

- The CFHT exposures on 22 August 2006 span 87.6 minutes. The z exposure is marginal. On 31 August 2011 the two centroids are only 0.132″ apart in 6.96 minutes. That pair alone provides little motion information.
- A stationary neighbour lies near the source in July 2017. The grey part of the final 17 September image is masked. The target lies within the valid region. The second 24 September detection is faint.
- Five 40 s frames on 25 May 2020 form two disjoint groups of two and three. The alignment used the expected rate. Within each group the centroid was measured on the resulting map. For each frame the weight on the normalized map scales with expected flux divided by noise. The time weights are proportional to its square. The recorded grid rounding changes the weighted times by less than 3 ms.
- The two fixed-track scores are 3.19 and 4.61. Nearby control tracks equalled or exceeded these scores in 9/7,356 and 0/7,289 cases. All five images together give 5.51 with 0/6,995 such controls. This reuses the same frames and contributes no extra position. Controls share images and sky structure, so these fractions cannot be read as global false-alarm probabilities.
- Display cutouts are resampled, smoothed and contrast stretched, north up and east left, over 12″. The late May panel is an illustrative coadd of the same three visits. Its display weighting differs from the astrometric reduction. Crosshairs mark the source or corresponding control position. Off-epoch comparison panels sample the 2006, 2011 and 2020 fields.
- Exclusions include the uneven CFHT pair of 4 August 2011, faint or isolated Subaru measurements in August and September 2017, and shallow or contaminated 26–27 May 2020 exposures. No tentative 2012, 2013, 2016 or 2019 positions enter these fits.

## What was compared

The 21 December 2026 search used the [MPC orbit catalogue](https://www.minorplanetcenter.net/iau/MPCORB/MPCORB.DAT.gz), [MPC Distant](https://minorplanetcenter.net/iau/MPCORB/Distant.txt), [MPC isolated tracklets](https://www.minorplanetcenter.net/iau/ITF/itf.txt.gz) and [JPL SBDB](https://ssd-api.jpl.nasa.gov/doc/sbdb_query.html). The catalogues overlap. Nominal orbits were compared at the 17 times. The attached log distinguishes detailed integrations from approximate foreground and isolated-tracklet checks.

For context, a separate filter on JPL asteroid entries using heliocentric osculating a > 250 AU and 50 < q < 60 AU returned 2020 MQ53, 2021 RR205 and 2026 DE92. Only 2021 RR205 had an arc of at least 365 days and condition code at most 5 in this snapshot. These cuts illustrate the importance of orbit quality. They are neither a population census nor a direct comparison with the candidate’s barycentric elements.

The earlier SkyBoT requests returned HTTP 403. No successful live SkyBoT or MPChecker clearance is claimed. Uncertain arcs, comets, unpublished submissions and work awaiting review remain possible. The searches cannot establish priority.

## Observations and analysis credits

- Canada-France-Hawaii Telescope, MegaPrime/MegaCam, public Elixir products via [CADC](https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/en/cfht/). Runs 06BT05 and 11BS12 identify QSO observers Adam Draginda and Peter Forshay in QOBSERVE. See the [CFHT MegaPrime acknowledgments](https://www.cfht.hawaii.edu/Instruments/Imaging/MegaCam/megaprimepublitext.html).
- Subaru Telescope, operated by NAOJ. [HSC-SSP PDR3](https://hsc-release.mtk.nao.ac.jp/doc/index.php/acknowledging-hsc__pdr3/) programs o17406 and o17426 list Finet, Koshida and Kikuta. The initial for S. Kikuta is inferred from the team roster. We thank the HSC collaboration, instrument, survey and processing teams and recognize the cultural, historical and natural significance of Maunakea to Hawai‘i.
- This paper is based in part on data from the Hyper Suprime-Cam Legacy Archive (HSCLA), which is operated by the Subaru Telescope. [HSCLA2020](https://hscla.mtk.nao.ac.jp/doc/acknowledgement-hscla2020/) program o20312 lists Kleyna. We thank the Subaru and NAOJ Astronomy Data Center archive teams and acknowledge the use of [Rubin software](https://dm.lsst.org/) in HSC data processing. All imaging here comes from other facilities. See [Tanaka et al. 2021](https://arxiv.org/abs/2101.05463).
- The 2006 comparison panel uses [Legacy Surveys / D. Lang (Perimeter Institute)](https://www.legacysurvey.org/acknowledgment/), DR10 r, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The image was cropped, resampled, smoothed and colour mapped for display. The other comparison fields use HSC data.
- We used ESA Gaia DR3 and DPAC products for astrometry, Pan-STARRS1 DR2 via MAST for photometry and JPL planetary ephemerides and small-body data.
- Álvaro Menjón (@alvaromenjon) directed the search and analysis. AI assistance included code, image analysis, orbit fitting, catalogue comparisons and drafting.
