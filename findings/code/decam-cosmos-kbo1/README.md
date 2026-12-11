# DECam COSMOS KBO1 (CKB1301)

## Check the orbit

Run these commands from this directory with Python 3.11. Astropy downloads JPL DE440s on first use unless the kernel is already cached.

```sh
python -m pip install -r requirements.txt
python verify_7yr_recovery.py
```

The inputs are [21 DECam positions](astrometry.psv), [eight Subaru positions](astrometry_T09_subaru_2019_2020.psv) and the [Subaru source table](hsc_observations.csv). The verifier checks the ADES positions, source selection, fit and predictions against [the reference report](results_7yr_recovery.json). Use `--output new-fit.json` to save a separate calculation.

| Test | Result |
|---|---|
| All 29 single exposures | 2,545.298 days, χ² 54.87 for 52 degrees of freedom |
| DECam plus 1, 3 and 22 January 2020 | The other five Subaru positions differ from predictions by 0.012″–0.102″ |
| Omit one Subaru night at a time | Eight offsets of 0.023″–0.123″ |

The six-parameter fit uses topocentric positions, UTC converted to TDB, light time, the Sun and eight planets. Weights come from the ADES coordinate errors. At JD 2456335.451209 TDB, the barycentric elements in the J2000 ecliptic frame are

| Element | Estimate | Formal 1σ |
|---|---:|---:|
| Semimajor axis | 46.809 AU | 0.008 AU |
| Perihelion distance | 35.2600 AU | 0.0007 AU |
| Eccentricity | 0.24673 | 0.00012 |
| Inclination | 29.4814° | 0.0002° |

The state and covariance use barycentric ICRF axes, AU and AU/day. Formal covariance is scaled by reduced χ². Shared calibration errors and blending can increase uncertainty. The viewer uses heliocentric elements, which give a perihelion distance of 35.27 AU.

**Follow-up example.** At CTIO (W84) on 15 March 2027 at 06:00 UTC, the prediction is RA 176.745105°, Dec +5.686510°. The formal 1σ ellipse has semiaxes 10.67″ and 0.087″ at 82.6° east of north. The 24-position fit has a 29.36″ major semiaxis. Allow a wider field and recompute for the actual site and time.

## How the link was tested

DECam revealed the source in a search that combined exposures along trial motions. On 12 February 2013, 5 of 64 alternative motions, 2 of 25 shuffled time sequences and 0 of 25 blank fields passed the initial cuts. None reached the candidate’s score. These local controls give no survey-wide false-alarm probability. The [exposure log](exposure_manifest.csv) explains every inclusion and rejection. The first z image stacks three frames, two of which supply positions.

Five ESO UltraVISTA Y stacks narrowed the search field. Their positions were selected from a search over distance and position and some nightly signals were weak. They carry no weight in either fit. A retrospective catalogue search on 22, 26 and 30 January found competing matches. The original search log is incomplete. This package tests the reported measurements and does not repeat the discovery search.

For the separate five-night test, require HSC `extendedness=0` and `parent_id=0`. This keeps only 1, 3 and 22 January. The test reuses selected detections. In particular, it omits 30 January, when the difference-image centroid is 0.162″ from the catalogue position.

Of 14 Subaru dates examined, eight supplied astrometry. A 28 December 2019 source was unconfirmed. Coverage or rejection records are incomplete for 28–29 November, 31 December, 19 January and 28 January. Four early visits on 2 January near a galaxy were excluded. These omissions cannot be treated as clean non-detections.

**Other epochs.** CFHT in February 2013 gave marginal support. March 2014 DECam images were shallow. The predicted positions in VST r on 15 February 2019 and HSC g on 7 April 2019 showed little signal despite useful sensitivity. A nearby peak selected in the February moving stack has a possible April counterpart in a saturated star’s halo. An independent g reference for visit 173736, CCD 102, could resolve it. Shallower checks on 23 February and 8 April 2019 and 25 February 2023 used an exploratory orbit including VISTA. None of these epochs enters the fit.

## Recheck the images

```sh
python -m pip install matplotlib Pillow
python verify_hsc_images.py --fits-dir /path/to/cutouts --out-dir replay/hsc
```

[Subaru source and image checks](hsc_observations.csv) lists visit, detector, SRC and CORR filenames, native magnitudes, Gaia offsets, image scores and hashes. Read source IDs as exact integers. [PDR3](https://hsc-release.mtk.nao.ac.jp/doc/index.php/processing__pdr3/) uses PS1 DR2. The Gaia DR3 tie uses median offsets of pointlike reference stars per detector. Gaia stars within 0.48° of (164.16°, +3.55°), with G 15–20.5 and RUWE < 1.4, were propagated to J2020.04 and matched within 0.5″ to HSC sources with no children, PSF S/N > 30 and magnitudes 16.5–21.

Use the midpoint of MJD-STR and MJD-END. Combine detector centroid errors at 0.168″/pixel, the respective robust tie scatter and 0.015″ in quadrature, with a floor of 0.035″ per axis.

1. For the eight science exposures and two off-date references, crop 141 × 141 pixels from the listed zero-based origins in CORR extensions 1–3. Preserve the primary header, mask definitions, image, mask and variance. Subtract the crop origin from CRPIX1/2 and retain SIP coefficients.
2. For the other six references use the [PDR3 cutout service](https://hsc-release.mtk.nao.ac.jp/das_cutout/pdr3/cgi-bin/cutout) with the listed query coordinates and coadd filter, `rerun=pdr3_wide`, `type=coadd`, `sw=12asec`, `sh=12asec` and image, mask and variance enabled. Use the science and template filenames from the CSV. Add `--check-hashes` only for byte-identical copies.
3. Compare the output with the [eight-night figure](../../assets/decam-cosmos-kbo1/subaru_8night_heldout_diff_qa.webp). Each column omits that night from the orbit. The raw filter uses diagonal variance weights. The local score subtracts the median of 300 nearby offsets and divides by 1.4826 times their median absolute deviation. Controls overlap. Six coadds share science-frame noise. Neither score is a Gaussian significance.

**DECam.** For the original extraction obtain the 38 MEFs with MD5 values in the exposure log from the [NOIRLab archive](https://astroarchive.noirlab.edu/) at `/api/retrieve/<md5>/`. Keep the filenames under `cosmos_20130209_z`, `cosmos_20130210_i`, `cosmos_20130211_r`, `cosmos_20130212_i` and `cosmos_20130222_i`. The separate g cutout is corroborative only. Keep `--run-controls` to reproduce the calibrated weights. The DECam extraction script also requires `requests` (and can query Gaia live if its cache is absent).

```sh
python extract_candidate.py --data-dir /path/to/decam_mef --gaia-cache replay/gaia.csv --run-controls --out-dir replay/decam
python verify_orbit.py --psv replay/decam/astrometry.psv --out-dir replay/decam
```

`results.json`, `astrometric_residuals.csv`, `orbit_clones.csv` and the legacy MPC80 file describe the four-night record. See [catalogue checks](catalogue_checks.md) for identification limits. The ADES tables are verification copies. Observer, program and photometric conventions await archival coordination before any MPC submission.

## Credits

CTIO Blanco/DECam data were obtained through NSF NOIRLab, operated by AURA for NSF (2013A-0351, PI A. Dey and 2012B-0003, PI J. Frieman). We acknowledge Subaru/HSC (o19426, PI S. Miyazaki), the HSC-SSP partners in Japan, Taiwan and at Princeton, NAOJ’s archive, ADC and CfCA, and Rubin Observatory software. We recognize the cultural significance of Maunakea to Native Hawaiians. See the [HSC collaboration and funding credits](https://hsc-release.mtk.nao.ac.jp/doc/index.php/acknowledging-hsc__pdr3/).

Other data and services include ESO UltraVISTA (179.A-2005, PI J. Dunlop), VST OmegaCAM, CFHT via CADC, ESA Gaia and DPAC, Pan-STARRS1, MPC, IMCCE and JPL.
