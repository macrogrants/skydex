## Evidence
- **How it was found.** A catalogue-level appear/disappear comparison of the per-exposure catalogues of Roman program 1049 (COSMOS field; 2026-10-24, 2026-11-12, 2026-12-08; filters F062 and F158), with cuts frozen on 2026-12-11 before any field was unblinded and later amendments dated. This source is in the second tier of that list: it appears between 2026-11-12 and 2026-12-08 in F062; in F158 the earlier date has one catalogue row at the position, which the images show to be a cosmic-ray hit. It was then measured on the calibrated images, which is the evidence used here.
- **Two filters, two detectors.** Forced 0.2 arcsec aperture photometry on 2026-12-08 (02:46:13 to 03:13:44 UT, six 60 s exposures) detects the source at signal-to-noise 32 in F062 and 12 in F158. It fell on detectors WFI04 (two pixel positions 1,900 pixels apart) and WFI08; the two detectors agree within 1.7 sigma in F062 and 0.2 sigma in F158. No exposure used has a flagged pixel in the aperture. The pipeline catalogue also lists it in a fourth exposure per filter, 4 pixels from the edge of detector WFI07 (signal-to-noise 20 and 10), which was not measured here.
- **Absent 26 days earlier.** The same photometry on 2026-11-12 (00:54 to 01:59 UT, detectors WFI04, WFI07 and WFI08) gives 71 ± 32 nJy in F062 (four exposures) and 124 ± 47 nJy in F158 (three exposures): 3 sigma limits of AB 26.46 and 26.02. The pipeline catalogues have no source within 3 arcsec in two or more exposures on either earlier date.
- **It rose by more than 2.7 magnitudes in F062 in 26.0 days.**
- **It does not move.** Roman centroids in the six exposures over 0.46 hours give a rate of (-0.002 ± 0.032, -0.002 ± 0.038) arcsec per hour east and north, a 2 sigma limit of 0.073 arcsec per hour (both filters fitted with one position; with a free offset between the filters the limit is 0.46). The field is 9 degrees from the ecliptic, so this alone is not decisive: computed for circular orbits at this place and date, every orbit between 3 and about 530 au moves faster than the limit, except in a window at 10.4 to 11.1 au where under 0.5 percent of orbit orientations are slow enough. The Rubin alert positions close the question: 63 detections over 3.05 days stay within 0.04 arcsec of the Roman position in the mean (offset -0.005 ± 0.010 east, -0.033 ± 0.010 north, formal errors, two different astrometric solutions), with a drift below 0.0021 arcsec per hour (2 sigma). That excludes a Solar System object.
- **Point-like.** The flux gained between the dates is the same in a 0.4 arcsec aperture as in a 0.2 arcsec one after the stellar aperture corrections (ratio 1.02 ± 0.10 in F062, 0.87 ± 0.29 in F158). The catalogue widths (0.27 and 0.24 arcsec) are at or below those of other compact sources in the same exposures.
- **Rubin saw it independently.** The public ALeRCE broker lists Rubin alert object 171303966952914962 at 0.03 arcsec from the Roman position: 63 alert detections (22 in r, 41 in i) from 2026-12-06 06:38:55 to 2026-12-09 07:49:13 UT, the first at 1,310 ± 204 nJy in r. The Rubin r magnitude on 2026-12-08 (23.75) matches the Roman F062 magnitude four hours earlier (23.76). The broker's image classifier labels the object bogus (probability 0.64); the Roman detection on two detectors shows that it is real.
- **Where it is.** No galaxy is catalogued at the position. The nearest COSMOS2020 objects are 2.3 to 2.6 arcsec away and faint; a bright edge-on galaxy at redshift 0.758 lies 3.7 arcsec to the north-east.

## Measured
Roman forced aperture photometry, means over the exposures of each date (AB magnitudes; limits are 3 sigma). "Gained" is the 2026-12-08 flux minus the 2026-11-12 flux in the same aperture:

| Filter | 2026-11-12 | 2026-12-08 | Flux (nJy) | Gained (nJy) | Gained (AB) |
|---|---|---|---|---|---|
| F062 | > 26.46 (71 ± 32 nJy) | 23.76 ± 0.03 | 1134 ± 35 | 1063 ± 47 | 23.83 ± 0.05 |
| F158 | > 26.02 (124 ± 47 nJy) | 24.44 ± 0.09 | 608 ± 49 | 484 ± 68 | 24.69 ± 0.15 |

- Exposures set aside, three of sixteen. The two exposures of 2026-10-24 (10:42 and 11:06 UT, detector WFI07, one per filter) have a do-not-use pixel inside the aperture; they give 108 ± 74 nJy (F062) and -72 ± 115 nJy (F158) and are not used. One F158 exposure of 2026-11-12 (01:59:02 UT, WFI04) gives 791 ± 80 nJy: a block of 3 by 3 pixels at the position carries the cosmic-ray (jump) flag and the three other exposures of that date do not show the flux, so it is a cosmic-ray hit. With it the F158 mean would be 297 ± 41 nJy with chi-square 52.5 for 3 degrees of freedom.
- The flux on 2026-11-12 is positive at 2.2 sigma in F062 and 2.6 sigma in F158. That is not a detection. It may be the start of the rise or a faint underlying object.
- Per detector on 2026-12-08: F062 1092 ± 43 nJy (WFI04, two exposures) and 1220 ± 61 nJy (WFI08); F158 614 ± 60 and 596 ± 86 nJy.
- Colour of the gained flux: F062 - F158 = -0.86 ± 0.16 AB. Sunlight in the same bandpasses has -0.00 (CALSPEC solar reference spectrum).
- Rubin difference-image fluxes at the position, from the forced photometry served by ALeRCE (weighted means per UT date; not re-measured by us):

| UT date | g | r | i | z |
|---|---|---|---|---|
| 2026-12-06 | 24.72 ± 0.22 | 23.74 ± 0.04 | 23.16 ± 0.08 | |
| 2026-12-07 | 25.13 ± 0.24 | 23.65 ± 0.05 | 23.06 ± 0.02 | 23.23 ± 0.07 |
| 2026-12-08 | 2 sigma | 23.75 ± 0.04 | 23.10 ± 0.02 | 23.33 ± 0.05 |
| 2026-12-09 | | | 23.15 ± 0.07 | |

- Errors in this table are formal. The u band gives no detection (3 sigma limits AB 25.0 to 25.4 on 2026-12-07 to 12-09). The i flux is steady within 10 percent over the four dates (1970 ± 144, 2170 ± 33, 2081 ± 37, 1994 ± 124 nJy). The g values scatter more than their errors on 2026-12-08.
- The broker serves no measurement at this position before 2026-12-06 (its forced photometry starts with the first alert), so the Rubin record does not date the rise; the Roman limit of 2026-11-12 does.
- Host catalogues (IRSA, 6 arcsec cones). COSMOS2020 Classic: 1030588 at 2.33 arcsec (i = 26.1, photometric redshift 0.78, 68 percent interval 0.54 to 3.86) and 1032564 at 2.64 arcsec (i = 25.6, H = 23.2, photometric redshift 0.92, 0.84 to 0.98). COSMOS2020 Farmer: 364057 at 2.34 arcsec (photometric redshift 0.93, 0.84 to 1.01). COSMOS2015: 723063 at 2.59 arcsec (0.93, 0.80 to 1.01). NED lists a galaxy COSMOS 2016060 at 1.09 arcsec with a photometric redshift of 1.02; no object of the four IRSA catalogues corresponds to it. The edge-on galaxy 3.7 arcsec to the north-east is COSMOS2020 1038321 (i = 20.9; NED spectroscopic redshift 0.7583 under the name WISEA J095945.96+022344.6; a VLA 3 GHz source). No DEIMOS redshift and no Chandra source within 6 arcsec.
- Milky Way reddening at the position is E(B-V) = 0.016 (IRSA dust service); no correction is applied.
- No Roman prism or grism exposure contains the position (26,729 dispersed detector-exposures searched).

## Inferred
- **Extragalactic transient.** A stationary point source that rises by more than 2.7 magnitudes in 26 days, stays steady for three days, and has no counterpart to AB 26 beforehand is most simply a supernova or another extragalactic transient. No redshift is measured.
- **Luminosity.** At redshift 1.0 the gained F062 flux corresponds to absolute magnitude -19.5 at a rest wavelength of 0.31 micron; at 0.758, the redshift of the edge-on galaxy, to -18.9 at 0.35 micron (27 kpc from that galaxy in projection).
- **Template check, Roman only.** With the two Roman fluxes and the two limits, supernova templates fit as Type Ia at redshift 0.4 to 1.0, Type IIn at 0.3 to 0.6 and stripped-envelope types at 0.15 to 0.3, each with a peak luminosity normal for its class; Type II templates do not. Two filters at one date cannot give a class.
- **Template check with the Rubin fluxes.** Adding the Rubin g, r, i and z fluxes of 2026-12-08, only Type Ia templates remain acceptable with a normal luminosity: redshift 0.85 or 1.0 on the grid, within about four rest-frame days of maximum, peak absolute B magnitude -19.8 to -20.1. Redshift 0.73 to 0.76 is marginally rejected (chi-square 13 to 16 against a threshold of 12.6 for 6 degrees of freedom). This agrees with the steady Rubin fluxes and with the photometric redshifts of the faint neighbours, but the grid is coarse (0.73, 0.76, 0.85, 1.0, 1.15), one Type Ia template family was used, and superluminous supernovae and tidal disruption events were not tested.
- **Galactic alternatives.** A dwarf nova or a stellar flare would be blue in the optical; the Rubin fluxes are red there (g fainter than r by 1.0 to 1.5 magnitudes) and steady over three days, which a flare is not. Neither is supported.
- **The earlier faint flux.** For a Type Ia supernova at redshift 0.9, 2026-11-12 is about 14 rest-frame days before 2026-12-08, when a few percent of the peak flux is expected. The 71 ± 32 nJy measured in F062 is compatible with that and with no flux.

## Confidence
- A real, stationary new point source on 2026-12-08: high. Two Roman filters, two detectors, three pixel positions, absent 26 days earlier, and independent Rubin detections on four nights. Judgment call.
- Extragalactic: likely, from the colours and the absence of motion and of a counterpart. Not demonstrated.
- Class: supernova candidate, with Type Ia near maximum at redshift 0.85 to 1.0 preferred by a coarse template check. Not confirmed; no spectrum.
- Novelty: limited. The Rubin alert stream has had this source since 2026-12-06. It is not on the Transient Name Server as checked through a mirror, and the broker labels it bogus. What the Roman data add is the non-detection of 2026-11-12, the F158 flux, a position at 0.1 arcsec resolution with no host at it, and independent evidence that the alert object is real.

## Left out
- **The search is catalogue-level, and its cuts were amended after freezing.** The cuts were frozen on 2026-12-11; amendments AM1 to AM5 are dated in the cuts file. One of them, AM1b (a veto on single-pixel spikes by sharpness alone), was made after three hot-pixel pairs in this very field had been inspected, so the search of this field is not blind in that respect. This candidate passes with or without it (catalogue sharpness 0.92 and 0.78, veto at 1.15).
- **The tier it comes from is not clean.** One-filter appearing sources: 7 position-comparisons in the real data against 4 in the scrambled-epoch control and 3 in the same-night split control. The claim rests on the forced photometry and the Rubin alerts, not on the catalogue counts. The other tier-2 positions of the field are not covered here.
- **The search misses most transients in this field.** It missed three of the four LSST transients in this field that change in the Roman data (AT 2026ajoc, AT 2026akgk, AT 2026amau): they sit on or beside resolved hosts and have no catalogue row of their own. No detection efficiency is quoted.
- **One Roman detection date, two filters, no spectrum.** The earlier dates give limits only, and 2026-10-24 gives nothing usable at this position.
- **Rubin photometry is quoted, not measured.** The fluxes are the broker's difference-image values; they assume the Rubin template holds no flux from the source. The alert images were not examined. The alert times are the broker's MJD values, which may be on the TAI scale, 37 seconds ahead of UTC.
- **A hot pixel was removed from the cutouts.** One hot pixel of WFI04 (pixel 3707, 2172; flagged hot and warm) would show as a false second source 2.3 arcsec east on 2026-12-08 in one of the three exposures; hot, warm, cosmic-ray and do-not-use pixels are masked in the stacks. The masked 2026-10-24 exposures are not shown.
- **Pre-event and contemporaneous images not inspected.** MAST lists HST ACS exposures of 2026-11-20 to 11-22 containing the position, between the last Roman non-detection and the Rubin alerts, and JWST NIRCam, HST and Euclid images from earlier years; CFHT MegaPrime exposures of 2026-11-10 to 2026-12-11 are listed by the Canadian archive. None was examined; some may be proprietary.
- **Checks that failed or were not made.** AAVSO VSX refused the scripted query (HTTP 403). VizieR TAP timed out, so the COSMOS catalogues were read at IRSA. ANTARES, the XMM archive and the NOIRLab catalogue service were unavailable; Lasair, the Rubin Science Platform and HSC-SSP need accounts. DESI redshifts were not queried. The Euclid catalogue query returned nothing within 5 arcsec at a neighbouring position where a 21.8 magnitude galaxy lies, so its empty result here is not informative. The Transient Name Server was checked through the Fink mirror, not directly.
- The forced-photometry errors come from random apertures in each cutout; they were not tuned. The four F062 exposures of 2026-11-12 scatter slightly more than their errors (chi-square 5.4 for 3 degrees of freedom).

## Open questions
- Is there a spectrum or a redshift from any follow-up of the Rubin alert?
- What do the HST exposures of 2026-11-20 to 11-22 show at this position?
- Is there a faint host in the JWST or HST images at the position?
- How does the light curve decline in later Roman and Rubin visits?

## Reproduce
Scripts, tables and logs are under `findings/code/roman-j095945p022342-transient/`. `run_cosmos_t.sh` lists the commands in order; they read the public Roman bucket anonymously and query public archives and the ALeRCE broker. The steps were run one by one on 2026-12-11; the sequence has not been re-executed end to end from a clean copy. Python 3.12 with numpy, scipy, pandas, pyarrow, asdf, gwcs, astropy, sncosmo, matplotlib and pillow.
