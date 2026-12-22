# HD 107693 · checking the two additional TESS transitions

**Timing support survives.** Two serious instrumental effects remain. A detector boundary cuts off the central light in Sector 37. At the start of Sector 101 the sky drops steeply and targeted photometry carries quality flags. These measurements can strengthen the case for recurring transitions. They leave absolute depths, complete coverage and totality uncertain.

## Tests that could have failed

Using [Jacob West-Roberts’s original analysis](https://skydex.org/hd-107693-zeta-aurigae-giant-eclipse), keep the Sector 37 ingress at BTJD 2316.5520, the Sector 101 egress at 4103.0896 and the Gaia period at 68.62645961 days. Propagate by 26 periods. This places the additional egress at 2318.80165 and ingress at 4100.83995. Compare median flux 0.10–0.22 days on either side, dividing each change by the brighter median. These windows were chosen after inspecting the light curves. They sample different parts of the transitions.

**Detector boundary.** The target projects to local column 17.03 of the extended 21 × 101 stamp. Only columns 0–16 contain useful flux. A radius of 2.5 pixels with the median local sky removed gives −2.78% at ingress and +3.25% at egress. A quadratic sky model gives −2.67% and +3.21%. Construct ten control apertures on bright peaks and systematically discard the central column and everything to its right. At egress, even the largest absolute change among these cropped controls is 1.14%. Discarding the target’s brightest remaining column leaves a 3.48% rise in a 3.5-pixel aperture. These controls cannot perfectly reproduce a physical detector boundary.

**A real false alarm.** At BTJD 2307.468 the target shows a separate 2.60% drop. The fraction of the brightest control’s light falling on its left wing also drops by 2.12%. Treat that fraction as a proxy for common motion and image shape. Fit a robust linear relation in log flux, withholding the entire predicted eclipse plus 0.40 day on either side. After dividing out that relation the early drop shrinks to 0.26%, and the two eclipse changes are −2.90% and +2.85%. The largest absolute change among 883 overlapping comparison windows is 0.364%. Fitting only data after BTJD 2320 gives −2.87% and +2.73% at the predicted edges. The later bright-side baseline is short. The last 15 measurements from 2318.93 to 2319.03 sit 0.50% above the corrected reference. This residual matters for depth. The comparisons reuse the same measurements and do not define a false-alarm probability.

**Scattered light.** Compare Sector 101 measurements when annular sky is 1450–1650 versus 600–710 electrons per second per pixel. The recovered target flux is 2.76% higher at the high background during ingress. On three other sweeps through both sky ranges the corresponding differences are −0.03%, +0.05% and −0.21%. Only one of those also has falling sky. Different Sun and Earth angles can produce different spatial patterns at equal background.

**Spatial check.** Take bright-minus-faint median images and remove a quadratic surface fitted between radii 4 and 8 pixels. Compare vectors of signed pixel values inside 3.5 pixels. Sector 37 ingress and egress differences have cosine similarity 0.996, with both local peaks at the target wing. In Sector 101 the cosine is only 0.823 and the early change is centered 0.44 pixel from the bright image centroid. This distortion is a warning. Comparing the high-minus-low sky contrast during ingress after subtracting its counterpart on the later falling sweep brings the cosine against egress to 0.951. This alternative uses different windows. None of these tests can exclude a source-specific bias or an unresolved neighbor.

## Reproduction

From this folder run `python audit.py` and `python decor.py` with NumPy and SciPy. Compare with `values.txt` and `changes.txt`. The latter converts signed changes to chronological order. The former uses predicted bright minus predicted faint for the eclipse checks. The timing grid advances by 0.025 day, excludes centers within 0.42 day of either edge and requires at least ten measurements per side. A separate ensemble and alternate training windows test sensitivity to control choice. For the figure run `python figure.py` with Matplotlib and Pillow.

The CSVs provide derived aperture sums, median sky, detector coordinates and median images. Each image column uses row-major order with a width of 17 for Sector 37 and 31 for Sector 101. Time follows TESScut’s delivered TDB time column. No additional target-position correction is applied. Full-frame quality zero does not guarantee a clean targeted measurement.

For an optional rebuild in a fresh copy run `python prepare.py cache` with Astropy and requests. This downloads roughly 360 MB and replaces the CSVs. See `inputs.csv` for the exact public URLs and original FITS hashes. Archive metadata may change. Credits to NASA TESS, [MAST TESScut](https://mast.stsci.edu/tesscut/) (Brasseur et al. 2019), ESA/Gaia/DPAC and West-Roberts for the original candidate and timing question.

## Fitted times and quality checks

Run `python -B replay.py` to perform both tests above and the following checks. Times are BTJD (BJD in TDB minus 2457000). Each edge fit allows a local linear trend and a smooth step with a free midpoint, height and width. We fit a 2.5-pixel aperture and a median sky with a robust soft-L1 loss. Repeating with three alternative extractions, a ramp and three fitting spans gives 24 timing variants per transition. The limits below measure model sensitivity. They omit correlated errors and the uncertainty of the period and orbital cycle count.

| Sector, edge | Midpoint | Range | Reference from parent or propagation |
|---|---:|---:|---:|
| 37 ingress | 2316.53275 | 2316.53185–2316.53654 | 2316.55200 |
| 37 egress | 2318.77903 | 2318.77795–2318.78202 | 2318.80165 |
| 101 ingress | 4100.83821 | 4100.83669–4100.84446 | 4100.83995 |
| 101 egress | 4103.09462 | 4103.09433–4103.09476 | 4103.08960 |

The 26-cycle propagated uncertainty from the reported period error of 0.00327 day alone is about 2 hours. Sector 37 relies on the light reaching the detector from the wing of the image. The last part of the event approaches a data gap. In Sector 101 the first usable full-frame points are only about 0.16 day before the fitted descent. A local shape fit can absorb background variation and bias the midpoint. The stated 53.91 and 54.15 h widths measure half depth, distinct from the parent’s 57.6 h at its outer thresholds.

`quality.csv` preserves selected MAST pipeline measurements, including flags and missing flux. See `mast.csv` and, for an optional rebuild, `python extract_flags.py cache`. In the Sector 101 ingress comparison windows all 118 finite SPOC SAP points are flagged (4096 or 32768). No two-sided PDCSAP measurement is available. SAP decreases 2.76% while reported background falls 58.64%. All 79 finite QLP SAP points there have both high-background and internal quality flags. QLP SAP drops 2.26% and detrended QLP rises 0.41%. The latter also suppresses the published egress to a 0.40% rise. These reductions use the same telescope data. See [TESS Sector 101 data release notes](https://archive.stsci.edu/missions/tess/doc/tess_drn/tess_sector_101_drn138_v01.pdf) and [MIT QLP](https://tess.mit.edu/qlp/). We thank NASA TESS, SPOC, MIT QLP and STScI/MAST.

The [Hipparcos Main Catalogue, I/239](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/239/hip_main&HIP=60371,60372&-out=HIP,HD,RAICRS,DEICRS,SpType) gives HIP 60371, HD 107693, declination −44.38078°. HIP 60372 is HD 107730 at −13.11553°. The Gaia DR3 hipparcos2_best_neighbour table associates 6143750850629510272 with 60371. This checks the name. The pixel extraction used the original sky position.

We checked the parent, its follow-up list, the original [code](https://github.com/macrogrants/skydex/blob/51c5516/findings/code/hd-107693-zeta-aurigae-giant-eclipse/analyze.py), GitHub and public web results for these identifiers on 20 December 2026 UTC. We saw no earlier explicit measurement of the two complementary edges in that material. SIMBAD bibliography access was incomplete. We make no priority claim.
