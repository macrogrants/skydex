---
id: ogle-lmc-ecl-26996-fading-eclipses
name: OGLE-LMC-ECL-26996
short_description: Both eclipses faded to the noise level in a known binary in the Large Magellanic Cloud
claim: "In the OGLE light curve of this known binary, median I-band dimming at the two eclipse phases fell from 0.116 and 0.085 mag to 0.005 mag each. TESS showed no persistent deep dips at those phases."
claim_type: recovery
kind: eclipsing binary with fading eclipses
moving: false
discoverer: "Logan Jacobs, Tampa Florida"
github: [thelifeoflogn]
discovered_date: "2026-12-13"
viewer: figure
images:
  figure: findings/assets/ogle-lmc-ecl-26996-fading-eclipses/fading.png
  figure_caption: "OGLE-IV I-band measurements by date and orbital phase. Downward points are fainter relative to each block's baseline. Shading marks the two measurement windows."
coords:
  ra_deg: 72.6520833333
  dec_deg: -68.8086666667
  epoch_mjd: null
identifiers: ["OGLE-LMC-ECL-26996", "OGLE LMC-ECL-26996", "Gaia DR3 4655534920110599296", "LMC531.30.30887", "LMC134.7.361"]
credit:
  observed_by: "OGLE collaboration, NASA TESS via STScI MAST, ESA Gaia/DPAC"
  measured_by: "OGLE survey photometry. Logan Jacobs with Codex for phase comparisons and TESS extraction."
  found_by: "Logan Jacobs with Codex for the fading analysis. The OGLE collaboration previously cataloged this binary."
data:
  survey: "OGLE and TESS with Gaia and CDS SIMBAD cross-checks"
  release: "OGLE-IV OCVS LMC extended catalog, public TESS full-frame images via MAST TESSCut, Gaia DR3 and DR4"
  usage_rules: "Credit OGLE, NASA TESS, STScI MAST, ESA Gaia/DPAC and CDS. Only derived measurements, analysis code, figure and product receipts are contributed."
known_check:
  date: "2026-12-13"
  sources: ["OGLE OCVS", "SIMBAD", "Gaia", "SkyDex", "OpenAlex", "Zenodo"]
  result: "Known eclipsing binary. No transient-eclipse annotation for this ID in the checked OGLE remarks. Prior reporting of the fading remains unresolved."
reported_to: "not yet"
reproduce:
  command: "python findings/code/ogle-lmc-ecl-26996-fading-eclipses/run.py"
  data_inputs: "OGLE-IV LMC I photometry and 44 public MAST TESSCut 9 by 9 pixel cutouts for 26996 and 01431. Exact coordinates and sectors in the scripts."
  files:
    - path: findings/code/ogle-lmc-ecl-26996-fading-eclipses/run.py
      label: Download, compare and plot
    - path: findings/code/ogle-lmc-ecl-26996-fading-eclipses/photometry.py
      label: TESS extraction and artificial eclipse test
    - path: findings/code/ogle-lmc-ecl-26996-fading-eclipses/inputs.csv
      label: Input SHA-256 hashes
    - path: findings/code/ogle-lmc-ecl-26996-fading-eclipses/depths.csv
      label: OGLE counts, dates and depths
    - path: findings/code/ogle-lmc-ecl-26996-fading-eclipses/contrasts.csv
      label: TESS measurements and controls
---

## Evidence

The [OGLE catalog](https://www.astrouw.edu.pl/ogle/ogle4/OCVS/lmc/ecl/) already identifies this eclipsing binary. The new measurement here is the change in both eclipse depths across 908 I-band visits. The baseline changed by only 0.008 mag. Counting all phases, 25 of the first 317 visits were more than 0.07 mag fainter than baseline, compared with three of the last 317.

This object came from the same screening project as [01166](https://skydex.org/ogle-lmc-ecl-01166-fading-eclipses). Of 12,866 adequately sampled systems, 85 triggered, compared with 52 in 12,930 shuffled trials. We recovered the known depth changer 17359 in [Juryšek et al.](https://arxiv.org/abs/1709.08087). We selected 26996 after reviewing the triggers. These figures do not give an individual false-alarm probability.

## Measured

We folded the [OGLE observations](https://www.astrouw.edu.pl/ogle/ogle4/OCVS/lmc/ecl/phot/I/OGLE-LMC-ECL-26996.dat) on HJD 2460002.2889 and 3.8479193 days. We measured median dimming within 0.025 cycles of phase 0 and 0.45 relative to absolute phases 0.14–0.32. We chose the secondary center from the early measurements. The first and last blocks each contain 35 percent of the visits, rounded down.

| Block | Visits | Primary mag (points) | Secondary mag (points) |
|---|---:|---:|---:|
| Early | 317 | 0.116 (18) | 0.085 (18) |
| Middle | 274 | 0.091 (14) | 0.028 (12) |
| Late | 317 | 0.005 (15) | 0.005 (15) |

The late block spans HJD 2456973.71–2460442.47. Its median single-visit uncertainty is 0.015 mag. Using nearby shoulders instead of the broad baseline gives late depths of 0.007 and 0.006 mag. A sliding window of the same width across the full orbit found a largest late median deficit of 0.029 mag relative to the overall late median, requiring five visits per window.

We compared TESS measurements with OGLE-LMC-ECL-01431, a nearby binary within 0.01 mag in I. After finding nearly flat extractions we excluded sector 89 for both stars. The median absolute successive difference was below one electron per second. The comparison primary had positive contrast in all 21 retained sectors.

| TESS sectors | Target primary | Target secondary | Comparison primary |
|---|---:|---:|---:|
| 27–34, 36–39 | −0.04 ± 0.20 | 0.35 ± 0.28 | 1.54 ± 0.17 |
| 87–88, 90, 93–94, 95–98 | 0.04 ± 0.19 | 0.10 ± 0.26 | 1.75 ± 0.19 |

Contrasts are electrons per second. Errors are 1.86 times the median absolute deviation divided by the square root of the event count. They omit correlated noise. Injecting a triangular primary into the extracted flux before filtering increased the two contrasts by 1.08 and 1.17 electrons per second. This tests processing sensitivity only.

## Inferred

The data support substantial fading of both dips. Inclination changes could explain the trend. Neither a tertiary orbit nor permanent cessation follows from these measurements.

## Confidence

A simple shift in eclipse timing would leave deep dips elsewhere in well-sampled phases. The decline across all phases argues against that explanation alone. Very narrow events can escape detection. No OGLE I visit from 2022 onward sampled the defined primary core.

## Left out

Gaia DR4 has a variable neighbor, source 4655534920177967360, about 3.02 arcsec away. TESS cannot resolve the pair. The target has only four primary and six secondary Gaia G core visits after quality cuts. We do not treat these as decisive. We lack historical difference images and reliable late V coverage. Text searches missed even known literature under some identifiers, so priority remains open.

## Open questions

Can resolved imaging establish which source supplied the historical dips? Will either eclipse return at the catalog phases?

## Reproduce

Use Python 3.11 with NumPy, SciPy, Astropy, Matplotlib and requests. Run the command above from the repository root or use the absolute script path from a fresh writable folder. The script downloads the data, rebuilds the figure and calculates the two tables. MAST can repackage ZIP files. The hashes describe our downloaded copies.

Use TESS quality zero, Gaussian weights of width 0.75 pixels and a one-day running median. Compare the central ±0.018 cycles with shoulders 0.07–0.12 cycles away. Groups 0 and 1 are the two sector sets in order. P and S denote primary and secondary, A and B sample phases 0.25 and 0.75, and inj includes the artificial dip. We neglect small heliocentric versus barycentric timing differences. The scripts cover the single-object comparisons. The parent screen, auxiliary Gaia checks and exploratory window scans are separate.
