---
id: roman-j100038p020701-transient
name: Roman J100038.89+020701.3
short_description: Point source fading on three Roman dates in the COSMOS field, 3 arcsec from a galaxy at z = 0.25; supernova candidate
claim: 'Candidate extragalactic transient in the COSMOS field: a stationary point source that faded from AB 23.29 to 25.02 (F062) and from 23.45 to 24.55 (F158) between 2026-10-24 and 2026-12-08, on 24
  Roman exposures at 12 pixel positions. No catalogued object within 3 arcsec in COSMOS2020; the nearest galaxy, 3.1 arcsec away, is at redshift 0.25. Not a latent image. Not on the Transient Name Server
  as checked through a mirror. Most likely a supernova after maximum (inferred); Type Ia templates do not fit; no class is claimed. No spectrum.'
claim_type: new discovery
status: candidate
kind: transient-candidate
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-11'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-j100038p020701-transient/f062_2026-10-24.webp
    label: 2026-10-24 · F062, mean of 4 exposures (N up, E left)
  - src: findings/assets/roman-j100038p020701-transient/f062_2026-11-12.webp
    label: 2026-11-12 · F062, mean of 4 exposures
  - src: findings/assets/roman-j100038p020701-transient/f062_2026-12-08.webp
    label: 2026-12-08 · F062, mean of 4 exposures
  - src: findings/assets/roman-j100038p020701-transient/f062_diff.webp
    label: F062 · 2026-10-24 minus 2026-12-08
  - src: findings/assets/roman-j100038p020701-transient/f158_2026-10-24.webp
    label: 2026-10-24 · F158, mean of 4 exposures
  - src: findings/assets/roman-j100038p020701-transient/f158_2026-11-12.webp
    label: 2026-11-12 · F158, mean of 4 exposures
  - src: findings/assets/roman-j100038p020701-transient/f158_2026-12-08.webp
    label: 2026-12-08 · F158, mean of 4 exposures
  - src: findings/assets/roman-j100038p020701-transient/f158_diff.webp
    label: F158 · 2026-10-24 minus 2026-12-08
  cutout_label: Roman WFI · one linear stretch per filter · flagged pixels (do-not-use, jump, hot, warm) left out · the galaxy at z = 0.25 is 3.1 arcsec to the north-east, at the upper-left edge
  fov_arcsec: 6.7
  scale_label: 1" (18 cutout pixels of 0.055 arcsec)
coords:
  ra_deg: 150.162037
  dec_deg: 2.11703
  epoch_mjd: 61337.45
identifiers:
- Roman program 1049 by-product C1049_F00
- ICRS 150.162037 +2.117030
- cosmos1049_61185 in the table of roman-commissioning-tde-search-null
summary_rows:
- label: brightness
  value: AB 23.29 ± 0.02 (F062), 23.45 ± 0.04 (F158)
  dim: 2026-10-24, the first Roman date; brightest seen
- label: fading
  value: 1.73 mag (F062), 1.10 mag (F158) in 44.7 days
  dim: AB 25.02 ± 0.10 and 24.55 ± 0.10 on 2026-12-08; reddened by 0.84 mag in F062 - F158 by 2026-11-12
- label: detections
  value: 2 filters, 3 dates, 24 exposures
  dim: 4 pixel positions per date, detector WFI10; signal-to-noise 11 to 46 per date and filter
- label: motion
  value: < 0.02 arcsec over 44.7 days
  dim: -0.043 ± 0.062 and -0.034 ± 0.064 arcsec/yr (east, north)
- label: latent image
  value: excluded
  dim: 48 earlier exposures read, no saturated pixel within 6 px; largest expected latent 6 % of the signal
- label: host
  value: none catalogued within 3 arcsec (COSMOS2020)
  dim: galaxy 3.1 arcsec NE, HSC r 19.66, redshift 0.247 (NED) / photometric 0.249; 12 kpc projected at that redshift
- label: class
  value: supernova candidate, class not known
  dim: Type Ia templates excluded in both redshift modes; stripped-envelope and IIn fit (inferred)
viewer_data:
  export_pill: Fading point source in COSMOS · three Roman dates, two filters · 2026-10-24 to 2026-12-08
  plot:
    mode: timeseries
    title: Roman forced photometry at the position (0.2 arcsec aperture, corrected to total)
    x_label: Modified Julian Date
    y_label: Flux (nJy)
    y_ref: 0
    legend_pos: top-right
    series:
    - label: Roman F062, mean of 4 exposures per date
      color: '#257de0'
      style: points
      points:
      - - 61337.447
        - 1760.7
        - 38.0
      - - 61356.04
        - 571.8
        - 31.3
      - - 61382.118
        - 355.0
        - 30.9
    - label: Roman F158, mean of 4 exposures per date
      color: '#008a17'
      style: points
      points:
      - - 61337.464
        - 1515.6
        - 60.7
      - - 61356.076
        - 1072.8
        - 49.0
      - - 61382.133
        - 550.7
        - 50.2
reproduce:
  command: see findings/code/roman-j100038p020701-transient/run.txt
  files:
  - path: findings/code/roman-j100038p020701-transient/photometry.csv
    label: Forced photometry per date and filter (the plotted points), with 3-sigma limits and within-date chi-square
  - path: findings/code/roman-j100038p020701-transient/forced_exposures.csv
    label: 'Forced photometry per exposure: pixel position, aperture sums, aperture corrections, relative zero points'
  - path: findings/code/roman-j100038p020701-transient/centroids.csv
    label: Per-exposure centroids relative to the position (motion fit input)
  - path: findings/code/roman-j100038p020701-transient/stacks_motion.txt
    label: Aperture sums, aperture ratios and centroids on the stacked cutouts; motion fit
  - path: findings/code/roman-j100038p020701-transient/latent_table.csv
    label: Latent-image test per object, with the two control latent images
  - path: findings/code/roman-j100038p020701-transient/latent_rows.csv
    label: Latent-image test per detection exposure and earlier exposure
  - path: findings/code/roman-j100038p020701-transient/host.json
    label: COSMOS2020 (Classic, Farmer), COSMOS2015, DEIMOS, Chandra (IRSA), NED, SIMBAD and ALeRCE cones, dust value; with the control C1049_T07
  - path: findings/code/roman-j100038p020701-transient/simbad.csv
    label: SIMBAD rows within 10 arcsec (Harvard mirror)
  - path: findings/code/roman-j100038p020701-transient/simbad_log.txt
    label: SIMBAD query log with the control
  - path: findings/code/roman-j100038p020701-transient/alerce_objects.json
    label: ALeRCE Rubin objects within 5 arcsec as returned
  - path: findings/code/roman-j100038p020701-transient/alerce_control_objects.json
    label: The same for the control position (C1049_T07, a known Rubin object)
  - path: findings/code/roman-j100038p020701-transient/alerce_area_p1.json
    label: ALeRCE Rubin objects within 3 arcmin, page 1
  - path: findings/code/roman-j100038p020701-transient/alerce_area_p2.json
    label: ALeRCE Rubin objects within 3 arcmin, page 2
  - path: findings/code/roman-j100038p020701-transient/alerce_area_p3.json
    label: ALeRCE Rubin objects within 3 arcmin, page 3
  - path: findings/code/roman-j100038p020701-transient/alerce_area_p4.json
    label: ALeRCE Rubin objects within 3 arcmin, page 4
  - path: findings/code/roman-j100038p020701-transient/alerce_area_p5.json
    label: ALeRCE Rubin objects within 3 arcmin, page 5
  - path: findings/code/roman-j100038p020701-transient/alerce_area_p6.json
    label: ALeRCE Rubin objects within 3 arcmin, page 6
  - path: findings/code/roman-j100038p020701-transient/objects.csv
    label: Inputs of the light-curve fits (redshift, host, flux mode)
  - path: findings/code/roman-j100038p020701-transient/fit_classes.csv
    label: Light-curve fit per class and redshift mode, as the rules require (free constant per filter)
  - path: findings/code/roman-j100038p020701-transient/fit_row.json
    label: Label and summary of that fit
  - path: findings/code/roman-j100038p020701-transient/fit_raw_classes.csv
    label: The same without the free constants (variant, not the rules)
  - path: findings/code/roman-j100038p020701-transient/fit_raw_row.json
    label: Label and summary of the variant
  - path: findings/code/roman-j100038p020701-transient/fit.png
    label: Best fit per class, as the rules require
  - path: findings/code/roman-j100038p020701-transient/fit_raw.png
    label: Best fit per class, variant
  - path: findings/code/roman-j100038p020701-transient/RULES_classification.txt
    label: Classification rules written 2026-12-11, with dated amendments
  - path: findings/code/roman-j100038p020701-transient/RULES_byproducts_2026-12-12.txt
    label: Rules for drafting by-products, written 2026-12-12 after the light curves had been seen
  - path: findings/code/roman-j100038p020701-transient/CUTS_v2_2026-12-11.txt
    label: Catalogue-search cuts frozen before unblinding, with dated amendments
  - path: findings/code/roman-j100038p020701-transient/cutflow_F_cosmos1049.csv
    label: Real versus scrambled-date and same-night control counts at each cut, F channel, program 1049
  - path: findings/code/roman-j100038p020701-transient/amend_counts_cosmos1049.csv
    label: Counts after the dated amendments
  - path: findings/code/roman-j100038p020701-transient/cat_candidates_cosmos1049.csv
    label: Catalogue-level candidate list of the field
  - path: findings/code/roman-j100038p020701-transient/tns_mirror_cone.txt
    label: Transient Name Server check through the Fink mirror, with the control
  - path: findings/code/roman-j100038p020701-transient/skydex_match.txt
    label: Skydex position index check
  - path: findings/code/roman-j100038p020701-transient/code.txt
    label: Every script of this entry, concatenated; split at the lines "### <file name>"
  - path: findings/code/roman-j100038p020701-transient/run.txt
    label: Commands in order
  - path: findings/code/roman-j100038p020701-transient/make_entry.py
    label: Assembles this entry
  - path: findings/code/roman-j100038p020701-transient/body.md
    label: Text of this entry
  repo: null
  data_inputs: Roman WFI program 1049 (RAPID CAR-198 Implementation), L2 calibrated images and L4 per-exposure catalogues of 2026-10-24, 2026-11-12 and 2026-12-08, public bucket s3://stpubdata/roman/public/1049/
    (anonymous HTTPS), as listed on 2026-12-11; for the latent-image test, the exposures taken before each detection exposure (programs 1049 and 1008). Catalogue and broker queries as logged in the files
    above.
credit:
  observed_by: Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1049 'RAPID CAR-198 Implementation' (PI Jacob Jencson); data processed and served by the Roman Science Operations
    Center at STScI (MAST).
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1049 (COSMOS field)
  release: First public commissioning release; bucket listing of 2026-12-11
  usage_rules: Public, non-proprietary data served from the STScI public bucket. Cutouts are derived from the public L2 images.
known_check:
  date: '2026-12-12'
  sources:
  - 'Transient Name Server, through the public copy held by the Fink broker (2026-12-12 15:08 UT; 82,360 objects of 2024-2026, latest discovery 2026-12-10 13:35 UT; the control AT 2026amvp is returned at
    0.03 arcsec): nothing within 30 arcsec; nearest AT 2025ogt at 345 arcsec. The Transient Name Server itself was not queried'
  - 'Rubin alerts through ALeRCE (2026-12-12 09:24 UT; control C1049_T07, a known Rubin object, returned at 0.03 arcsec): no object within 3 arcsec; two single-detection objects 3.05 and 3.9 arcsec away,
    at the galaxy, both of 2026-02-19'
  - 'COSMOS2020 (Classic and Farmer), COSMOS2015, DEIMOS 10k redshifts and Chandra COSMOS-Legacy at IRSA (2026-12-12 09:23 UT): nearest object the galaxy 3.1 arcsec away; nothing at the position; no X-ray
    source'
  - 'NED (2026-12-12 09:24 UT): nearest WISEA J100039.06+020703.1 (galaxy, z = 0.24719) at 3.2 arcsec. SIMBAD (Harvard mirror, 2026-12-12 09:30 UT; control M31 found): 12 COSMOS galaxies within 10 arcsec,
    none within 3 arcsec. SIMBAD at CDS answered HTTP 404'
  - 'Skydex position index (commit c523f90, 2026-12-12 15:09 UT): the position is in the candidate tables attached to roman-j095945p022342-transient and roman-j100103p022338-transient (as C1049_F00) and
    in the table of roman-commissioning-tde-search-null (as cosmos1049_61185); no entry is about the source'
  - 'NOT CHECKED: AAVSO VSX, Gaia, CatWISE, Legacy Surveys and ZTF at this position; Fink and other Rubin brokers; HST, JWST, Euclid, HSC and CFHT images of the position; VizieR (connection timed out);
    DESI redshifts'
  result: Not on the Transient Name Server as checked through the mirror, no Rubin alert object and no catalogued source at the position. Queries were validated on known objects.
reported_to: not yet
---

## Evidence
- **How it was found.** It came from the catalogue-level flux-change comparison (F channel) of the per-exposure catalogues of Roman program 1049 (COSMOS field; 2026-10-24, 2026-11-12, 2026-12-08; filters F062 and F158). The cuts were frozen on 2026-12-11 before any field was unblinded, and later amendments are dated. It is the one tier-1 position of that channel in this field after the amendments. It was set aside then as a by-product. It was taken up again on 2026-12-12 under a dated rules file for by-products, written after its light curve had been seen.
- **The tier it comes from is not clean.** F-channel tier 1 in this field has 1 position in the real comparisons (2 before amendment AM4), against 2 in twelve scrambled-date comparisons (1.0 expected per real set of six) and 0 in the same-night split. The claim rests on the pixels and the light curve, not on the catalogue counts.
- **A point source fading on three dates.** Forced 0.2 arcsec aperture photometry on the calibrated images (four 60 s exposures per filter and date, detector WFI10, four pixel positions about 1,900 pixels apart on each date) gives F062 1761 ± 38, 572 ± 31 and 355 ± 31 nJy and F158 1516 ± 61, 1073 ± 49 and 551 ± 50 nJy on 2026-10-24, 11-12 and 12-08. The four exposures of each date agree (chi-square 0.9 to 7.6 for 3 degrees of freedom).
- **It does not move.** The per-exposure centroids give a motion of -0.043 ± 0.062 arcsec per year east and -0.034 ± 0.064 north over 44.7 days, which is less than 0.02 arcsec over the whole interval (2 sigma). The stacked centroids of the three dates agree within 0.02 arcsec.
- **No catalogued object at the position.** COSMOS2020 (Classic and Farmer) and COSMOS2015 have nothing within 3 arcsec. Their faintest objects reach about AB 27. The nearest object is a galaxy 3.1 arcsec to the north-east (position angle 57 deg), HSC r 19.66, with photometric redshift 0.249 (68 percent range 0.243 to 0.257; COSMOS2015 0.25). NED lists the same galaxy (WISEA J100039.06+020703.1) at redshift 0.24719. The next COSMOS2020 object is a faint galaxy (r 27.0) 4.1 arcsec away. SIMBAD and NED list nothing closer than 3 arcsec. The COSMOS DEIMOS redshift catalogue and the Chandra COSMOS-Legacy catalogue have nothing at the position.
- **Not a latent image.** For all 24 detection exposures the one and two exposures taken before them on the instrument were read at the same detector pixel. That is 48 earlier images, four of program 1008 read in full after the partial read failed. None has a saturated pixel within 6 px. The largest upper estimate of latent flux is 6 percent of the signal, and in 24 of 24 exposures it is below 10 percent. Two known latent images, used as controls, fail the same test. Four dithered positions per date and three dates also rule a latent image out on their own.

## Measured
Roman forced aperture photometry (0.2 arcsec aperture corrected to total), weighted mean over the four exposures of each date; AB magnitudes.

| Date (UT) | MJD | F062 (nJy) | F062 (AB) | F158 (nJy) | F158 (AB) | F062 - F158 |
|---|---|---|---|---|---|---|
| 2026-10-24 | 61337.45 | 1761 ± 38 | 23.29 ± 0.02 | 1516 ± 61 | 23.45 ± 0.04 | -0.16 ± 0.05 |
| 2026-11-12 | 61356.05 | 572 ± 31 | 24.51 ± 0.06 | 1073 ± 49 | 23.82 ± 0.05 | +0.68 ± 0.08 |
| 2026-12-08 | 61382.12 | 355 ± 31 | 25.02 ± 0.10 | 551 ± 50 | 24.55 ± 0.10 | +0.48 ± 0.14 |

- Fading rates: F062 1.22 mag in 18.6 days (0.066 mag per day), then 0.52 mag in 26.1 days (0.020 per day). F158 0.38 mag, then 0.72 mag over the same intervals. The source reddened by 0.84 mag in F062 - F158 between the first two dates.
- No Roman image of this position exists before 2026-10-24. The source was brightest on the first date, so the rise and the peak were not observed.
- Shape: raw 0.4/0.2 arcsec aperture ratios on the stacks of the three dates are 1.16 ± 0.03, 1.11 ± 0.07 and 1.20 ± 0.11 in F062, and 1.23 ± 0.05, 1.39 ± 0.07 and 1.47 ± 0.12 in F158 (stars in F158 about 1.31). The F062 values are constant. The last F158 value is 1.2 sigma above a star. The source is point-like within these errors; faint extended light under the F158 aperture on the last date is not excluded.
- Projected distance to the galaxy 3.1 arcsec away, if the source lies at its redshift (0.249): 12.1 kpc. At that redshift the F062 flux of 2026-10-24 corresponds to absolute magnitude -17.2 (rest wavelength about 0.50 micron, no K-correction), and F158 to -17.0 (about 1.26 micron).

## Inferred
- **An extragalactic transient, most likely a supernova seen after maximum.** A stationary point source that fades by 1.7 mag in F062 over 45 days, with no catalogued counterpart to about AB 27, is most simply an explosive transient. The reddening and the slowing decline fit a supernova past peak. No redshift of the source is measured.
- **Class.** The light-curve fits follow the classification rules this search wrote on 2026-12-11 (attached). As those rules require (amendment 4: no clean reference date, faintest date still detected), they add a free constant per filter. They use the galaxy 3.1 arcsec away as the host, because its Roman catalogue distance is 3.6 times its semi-major axis, below the adoption limit of 4. With six points and these free parameters the fits leave no degrees of freedom, so the label under the rules is "unclassified". Even so, Type Ia templates cannot reproduce the points in either redshift mode (chi-square 25 and 23 above the best class; best Type Ia needs x1 at the bound of -3). A stripped-envelope template at the host redshift fits (chi-square 0.6), with host reddening E(B-V) 0.66 and peak absolute B magnitude -19.6. A IIn template fits in the free-redshift mode. A variant without the free constants, which is not the rules and is justified only by the empty COSMOS2020 position, also excludes Type Ia (chi-square 61 for 1 degree of freedom at the host redshift, 36 for 1 at free redshift) and leaves stripped-envelope and IIn templates. No class is claimed.
- **Association with the galaxy at redshift 0.25** is plausible (12 kpc in projection) but not shown. A faint host below the COSMOS2020 limit at the position cannot be excluded.

## Confidence
- A real, stationary point source that faded on three dates: high. 24 exposures at 12 pixel positions, consistent within each date, with no latent-image aggressor.
- New, rather than a known variable: likely. Nothing is catalogued at the position to about AB 27, and the source was at AB 23.3 on 2026-10-24.
- Supernova: likely but not shown. Type Ia disfavoured by the fits. No spectrum, no rise observed.
- Novelty: the position already appears in two published tables. It is in the candidate tables attached to entries roman-j095945p022342-transient and roman-j100103p022338-transient, and in the tidal-disruption search entry roman-commissioning-tde-search-null as cosmos1049_61185 ("fading; transient without an established host"). This is the first entry about the source itself. It is not on the Transient Name Server as checked through the Fink mirror.

## Left out
- **The search tier is not clean** (above), and the by-product rules were written after the light curve was seen. The cuts of the catalogue search were amended after freezing (AM1 to AM5, dated in the cuts file).
- **Rubin.** ALeRCE lists no Rubin alert object within 3 arcsec. Two single-detection objects lie 3.05 and 3.9 arcsec away, at the galaxy, both from 2026-02-19, eight months before. Of the 1,059 Rubin alert objects within 3 arcmin, the first alerts fall on dates from 2025-12-15 to 2026-05-26 and then only on 2026-11-11, 2026-12-06 and 2026-12-08, so the field was probably not imaged by Rubin between late May and 11 November, which covers the Roman peak. Whether Rubin observed this position after that, and how deep, is not known from here; by 2026-11-12 the source was at AB 24.5 in F062.
- **Not inspected:** HST, JWST, Euclid and HSC images of the position, and any image taken between 2026-10-24 and the dates around it. SIMBAD at CDS returned HTTP 404; the Harvard mirror answered (control M31 found). DESI and other redshift surveys were not queried beyond NED, SIMBAD and the COSMOS DEIMOS catalogue. AAVSO VSX, Gaia, CatWISE and the Legacy Surveys catalogues were not queried for this position.
- The forced-photometry fluxes are 0.2 arcsec aperture sums corrected to total with stars in the same images; a relative zero point from stars in the same exposures is applied where it is measured. The errors come from random blank-sky apertures in each cutout and do not include a calibration term.
- The latent fractions used in the latent test were measured in program 1084 and not re-measured here.

## Open questions
- Was the source observed by Rubin, HSC or CFHT in October 2026, before or near its peak?
- Is there a host at the position in the HST or JWST images of COSMOS?
- What do later Roman visits of COSMOS show?

## Reproduce
Scripts, tables and logs are under `findings/code/roman-j100038p020701-transient/`. `code.txt` holds every script of this entry, concatenated; split it at the lines `### <file name>`. `run.txt` lists the commands in order. The scripts read the public Roman bucket anonymously and query public catalogues (IRSA, NED, SIMBAD, ALeRCE). The steps were run one by one on 2026-12-11 and 2026-12-12; the sequence has not been re-executed end to end from a clean copy. Python 3.12 with numpy, scipy, pandas, pyarrow, asdf, astropy, sncosmo, matplotlib and pillow.
