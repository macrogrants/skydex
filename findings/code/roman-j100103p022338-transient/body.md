## Evidence
- **How it was found.** A catalogue-level appear/disappear comparison of the per-exposure catalogues of Roman program 1049 (COSMOS field; 2026-10-24, 2026-11-12, 2026-12-08; filters F062 and F158), with cuts frozen on 2026-12-11 before any field was unblinded and later amendments dated. This source is in the second tier of that list: it appears between 2026-11-12 and 2026-12-08 in F062 only. In F158 the pipeline catalogue has no separate row for it, because it is blended with the galaxy 0.85 arcsec away. It was then measured on the calibrated images, which is the evidence used here.
- **Two filters, four pixel positions, one detector.** Forced 0.2 arcsec aperture photometry on 2026-12-08 (02:53:30 to 03:06:26 UT, eight 60 s exposures, all on detector WFI02 at four pixel positions about 1,900 pixels apart) gives 852 ± 26 nJy in F062 (signal-to-noise 33) and 733 ± 41 nJy in F158. Each of the four F062 exposures detects it at signal-to-noise 14 to 19. No exposure has a do-not-use or cosmic-ray flag in the aperture.
- **Absent 26 and 45 days earlier.** The same photometry gives 13 ± 37 nJy (2026-10-24, 10:48 to 11:02 UT) and 37 ± 30 nJy (2026-11-12, 01:02 to 01:22 UT) in F062, 3 sigma limits of AB 26.29 and 26.52; four F062 exposures per date on the same detector. In F158 the aperture holds light of the neighbouring galaxy on every date (248 ± 54 and 102 ± 43 nJy before, 733 ± 41 nJy on 2026-12-08), so the new source is measured there as the flux gained: 574 ± 53 nJy, 10.8 sigma.
- **It rose by more than 2.4 magnitudes in F062 in 26.1 days.**
- **It does not move.** The Roman visit is short (0.22 hours). The F158 centroid is pulled 0.03 arcsec towards the galaxy, so the rate was fitted with a free offset between the filters: (+0.00 ± 0.11, +0.06 ± 0.12) arcsec per hour east and north, a 2 sigma limit of 0.30 arcsec per hour. Computed for circular orbits at this place and date (9 degrees from the ecliptic), that excludes 3 to 9.8 au and 13.3 to 100 au but not a body near its stationary point at 9.8 to 13.3 au (at most 2.4 percent of orbit orientations) or one beyond 100 au. The Rubin alert positions close the question: 38 detections over 3.04 days give a drift of (+0.0019 ± 0.0012, -0.0001 ± 0.0011) arcsec per hour, below 0.0052 arcsec per hour at 2 sigma. That excludes a Solar System object. In the difference of the stacked images the F062 and F158 centroids agree within 0.015 arcsec.
- **Point-like.** The flux gained between the dates is the same in a 0.4 arcsec aperture as in a 0.2 arcsec one after the stellar aperture corrections (ratio 1.01 ± 0.10 in F062, 0.99 ± 0.18 in F158). The F062 catalogue rows have a width of 0.27 arcsec and are not flagged as extended.
- **Rubin saw it independently.** The public ALeRCE broker lists Rubin alert object 171303969238286480 at 0.07 arcsec from the Roman position: 39 alert detections (9 in r, 30 in i) from 2026-12-06 06:55:07 to 2026-12-09 07:49:13 UT, the first at 997 ± 155 nJy in r. The Rubin r magnitude on 2026-12-08 (24.04) matches the Roman F062 magnitude four hours earlier (24.07). The broker's image classifier labels the object bogus (probability 0.44); the Roman detection at four pixel positions shows that it is real.
- **Where it is.** 0.85 arcsec south of the centre of a galaxy with a zCOSMOS spectroscopic redshift of 0.7285 (i = 21.8).

## Measured
Roman forced aperture photometry, means over the four exposures of each date and filter (nJy; AB limits are 3 sigma). "Gained" is the 2026-12-08 flux minus the mean of the two earlier dates in the same aperture:

| Filter | 2026-10-24 | 2026-11-12 | 2026-12-08 | Gained (nJy) | Gained (AB) |
|---|---|---|---|---|---|
| F062 | 13 ± 37 (> 26.29) | 37 ± 30 (> 26.52) | 852 ± 26 (24.07 ± 0.03) | 824 ± 35 | 24.11 ± 0.05 |
| F158 | 248 ± 54 | 102 ± 43 | 733 ± 41 | 574 ± 53 | 24.50 ± 0.10 |

- All 24 detector-exposures covering the position were measured; none was set aside. One exposure per filter on 2026-12-08 has a do-not-use pixel between 0.2 and 0.4 arcsec from the position and an "other bad pixel" flag inside the aperture; its fluxes (955 ± 51 nJy in F062, 597 ± 81 nJy in F158) are within the range of the others.
- The exposures scatter more than their errors: chi-square 11.1 for 3 degrees of freedom in F062 on 2026-12-08 (837, 891, 955 and 719 nJy, each ± 52) and 12.1 for 7 on the two earlier dates together, where the two pixel positions at low detector row give 100 to 180 nJy more than the two at high row. With the errors scaled by that scatter the gained F062 flux is 824 ± 59 nJy (14 sigma) and the limit before is AB 26.5.
- Colour of the gained flux: F062 - F158 = -0.39 ± 0.11 AB. Sunlight in the same bandpasses has -0.00 (CALSPEC solar reference spectrum).
- Rubin difference-image fluxes at the position, from the forced photometry served by ALeRCE (weighted means per UT date, formal errors; not re-measured by us). The broker's forced photometry starts on 2026-12-07; the 2026-12-06 value is the single alert of that night:

| UT date | g | r | i | z |
|---|---|---|---|---|
| 2026-12-06 | | 23.90 ± 0.17 | | |
| 2026-12-07 | 25.60 ± 0.32 | 24.26 ± 0.08 | 23.63 ± 0.03 | 23.81 ± 0.12 |
| 2026-12-08 | | 24.04 ± 0.06 | 23.52 ± 0.03 | |
| 2026-12-09 | | | 23.59 ± 0.10 | |

- One of the 86 i-band measurements of 2026-12-07 (224,570 nJy) was left out as an artefact. The u band gives no detection (3 sigma limits AB 25.1 to 25.3). The r and i fluxes of 2026-12-08 are 22 and 11 percent above those of 2026-12-07 (2.2 and 2.6 sigma).
- The broker serves no measurement at this position before 2026-12-06, so the Rubin record does not date the rise; the Roman limits of 2026-10-24 and 2026-11-12 do.
- Host. COSMOS2020 Classic 1032960, 0.82 arcsec away at position angle 4 degrees: r = 22.79, i = 21.77, J = 20.91, H = 20.58, Ks = 20.26; photometric redshift 0.60 (0.59 to 0.61, LePhare) or 0.72 (0.70 to 0.72, EAZY); stellar mass 10^10.4 solar masses. COSMOS2015 722944: photometric redshift 0.66 (0.65 to 0.67). NED: zCOSMOS 830919, spectroscopic redshift 0.7285; the zCOSMOS-bright DR3 table at IRSA lists the target 0.77 arcsec north of the source. The Roman catalogues list the galaxy as an extended source 0.85 arcsec to the north on all three dates (F158 Kron magnitude 20.7). No DEIMOS redshift, no Chandra source and no VLA 3 GHz source within 6 arcsec.
- Other neighbours: a faint source 2.1 to 2.2 arcsec to the south-west (COSMOS2020 1030075, i = 25.2, discordant photometric redshifts 0.07 and 2.3; F158 AB 24.3 in the Roman catalogues on all dates) and a second zCOSMOS entry 2.5 arcsec away (z = 0.796).
- At redshift 0.7285 one arcsecond is 7.3 kpc, so the projected offset from the galaxy centre is 6 kpc.
- Milky Way reddening at the position is E(B-V) = 0.016 (IRSA dust service); no correction is applied.
- No Roman prism or grism exposure contains the position (26,729 dispersed detector-exposures searched).

## Inferred
- **Associated with the galaxy.** In COSMOS2020 the density of galaxies with i < 21.8 around this field is 1.0 per thousand square arcseconds, so a random position lies within 0.85 arcsec of one 0.2 percent of the time. The source is taken to be in the galaxy at redshift 0.7285; this is not demonstrated. The photometric redshifts of the galaxy (0.60 to 0.72) differ from the spectroscopic value, and the confidence class of the zCOSMOS redshift was not retrieved.
- **Luminosity.** At redshift 0.7285 the gained fluxes correspond to absolute magnitude -18.6 at a rest wavelength of 0.36 micron (F062) and -18.2 at 0.91 micron (F158); the Rubin i flux of 2026-12-08, close to rest-frame B, gives about -19.1. That is the range of normal supernovae.
- **Template check, Roman only.** With the two Roman fluxes and the limits, supernova templates of every class tried (Type Ia, II, IIn, stripped-envelope) fit at the host redshift with a peak luminosity normal for the class. Two filters at one date cannot give a class.
- **Template check with the Rubin fluxes.** Adding the Rubin g, r, i and z fluxes, the acceptable fits at redshift 0.7285 are a Type Ia supernova 1 to 12 rest-frame days before maximum (peak absolute B magnitude -19.1 to -20.0) and one stripped-envelope template near maximum at -19.2, which is luminous for that class. Type II and IIn templates do not fit with a normal luminosity. A rising flux in the Rubin data would agree with the pre-maximum Type Ia fits. The template set is small, the Rubin fluxes are taken from two different dates, and superluminous supernovae and tidal disruption events were not tested.
- **Galactic alternatives.** A dwarf nova or a stellar flare would be blue in the optical; the Rubin fluxes are red there (g fainter than r by 1.3 magnitudes) and last at least three days. Together with the position beside a galaxy, neither is supported.
- **Not a brightening of the galaxy nucleus.** The source is 0.85 arcsec from the galaxy centre and point-like, and the galaxy has no X-ray or radio counterpart in the COSMOS catalogues.

## Confidence
- A real, stationary new point source on 2026-12-08: high. Two Roman filters and four pixel positions, though on a single detector, absent on two earlier dates, and independent Rubin detections on four nights. Judgment call.
- In the galaxy at redshift 0.7285: likely, from the 0.85 arcsec offset. Not demonstrated.
- Class: supernova candidate; a Type Ia supernova before maximum is the best fit of a coarse template check. Not confirmed; no spectrum.
- Novelty: limited. The Rubin alert stream has had this source since 2026-12-06. It is not on the Transient Name Server as checked through a mirror, and the broker labels it bogus. What the Roman data add is the non-detections of 2026-10-24 and 2026-11-12, the F158 flux, a position at 0.1 arcsec resolution that separates the source from the galaxy centre, and independent evidence that the alert object is real.

## Left out
- **The search is catalogue-level, and its cuts were amended after freezing.** The cuts were frozen on 2026-12-11; amendments AM1 to AM5 are dated in the cuts file. One of them, AM1b (a veto on single-pixel spikes by sharpness alone), was made after three hot-pixel pairs in this very field had been inspected, so the search of this field is not blind in that respect. This candidate passes with or without it (catalogue sharpness 0.86, veto at 1.15).
- **The tier it comes from is not clean.** One-filter appearing sources: 7 position-comparisons in the real data against 4 in the scrambled-epoch control and 3 in the same-night split control. The claim rests on the forced photometry and the Rubin alerts, not on the catalogue counts. The other tier-2 positions of the field are not covered here.
- **The search misses most transients in this field.** It missed three of the four LSST transients in this field that change in the Roman data (AT 2026ajoc, AT 2026akgk, AT 2026amau): they sit on or beside resolved hosts and have no catalogue row of their own. This source was caught only because it is far enough from its host to get its own F062 row. No detection efficiency is quoted.
- **One Roman detection date, two filters, one detector, no spectrum.** All exposures of this position fall on WFI02. A detector artefact is made unlikely by the four pixel positions and by the Rubin detections, not by a second detector.
- **Galaxy light in the F158 aperture.** The F158 flux before the event differs between the two earlier dates by 145 ± 69 nJy, which shows the size of the systematic error from the galaxy at the dither positions used. The gained F158 flux carries that uncertainty in addition to the error quoted.
- **Rubin photometry is quoted, not measured.** The fluxes are the broker's difference-image values; they assume the Rubin template holds no flux from the source. The alert images were not examined. The alert times are the broker's MJD values, which may be on the TAI scale, 37 seconds ahead of UTC. The Rubin positions lie 0.06 arcsec west of the Roman one on average, which was not investigated.
- **Pre-event and contemporaneous images not inspected.** The archives list Gemini GMOS-N exposures of 2026-11-19 and CFHT MegaPrime exposures of 2026-11-10 to 2026-12-11 containing the position, and HST, JWST NIRCam and Euclid images from earlier years; MAST also lists one JWST NIRSpec observation whose footprint contains it. None was examined; some may be proprietary.
- **Checks that failed or were not made.** AAVSO VSX refused the scripted query (HTTP 403). VizieR TAP timed out, so the COSMOS catalogues were read at IRSA. ANTARES, the XMM archive and the NOIRLab catalogue service were unavailable; Lasair, the Rubin Science Platform and HSC-SSP need accounts. DESI redshifts were not queried. The Euclid catalogue query returned nothing within 5 arcsec although the galaxy lies there, so it is not informative. The Transient Name Server was checked through the Fink mirror, not directly.
- The forced-photometry errors come from random apertures in each cutout; they were not tuned.

## Open questions
- Is there a spectrum or a redshift of the transient from any follow-up of the Rubin alert?
- Do later Roman and Rubin visits show a maximum and a decline, and with what colours?
- What do the Gemini and CFHT exposures of November 2026 show at this position?
- What is the confidence class of the zCOSMOS redshift of the galaxy?

## Reproduce
Scripts, tables and logs are under `findings/code/roman-j100103p022338-transient/`. `run_cosmos_t.sh` lists the commands in order; they read the public Roman bucket anonymously and query public archives and the ALeRCE broker. The steps were run one by one on 2026-12-11; the sequence has not been re-executed end to end from a clean copy. Python 3.12 with numpy, scipy, pandas, pyarrow, asdf, gwcs, astropy, sncosmo, matplotlib and pillow.
