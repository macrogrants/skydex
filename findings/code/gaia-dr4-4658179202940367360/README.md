# Checking Gaia DR4 4658179202940367360

Run from the repository root with Python 3, NumPy, pandas and SciPy. The script checks the measurements for this star offline. It starts from three brightness tables and does not repeat the search for candidates.

```sh
python3 findings/code/gaia-dr4-4658179202940367360/check.py
```

## Measurements

Times marked `bjd` or `bjd_wfi` are BJD (TDB) minus 2,400,000.5 days. The `utc` columns give exposure midpoints. Exposure names and transit IDs identify the source data.

- **Roman** — [MAST](https://mast.stsci.edu/), WFI F146. We noticed the dip in [program 1006](https://www.stsci.edu/roman-program-info/program/?program=1006). The plot uses the November 29–30 visit of [1018](https://www.stsci.edu/roman-program-info/program/?program=1018), WFI03. We subtracted local sky and measured flux in nanojanskys within 0.17″ of each star. Blanks mark rejected measurements. After excluding flagged pixels, 606 of 646 frames yielded at least one measurement. Each star’s median from 61374.35 to 61374.72 defines 100%. Alternating usable exposures gave drops of 27.6% and 28.0%. The combined-light check uses only the 311 exposures with both stars measured.
- **Timing** — [DECam](https://astroarchive.noirlab.edu/), [OGLE-II](https://ogledb.astrouw.edu.pl/~ogle/photdb/phot_query.html) and [Gaia DR4](https://gea.esac.esa.int/archive/) relative fluxes include corrections for observing conditions. We excluded duplicates and poor images, including unreliable N662 exposures. The OGLE-II measurements include both stars. A separate search using DECam alone recovered the same spacing to the nearest minute. The script refits the corrected data near the reported interval. It resamples nights within surveys and allows 0.0015 days of uncertainty in the Roman minimum. The quoted error assumes evenly spaced dips.
- **Blanco** — [NOIRLab](https://astroarchive.noirlab.edu/), Mosaic II, VR. Image quality and alignment checks left 78 of 103 exposures. These images stayed out of the period fit. Before measuring them, we fixed the spacing at 1.407137383 days using an earlier fit. The later fit rounds to 1.407138 days. The script uses the original prediction for this test.
- **Eight nights** — We took nightly medians after normalizing the raw and processed images separately. The 54 nights outside predicted dips set the normal level. Eight nights fell past half the predicted depth, and five fell near the edges. Some other nights were faint too. We estimated the depth uncertainty by omitting each night in turn. Shuffling the 67 nightly brightnesses within processing groups tests the timing for this one star. It cannot give the false alarm rate for the original search.
- **December 21, 2001** — The 03:07 UTC measurement was 97% of normal. The next three, at 05:31–05:39, were 79%, 79% and 69%. Their median was 79%. The chart uses the median of all four, also 79% after rounding.
- **Orbit** — Halfway to the next predicted dip, Roman saw no clear second eclipse. The 28 measurements within 50 minutes of that time had a median brightness of 99.9% of normal. A shallow eclipse or one at a different time could escape this check.

## Earlier reports

- **December 18, 2026** — SIMBAD returned no entry within 8″. No matching period emerged in Hubble Catalog of Variables, MACHO or EROS checks. Both [Mowlavi et al.](https://arxiv.org/abs/2009.07746) and Gaia DR4 flagged the bright neighbor as variable. Hubble and Roman resolve the two points.
- **December 20** — The AAVSO Variable Star Index (VSX) returned no entry within 5″.
- **December 26** — Direct VSX and SIMBAD requests timed out. [VSX via VizieR](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=B/vsx/vsx) and [NASA’s VSX snapshot](https://heasarc.gsfc.nasa.gov/W3Browse/all/aavsovsx.html) gave the same six entries within 45″, nearest 14.6″ away. The nearest [OGLE eclipsing binary](https://ogle.astrouw.edu.pl/ogle/ogle4/OCVS/lmc/ecl/) lies 8.71″ away with a 6.65-day period. Among GCVS entries with positions, none lay within 60″.
- **December 26, earlier searches** — [ExoFOP](https://exofop.ipac.caltech.edu/tess/) places TIC 680099086 at the neighbor. Searches of arXiv, OpenAlex and Zenodo by Gaia ID and decimal coordinates found no report. Other names or rounding could hide a match.
- **December 26, local checks** — Neither star appears in Gaia DR4’s eclipsing binary table. No Gaia source within 10.8″ matched a DR3 or DR4 two-body orbit or a DR4 black hole or planet candidate. No confirmed host in the [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/) lies within 30″.
- **December 26, Skydex** — The closest of the 2,307 stars in [the earlier Roman dip search](https://skydex.org/roman-lmc-dip-star-period-search-limits) was 14.8″ away. The [offline checker](https://github.com/macrogrants/skydex/blob/add9f56496b10ce03610b2e72aa11bf4e53e490a/scripts/check_finding.py) flagged [Wilson Ching Wai Fung’s cluster study](https://skydex.org/roman-lmc-clusters), centered 57.7″ away. We found no report of this dip there. Priority remains open.
