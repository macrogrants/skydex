# Rechecking the fade of HSC 44261340

The target position comes from [Craig Vander Galien’s report](https://doi.org/10.5281/zenodo.25269907), ICRS 169.553735°, −32.828286°. The second source lies 0.0643″ west and 0.2774″ north. This analysis revisits the [first infrared follow-up](https://skydex.org/ngc-3621-hsc-44261340-fade#followup-vlt-spitzer-jwst-bolometric-collapse) using a new reduction of archival observations. The two reductions share data.

## Check the published tables

From this directory, run the following with standard Python. No image downloads are needed.

```sh
python3 quick_check.py
```

## Remeasure the images

Use a fresh Python 3.12 environment and a system with gzip that can decode Unix compress files. Allow at least 4 GB of free space. The [manifest](inputs.csv) lists URLs, uncompressed file sizes and SHA-256 hashes for 130 FITS files totaling 2.57 GB.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run.py --fetch
```

The default workspace is `ngc3621-work` under the current directory. Use a dedicated directory containing only these inputs and outputs. To supply downloaded files, put uncompressed FITS files named as in the manifest in a separate folder and pass `--work-dir FOLDER`. Omitting `--fetch` disables downloads. The script checks hashes. If the archive reprocesses an exposure, inspect the version difference before deciding whether to use `--allow-changed`. Use a fresh directory after any change of inputs.

The run produces CSV tables, per-stage logs and two PNG figures. The published montage is a WebP compression of images.png. The dust figure is models.png. To reproduce just the calculations with the quoted MIRI inputs, use `.venv/bin/python sed.py`.

## Reading the results

- **Hubble.** [acs.csv](acs.csv) contains rates in electrons per second on a common F814W zero point of 25.953794 AB. The column suffix is aperture radius in pixels. Compare the four j8 and four je frames by median. Neighbor light and the sky estimate limit the accuracy. Registration uses field sources outside the central arcsecond.
- **VLT.** [ks.csv](ks.csv) reports relative 0.30″ aperture signals after scaled median sky subtraction and registration to ACS. Divide scaled_epoch by early for each flux ratio. The suffix in each group is the detector integration time in seconds. [injections.csv](injections.csv) uses the final stacks and scales the empirical stellar profile by the 2004 target signal and a random field-star scale ratio. The test measures recovery in the existing background. It does not model losses earlier in image processing. [opt_controls.csv](opt_controls.csv) compares 1999 FORS1 (obs0) and 2009 FORS2 (obs1, obs3) with Hubble using field-fitted linear combinations of blurred I and V images. x and y run east and north in arcseconds. vi is a count ratio. The indices are approximate relative signals. Other red stars are also faint in the 2009 filter, so that epoch gives no firm date.
- **Spitzer.** [irac1.csv](irac1.csv) and [irac2.csv](irac2.csv) give 1.5″ and 2.4″ aperture differences in μJy with a 4.2–6.0″ sky annulus. The alignment fit estimates a diagnostic gain while retaining the pipeline flux scale. Both 2004 visits (AORs 5507840 and 5507584) cover the position. Subtracting the 19-date warm median removes any steady light. Applying approximate [IRAC handbook](https://irsa.ipac.caltech.edu/data/SPITZER/docs/irac/iracinstrumenthandbook/17/) corrections with a different sky annulus of 2.4–7.2″ to the combined 2.4″ measurement gives 11.31 and 10.97 μJy with field scatter of 2.76 and 2.09 μJy. The aperture dependence and outliers in 204 control apertures limit significance estimates.
- **Webb.** [miri.csv](miri.csv) lists the uncorrected 0.25″ cores and the larger [STScI 70% apertures with corrections](https://jwst-docs.stsci.edu/jwst-mid-infrared-instrument/miri-performance/miri-zero-magnitude-flux-densities-aperture-corrections-and-color-corrections). The repeated rows vary the control radius. The 7.7 μm fit after a local registration shift favors the target over the neighbor, with about 0.07″ residual offset. At 21 μm the [0.685″ PSF width](https://jwst-docs.stsci.edu/jwst-mid-infrared-instrument/miri-performance/miri-point-spread-functions) leaves substantial blending uncertainty. Local scatter in all tables is 1.4826 times the median absolute deviation, including actual structures and sources. It is not a Gaussian significance.
- **Dust.** The examples use nominal wavelengths, isotropic luminosities, and 6.64 Mpc. The plotted models use the earlier 8.2 and 24.2 μJy values. A 297 K blackbody gives 9,855 solar luminosities. A mathematical alternative assigns 8,749 solar luminosities to 314 K and 30,251 to 60 K. The cooler component would need a blackbody radius of about 7,500 AU, or around 1,800–3,200 km/s if it expanded from the star for 20–11 years. These examples do not establish a physical shell. Testing one requires dust opacities, geometry, mass and an expansion history. No simultaneous 2024 near-infrared upper limits are assumed.

Data credits include NASA/ESA HST ACS GO 9492 and 17189, ESO VLT FORS1, FORS2 and ISAAC, NASA Spitzer SINGS and SPIRITS, and NASA/ESA/CSA JWST MIRI GO 3707. The data sources are MAST, ESO and IRSA. OpenAI Codex carried out the reanalysis and prepared the text, code and figures.
