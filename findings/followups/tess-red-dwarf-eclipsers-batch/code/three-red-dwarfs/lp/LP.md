# LP 588-14 (TIC 35665763)

Yuvraj Fowdar's [SkyDex report](https://skydex.org/tess-red-dwarf-eclipsers-batch) identified the 2023 dip and proposed testing the Gaia orbit. The [Gaia DR4 Orbital solution](https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY=SELECT+%2A+FROM+gaiadr4.nss_two_body_orbit+WHERE+source_id%3D2485629313727736832) gives 34.34617 ± 0.03752 d. The photometric recurrence is 2.05 formal Gaia errors longer. The physical connection remains uncertain.

Run `python -B replay.py` offline with NumPy and SciPy. Astropy adds approximate geocentric UTC conversion. To regenerate the CSVs in the current directory, install Astropy and run `python -B extract.py`. It requests NASA TESS [MAST TESScut](https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=23.69185&dec=-1.04305&y=5&x=5&units=px&sector=3) 5×5 stamps for sectors 3, 30, 42, 43, 70, 97 and 108. Alternatively pass a directory of s3.zip, s30.zip, etc. Keep finite pixels and TIME with QUALITY zero. BTJD is BJD (TDB) minus 2457000. Extra digits aid replay.

## Deep timing

`deep.csv` contains ±9 hours around four selected dips. Subtract the border median, then sum the inner 3×3 pixels or use the central pixel (electrons/s). Fit each dip with a trapezoid averaged over a cadence in 25 steps, linear baseline and soft-L1 loss. The nominal ±7 h box-aperture fits give 25–27% peak losses, sensitive to aperture and background. An unweighted line through the four fitted times gives BTJD 3230.5365805 + 34.42291011 × cycle.

The 2018–2023 interval spans 53.1185 Gaia cycles. Fixing 53 and fitting those two times alone predicts both 2025 centers within 4.22 minutes. This retrospective test benefited from hindsight. The cycle 34 date is a prediction.

`coverage.csv` tests extra dips at period divisors 2 through 10. Require ≥2 points within ±0.5 h and ≥3 per flank 0.09–0.28 d away. All comparable extra windows retain >94% of median reference flux in both apertures. This disfavors identical shorter repeats. Longer periods remain possible. Sectors 30 and 108 lack usable deep cores.

## Shallow phase

The [sector 70 TESS-SPOC XML](https://stpubdata.s3.amazonaws.com/mast/hlsp/tess-spoc/s0070/target/0000/0000/3566/5763/hlsp_tess-spoc_tess_phot_0000000035665763-s0070-s0070_tess_v1_dvr.xml) already flagged two events at trial spacing 18.32638 d. Use its planetCandidate epoch 3212.20344784 plus 34.42291 d × cycle for predicted windows. No individual shallow centers are fitted. Sector 97 cycle 21 has zero clean core samples out of 21. Sector 3 has just two clean samples.

`shallow.csv` stores row-major expected and missing pixel fluxes (electrons/s). Compare the ±0.025 d core mean with per-pixel linear trends from 0.10–0.30 d flanks. Remove a plane from each image and regress loss on scene. Compare best Gaussian positions (σ 0.70 pixel, grid 0.05 pixel). Sector 70's 0.75-pixel offset is unreliable. Unresolved blends remain possible.

Shift all six windows together by ±0.50–10 d in 0.05 d steps. Require ≥2 core and ≥3 per flank, ≥80% of nominal core and total reference counts respectively, and plane-subtracted scene norm within 30%. The 21 surviving shifts reach at most 0.189% median loss versus 1.687% nominal. Overlap and selection prevent a false-alarm interpretation.

`profiles.csv` gives display-only per-cadence losses from the same images and local linear references. Separate TESS-SPOC/QLP fits supplied plotting epochs 3230.53624 and 3212.21230. These do not enter the timing or fixed-trigger tests.
