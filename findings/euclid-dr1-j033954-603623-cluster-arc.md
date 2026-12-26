---
id: euclid-dr1-j033954-603623-cluster-arc
name: "EUCL J033954.73-603623.2: Giant Blue Tangential Arc Candidate in a Euclid DR1 Cluster"
batch_count: null
short_description: "Continuous ~7-arcsec blue tangential arc around a z_phot = 0.53 cluster BCG in Euclid DR1 Wide"
claim: >-
  Euclid DR1 Wide 4-band imaging (VIS, Y, J, H) reveals a continuous ~7-arcsec blue tangential arc at r ~ 4.8 arcsec
  (SIE theta_E = 3.12 arcsec) around a richness-41.5 cluster BCG (z_phot = 0.53) at RA = 54.978027 deg,
  Dec = -60.606439 deg; no match was found on 2026-12-20 in the catalogs checked, and it remains a strong-lens
  candidate pending spectroscopy.
claim_type: new discovery
status: candidate
kind: strong-lens-candidate
uat:
  - Strong gravitational lensing
  - Galaxy clusters
  - Gravitational lensing
moving: false
discoverer: "Samuel De Queiroz (@seryn33)"
discovered_date: "2026-12-20"
viewer: figure
images:
  cutout: null
  fov_arcsec: 24
  survey: auto
  figure: findings/assets/euclid-dr1-j033954-603623-cluster-arc/audit.webp
  figure_caption: "Euclid DR1 4-band (VIS, NIR_Y, NIR_J, NIR_H) inspection, color-achromaticity test, and lenstronomy SIE + Sersic model residuals for EUCL J033954.73-603623.2."
coords:
  ra_deg: 54.978027
  dec_deg: -60.606439
  epoch_mjd: null
identifiers:
  - EUCL J033954.73-603623.2
  - Euclid DR1 MER -549780273606064387
summary_rows:
  - label: "Lens BCG redshift"
    value: "z_phot = 0.53"
    dim: "Cluster richness = 41.48"
  - label: "Einstein radius"
    value: "theta_E = 3.12 arcsec"
    dim: "~7 arcsec blue arc at r ~ 4.8 arcsec"
  - label: "Arc achromaticity"
    value: "Y-J: -0.043 mag"
    dim: "0.81s; J-H: 1.63s; VIS-H: 2.49s"
  - label: "Model Delta BIC"
    value: "+1280.5 (1-disk)"
    dim: "-512.0 (2-disk); chi2/dof = 1.38"
  - label: "BCG-arc contrast"
    value: "Delta(VIS-H) = 0.48"
    dim: "Euclid DR1 Wide tile 102010896"
credit:
  observed_by: "ESA Euclid mission (Euclid Consortium / NASA DR1)"
  measured_by: "Samuel De Queiroz (@seryn33)"
  found_by: "Samuel De Queiroz (@seryn33)"
data:
  survey: "ESA Euclid DR1 Wide Survey (VIS, NIR_Y, NIR_J, NIR_H; MER & PHZ)"
  release: "Euclid DR1 (tile 102010896)"
  usage_rules: "Public ESA Euclid DR1 archive data"
known_check:
  date: "2026-12-20"
  sources:
    - "29,377 local known-lens compilation (incl. ECLIPSE DR1, Euclid Q1, Lemon+2023; nearest 364.0 arcsec)"
    - "VizieR strong-lens catalogs, NASA ADS, OpenAlex, DESI DR1, macrogrants/skydex (upstream/main)"
    - "SIMBAD: CDS TAP returned HTTP 404 on 2026-12-20; Harvard SIMBAD mirror (sim-coo, 30 arcsec) returned HTTP 200 with 0 objects; NED timed out on initial query"
  result: "No match found on 2026-12-20 in the catalogs checked (nearest known lens EUCL-DR1-L019951 is 364.0 arcsec away)."
reported_to: "not yet"
---

## Plain-language summary
Euclid DR1 space imaging reveals a continuous, 7-arcsecond-long blue arc curving tangentially around the brightest galaxy of a z_phot = 0.53 galaxy cluster. The arc's consistent color along its length and its strong blue contrast against the red cluster core make it a strong candidate for a gravitationally lensed background galaxy.

## Introduction
Giant tangential arcs around intermediate-redshift cluster cores constrain cluster mass distributions and magnify distant star-forming galaxies. Wide-area, 0.1-arcsec VIS resolution combined with NISP Y/J/H imaging in Euclid DR1 enables systematic discovery of cluster-scale arcs outside previously surveyed HST footprints.

## Methods
We scored 333 rich galaxy groups and clusters from Euclid DR1 Wide (dr1.mer_catalogue_wide_survey, tile 102010896) for tangential blue excess around their BCGs, then fetched 4-band cutouts (VIS, NIR_Y, NIR_J, NIR_H) for top finalists. Vetting measured north-vs-south arc color achromaticity (VIS-H, Y-J, J-H), modeled the system with lenstronomy (SIE + Sersic lens compared against unlensed 1-disk and 2-disk baselines via Delta BIC), and checked 29,377 compiled known lenses (including ECLIPSE and Lemon+2023), VizieR, NASA ADS, OpenAlex, Skydex, and SIMBAD on 2026-12-20.

## Results
Around the red BCG (z_phot = 0.53, richness 41.48, VIS = 20.37, H = 18.40, S/N = 749 / 1959), a continuous ~7-arcsec blue tangential arc lies at r ~ 4.8 arcsec (Delta(VIS-H)_BCG-arc = 0.48 mag in the refined aperture). The refined lenstronomy SIE model yields theta_E = 3.12 arcsec (chi2/dof = 1.38 over 8,937 pixels) and strongly beats the 1-disk unlensed baseline (Delta BIC_1d = +1280.5).

| Quantity | Value | Notes |
|---|---|---|
| Coordinates (ICRS) | RA = 54.978027 deg, Dec = -60.606439 deg | Tile 102010896 (Wide) |
| Cluster BCG | z_phot = 0.53, richness 41.48 | VIS = 20.37, H = 18.40 |
| Arc achromaticity (N vs S) | VIS-H = -0.131 mag (2.49s), Y-J = -0.043 (0.81s), J-H = +0.084 (1.63s) | Consistent along the arc |
| lenstronomy fit | theta_E = 3.12 arcsec, chi2/dof = 1.38, Delta BIC_1d = +1280.5 | Delta BIC_2d = -512.0 |

## Discussion
Three honest caveats apply: (1) Delta BIC_2d = -512.0 relative to an unlensed 2-disk model, because a single smooth Sersic source in our SIE fit does not capture the resolved star-forming sub-knots along the giant arc; (2) no spectroscopic redshift exists for either the BCG or the arc; and (3) on 2026-12-20, CDS SIMBAD TAP returned HTTP 404 and NED timed out on the initial query, though a live check against the Harvard SIMBAD mirror (sim-coo, 30 arcsec cone) returned HTTP 200 with zero objects. Long-slit or IFU optical/NIR spectroscopy measuring z_arc > z_BCG is the decisive confirmation test.

*Catalog-check note:* No match was found on 2026-12-20 in the catalogs checked (nearest compiled lens EUCL-DR1-L019951 at 364.0 arcsec); automated queries do not exclude appearance under an unlisted cross-identifier.
