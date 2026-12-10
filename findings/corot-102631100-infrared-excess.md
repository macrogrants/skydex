---
id: corot-102631100-infrared-excess
name: CoRoT 102631100
short_description: "A G8 dwarf aligned with a bright 12 and 22 µm source"
claim: "Dyson Atlas identified a strong 12 and 22 µm excess aligned with the spectroscopically classified G8V star CoRoT 102631100. The origin of the excess is unresolved at WISE resolution."
claim_type: archival candidate
status: candidate
kind: stellar-infrared-excess
topic: stars-transients
known_host: true
moving: false
discoverer: "Sahin Torlakcik (@torlakciksahin)"
discovered_date: "2026-10-28"
viewer: figure
coords:
  ra_deg: 100.54558152425133
  dec_deg: -0.38775759177611807
identifiers:
  - Gaia DR3 3119453546162569984
  - CoRoT 102631100
  - WISEA J064210.93-002315.8
  - 2MASS J06421094-0023158
  - SSTSL2 J064210.93-002315.5
images:
  cutout: findings/assets/corot-102631100-infrared-excess/wise-w4.webp
  cutout_label: "AllWISE W4 at 22 µm (north up, east left)"
  fov_arcsec: 60.5
  figure: findings/assets/corot-102631100-infrared-excess/wise-w1-w4.webp
  figure_caption: "AllWISE W1–W4. Cyan marks the Gaia position at the WISE epoch. White circles mark the two nearest AllWISE neighbours."
summary_rows:
  - label: Star
    value: "G8V at ~526 pc"
    dim: "AAOmega spectral classification and Gaia DR3 parallax"
  - label: W3 / W4
    value: "7.5 / 37.4 mJy"
    dim: "AllWISE signal-to-noise 29.9 / 18.9"
  - label: WISE images
    value: "12/12 positive per band"
    dim: "2010 March 27–28, with both halves recovering W3 and W4"
  - label: Spitzer 8 µm
    value: "2.364 mJy"
    dim: "SEIP source 0.43″ from the Gaia position"
reproduce:
  data_inputs: "Gaia DR3 source 3119453546162569984, AllWISE source WISEA J064210.93-002315.8, Atlas tile 0998p000_ac51 and AllWISE MEP source 0998p000_ac51-024369, and Spitzer SEIP source SSTSL2 J064210.93-002315.5."
credit:
  observed_by: "NASA WISE and Spitzer, ESA Gaia and the AAOmega team"
  measured_by: "WISE, Spitzer and Gaia catalogue teams, Guenther et al. for spectral classification, and Sahin Torlakcik (Dyson Atlas) for the excess and image checks"
  found_by: "Sahin Torlakcik (Dyson Atlas)"
data:
  survey: "WISE, Spitzer, Gaia, 2MASS and AAOmega"
  release: "WISE All-Sky, AllWISE Source Catalog and Multiepoch Photometry, Spitzer Enhanced Imaging Products Source List, Gaia DR3, 2MASS PSC and Guenther et al. (2012)"
  usage_rules: "WISE cutouts are drawn from public AllWISE Atlas images supplied by NASA/IPAC IRSA."
known_check:
  date: "2026-12-11"
  sources:
    - Skydex findings and pull requests
    - SIMBAD and Guenther et al. (2012)
    - AllWISE, Spitzer SEIP and 2MASS catalogue lookups through NASA/IPAC IRSA
    - Literature searches by Gaia, CoRoT, WISE, Spitzer and 2MASS identifiers
  result: "The star and the WISE detections are catalogued. The searches did not find an earlier report interpreting this particular infrared excess."
reported_to: "not yet"
---

## Evidence

The W3 and W4 peaks lie close to the Gaia position. The Atlas-image centroid offsets are approximately 0.5″ in W3 and 0.9″ in W4. The bright neighbour southwest of the star in W1 and W2 is about 22″ away and is visibly separate from the main mid-infrared peak. AllWISE used two components in the local fit (`nb=2`, `na=0`). The band-specific profile-fit reduced chi-square values are 0.95 and 0.84 in W3 and W4.

The AllWISE Multiepoch Photometry table contains 12 finite measurements with positive errors in each band on 2010 March 27–28. All 12 fluxes are positive in both bands. Splitting chronologically into two groups of six gives inverse-variance weighted signal-to-noise ratios of approximately 35 and 36 in W3, and 21 and 27 in W4. These are formal values from the forced-photometry uncertainties. The WISE All-Sky reduction also recovers both bands from overlapping observations.

A Spitzer SEIP source lies 0.43″ from Gaia. Its IRAC flux density rises from 1.654 mJy at 5.8 µm to 2.364 mJy at 8.0 µm, opposite a bare G-dwarf photosphere. Both bands are direct IRAC detections in normal regions of their mosaics. The two catalogue aperture sizes give similar fluxes. The source-level background match flag warrants checking the mosaics. The SEIP entry has no MIPS 24 µm measurement.

## Measured

| Band | AllWISE magnitude | Catalogue S/N |
| --- | ---: | ---: |
| W1, 3.4 µm | 12.287 ± 0.036 | |
| W2, 4.6 µm | 12.261 ± 0.027 | |
| W3, 12 µm | 9.063 ± 0.036 | 29.9 |
| W4, 22 µm | 5.874 ± 0.057 | 18.9 |

Guenther et al. classified the star as G8V with AAOmega. Its Gaia DR3 parallax is 1.89966 ± 0.01739 mas, corresponding to approximately 526 pc by direct inversion.

## Inferred

In the Dyson Atlas reference fit, the W3 and W4 fluxes are about 19 and 359 times the stellar photospheric predictions. If the emission is associated with the star, a single-temperature model gives approximately 160 K and an infrared fraction near 8%. The stellar age is unmeasured.

## Open questions

Can higher-resolution mid-infrared images place the emission on the star or resolve a distinct source? The field lies 2.2° from the Galactic plane, so a closely aligned object or local background structure remains plausible.

## Reproduce

- [AllWISE catalogue cone](https://irsa.ipac.caltech.edu/cgi-bin/Gator/nph-query?catalog=allwise_p3as_psd&objstr=100.5455815%20-0.3877576&spatial=Cone&radius=35&radunits=arcsec&outfmt=1)
- [AllWISE single-exposure photometry cone](https://irsa.ipac.caltech.edu/cgi-bin/Gator/nph-query?catalog=allwise_p3as_mep&objstr=100.5455815%20-0.3877576&spatial=Cone&radius=3&radunits=arcsec&outfmt=1)
- [W3 Atlas FITS cutout](https://irsa.ipac.caltech.edu/ibe/data/wise/allwise/p3am_cdd/09/0998/0998p000_ac51/0998p000_ac51-w3-int-3.fits?center=100.54558152%2C-0.38775759deg&size=240arcsec) and [W4 Atlas FITS cutout](https://irsa.ipac.caltech.edu/ibe/data/wise/allwise/p3am_cdd/09/0998/0998p000_ac51/0998p000_ac51-w4-int-3.fits?center=100.54558152%2C-0.38775759deg&size=240arcsec)
- [Spitzer SEIP catalogue cone](https://irsa.ipac.caltech.edu/cgi-bin/Gator/nph-query?catalog=slphotdr4&objstr=100.5455815%20-0.3877576&spatial=Cone&radius=25&radunits=arcsec&outfmt=1). Use the `i3_f_ap1` and `i4_f_ap1` fluxes for `SSTSL2 J064210.93-002315.5`.
- [Guenther et al. (2012), Table 2](https://doi.org/10.1051/0004-6361/201219121)

For the split check, select MEP source `0998p000_ac51-024369`. Sort by MJD, then keep finite fluxes and finite positive flux errors independently in each band. In each half compute the sum of flux divided by squared error, divided by the square root of the sum of inverse squared errors.

## Corrections

- 2026-12-11. Added the Spitzer SEIP counterpart and its IRAC measurements.
