---
id: erass1-soft-xray-counterpart-audit
name: "1eRASS J063153.4-471955"
batch_count: 20
short_description: "Twenty soft X-ray detections with empty 15-arcsecond SIMBAD searches."
claim: "Of 69 eRASS1 detections passing the specified soft-band and flag cuts, 20 had no SIMBAD entry within 15 arcseconds on 2026-12-10."
claim_type: catalog audit
kind: Soft X-ray sources
moving: false
discoverer: "Stephen Lantin (@astrobiopunk)"
discovered_date: "2026-12-10"
viewer: data-plot
coords: {ra_deg: 97.97262175084329, dec_deg: -47.331959020824826}
identifiers: ["1eRASS J063153.4-471955"]
images: {survey: legacy, fov_arcsec: 60}
viewer_data:
  plot:
    mode: spectrum
    x_label: "Band midpoint (keV)"
    y_label: "Count rate per band (counts/s)"
    series:
      - label: "1eRASS J063153.4-471955"
        style: points
        points: [[0.35, 0.186920986], [0.75, 0.0433388576], [1.5, 0.025832592]]
reproduce:
  command: python3 findings/code/erass1-soft-xray-counterpart-audit/summarize.py
  files:
    - {path: findings/code/erass1-soft-xray-counterpart-audit/catalog.csv, label: "All 20 detections and field checks"}
    - {path: findings/code/erass1-soft-xray-counterpart-audit/parent.csv, label: "69-source selection and SIMBAD cone outcomes"}
    - {path: findings/code/erass1-soft-xray-counterpart-audit/summarize.py, label: "Check selection and reproduce summary counts"}
  data_inputs: "HEASARC erass1main and XRAY, SIMBAD, Gaia DR3, Legacy Surveys DR10 and AllWISE"
credit:
  observed_by: "eROSITA collaboration and the multiwavelength survey teams"
  measured_by: "Original survey catalog teams. Cross-matching and catalog audit by Stephen Lantin (@astrobiopunk), with OpenAI Codex assistance."
  found_by: "Stephen Lantin (@astrobiopunk), catalog audit"
data:
  survey: "SRG/eROSITA, ROSAT, Gaia, DESI Legacy Imaging Surveys, WISE"
  release: "eRASS1 DR1, 2RXS, Gaia DR3, Legacy Surveys DR10, AllWISE"
  usage_rules: "Public catalog measurements and derived cross-matches. Survey and archive acknowledgments appear below."
known_check:
  date: "2026-12-10"
  sources: ["SIMBAD", "HEASARC XRAY", "Gaia DR3", "Legacy Surveys DR10", "AllWISE", "Skydex findings"]
  result: "All 20 detections are cataloged in eRASS1. All 20 SIMBAD cones were empty at 15 arcseconds. Larger searches and other catalogs yield possible counterparts."
reported_to: "not yet"
---

## Evidence

Twenty of 69 color-selected eRASS1 sources had empty 15-arcsecond SIMBAD cones. The other 49 included fields of known white dwarfs GD 50 and GD 153 and the pulsar Geminga. The attached parent table preserves each cone outcome so the denominator and membership can be checked as SIMBAD changes.

The featured source illustrates the sensitivity to search radius. The SIMBAD position of 1RXS J063154.6-471945 lies 15.5 arcseconds away. The revised ROSAT catalog lists 2RXS J063154.3-471942 at 15.4 arcseconds with a positional uncertainty of about 10.1 arcseconds. These two ROSAT entries derive from the same survey. A common source across ROSAT and eROSITA is plausible. [ROSAT 2RXS catalog](https://heasarc.gsfc.nasa.gov/W3Browse/rosat/rass2rxs.html)

## Measured

The featured source has 42.80 net counts in 0.2–0.5 keV, a rate of 0.1869 ± 0.0294 counts/s, and a catalog positional uncertainty of 2.19 arcseconds. The graph shows integrated count rates for the 0.2–0.5, 0.5–1 and 1–2 keV bands at their midpoints. Seven primary Legacy DR10 objects fall within 12 arcseconds. The nearest has a point-source fit at 2.65 arcseconds, with AB magnitudes g = 22.65 and r = 21.45.

Across the batch, eight entries have positive fitted X-ray extent, 15 have a Legacy DR10 primary object within 12 arcseconds, and ten have empty Gaia DR3 cones at 20 arcseconds. Four detections lie near Canopus, Sirius, Antares or Betelgeuse. These groups overlap.

## Inferred

The sample measures the outcome of a positional search. Source extent, field crowding, bright stars and catalog astrometric errors complicate individual associations. White dwarf and neutron star classifications remain open. The nearest optical source in each row is a field neighbor whose physical association has yet to be established.

## Confidence

The sample counts can be recomputed from the archived tables. Confidence in a physical association varies by field. No false-association probability was estimated, and no exposure-split, local-background or image-level test was performed. A blank photometry cell supplies no limiting magnitude.

## Left out

The parent selection excludes sources failing the cuts below and covers the public eRASS1 footprint. Follow-up photometry includes only the nearest primary Legacy source and only bands with signal-to-noise at least five. The complete catalog lists neighbor counts to show where that choice discards alternatives.

## Open questions

Does the featured eROSITA source share a counterpart with the ROSAT detection? Improved X-ray localization and inspection of the seven optical sources would help distinguish them. The extended and bright-star fields warrant separate image and exposure-map checks before compact-object follow-up.

## Reproduce

Run the command in the metadata with Python 3 to reselect the empty cones from the archived parent sample and reproduce the counts. To refresh the parent sample, run this ADQL at [NASA HEASARC TAP](https://heasarc.gsfc.nasa.gov/xamin/vo/tap).

```sql
SELECT TOP 1000 name, ra, dec, p1_count_rate, p2_count_rate, p3_count_rate, p1_counts
FROM erass1main
WHERE p1_counts >= 25
  AND p1_count_rate > 4 * p2_count_rate
  AND p1_count_rate > 6 * p3_count_rate
  AND optical_flag = 0 AND srcpos_snr_flag = 0 AND srcpos_bps_flag = 0
  AND srcpos_lga_flag = 0 AND srcpos_scl_flag = 0 AND srcpos_gc_flag = 0
ORDER BY p1_count_rate DESC
```

At each returned ICRS position rounded to five decimal degrees, run a 15-arcsecond SIMBAD coordinate search and retain explicit empty results. For the retained sources use catalog coordinates at full precision. Search Gaia DR3 to 20 arcseconds, Legacy DR10 primary objects and AllWISE to 12 arcseconds, HEASARC XRAY to 60 arcseconds, and SIMBAD to five arcminutes for field context. Separate catalog rows can describe the same observation. For Legacy nanomaggies use AB magnitude = 22.5 − 2.5 log10(flux) where flux × sqrt(inverse variance) ≥ 5. Catalogs queried on 2026-12-10. [SIMBAD, CDS Strasbourg](https://simbad.cds.unistra.fr/simbad/) · [Gaia, ESA/DPAC](https://gea.esac.esa.int/archive/) · [Legacy Surveys DR10](https://www.legacysurvey.org/dr10/) · [AllWISE, NASA/IPAC](https://irsa.ipac.caltech.edu/Missions/wise.html)

The X-ray measurements come from eROSITA-DE DR1 (Merloni et al. 2024), processed by the eSASS/NRTA team. This audit also uses HEASARC, NOIRLab Astro Data Lab, the ROSAT catalog of Boller et al. (2016), and the NWAY cross-associations of Salvato et al. (2018). [eROSITA-DE DR1](https://erosita.mpe.mpg.de/dr1/) · [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/) · [Legacy Surveys acknowledgments](https://www.legacysurvey.org/acknowledgment/)

## Corrections

Initial submission, 2026-12-10.
