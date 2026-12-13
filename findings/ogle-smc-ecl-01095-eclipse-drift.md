---
id: ogle-smc-ecl-01095-eclipse-drift
name: OGLE-SMC-ECL-01095
short_description: "An eclipsing binary whose eclipses drift off schedule over two decades"
claim: "For this known binary, a quadratic timing model fitted to OGLE beats a constant period in seven TESS sectors, including two later sectors."
claim_type: candidate
kind: eclipsing binary timing variation
moving: false
discoverer: "Logan Jacobs, Tampa Florida (archival analysis and audit only)"
github: [thelifeoflogn]
discovered_date: "2026-12-13"
viewer: figure
images:
  figure: findings/assets/ogle-smc-ecl-01095-eclipse-drift/timing.png
  figure_caption: "Upper panel shows OGLE yearly timings and two full photometry fits. Lower panel shows TESS measurements with three-day block jackknife errors. The shaded interval follows OGLE coverage."
coords:
  ra_deg: 11.6833333333
  dec_deg: -73.2279722222
  epoch_mjd: null
identifiers: ["OGLE-SMC-ECL-01095", "OGLE-SMC-ECL-1095", "Gaia DR3 4685853132931157248", "TIC 180609293", "SMC_SC4_67183"]
reproduce:
  command: "python findings/code/ogle-smc-ecl-01095-eclipse-drift/run.py"
  data_inputs: "OGLE-III and IV SMC I-band series and MAST TESSCut 9 by 9 pixels, sectors 1, 27, 28, 67, 68, 94 and 95. Additional OGLE-II I, B and V, OGLE-III and IV V and Gaia DR3 epoch photometry. Exact URLs and hashes in inputs.json."
  files:
    - path: findings/code/ogle-smc-ecl-01095-eclipse-drift/audit.py
      label: audit.py
    - path: findings/code/ogle-smc-ecl-01095-eclipse-drift/check.csv
      label: check.csv
    - path: findings/code/ogle-smc-ecl-01095-eclipse-drift/clockfit.py
      label: clockfit.py
    - path: findings/code/ogle-smc-ecl-01095-eclipse-drift/inputs.json
      label: inputs.json
    - path: findings/code/ogle-smc-ecl-01095-eclipse-drift/rival.py
      label: rival.py
    - path: findings/code/ogle-smc-ecl-01095-eclipse-drift/run.py
      label: run.py
    - path: findings/code/ogle-smc-ecl-01095-eclipse-drift/tess.py
      label: tess.py
    - path: findings/code/ogle-smc-ecl-01095-eclipse-drift/years.csv
      label: years.csv
    - path: findings/code/ogle-smc-ecl-01095-eclipse-drift/cadence.py
      label: cadence.py
    - path: findings/code/ogle-smc-ecl-01095-eclipse-drift/cadence.txt
      label: cadence.txt
    - path: findings/code/ogle-smc-ecl-01095-eclipse-drift/direct.py
      label: direct.py
    - path: findings/code/ogle-smc-ecl-01095-eclipse-drift/forecast.csv
      label: forecast.csv
    - path: findings/code/ogle-smc-ecl-01095-eclipse-drift/gaiafit.py
      label: gaiafit.py
    - path: findings/code/ogle-smc-ecl-01095-eclipse-drift/periodplot.py
      label: periodplot.py
    - path: findings/code/ogle-smc-ecl-01095-eclipse-drift/periods.csv
      label: periods.csv
credit:
  observed_by: "OGLE collaboration, NASA TESS and ESA Gaia/DPAC"
  measured_by: "OGLE survey team for I photometry. Codex for timing fits and TESS extraction."
  found_by: "No discovery credit claimed by Logan Jacobs. Checked eclipse timing in a system cataloged by OGLE."
data:
  survey: "OGLE, TESS and Gaia"
  release: "Gaia DR3, OGLE-II, OGLE-III, extended OGLE-IV OCVS, public TESS full-frame images via MAST TESSCut"
  usage_rules: "Credit ESA Gaia/DPAC, OGLE, NASA TESS and STScI MAST. Only derived measurements, scripts and locators included."
known_check:
  date: "2026-12-13"
  sources: ["OGLE-III", "OGLE-IV", "SIMBAD", "VSX", "SkyDex", "Hong et al. 2016", "Zasche et al. 2017"]
  result: "Known OGLE eclipsing system. VSX 2623792 has a conflicting RR label. No matching timing analysis located in the checked material. Priority remains open."
reported_to: "not yet"
---

## Evidence

The search joined 5,611 SMC catalog records and screened 24 systems selected for discrepancies among 638 eligible pairs of ephemerides. We recovered the published changes of OGLE-SMC-ECL-01232. None of six scoreable low-disagreement controls favored curvature in the initial block comparison. These controls were selected for stability and do not measure a survey false-positive rate.

In seven time blocks both eclipses of 01095 shifted together within 0.01 cycle. An initial quadratic trained on six blocks missed the final block by 11.8 minutes versus 50.9 for a straight line. This was an internal check because the catalog used for selection incorporates later data.

I then fitted all retained OGLE measurements and froze the models before measuring TESS timing. Both models used eight harmonics, a free survey zero point and robust residual loss. The median absolute timing error across seven TESS sectors fell from 12.41 to 1.02 minutes. The absolute errors in sectors 94 and 95, beyond the OGLE series, were 20.73 and 12.71 minutes for a constant period versus 0.06 and 8.61 minutes for the quadratic. The last discrepancy exceeds three nominal jackknife errors. These are seven correlated measurements across four observing seasons.

## Measured

The reference is HJD 2460000.4729 plus 0.9888049 days per cycle. Positive offsets mean late eclipses. The 732 OGLE-III and 2,373 OGLE-IV I-band measurements give unequal eclipse depths near 0.44 and 0.35 mag. This supports the OGLE binary identification despite the [VSX entry](https://www.aavso.org/vsx/index.php?view=detail.top&oid=2623792). The [OGLE collection](https://www.astrouw.edu.pl/ogle/ogle4/OCVS/smc/ecl/) already lists the binary and its period. The proposed contribution is the cross-survey timing test.

For 50,722 clean TESS frames I subtracted a local outer-pixel median and smoothed trend, then correlated summed flux inside 1.55 pixels with the OGLE flux template. The strongest correlated pixel is the nearest one to the catalog position in every sector. A one-pixel radius changes the timings by at most 1.57 minutes. Blending inside a pixel remains possible. Sector offsets and delete-three-day-block errors in check.csv are in cycles. Multiply by 1423.879056 for minutes. I subtracted 69.184 seconds from BTJD plus 2457000 to approximate HJD UTC, neglecting seconds of barycentric versus heliocentric difference. Sub-minute agreement should not be interpreted as absolute accuracy.

## Independent period measurements

![Independent timing and cadence checks](assets/ogle-smc-ecl-01095-eclipse-drift/periods.png)

A second test fitted each era with its own light curve and time origin. The five-harmonic OGLE periods differ by 2.03 seconds between III and IV. The estimates are 0.98878146 and 0.98880497 days, respectively. Splitting IV at HJD 2457800 gives a further internal difference of 0.80 seconds. This split was exploratory. A four-harmonic fit to the TESS fluxes alone gives 0.98880960 days compared with 0.98880951 days for late IV. The 0.008-second difference is much smaller than the roughly 0.10 and 0.09-second sector and annual jackknife scales. TESS and late IV overlap in time. TESS used the established period neighborhood but no OGLE shape or phase.

In 250 simulations with a fixed period of 0.988794 days, actual times, separate seven-harmonic shapes, and residuals sign-flipped in yearly blocks, the largest absolute III to IV difference was 0.146 seconds. A local refit with five harmonics was used for both real and simulated samples. The test checks cadence effects around the known period. It does not test every alias or generate a global significance.

I also tested the original models on 299 earlier [OGLE-II DIA observations](https://ftp.astrouw.edu.pl/ogle/ogle2/var_stars/smc/ecl/smc_sc4/phot/Idia/OGLE004644.02-731340.1.dat) from 1997 to 2000. Only a magnitude scale and offset were refitted. RMS decreased from 0.100 to 0.019 mag, with no phase adjustment. The earlier catalog period was known before this check. The second I reduction shares exposures. The quadratic also reduced scatter in OGLE-II B and V and III and IV V.

Gaia DR3 source 4685853132931157248 gives mixed evidence. After variability flags and finite-value cuts, the fixed-to-quadratic RMS changes in magnitudes were 0.096 to 0.091 in G (44), 0.036 to 0.029 in BP (42) and 0.047 to 0.049 in RP (41). The red band favors a constant period by this metric. Gaia is inconclusive. These bands share transits. The code approximates HJD UTC from Gaia BJD TCB with a 68-second subtraction, ignoring additional differences of seconds. In the Gaia DR4 gaia_source cone within 3.6 arcsec of the OGLE coordinates, a source at about 0.8 arcsec (4685853132941670144, G 16.75) complicates the photometry. This test concerns the observed eclipse signal, not a unique component assignment.

## Inferred

The fitted curvature corresponds to an average apparent period increase of 0.148 seconds per year. Separate yearly primary and secondary fits give 0.155 and 0.148. Dropping one annual bin at a time gives 0.149 to 0.158 seconds per year. These are sensitivity checks. A cubic fits the annual timings better and the individual OGLE eras have shallower curvature. A constant physical rate is unwarranted.

## Confidence

Strong evidence against a single constant period under this model. The period is close to one day, which makes ground-based sampling a concern. With actual OGLE cadence, fixed shape and randomized residual signs, 25 constant-period simulations returned rates between -0.008 and +0.006 seconds per year. Another 25 with injected curvature returned 0.140 to 0.154. These post-selection tests omit correlated noise and selection effects. The initial 24-object ranking was exploratory.

## Left out

Only I photometry with positive errors below 0.04 mag and within 0.65 mag of 15.7 entered the full fit. TESS quality flags, nonfinite frames and large aperture excursions were rejected. The cadence count precedes aperture clipping. No TESS epoch was used to fit the ephemerides. The shorter aperture test shares the same pixels.

## Open questions

A changing light travel time, intrinsic period evolution and changing eclipse shape remain possible. The sector 95 residual and the transition between OGLE releases deserve particular scrutiny. A useful archival discriminator would be independently timed OGLE-II or MACHO minima. Searches by identifier and bibliography can miss machine-readable tables.

## Reproduce

Use Python 3.11 with NumPy, SciPy, Astropy, Matplotlib and requests. Run the command above in a fresh checkout. The runner fetches sixteen products and prints changed hash warnings because repackaged ZIP headers can differ. Inspect any changed data before comparing. The scripts reproduce the single-object analysis. The wider pilot is summarized for selection context.

## Corrections

2026-12-13. Updated the report byline from Project Skywatch to Logan Jacobs, Tampa Florida.

2026-12-13. Clarified the byline in response to [#1276](https://github.com/macrogrants/skydex/issues/1276). Logan Jacobs contributed archival analysis and auditing with OpenAI Codex assistance. Logan Jacobs claims no original observations, discovery credit, or priority. The scientific results are unchanged.
