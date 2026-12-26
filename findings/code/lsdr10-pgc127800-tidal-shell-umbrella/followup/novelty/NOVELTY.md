# PGC 127800 follow-up: catalog and systematics audit (2026-12-26)

Follow-up analysis. Target ICRS 12.113283°, −59.124091°; FK4/B1950 00h46m16.482s, −59°23′47.966″. Original [finding](https://skydex.org/lsdr10-pgc127800-tidal-shell-umbrella), [commit fe43410](https://github.com/macrogrants/skydex/commit/fe43410).

## Coordinate-based novelty screen

Actual VizieR ASU TSV queries from the Harvard mirror (query URLs are embedded in the response headers), 120″ radius: Arp–Madore southern peculiar galaxies VII/170/catalog: zero returned rows; ESO/Uppsala VII/34C/catalog: zero; RC3 VII/155/rc3: zero; Arp Atlas VII/192: zero returned rows. The Strasbourg endpoint returned HTTP 404 and was not used as evidence. Positive controls: 2MASS XSC VII/233/xsc contains 00482717-5907269 within 0.253″; APM Bright Galaxy Catalogue J/MNRAS/278/1025/galaxy contains 112-055-037 within 1.82″; 2MRS J/ApJS/199/26/table3 matches within 0.13″, cz=8352±29 km/s (z=0.027859273±0.000096734), morphology code −2. Therefore the host itself is not a discovery. 2MASS cross-identification includes APMBGC_112-055-03 as truncated in the source field; full APM ID verified by coordinates. No evidence here for prior catalogued tidal structures.

Malin & Carter (1983), [Tables 1 and 2](https://adsabs.harvard.edu/pdf/1983ApJ...274..534M#page=3), use B1950 coordinates. No entry near the transformed target; the nearest entry among the first-hour main list is 0050−654, about 6.12 degrees away, not a match. The supplementary list does not include a southern object near this coordinate.

Modern survey scope: [Miró-Carretero et al. 2024 A&A 691 A196](https://doi.org/10.1051/0004-6361/202451685), §2.1, selects z<0.02 parent galaxies, D≤100 Mpc; target z≈0.02786 and reported D_L≈121.9 Mpc lie outside. [STRRINGS 2025](https://doi.org/10.1093/mnras/staf1647), 19,387 galaxies z≤0.02, also excludes it. [SSLS overview 2023](https://arxiv.org/abs/2104.06071) has z≈0.02 sample; [Miró-Carretero 2023 L13](https://simbad.idia.ac.za/simbad/sim-ref?bibcode=2023A%26A...669L..13M) SAGA sample nearby MW analogs, reported 25–40 Mpc in 2024 paper. A&A 669 A103 is a single-object study of NGC 922 by Martínez-Delgado et al., not an all-sky catalog. The original finding's 691 A194 citation should be corrected to A196. VizieR returned explicit catalog-not-found errors for these two A&A identifiers; those responses are not negative positional matches. Name-alias searches did not surface prior shell descriptions; this is a bounded novelty screen, not proof of priority.

## Independent telescope coverage

- IRSA SIA2 query CIRCLE 12.113283 −59.124091 0.05 deg, three Euclid DR1 wide/deep and Q1 MER mosaic collections: QUERY_STATUS OK, zero rows. Does not establish no raw observation or future coverage.
- ESO Phase 3 ObsCore footprint query, 0.05° radius: 14 image records (VHS/VIRCAM J and Ks), no optical images; near-IR archive not yet analyzed, not equivalent optical confirmation.
- SkyMapper DR4 SIA POS=12.113283,-59.124091, SIZE=.09°, INTERSECT=COVERS, BAND=r: four frames, three 5 s and one 100 s. Retrieved the 100 s 2018-07-14 frame (ID 20180714164546-27, seeing 2.67″) and its DQ mask. Native WCS, robust plane sky, compact mask and 30″ star mask, no galaxy subtraction. W/SW 72–82 minus 87–97″ mean contrast −0.222 counts, range of five angular sector contrasts −2.44 to +1.87; median −0.023 counts. East contrast −4.13 counts indicates local profile/systematic variations. High-pass scatter 18.94 counts/pixel, approximate zero point 28.815 and 0.4974″ pixel imply μ_r=26.76 expected ~1.64 counts/pixel (with no throughput/colour correction). This single shallow image is inconclusive, not independent confirmation and not evidence of absence. Rubin DP2 access requires data rights; no assumption of permission or coverage. MAST cone request timed out, no HST/JWST coverage conclusion. No external contact.

## Correction to empirical noise apertures

The published standalone reproduce.py uses 24 circular apertures around R=148″. Recomputed original mask and circular geometry using the exact same primary DR10 data; for the W/SW rim effective radius 21.191″ and for the S shell 26.573″; adjacent centers 38.636″. Each has 24 adjacent pairs sharing unmasked pixels (13,634/113,921 overlapping pixels respectively). This falsifies the description of 24 non-overlapping apertures, not the morphology. Rerun with genuinely non-overlapping 20 and 16 circles, fixed angular origin, same symmetric full-360° Model A and original mask. Verify 0 shared pixels.

| Filter/reduction | W/SW 24 | W/SW 20 | S 24 | S 16 |
|---|---:|---:|---:|---:|
| LS DR10 r | 10.9599 | 10.2307 | 19.2702 | 19.3175 |
| DES DR1 r | 5.5265 | 5.1771 | 11.1849 | 11.1005 |

These are descriptive aperture mean / blank-sky aperture standard deviation; no calibrated Gaussian tail probability, global false-alarm rate or model uncertainty. DR10 24-aperture standalone Model A replicates reported rounded 11.0 and 19.3. DES standalone Model A differs from article's listed 8.6 and 13.0 (evaluation may use another host model); don't overwrite those historical values as though same model. Note that masks, radial covariance, sky gradients and a posteriori selection over 400 galaxies still affect interpretation. The correction is limited to the geometry claim and adds non-overlap results.

## Disjoint DECam observations already verified

Separate 2017 (687877/S9 and 697936/S27) versus 2018 (797090/N8) r-band CP exposures, no shared photons, common region and foreground mask, relative star calibration, independent sky planes. W/SW 60→75″ rise 30.8% / 29.1%; 75→87.5″ fall 80.1% / 92.9%. Rim-minus-outer 0.001843 / 0.001690 nMgy/reference pixel, survives 45″ star exclusion. Both epochs show southern excess; no unique merger classification. The sibling `split_check.py` and `reproduce_followup.py` provide the complete reproducible split. No overlapping data independence claim for LS DR10 vs DES DR1 coadds. The separate observations plus novelty screen justify a cautious follow-up correction/validation PR, with the original author approving publication of this follow-up. The independent telescope test is inconclusive, not a prerequisite to report the successful DECam split.
