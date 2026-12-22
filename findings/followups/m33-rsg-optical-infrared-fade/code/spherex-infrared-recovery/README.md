# SPHEREx sees a wavelength-dependent recovery at the M33 red supergiant position

Wentao Li (@VictorLiwentao), with AI assistance from GPT-Astra 6.3. Prepared 22 December 2026 UTC. Local follow-up draft for [the M33 fading report](https://skydex.org/m33-rsg-optical-infrared-fade).

**Near 1 μm, the light at LGGS J013310.71+302714.9 increased by about 36% from summer 2025 to winter 2025–26, and was still about 30% above baseline in summer 2026.** Each increase was larger in absolute magnitude than any of 19 nearby control stars. This is a new data set from a third observatory in addition to ZTF and Las Cumbres. The shortest wavelength range overlaps red optical passbands. A smaller increase is visible through about 2.4 μm. The longer bands merit more visits. The images measure the unresolved position and cannot establish a cause.

## Reproduce

In this directory run the following under Python 3.12. Use a working copy because the scripts regenerate output tables.

```sh
export OPENBLAS_NUM_THREADS=1
python -m pip install -r requirements.txt
python replay.py
```

The default replay recomputes 15 detector and visit comparisons from six detector tables and the aperture measurements. It also writes a figure and verifies the supplied summary. For an independent pixel extraction run `python replay.py --images`. It requests the 360 public cutouts in manifest.csv (about 1.45 GB), verifies checksums and recomputes the photometry. Optional offline input pack m33-spherex-inputs.zip extracts here with a raw/ subdirectory. The reduced files retain all pixels and only the rows of the effective PSF table used by our sky positions. Running slim.py on original downloads creates this reduced copy. A fresh scan of the reduced files reproduced all 10,923 accepted source measurements from the original cutouts at the recorded precision. Checksums can change if IRSA reprocesses the files.

## Archive inputs and status

* IRSA [Simple Image Access](https://irsa.ipac.caltech.edu/SIA) with COLLECTION=spherex_dr1 or spherex_qr3 and POS=CIRCLE 23.294458 30.454083 0.001 returned 241 and 119 images. Each IBE cutout request used center=23.294458,30.454083 and size=0.12 degrees. All 360 downloads succeeded. We retained 349 target fits and 58 of 61 detector 1 target fits. Pass 0 covers 15 July–17 August 2025, pass 1 covers 27 December 2025–28 January 2026 and pass 2 covers 16 July–7 August 2026. DR1 covers the first two passes. QR3 covers the third. [IRSA](https://irsa.ipac.caltech.edu/data/SPHEREx/docs/overview_qr.html) describes their common processing.
* [IRSA TAP](https://irsa.ipac.caltech.edu/TAP/) supplied fp_psc (tmass.csv, 109 entries) and allwise_p3as_psd (allwise.csv, 346 entries) within 0.06° of that center. Columns in the files have their original catalog names. The nearest 2MASS source 01331067+3027146 lies 0.11″ from the optical position. We use the optical coordinates from the original finding. The nearest next 2MASS source is 15.64″ away, but fainter optical objects exist inside a single SPHEREx pixel.
* Searches of the Skydex index, OpenAlex and arXiv for the LGGS and 2MASS coordinates with SPHEREx returned no specific earlier report of this change. The name search is limited by indexing and alternate designations. We make no claim of priority. [Massey et al. 2021](https://doi.org/10.26093/cds/vizier.51610079) list M33 object 1675. [Alexeeva and Zhao 2022](https://doi.org/10.3847/1538-4357/ac38ab) report nebular emission here.

## Measurement

The primary comparison and wavelength pairing are recorded in plan.md and windows.md. Neighbor positions come from 2MASS in increasing K magnitude followed by AllWISE with W1 brighter than 15.5. Retain a position only if it lies at least 6″ from those already included. Fit the target and comparison sample within 151″, with 2MASS J ≤16.8 and K ≤15.6. Use the cutout WCS with SIP for the sky position, and the WAVE-TAB transformation without SIP for wavelength and bandwidth. Select the nearest [effective PSF](https://caltech-ipac.github.io/irsa-tutorials/spherex-psf/) zone for each source using parent detector coordinates. Cubically sample its 5× oversampled model at native pixels and multiply by 25.

Use the IMAGE and VARIANCE arrays and keep pixels free of FLAGS except SOURCE. Convert MJy/sr to nominal mJy per pixel with the WCS area. Fit a 9×9-pixel scene with a tilted plane, the target, and contributing nearby catalog positions whose model peaks in usable pixels exceed 0.07. Require 30 usable pixels, target model sum ≥0.78 and peak ≥0.09. The primary fit weights by inverse variance. The alternate fit uses a 7×7 region with constant sky, equal weights and at least 16 pixels. Stars are represented only by their locations. No catalog brightness is imposed on the fits. The scene is incomplete. The median target reduced χ² is about 3 on the first detector and 8 on the fourth. Formal errors exclude crowding and correlated structure.

Detector tables list per-frame flux and alt in mJy, statistical noise estimate stat, wave and bw in μm, WCS angle in degrees, fit diagnostics, date in MJD, passid and detector d. In each detector, pair distinct frames once per comparison by minimizing absolute wavelength mismatch in units of mean bandwidth under a 0.75 threshold, with unmatched pairs penalized. Both fluxes must exceed 5× their reported statistical errors and both alternate fluxes must be positive. Use controls over 30″ from the target with both fits usable and individual wavelength mismatch below 1.25 bandwidths. Subtract the median control magnitude change for each pair, requiring five other controls and omitting each comparison star itself. Median changes in CSV files equal later minus earlier magnitude, so a negative value means brighter. The figure and article reverse that sign to show brightening. Controls in the ranking need at least five pairs and at least half the target's matched pairs. Some rows on detector 6 have too few controls. No comparison there retained five target pairs with adequate control counts. No inference is made above 4.42 μm.

## Checks and interpretation

* Detector 1's summer–winter change is −0.336 mag (18 of 19 pairs brighter) on four and six UTC days. Leaving out one date at a time gives −0.378 to −0.316 mag. Splitting by wavelength gives −0.378 and −0.310 mag. The largest absolute control change is 0.178 mag. A different fit gives −0.417 mag. The next 2MASS source changed by +0.048 mag. Restricting controls by color or brightness gives −0.329 and −0.332 mag. Using only a similar subpixel phase up to reversal gives −0.245 mag in eight pairs.
* For the two summers all 19 matched pairs brightened, with a median −0.282 mag. The same scan angles (−157.6° and −157.5° median versus +24.8° in winter) reduce concern about the opposite winter scan direction. Dropping a date gives −0.324 to −0.116 mag. The difference between winter and the second summer is smaller than six of 20 absolute control shifts.
* Linear spectral interpolation onto either visit's wavelengths, with no extrapolation or gaps over 1.65 bandwidths, gives −0.283 and −0.332 mag in winter, then −0.289 and −0.227 mag for the second summer. Values in common.csv use the common wavelength of the reference exposure for the same source and the same reference frame for comparison stars. A simple native Gaussian aperture with sigma one pixel and median sky at 3–4.5 pixels gives −0.191 and −0.182 mag on 14 and 15 pairs. This method includes additional neighbors. The aperture disagreement limits precision in the recovered amplitude.
* Median radial offsets of first-order PSF centroid fits after local registration are 0.53″, 0.34″ and 0.44″ across the three passes. These are approximate diagnostics of the light distribution, not subarcsecond identification of the varying source. The controls include possible variables with different colors and background levels. The matched channels are correlated. Both comparisons share the same baseline. Secondary changes can reflect source confusion or calibration systematics.

## Credit

[SPHEREx DR1 spectral images](https://doi.org/10.26131/IRSA678) and [SPHEREx QR3 spectral images](https://doi.org/10.26131/IRSA662) were obtained through NASA/IPAC IRSA. This publication makes use of data products from the Spectro-Photometer for the History of the Universe, Epoch of Reionization and Ices Explorer (SPHEREx), which is a joint project of the Jet Propulsion Laboratory and the California Institute of Technology, and is funded by the National Aeronautics and Space Administration.

We also acknowledge the Two Micron All Sky Survey (University of Massachusetts and IPAC/Caltech, NASA and NSF) and the AllWISE data products of the Wide-field Infrared Survey Explorer (UCLA, JPL/Caltech and NASA).
