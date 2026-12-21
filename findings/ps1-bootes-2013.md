---
id: ps1-bootes-2013
name: Boötes transient candidate · April 2013
short_description: A point of light in Boötes faded by nearly half in 19 days
claim: Nine Pan-STARRS1 images on five nights show a transient candidate at PS1 DR2 144512191802382047. Its i-band flux fell by 47.2% from April 1 to 20, 2013.
claim_type: archival candidate
kind: Optical transient candidate
status: candidate
uat:
- Transient sources
- Light curves
- Time domain astronomy
moving: false
discoverer: David Zhou (@daviddzhou)
discovered_date: '2026-12-20'
viewer: data-plot
images:
  cutout: findings/assets/ps1-bootes-2013/2013-04-01.webp
  cutout_label: PS1 i · 2013-04-01 UTC
  cutouts:
  - src: findings/assets/ps1-bootes-2013/2013-04-01.webp
    label: PS1 i · 2013-04-01 UTC
  - src: findings/assets/ps1-bootes-2013/2013-04-20.webp
    label: PS1 i · 2013-04-20 UTC
  - src: findings/assets/ps1-bootes-2013/2014-06-11.webp
    label: PS1 i · 2014-06-11 UTC
  - src: findings/assets/ps1-bootes-2013/2012-04-14.webp
    label: PS1 i · 2012-04-14 UTC
  crosshair: true
  fov_arcsec: 16
  scale_label: 16″ across · N up, E left
coords:
  ra_deg: 219.180287
  dec_deg: 30.42624
  epoch_mjd: 56383.60220310741
identifiers:
- PS1 DR2 144512191802382047
- PSO J219.1803+30.4262
summary_rows:
- label: fading
  value: 0.692 ± 0.046 mag in i
  dim: April 1 to 20, 2013 · statistical errors only
- label: other filters
  value: 0.285 ± 0.040 mag in g and 0.370 ± 0.087 mag in r
  dim: April 8 to 11 and April 8 to 15, respectively
- label: before
  value: z > 20.96 AB mag on January 27, 2013
  dim: Local 5σ limit in a different filter. The onset is unknown.
- label: position
  value: 14h 36m 43.269s  +30° 25′ 34.46″
  dim: ICRS · PS1 DR2 144512191802382047
- label: type
  value: Unclassified
  dim: A supernova is plausible. No spectrum of the transient was found.
viewer_data:
  plot:
    mode: timeseries
    x_label: Day of April 2013 (UTC)
    y_label: AB magnitude
    invert_y: true
    legend_pos: bottom-left
    series:
    - label: PS1 g
      color: '#20b981'
      style: points
      points:
      - - 8.510087707407365
        - 19.522453216018892
        - 0.03021245687949132
      - - 11.600525399764592
        - 19.80773801758089
        - 0.025936431979404626
    - label: PS1 r
      color: '#f38149'
      style: points
      points:
      - - 8.531025207405037
        - 19.487620139544546
        - 0.03452500592804085
      - - 15.558400707413966
        - 19.857992314003177
        - 0.07972731369840286
    - label: PS1 i
      color: '#5399f4'
      style: points
      points:
      - - 1.608672553251381
        - 19.601618370116555
        - 0.027940582769997516
      - - 20.53556600446609
        - 20.294077059745465
        - 0.036576741615156116
credit:
  observed_by: Pan-STARRS1 Surveys and PS1 Science Consortium, GPC1 on Haleakalā. STScI hosts the DR2 data at MAST.
  measured_by: Pan-STARRS1 supplied the catalog photometry. OpenAI Codex ran the archive search, image checks, subtractions and light-curve analysis for David Zhou.
  found_by: David Zhou (independent amateur, @daviddzhou), with AI assistance. The finding concerns the 2013 event at an existing catalog position.
data:
  survey: Pan-STARRS1 3π Survey
  release: PS1 DR2 at MAST · https://doi.org/10.17909/s0zg-jx37
  usage_rules: Public DR2 detections and calibrated warp images. PS1 Surveys, PS1 Science Consortium and STScI/MAST. The four fields use the same linear display scale. See https://archive.stsci.edu/publishing/mission-acknowledgements and https://archive.stsci.edu/publishing/data-use.
known_check:
  date: '2026-12-21'
  sources:
  - TNS
  - Skydex
  - SIMBAD
  - NED
  - WISeREP
  - AAVSO VSX
  - Gaia DR3
  - SkyBoT
  - Fink
  - ALeRCE
  - ANTARES
  - Lasair
  - Rochester
  - Open Supernova Catalog
  - CBAT
  - CRTS
  - MASTER
  - PTF/iPTF
  result: No matching public transient report located. The December 21 TNS search covered all dates within 60″, including entries flagged as bogus. NED lists a galaxy 5.4″ away. Some historical positions are missing and private records are inaccessible. Discovery priority remains open.
reported_to: not yet
reproduce:
  command: python3 findings/code/ps1-bootes-2013/verify.py
  files:
  - path: findings/code/ps1-bootes-2013/verify.py
    label: Recalculate nightly brightness and fading. Optional full image replay with --raw DIR --fetch.
  - path: findings/code/ps1-bootes-2013/photometry.csv
    label: All 12 PS1 DR2 detections, catalog fluxes in Jy, UTC times and exclusion reasons
  - path: findings/code/ps1-bootes-2013/comparisons.csv
    label: 92 event comparisons and 46 comparisons between reference frames
  - path: findings/code/ps1-bootes-2013/images.csv
    label: Image masks, January limit, display calibration and public FITS links
  - path: findings/code/ps1-bootes-2013/cutouts.py
    label: Rebuild the four display fields from PS1 image arrays
  - path: findings/code/ps1-bootes-2013/prior.csv
    label: Earlier reports, nearby objects, search limits and gaps in coverage
  - path: findings/code/ps1-bootes-2013/subtract.py
    label: Image subtraction with matched point spread functions and blank sky controls
  - path: findings/code/ps1-bootes-2013/inputs.csv
    label: Addresses and checksums for optional full replay of the image tests
  - path: findings/code/ps1-bootes-2013/coverage.csv
    label: 42 g, r and i exposures for the expanded comparison set
  - path: findings/code/ps1-bootes-2013/selection.csv
    label: Original frame selection including masks and the pre-event z limit
  data_inputs: Pan-STARRS1 DR2 GPC1, skycell 1978.064. The quick check runs offline. To reproduce the subtractions, add --raw DIR --fetch to the command. For the four display fields use cutouts.py DIR --fetch. Data source https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv?objID=144512191802382047
---

## Plain-language summary

In April 2013, a point of light in Boötes faded by nearly half in 19 days when viewed through the same Pan-STARRS1 filter. A supernova in the galaxy beside it could explain the change, but an outburst on a much closer star could look similar.

## Introduction

The [Pan-STARRS1 catalog](https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv?objID=144512191802382047) already lists the source as PS1 DR2 144512191802382047. The question is whether its recorded changes in brightness reveal a previously unreported transient.

## Methods

An AI-assisted search grouped public Pan-STARRS1 measurements by source and flagged short runs of detections, including the known transient PTF13aro. Nine of the 12 catalog detections at this position had usable images on five nights. One April 8 detection lacked a matching archived image, and detector masks affected the source on April 17 and 26.

## Results

From April 1 to 20, the nightly mean i-band magnitude changed from 19.602 ± 0.028 to 20.294 ± 0.037 AB, a flux decline of 47.2% with a statistical uncertainty of 2.2 percentage points. The source also faded in g and r, and all nine positions fall within 0.17 arcseconds of the reported coordinates. Subtraction against 29 reference images recovered the source in all 92 comparisons, which reuse those nine exposures.

## Discussion

The galaxy SDSS J143642.89+302532.0 lies 5.4 arcseconds away on the sky, but no spectrum of the transient establishes its type or connects it to that galaxy. The [Transient Name Server](https://www.wis-tns.org/search?reported_within_last_value=&ra=219.180287&decl=30.426240&radius=60&coords_unit=arcsec&unreal=all) returned no public match within 60 arcseconds, and 108 historical Palomar names still lack verified positions in this search. Measuring the same position in the [Catalina exposures](http://nunuku.caltech.edu/cgi-bin/getcsssiap.cgi?RA=219.180287&Dec=30.42624&Rad=0.28&OUT=csv&.submit=Submit) listed for April 6 and 22, 2013, could show whether a second telescope recorded the fading.
