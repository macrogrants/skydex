---
id: asassn-14dx-infrared-rise
name: ASASSN-14dx
short_description: "The infrared source in a published flare catalog moves with a nearby dwarf nova."
claim: "NEOWISE positions favor ASASSN-14dx as the source of the published Flaires event J023427.78-045431.0. A close stationary blend remains possible."
claim_type: "follow-up"
kind: "dwarf nova infrared variability"
moving: false
discoverer: "Logan Jacobs, Tampa Florida (archival analysis and audit only)"
github: [thelifeoflogn]
discovered_date: "2026-12-13"
viewer: figure
images:
  cutout: null
  fov_arcsec: 90
  survey: ps1
  crosshair: true
  figure: findings/assets/asassn-14dx-infrared-rise/motion.png
  figure_caption: "Infrared positions compared with Gaia DR3 motion. The five highlighted visits did not enter the fit."
coords:
  ra_deg: 38.6159268
  dec_deg: -4.9086828
  epoch_mjd: null
identifiers: ["PHL 1364", "Gaia DR3 2488974302977323008", "TIC 251107048", "ASASSN-14dx"]
summary_rows:
  - {label: "W1 brightening", value: "0.351 mag"}
  - {label: "W2 brightening", value: "0.466 mag"}
  - {label: "Between visits", value: "173 days"}
reproduce:
  command: "cd findings/code/asassn-14dx-infrared-rise && python motion.py"
  files:
    - {path: findings/code/asassn-14dx-infrared-rise/blend.py, label: "Leave-one-visit-out blend test"}
    - {path: findings/code/asassn-14dx-infrared-rise/motion.txt, label: "Motion statistics"}
    - {path: findings/code/asassn-14dx-infrared-rise/field.csv, label: "Control positions"}
    - {path: findings/code/asassn-14dx-infrared-rise/track.csv, label: "NEOWISE target positions"}
    - {path: findings/code/asassn-14dx-infrared-rise/inputs.csv, label: "Archive queries and original hashes"}
    - {path: findings/code/asassn-14dx-infrared-rise/sky.py, label: "Motion figure"}
    - {path: findings/code/asassn-14dx-infrared-rise/motion.py, label: "Motion and blend tests"}
    - {path: findings/code/asassn-14dx-infrared-rise/gaia_test.py, label: "Optical comparison from Gaia DR3"}
    - {path: findings/code/asassn-14dx-infrared-rise/verify.py, label: "Scan statistics and sensitivity checks"}
    - {path: findings/code/asassn-14dx-infrared-rise/scans.csv, label: "Selected scan medians"}
    - {path: findings/code/asassn-14dx-infrared-rise/contrast.txt, label: "Test output"}
    - {path: findings/code/asassn-14dx-infrared-rise/plot.py, label: "Plot from derived scan medians"}
  data_inputs: "IRSA neowiser_p1bs_psd. See Reproduce for the three IPAC tables."
credit:
  observed_by: "ESA Gaia and NASA NEOWISE, JPL/Caltech and University of Arizona"
  measured_by: "NEOWISE pipeline photometry via IRSA. Logan Jacobs grouped scans and tested the contrast."
  found_by: "No discovery credit claimed by Logan Jacobs. Checked archival infrared measurements and source motion with Codex Astra and Sol. ASAS-SN reported the 2014 outburst."
data:
  survey: "NEOWISE and Gaia DR3"
  release: "NEOWISE-R Single Exposure (L1b) Source Table, accessed 2026-12-13"
  usage_rules: "Public archive. Derived data only. This work uses NEOWISE data products and NASA/IPAC Infrared Science Archive services."
known_check:
  date: "2026-12-13"
  sources: ["Necker et al. 2025 Table A.1", "NED", "VSX 398997", "SIMBAD", "Gaia DR3", "SkyDex", "Isogai et al. 2019", "MNRAS 540, 838 (2025)"]
  result: "Known object, known flare, existing SIMBAD identification. This is an independent test of the source attribution. Priority of the analysis is open."
reported_to: "not yet"
---

## Evidence

[Necker et al. 2025, Table A.1](https://www.aanda.org/articles/aa/pdf/2025/03/aa51340-24.pdf#page=20) include J023427.78-045431.0 among the brightest events in a search based on extragalactic catalogs, with peak MJD 57042 and no tabulated redshift for this row. The [SIMBAD notes for PHL 1364](https://simbad.cds.unistra.fr/simbad/sim-id?Ident=PHL+1364) explicitly flag the galaxy classification in this paper as erroneous. The identification is prior work. We test it quantitatively here. The [2026 corrigendum](https://doi.org/10.1051/0004-6361/202661646e) concerns bolometric estimates. We use the original event date and do not infer luminosity or energy. The corrected machine-readable row was unavailable for comparison. The SkyDex live checker returned a NED quasar label with z = 1.796 at this position. Its provenance is unverified. The competing interpretation is a nearby Galactic binary with a measured Gaia parallax of 12.28 mas and a documented 2014 outburst. We tested the association using apparent motion.

Across 22 NEOWISE visits, fit each sky component with a constant, linear motion and annual cosine for alternating scan directions. Exclude the five visits between MJD 56800 and 57650, chosen after inspection. The 17 other visits give east and north rates of +85.9 and −34.5 mas/year. Removing one reference visit at a time gives +84.5 to +87.0 and −36.5 to −33.2 mas/year. Gaia DR3 independently measures +85.76 and −35.76. The Gaia motion with fitted offset and seasonal term predicts the five bright positions with 0.044 arcsec radial RMS. A stationary source with the same nuisance terms gives 0.460 arcsec. Reference star A shows only +7.2 and −2.6 mas/year versus Gaia +13.9 and −8.4, illustrating systematics of several mas/year. Seasonal terms can absorb parallax. The older 2010 WISE positions show an additional frame offset and were excluded from the NEOWISE fit.

A stricter alternative allows a stationary flare atop a moving star. Assign constant stellar W1 of 14.1 and fit the background location to the five visits using their variable flux fractions. Its RMS is 0.057 arcsec, ranging from 0.055 to 0.059 for baseline 13.9 to 14.3. Fitting the stationary flare location on four of the five bright visits and predicting the fifth in turn gives 0.067 to 0.074 arcsec RMS across those baseline choices. Run blend.py on the attached track.csv to repeat this post-selection comparison. That small difference leaves a close blend unresolved. A single fixed source is a poor explanation. The motion, matching outburst date and absence of a resolved neighbor favor the binary. No claim of a newly discovered flare, quasar or catalog error follows.

A screen of 29 infrared-excess targets yielded 26 evaluable long-term comparisons. Two passed, GD 56 and ASASSN-14dx. The known variable WD 0145+234 passed as a separate positive control. Nine distinct no-excess controls yielded no passes. The early rise was noticed after selection. There was no blind prediction of its amplitude or date.

Every retained January 2015 scan was brighter than every July 2014 scan in each band. Splitting each visit in time gives W1 rises of 0.3705 and 0.3340 mag and W2 rises of 0.508 and 0.453 mag. Two field stars changed by at most 0.061 mag in absolute value. Within-scan overlaps count once. Direct aperture sums in one image per visit per band also rose, by factors of 1.32 and 1.47, with no flagged aperture pixels. Those are the same instrument and part of the same observations.

[Isogai et al., Fig. 1](https://arxiv.org/pdf/1811.10054#page=3) show a broad optical decline over this interval. Their own dense photometry ended before the January visit. [The 2025 analysis](https://arxiv.org/abs/2504.07071) discusses the long recovery and uses pre-outburst photometry for its spectral energy distribution. Neither provides a second infrared measurement of this change.

The independent [Gaia DR3 epoch table](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I%2F355%2Fepphot&-c=38.615927+-4.908683&-c.rs=12&-out.max=500&-out.all=1) supplies 28 transits. The nearest optical pairs to the infrared visits were about 36 days later and two days earlier. Median G faded from 14.373 to 14.533. The shorter baseline complicates the picture. G was 14.678 about 24 days before the January Gaia pair, and 14.728 about 27 days after. That local optical brightening leaves open related variability in both bands. All eight early G transits have the noisy flag, but passed the variability rejection flag. The blue and red photometers show the same local change. The Gaia observations are too sparse to infer exact simultaneity or an infrared-only event.

## Measured

Coordinates are Gaia DR3 ICRS at 2016.0. Visit medians use Vega magnitudes and approximate IRSA MJD. Lower values mean brighter.

| MJD | W1 | W2 | Scans per band |
|---|---:|---:|---:|
| 56679.5 | 14.0775 | 13.7165 | 10 |
| 56869.0 | 12.0315 | 11.5995 | 10 |
| 57041.5 | 11.6810 | 11.1340 | 9 |
| 57230.8 | 12.7515 | 12.1730 | 12 |

July minus January magnitudes are 0.3505 and 0.4655. Central 95% bootstrap intervals from 10,000 resamples of scans within each visit are 0.327 to 0.391 and 0.427 to 0.502 mag. These describe sampling scatter conditional on the selected visits. They exclude systematics, between-visit variability and search selection.

## Inferred

The flux ratios are 10 raised to 0.4 times each magnitude difference. The two bands share a telescope and schedule. The rise cannot establish a separate outburst, the date of a peak, a lag relative to optical maximum or the presence of dust.

## Confidence

Strong evidence for a difference between the sampled visits. The detector orientation reversed by about 180 degrees, yet January 2014 was much fainter at the January orientation. Both July visits used similar orientations. Repeating comparisons within 0.05 cycles using three trial periods near 0.0575 days retains positive contrasts. This is a sensitivity check using MJD, without a precision barycentric ephemeris. Gaia and AllWISE show no cataloged second source within 20 arcseconds. A faint blend or intrinsic fluctuations remain possible.

## Left out

Only scans within three days of the four tabulated visit centers enter the test. Reject moon masks, affected band flags, poor frame quality, multiple-component fits, photometry worse than C, reduced chi-square at least 3, proximity to the South Atlantic Anomaly and large errors as implemented in verify.py. Later visits inform the original screen only.

## Open questions

Independent contemporaneous 3 to 5 micron photometry would test the infrared rise. The optical data provide context only. Catalog and literature coverage is incomplete.

## Reproduce

Use the exact public query URLs and file names in inputs.csv and run python motion.py with NumPy. This uses W1-selected NEOWISE positions, with at least five usable frames per visit. Gaia constants are from source 2488974302977323008 and reference 2488974199898108544 at J2016.0. Run sky.py with matplotlib for the figure. The reported RMS values are in-sample diagnostics for the chosen model family, with five visits excluded from the motion fit. No blind significance is claimed.

Save the linked Gaia TSV as I_355_epphot.tsv next to gaia_test.py and run python gaia_test.py. TimeG plus 55197 gives the barycentric day on the MJD scale, adequate for this day-level comparison.

At [IRSA Gator](https://irsa.ipac.caltech.edu/cgi-bin/Gator/nph-query) use neowiser_p1bs_psd, 3.6 arcsec cones, MJD 56660 through 57255, IPAC format. Save the three tables beside verify.py as early_ASASSN-14dx.tbl (38.6159268, -4.9086828), early_field_1.tbl (38.6013459, -4.9177193) and early_field_2.tbl (38.6374155, -4.9296825). Select ra, dec, mjd, w1mpro, w1sigmpro, w2mpro, w2sigmpro, cc_flags, qi_fact, moon_masked, qual_frame, w1rchi2, w2rchi2, nb, na, ph_qual, scan_id, frame_num, saa_sep. Run Python 3.11 verify.py. Run plot.py with matplotlib from the same folder to redraw the figure using scans.csv.

## Corrections

Updated the prior identification using the SIMBAD object notes.

2026-12-13. Updated the report byline from Project Skywatch to Logan Jacobs, Tampa Florida.

2026-12-13. Clarified the byline in response to [#1276](https://github.com/macrogrants/skydex/issues/1276). Logan Jacobs contributed archival analysis and auditing with OpenAI Codex assistance. Logan Jacobs claims no original observations, discovery credit, or priority. The scientific results are unchanged.
