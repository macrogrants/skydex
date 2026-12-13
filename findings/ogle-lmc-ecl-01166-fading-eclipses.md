---
id: ogle-lmc-ecl-01166-fading-eclipses
name: OGLE-LMC-ECL-01166
short_description: Both deep eclipses faded by 2014 in a known binary in the Large Magellanic Cloud
claim: "OGLE recorded the loss of both deep eclipses at the catalog period of 3.2485053 days. A much smaller secondary dip in TESS during 2023 failed a persistence test in ten later sectors."
claim_type: recovery
kind: eclipsing binary with fading eclipses
moving: false
discoverer: "Logan Jacobs, Tampa Florida"
github: [thelifeoflogn]
discovered_date: "2026-12-13"
viewer: figure
images:
  figure: findings/assets/ogle-lmc-ecl-01166-fading-eclipses/01166.png
  figure_caption: "OGLE photometry over time and folded on the catalog period. Downward points are fainter. The two anomalously bright V points are retained. The later I observations lack both deep dips."
coords:
  ra_deg: 72.33329167
  dec_deg: -69.26802778
  epoch_mjd: null
identifiers: ["OGLE-LMC-ECL-01166", "OGLE LMC-ECL-1166", "Gaia DR3 4655422804281690368", "LMC531.23.42", "LMC142.2.18459"]
credit:
  observed_by: "OGLE collaboration, NASA TESS via STScI MAST and ESA Gaia/DPAC"
  measured_by: "OGLE survey photometry. Logan Jacobs with Codex for phase comparisons and TESS extraction."
  found_by: "Logan Jacobs with Codex for the fading analysis. Graczyk et al. (2011) cataloged the binary."
data:
  survey: "OGLE and TESS, with Gaia and SIMBAD cross-checks"
  release: "OGLE-III and extended OGLE-IV OCVS LMC, TESS public full-frame images, Gaia DR3 and DR4"
  usage_rules: "Public archive research. Credit OGLE, NASA TESS, STScI MAST, ESA Gaia/DPAC and CDS SIMBAD. Only analysis code, derived results and figures are included."
known_check:
  date: "2026-12-13"
  sources: ["OGLE-III", "OGLE-IV", "SIMBAD", "Gaia", "SkyDex", "Jurysek et al. 2018", "OpenAlex", "Zenodo"]
  result: "Known OGLE eclipsing binary. No matching report of the fading located in the material checked. Priority unresolved."
reported_to: "not yet"
reproduce:
  command: "python findings/code/ogle-lmc-ecl-01166-fading-eclipses/run.py"
  data_inputs: "Six OGLE time series and 62 MAST TESSCut 9 by 9 cutouts. See run.py for coordinates, sectors and public archive queries."
  files:
    - path: findings/code/ogle-lmc-ecl-01166-fading-eclipses/chart.py
      label: chart.py
    - path: findings/code/ogle-lmc-ecl-01166-fading-eclipses/hashes.txt
      label: hashes.txt
    - path: findings/code/ogle-lmc-ecl-01166-fading-eclipses/pairs.py
      label: pairs.py
    - path: findings/code/ogle-lmc-ecl-01166-fading-eclipses/pixels.py
      label: pixels.py
    - path: findings/code/ogle-lmc-ecl-01166-fading-eclipses/plot.py
      label: plot.py
    - path: findings/code/ogle-lmc-ecl-01166-fading-eclipses/products.csv
      label: products.csv
    - path: findings/code/ogle-lmc-ecl-01166-fading-eclipses/run.py
      label: run.py
    - path: findings/code/ogle-lmc-ecl-01166-fading-eclipses/summary.txt
      label: summary.txt
    - path: findings/code/ogle-lmc-ecl-01166-fading-eclipses/tess.py
      label: tess.py
---

## Evidence

[Graczyk et al. (2011)](https://www.astrouw.edu.pl/ogle/ogle3/OIII-CVS/lmc/ecl/) cataloged this binary. We followed both dips through the [extended OGLE collection](https://arxiv.org/abs/2503.15596). The strongest single check is independent of the predicted times. Among 305 I measurements after mid-2014 through 2024, none was more than 0.029 mag fainter than the local out-of-eclipse baseline. In the preceding 540 OGLE-IV measurements, 55 were more than 0.07 mag fainter.

The initial search tested 12,866 adequately sampled non-contact binaries. There were 85 triggers, compared with 52 in 12,930 shuffled trials. The screen recovered the known depth changer 17359 in [Juryšek et al.](https://arxiv.org/abs/1709.08087). We selected 01166 for follow-up after inspecting the sample. These counts do not establish a false alarm probability for this object.

## Measured

We folded on HJD 2460001.5025 plus 3.2485053 days per cycle. The table gives median I dimming in magnitudes within 0.018 cycles of phases 0 and 0.525 relative to the phase interval from 0.14 to 0.32. The split at HJD 2456839 and narrower windows are descriptive choices made after screening.

| Interval | Primary (visits) | Secondary (visits) |
|---|---:|---:|
| OGLE-III 2001–09 | 0.321 (14) | 0.208 (10) |
| OGLE-IV 2010 to early 2014 | 0.190 (24) | 0.155 (13) |
| OGLE-IV mid-2014 to 2024 | 0.009 (9) | 0.006 (10) |

In 444 paired OGLE-III I exposures, 01166 was over 0.12 mag below its median on 33 occasions. Comparing those exposures to the rest, 01166 faded by 0.233 mag while the neighbor OGLE-LMC-LPV-03766 changed by −0.002 mag. The neighbor lies about 3.2 arcsec away. Five deep points in 47 paired V observations also favor 01166.

![Neighbor comparison and TESS eclipse contrasts](findings/assets/ogle-lmc-ecl-01166-fading-eclipses/comparison.png)

TESS recovered both dips in OGLE-LMC-ECL-00921, a comparison star within 0.02 mag in I, in each of 31 sectors. For 01166 the 2023 secondary contrast was 0.758 ± 0.192 electrons per second across 65 events. We predicted a persistent signal above 0.38 and three estimated errors. Sectors 87–90 and 93–98 through January 2026 gave −0.016 ± 0.179 over 100 events. The primary gave −0.298 ± 0.216. Injected dips of 7 and 5 electrons per second into the extracted series yielded 5.447 and 4.113 after filtering.

## Inferred

The former deep eclipses faded below detectability. A changing inclination could account for the trend. The measurements do not establish a third body or permanent cessation.

## Confidence

The nearly stable OGLE baseline, paired neighbor test and lack of deep dips anywhere in the later I series favor real fading. TESS cannot separate the neighbor. The injected signals test processing sensitivity only. TESS errors use 1.86 times the median absolute deviation divided by the square root of the event count and omit correlated noise. The weak 2023 feature remains unexplained.

## Left out

The first 13 TESS sectors failed our two-eclipse sensitivity requirement on the changing control 17359. In sectors 27–39 the replacement control 00921 showed brighter quadratures, also seen in OGLE. In fresh sectors we therefore compared odd and even events at each eclipse. Both control contrasts agreed within three combined errors. Gaia DR4 sampled only one core visit out of 79 G visits. We did not use Gaia as confirmation.

SIMBAD lists the binary and the neighbor separately. Text searches can miss unindexed designations. The arXiv API was rate limited or timed out. We lack complete VSX, ExoFOP and registry coverage. No new object or priority is claimed.

## Open questions

Could a closer unresolved source contribute? Historical difference images could test that. Narrower dips, a changed ephemeris or a later return of the eclipses remain possible.

## Reproduce

Use Python 3.11 with NumPy, SciPy, Astropy, Matplotlib and requests in an empty writable directory. Run the script above using its absolute path if outside the checkout. It fetches the public data and reproduces the two figures and the matched TESS tests. Archive ZIP hashes can change when MAST repackages cutouts. The products table also identifies the preliminary sectors. The summary columns give observing group, object, eclipse, sectors, positive sectors, events, median contrast and estimated error.

Use zero TESS quality flags, Gaussian weights of width 0.75 pixels, local background subtraction and a one-day running median. Compare each core to shoulders 0.07–0.12 cycles away. We neglect small heliocentric versus barycentric time differences. The reproduction covers the single-object analysis and comparison binary. It excludes the initial catalog search, exploratory control and ancillary Gaia check.
