# Star-by-star notes: 27 V345 Lac TESS eclipsing-binary systems and candidates

Companion to `catalog.csv` in this folder and to the Skydex entry `v345-lac-tess-eclipsing-binary-candidates` (batch of 27, lead object TIC 414274124). Prepared 2026-12-24.

## Sources and conventions

- Eclipse depths, durations, counts, sectors, pixel and blend checks, timing notes, spectroscopy, and VSX status are transcribed from Sean League's published star pages (https://seansastronomyshop.com/tess-eclipses/tic-<tic>/) and the linked research notes. The live pages were re-fetched on 2026-12-24 and their scientific text matched the cached copies; only the rolling "next two eclipses" lists had advanced.
- Gaia DR3 values (source ID, G, BP-RP, parallax, RUWE) are the values published on each star page, checked against the ESA Gaia archive (gaiadr3.gaia_source) on 2026-12-24. TIC 330739083 has no Gaia table on its page, so its Gaia values come from its research note, except BP-RP, which the note rounds to 0.63 and which is given here as 0.628 from Gaia DR3.
- TESS magnitude (Tmag) and its error, TIC Teff, TIC radius, and the TIC contamination ratio are from the TESS Input Catalog v8.2 (Paegert et al. 2021; VizieR IV/39/tic82), queried 2026-12-24. TIC values assume a single star.
- Existing catalog columns, including T0, period, and the next predicted eclipse after 2026-12-24 10:00 UTC with its window, are unchanged. Predicted times are not repeated here.
- A blank field means the value is not reported on the star page or in the catalog query. Nothing has been estimated.
- Depths are measured in the TESS QLP aperture and are not corrected for contamination.
- All 27 are TESS-only candidates. None has been confirmed from the ground.

## Index

| TIC | Type (catalog) | Period (d) | Primary depth | Pixel / host check |
|---|---|---|---|---|
| [326807892](#tic-326807892) | EA: candidate, host uncertain at TESS resolution | 8.3985387 | 0.036 mag (3.23%) | Ambiguous |
| [328038154](#tic-328038154) | Eccentric EA candidate | 11.81327 | 0.24 mag | Centroid moves by 0.03 pixel |
| [328409385](#tic-328409385) | EA, late-B primary | 1.2880316 | 0.022 mag (2.04%) | Eclipse on TIC 328409385: difference image peaks on the target in all three sectors tested; free centroid 2.3, 0.4, and 3.7 arcsec from the Gaia position (S/N 25, 52, 26). |
| [328546841](#tic-328546841) | EA candidate, both minima | 8.384603 | 0.12 mag | Research note: centroid shifts during the primary are 0.07 to 0.36 arcsec, inside the out-of-eclipse scatter (0.33 to 0.87 arcsec) in every sector; nearest Gaia star brighter than G = 15 is 46 arcsec away. |
| [328548852](#tic-328548852) | Candidate, host not settled | 2.829242 | about 0.05 mag | Pixel maps favor the target within one pixel, but a G = 16.2 neighbor about 5 arcsec away is not excluded |
| [330136776](#tic-330136776) | EA, period not fixed | not fixed | 0.75 to 0.81 mag (to about half the light) | Centroid shifts by 0.08 pixel |
| [330137446](#tic-330137446) | EA candidate | 7.101016 | 0.25 mag | Eclipse most likely on TIC 330137446: its aperture fades by 21% while TIC 330137431 fades by 2.6%, and the centroid moves by 0.0009 pixel |
| [330247030](#tic-330247030) | EA, eclipses at both conjunctions | 12.47873 | 10.8 to 11.4% | No centroid test has been done; contamination ratio 0.31, so a neighbor inside the aperture is not ruled out. |
| [330613879](#tic-330613879) | EA candidate, host uncertain at TESS resolution | 6.7120558 | 0.066 mag (5.89%) | Ambiguous: on the 0.35-arcsec pair, component unknown |
| [330614546](#tic-330614546) | EA candidate, host uncertain at TESS resolution | 4.4679386 | 0.041 mag (3.69%) | Ambiguous |
| [330615780](#tic-330615780) | EA, day-long fades | 100.84635 | about 1.0 mag (down to 40-42% of aperture light) | Centers of stars 47 and 71 arcsec away move away from the giant while it is faint: the missing light belonged to BD+54 2721. |
| [330732812](#tic-330732812) | EA, period not fixed | not fixed | to about 80% and 78% of normal light | not stated |
| [330734153](#tic-330734153) | EA, flat-bottomed | 5.5709417 | 0.039 mag (3.56%) | Eclipse on TIC 330734153: difference image peaks on the target in sectors 57 and 84 (centroid 5.0 and 2.1 arcsec from the Gaia position, S/N 48 and 13); sector 17 S/N 2.8, not used. |
| [330735422](#tic-330735422) | EA, shallow primary | 28.239 | 2.1 to 2.5% in the TESS aperture | No centroid test has been done. |
| [330739083](#tic-330739083) | EA, primary only; Gaia DR3 SB1 | 7.62189 | 5.5 to 6.3% | No centroid test has been done. |
| [414274124](#tic-414274124) | EA, eccentric | 7.5062619 | 0.064 mag (5.70%) | Eclipse on TIC 414274124: difference image peaks on the target in sectors 57 and 84; centroid 3.9 and 0.7 arcsec from the Gaia position (S/N 104 and 42); sector 17 S/N 1.9, not usable. |
| [415460747](#tic-415460747) | One eclipse, two stars 0.75 arcsec apart | 4.5335997 | about 0.13 mag in the TYC star's aperture; about 0.11 mag in the other | Host not assigned: both apertures of the 0.75-arcsec pair fade on one clock |
| [422108500](#tic-422108500) | EA candidate, eccentric | 6.103105 | 0.24 mag | Research note: QLP centroid shifts during primary eclipse are 0.04 to 0.40 arcsec, direction changing from sector to sector, inside the out-of-eclipse scatter in every sector. |
| [422108893](#tic-422108893) | Candidate, period unsettled (41.2265 or 82.453 d) | 41.22652 | about 23% (0.29 mag) | Dip on this star: difference-image centroid 0.9 arcsec (sector 56) and 6.9 arcsec (sector 84) from the target; simple centroid, not a full pixel model. |
| [422224891](#tic-422224891) | One minimum every 2.99 d, star not assigned | 2.98922 | about 0.08 mag (down to 93% of aperture light) | Eclipse-depth maps peak 0.15-0.32 TESS pixel from the target, favoring it over the star 38 arcsec away, without excluding closer unresolved neighbors |
| [428180639](#tic-428180639) | Shallow candidate | 4.5865301 | 0.038 mag (3.4%) | Centroid moves by 0.006 pixel. |
| [431027162](#tic-431027162) | EA candidate, host uncertain at TESS resolution | 2.0802532 | 0.018 mag (1.68%) | Ambiguous |
| [431033666](#tic-431033666) | EA, flat-bottomed primary | 68.12269 | blended TESS light falls to about half | TESS does not assign the eclipse |
| [467474053](#tic-467474053) | EA candidate, primary and secondary | 3.316988 | about 0.19 mag (down to 84% of the light) | Centroid shift is inside the scatter (VSX note on page) |
| [467546768](#tic-467546768) | EA | 5.204252 | 0.052 mag (4.7% of aperture light) | Centroid moves by 0.019 pixel, which does not decide the host. |
| [470019013](#tic-470019013) | EA, depth changing | 12.96069 | 0.44 mag in 2019 (sector 16) to 0.044 mag in 2024 (sectors 83 and 84) | Centroid shifts by 0.014 pixel, and by 0.046 pixel in sector 16. |
| [64079704](#tic-64079704) | Candidate, period unsettled (5.37397 or 10.74793 d) | 5.373966 | about 22% (0.27 mag) | Dip on this star: difference-image centroid 1.8 arcsec (sector 57) and 4.0 arcsec (sector 83) from the target; simple centroid, not a full pixel model. |

## TIC 326807892

V-shaped 3.23% primary every 8.3985387 d, no secondary claimed. Host uncertain at TESS resolution; 16.8 d alias not excluded.

- Aliases: Gaia DR3 2005296767120061696; 2MASS J22084008+5351486
- Catalog type: EA: candidate, host uncertain at TESS resolution
- Ephemeris (catalog): T0 (BJD_TDB) 2459766.59842; period 8.3985387 d ± 0.0000076 d
- RA, Dec (deg, catalog): 332.167042, 53.8635
- Position (J2000, star page): 22h 08m 40.09s, +53° 51′ 48.6″
- Gaia DR3 source: 2005296767120061696
- Gaia G, BP-RP: 13.318, 1.254
- Parallax (mas), RUWE: 0.592 ± 0.012; RUWE 1.00
- Tmag (TIC v8.2): 12.676 ± 0.023
- V (catalog): 13.67
- Spectral type: none published; Gaia ESP-HS class F
- TIC v8.2 Teff (K), radius (Rsun): 5783.0, 4.477
- Primary depth: 0.036 mag (3.23%)
- Secondary depth: no secondary claimed
- Primary duration: about 8.5 h first to last contact; about 3.1 h at half depth
- Eclipses counted: 20 primary minima
- TESS sectors: 16, 17, 56, 57, 76, 77, 83, 84
- Pixel / host check: Ambiguous. Only sector 84 gives a usable centroid, 0.6 arcsec from the target, at S/N 2.7; sector 17 has S/N 1.0; sector 57 centroids 184 arcsec away (S/N 57) and is not used.
- Neighbors and blending: Gaia DR3 2005296767117065088 (G = 16.09), 12 arcsec away, could host the eclipse (it would need a 45% eclipse).
- Gaia RV, NSS, distance notes: Gaia RV −54.05 ± 4.25 km/s (18 transits); no RV-variability statistics published (faint in RVS); no NSS solution. Gaia DR3 gives no temperature.
- Spectroscopy: No LAMOST, APOGEE, RAVE, GALAH, or SB9 spectrum found.
- Eclipse timing: Revised 21 Nov 2026: 20 primary minima scatter by 5.0 min rms on the revised ephemeris, chi2_r = 1.6; no timing variation claimed.
- Alias or period notes: Odd and even dips differ by 2.4 sigma, which keeps a 16.8-day period with two similar eclipses open.
- Out-of-eclipse residual signals: No out-of-eclipse signal survived the cuts.
- VSX: Not filed. Nearest VSX object ZTF J220846.80+535035.1, 94 arcsec away.
- Catalog cross-matches: Not in the Villanova TESS EB catalog; nearest cataloged EB 2326 arcsec (TIC 329864959). SIMBAD: no object within 10 arcsec.
- Ground observing: Ground aperture that resolves the G = 16.09 neighbor 12 arcsec away is the test.
- Status on site: Not filed; not checked from the ground
- Research note date: 2026-11-20
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-326807892/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC326807892_research_note.pdf

## TIC 328038154

Eccentric EA candidate, P = 11.81327 d, primary 0.24 mag, secondary about 0.05 mag at phase 0.271.

- Aliases: TYC 3973-2590-1; Gaia DR3 2005726092050118656
- Catalog type: Eccentric EA candidate
- Ephemeris (catalog): T0 (BJD_TDB) 2458742.20084; period 11.81327 d; secondary phase 0.2710
- RA, Dec (deg, catalog): 331.444875, 54.904
- Position (J2000, star page): 22h 05m 46.77s, +54° 54′ 14.4″
- Gaia DR3 source: 2005726092050118656
- Gaia G, BP-RP: 12.054, 0.555
- Parallax (mas), RUWE: 0.803 ± 0.010; RUWE 0.90
- Tmag (TIC v8.2): 11.787 ± 0.017
- V (catalog): 12.04
- Spectral type: none published; Gaia GSP-Phot 8259 K, ESP-HS class A (8362 K)
- TIC v8.2 Teff (K), radius (Rsun): 8045.0, 2.787
- TIC v8.2 contamination ratio: 0.2355
- Primary depth: 0.24 mag
- Secondary depth: about 0.05 mag at phase 0.271
- Primary duration: 4.7 h below 98% of normal light; 2.9 h below half depth (200 s sectors)
- Eclipses counted: 12 primary minima
- TESS sectors: 16, 17, 56, 57, 77, 83, 84
- Pixel / host check: Centroid moves by 0.03 pixel. Contamination ratio 0.24 (page).
- Neighbors and blending: Stars inside 15 arcsec are about G = 20; a G = 15.1 star at 15 arcsec is too faint to make a 20% dip.
- Gaia RV, NSS, distance notes: Parallax about 1250 pc by inversion (page). Gaia RV −11.44 ± 10.43 km/s (22 transits), not RV-variable by the Gaia criterion; no NSS solution. GSP-Phot distance 1175 pc; FLAME radius 2.83 Rsun, mass 2.21 Msun, luminosity 35.9 Lsun (single-star fits).
- Spectroscopy: No LAMOST spectrum within 3 arcsec.
- Eclipse timing: Times scatter by 4.5 min rms; largest residual 7.8 min; no timing variation claimed.
- Alias or period notes: Secondary comes early (phase 0.271, 3.20 d after primary): eccentric orbit; e cos omega about −0.36, a guide only.
- Out-of-eclipse residual signals: No out-of-eclipse signal survived the cuts.
- VSX: Not filed. Nearest VSX star is a rotator 62 arcsec away.
- Catalog cross-matches: SIMBAD TYC 3973-2590-1, type *, 0 references. Not in the Villanova TESS EB catalog; nearest cataloged EB 3351 arcsec (TIC 329770815).
- Ground observing: Primary 0.24 mag, about 5 h below 98%; secondary about 0.05 mag follows 3.20 d later.
- Status on site: Not filed; not checked from the ground
- Research note date: 2026-11-05
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-328038154/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC328038154_research_note.pdf

## TIC 328409385

Short-period EA, P = 1.2880316 d, late-B primary, primary 2.04%, secondary 0.46%. Pixel check puts the eclipse on this star. Gaia RV variability supports a stellar companion.

- Aliases: Gaia DR3 2198030847543905408; 2MASS J22071825+5622390; UCAC4 732-079535
- Catalog type: EA, late-B primary
- Ephemeris (catalog): T0 (BJD_TDB) 2460073.76769; period 1.2880316 d ± 0.0000030 d; secondary phase 0.5030
- RA, Dec (deg, catalog): 331.826083, 56.377528
- Position (J2000, star page): 22h 07m 18.26s, +56° 22′ 39.1″
- Gaia DR3 source: 2198030847543905408
- Gaia G, BP-RP: 12.100, 0.666
- Parallax (mas), RUWE: 0.586 ± 0.021; RUWE 1.98
- Tmag (TIC v8.2): 11.795 ± 0.013
- V (catalog): 12.20
- Spectral type: none published; Gaia GSP-Phot 11228 K, ESP-HS class B (12670 K): late-B primary
- TIC v8.2 Teff (K), radius (Rsun): 8943.0, 3.728
- TIC v8.2 contamination ratio: 0.3005
- Primary depth: 0.022 mag (2.04%)
- Secondary depth: 0.005 mag (0.46%) at phase 0.503
- Primary duration: about 2.6 h first to last contact; about 1.8 h at half depth
- Eclipses counted: 6 sector times
- TESS sectors: 16, 17, 56, 57, 83, 84
- Pixel / host check: Eclipse on TIC 328409385: difference image peaks on the target in all three sectors tested; free centroid 2.3, 0.4, and 3.7 arcsec from the Gaia position (S/N 25, 52, 26).
- Neighbors and blending: No neighbor within 25 arcsec brighter than G = 16.66; closest G = 16.97 at 10 arcsec.
- Gaia RV, NSS, distance notes: Gaia RV −29.74 ± 13.60 km/s (30 transits); RV-variable by the Gaia criterion (amplitude 279 km/s); no NSS solution. FLAME radius 3.64 Rsun, mass 3.33 Msun, luminosity 191.6 Lsun (single-star fit).
- Spectroscopy: No LAMOST spectrum within 3 arcsec.
- Eclipse timing: 6 sector times scatter by 4.5 min rms (range 11.9 min); year means −6.8 (2019), +4.0 (2022), −2.4 min (2024). Times do not follow one straight line; third body, apsidal motion, or changing blend cannot be told apart. Predictions carry a ±10 min caution.
- Alias or period notes: Secondary fold S/N 31 (research note).
- Out-of-eclipse residual signals: Out-of-eclipse signals kept: 1.3086 d at 4.97 ppt (near the orbital period) and 1.0032 d at 2.26 ppt (near 1 cycle per day, flagged).
- VSX: Not filed. Nearest VSX object Gaia DR3 2198033729449137536, 123 arcsec away.
- Catalog cross-matches: SIMBAD: no object within 10 arcsec. Not in the Villanova TESS EB catalog; nearest cataloged EB 2493 arcsec (TIC 328866871).
- Ground observing: Primary 0.022 mag, about 2.6 h; secondary 0.005 mag follows 0.65 d later. Allow about ±10 min.
- Status on site: Not filed; not checked from the ground
- Research note date: 2026-11-20
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-328409385/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC328409385_research_note.pdf

## TIC 328546841

EA candidate with both minima, P = 8.384603 d, primary 0.12 mag, secondary 0.084 mag at phase 0.492. Bright (V = 10.51).

- Aliases: TYC 3973-1834-1; BD+53 2792; Gaia DR3 2005652596567308032
- Catalog type: EA candidate, both minima
- Ephemeris (catalog): T0 (BJD_TDB) 2459861.17478; period 8.384603 d; secondary phase 0.4920
- RA, Dec (deg, catalog): 332.086458, 54.50925
- Position (J2000, star page): 22h 08m 20.75s, +54° 30′ 33.3″
- Gaia DR3 source: 2005652596567308032
- Gaia G, BP-RP: 10.387, 0.341
- Parallax (mas), RUWE: 0.700 ± 0.021; RUWE 1.39
- Tmag (TIC v8.2): 10.227 ± 0.022
- V (catalog): 10.51
- Spectral type: A0IV/V, B9.5V (literature); SIMBAD B9.5V
- TIC v8.2 Teff (K), radius (Rsun): 8616.0, 5.647
- Primary depth: 0.12 mag
- Secondary depth: 0.084 mag at phase 0.492
- Primary duration: 6.1 h below 98% of normal light; 4.1 h below half depth
- Eclipses counted: 17 primary minima
- TESS sectors: 16, 17, 56, 57, 83, 84
- Pixel / host check: Research note: centroid shifts during the primary are 0.07 to 0.36 arcsec, inside the out-of-eclipse scatter (0.33 to 0.87 arcsec) in every sector; nearest Gaia star brighter than G = 15 is 46 arcsec away.
- Neighbors and blending: A star 96 arcsec away stays near full light.
- Gaia RV, NSS, distance notes: Gaia RV −23.40 ± 1.69 km/s (22 transits), not RV-variable by the Gaia criterion; no NSS solution. GSP-Phot distance 1400 pc; FLAME radius 5.57 Rsun, mass 3.44 Msun, luminosity 277.6 Lsun (single-star fits).
- Spectroscopy: LAMOST LRS obsid 836809146 (2020-09-18), low S/N (g = 5.6); classed B6 in DR10 and A3 in DR11, neither secure.
- Eclipse timing: Times scatter by 1.4 min rms; largest residual 2.3 min. Small correlated timing shifts of about 1-2 min are a weak candidate only.
- Out-of-eclipse residual signals: No out-of-eclipse signal survived the cuts.
- VSX: Not filed. Nearest VSX star 56 arcsec away.
- Catalog cross-matches: SIMBAD BD+53 2792, type *, 4 references. Not in the Villanova TESS EB catalog; nearest cataloged EB 1951 arcsec (TIC 329770815).
- Ground observing: Primary 0.12 mag, about 6 h below 98%; secondary 0.084 mag follows 4.12 d later.
- Status on site: Not filed; not checked from the ground
- Research note date: 2026-10-28
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-328546841/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC328546841_research_note.pdf

## TIC 328548852

Candidate, P = 2.829242 d, about 0.05 mag dip and a 1% dip at phase 0.502. Host not settled. Gaia acceleration solution.

- Aliases: TYC 3973-2754-1; Gaia DR3 2005681871064654208
- Catalog type: Candidate, host not settled
- Ephemeris (catalog): T0 (BJD_TDB) 2459868.63275; period 2.829242 d; secondary phase 0.5020
- RA, Dec (deg, catalog): 331.966667, 54.884167
- Position (J2000, star page): 22h 07m 52.00s, +54° 53′ 03.0″
- Gaia DR3 source: 2005681871064654208
- Gaia G, BP-RP: 11.684, 0.684
- Parallax (mas), RUWE: 1.386 ± 0.021; RUWE 1.42
- Tmag (TIC v8.2): 11.332 ± 0.010
- V (catalog): 11.75
- Spectral type: A2III (literature and SIMBAD); Gaia ESP-HS class A
- TIC v8.2 Teff (K), radius (Rsun): 7019.0, 2.161
- TIC v8.2 contamination ratio: 0.2441
- Primary depth: about 0.05 mag
- Secondary depth: about 1% at phase 0.502
- Primary duration: 1.8 h below 98% of normal light (under 2 h)
- Eclipses counted: 45 minima
- TESS sectors: 16, 17, 56, 57, 83, 84
- Pixel / host check: Pixel maps favor the target within one pixel, but a G = 16.2 neighbor about 5 arcsec away is not excluded. Host not settled. Research note: centroid shift during the dip is 0.04 to 0.29 arcsec, inside a scatter of 0.35 to 0.95 arcsec, so the centroid does not point at a neighbor.
- Neighbors and blending: V = 10.1 star 101 arcsec away does not fade; star 5 arcsec away is 4.5 mag fainter. Contamination ratio 0.24.
- Gaia RV, NSS, distance notes: Gaia DR3 astrometric acceleration solution (Acceleration7, significance 29.3): evidence of curvature, no orbital period. Gaia RV −10.30 ± 3.38 km/s (24 transits), narrowly misses the strict variability threshold.
- Spectroscopy: No ground spectrum found.
- Eclipse timing: Times scatter by 14 min rms; largest residual 45 min. Candidate timing variation, not a detected third body.
- Out-of-eclipse residual signals: Short-period signals kept: 0.0698 d at 2.39 ppt and 0.0783 d at 1.13 ppt, delta Scuti-like candidate pulsation, on the star within one pixel.
- VSX: Not filed. Candidate; a neighbor in the aperture is still possible.
- Catalog cross-matches: SIMBAD TYC 3973-2754-1, type *, 3 references. Not in the Villanova TESS EB catalog; nearest cataloged EB 2304 arcsec (TIC 329770815).
- Ground observing: Deeper dip 0.05 mag, under 2 h; 1% dip follows 1.42 d later. Keep the star 5 arcsec away and the bright star 101 arcsec away out of the aperture.
- Status on site: Not filed; candidate
- Research note date: 2026-10-28
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-328548852/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC328548852_research_note.pdf

## TIC 330136776

Deep EA, four eclipses to about half the light; period not fixed (67.43 or 33.71 d possible).

- Aliases: Gaia DR3 2198379736322859648
- Catalog type: EA, period not fixed
- Ephemeris (catalog): T0 (BJD_TDB) not given; period not fixed d
- RA, Dec (deg, catalog): 333.404167, 56.74525
- Position (J2000, star page): 22h 13m 37.00s, +56° 44′ 42.9″
- Gaia DR3 source: 2198379736322859648
- Gaia G, BP-RP: 11.635, 0.798
- Parallax (mas), RUWE: 1.512 ± 0.012; RUWE 0.86
- Tmag (TIC v8.2): 11.226 ± 0.026
- V (catalog): 11.77
- Spectral type: none published; Gaia GSP-Phot 7943 K, ESP-HS class A (7844 K)
- TIC v8.2 Teff (K), radius (Rsun): 7140.0, 2.455
- TIC v8.2 contamination ratio: 0.3416
- Primary depth: 0.75 to 0.81 mag (to about half the light)
- Primary duration: 5.6 to 6.5 h under 98%
- Eclipses counted: 4 eclipses (BTJD 1771.951, 2850.821, 3390.260, 3592.549)
- TESS sectors: 17, 56, 76, 84 (sectors with the four eclipses)
- Pixel / host check: Centroid shifts by 0.08 pixel. The dip removes about half the aperture light, more than the neighbor can supply, so the target fades.
- Neighbors and blending: Gaia DR3 2198379663295581440, 29 arcsec away, G = 12.86. Contamination ratio 0.342 (page).
- Gaia RV, NSS, distance notes: About 660 pc (page). Gaia RV −31.35 ± 4.63 km/s (21 transits), not RV-variable by the Gaia criterion; no NSS solution. Catalog radius 2.46 Rsun (page).
- Spectroscopy: No ground spectrum found.
- Alias or period notes: Periods of 67.43 d and 33.71 d both still fit; 22.48 d rejected.
- Out-of-eclipse residual signals: Out-of-eclipse signal 0.8916 d at 2.84 ppt on target, period wanders between 0.883 and 0.902 d (rotation/spots favored; pulsation or blend not excluded).
- VSX: Not filed. Nearest VSX object is a rotator 69 arcsec away.
- Catalog cross-matches: SIMBAD: no object within 10 arcsec. Not in the Villanova TESS EB catalog; nearest cataloged EB 2458 arcsec (TIC 329277372).
- Ground observing: No date to publish: period not fixed.
- Status on site: Not filed
- Research note date: 2026-11-10
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-330136776/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC330136776_research_note.pdf

## TIC 330137446

EA candidate, P = 7.101016 d, 0.25 mag, no secondary adopted. Bright neighbor 16 arcsec away; eclipse most likely on this star, ground aperture needed.

- Aliases: Gaia DR3 2198375097758073472; HD 211136B
- Catalog type: EA candidate
- Ephemeris (catalog): T0 (BJD_TDB) 2458739.92173; period 7.101016 d
- RA, Dec (deg, catalog): 333.412667, 56.6025
- Position (J2000, star page): 22h 13m 39.04s, +56° 36′ 09.0″
- Gaia DR3 source: 2198375097758073472
- Gaia G, BP-RP: 12.059, 0.849
- Parallax (mas), RUWE: 2.793 ± 0.010; RUWE 0.82
- Tmag (TIC v8.2): 11.616 ± 0.006
- V (catalog): 12.24
- Spectral type: none published; Gaia GSP-Phot 5942 K, ESP-HS class F
- TIC v8.2 Teff (K), radius (Rsun): 5976.0, 1.206
- TIC v8.2 contamination ratio: 6.9891
- Primary depth: 0.25 mag
- Secondary depth: no secondary adopted
- Primary duration: 3.4 h below 98% of normal light; 2.3 h below half depth (200 s sectors)
- Eclipses counted: 27 minima
- TESS sectors: 16, 17, 56, 57, 76, 77, 83, 84
- Pixel / host check: Eclipse most likely on TIC 330137446: its aperture fades by 21% while TIC 330137431 fades by 2.6%, and the centroid moves by 0.0009 pixel. Eclipse-depth pixel maps peak 0.43 pixel (sector 57) and 1.25 pixels (sector 83) from this star; the stars are 0.74 pixel apart, so the maps cannot separate them.
- Neighbors and blending: TIC 330137431 (V = 9.52, Gaia DR3 2198375097758073984, G = 9.46), 16 arcsec away, inside one TESS pixel. Similar parallax and proper motion: possibly a wide physical pair, not established. Contamination ratio 7.0 (page).
- Gaia RV, NSS, distance notes: Gaia RV −4.13 ± 1.53 km/s (21 transits), no velocity change seen; no NSS solution. GSP-Phot distance 355 pc.
- Spectroscopy: No ground spectrum found.
- Eclipse timing: Times scatter by 7.1 min rms; largest residual 13 min; no timing variation claimed.
- Alias or period notes: Ring search first locked onto 3.55 d, half the spacing of the deep minima.
- Out-of-eclipse residual signals: 0.1946 d signal is contamination from a G = 14.64 star 124 arcsec away.
- VSX: Not filed. Nearest VSX star 74 arcsec away.
- Catalog cross-matches: SIMBAD HD 211136B, type *, 0 references. Not in the Villanova TESS EB catalog; nearest cataloged EB 2890 arcsec (TIC 329277372).
- Ground observing: Minimum 0.25 mag, about 3.4 h below 98%. Keep TIC 330137431 out of the aperture.
- Status on site: Not filed; not checked from the ground
- Research note date: 2026-11-06
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-330137446/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC330137446_research_note.pdf

## TIC 330247030

EA with eclipses at both conjunctions, P = 12.47873 d. Already in VSX as an unspecified Gaia variable; the eclipses are the new result.

- Aliases: TYC 3986-528-1; Gaia DR3 2005420908854866432
- Catalog type: EA, eclipses at both conjunctions
- Ephemeris (catalog): T0 (BJD_TDB) 2458758.683; period 12.47873 d; secondary phase 0.5010
- RA, Dec (deg, catalog): 333.5995, 54.490583
- Position (J2000, star page): 22h 14m 23.88s, +54° 29′ 26.1″
- Gaia DR3 source: 2005420908854866432
- Gaia G, BP-RP: 11.231, 0.388
- Parallax (mas), RUWE: 0.777 ± 0.016; RUWE 0.84
- Tmag (TIC v8.2): 11.049 ± 0.012
- V (catalog): 11.49
- Spectral type: A0, A1V (literature); SIMBAD A0; Gaia ESP-HS class A (9224 K)
- TIC v8.2 Teff (K), radius (Rsun): 8257.0, 3.767
- TIC v8.2 contamination ratio: 0.3123
- Primary depth: 10.8 to 11.4%
- Secondary depth: 7.2 to 7.6% at phase 0.501
- Primary duration: about 0.40 d from start to end (V-shaped); about 10 h first to last contact
- Eclipses counted: 11 primary minima
- TESS sectors: 16, 17, 56, 57, 83, 84
- Pixel / host check: No centroid test has been done; contamination ratio 0.31, so a neighbor inside the aperture is not ruled out.
- Gaia RV, NSS, distance notes: Gaia RV −3.24 ± 9.17 km/s (20 transits); RV-variable by the Gaia criterion. Gaia short-timescale frequency 40.61 per day (35.5 min). phot_variable_flag = VARIABLE. No NSS solution.
- Spectroscopy: No ground spectrum found.
- Eclipse timing: Primary times scatter by 8 min rms, 19 min at worst; no timing variation claimed.
- Out-of-eclipse residual signals: 0.1921 d signal belongs to a G = 15.89 neighbor 122 arcsec away.
- VSX: Already in VSX as a Gaia variable of unspecified type, P = 0.0246243 d. VSX revision draft with the 12.5-day eclipses saved 15 Oct 2026, not public.
- Catalog cross-matches: SIMBAD TYC 3986-528-1, type V*, 5 references. Not in the Villanova TESS EB catalog; nearest cataloged EB 1377 arcsec (TIC 329770815).
- Ground observing: Primaries good to about 20 min, about 10 h long; secondary about 7.5% falls 6.25 d after each primary.
- Status on site: In VSX as a 35-minute Gaia variable (type VAR); VSX revision draft saved 2026-10-15, not public
- Research note date: 2026-10-09
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-330247030/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC330247030_research_note.pdf

## TIC 330613879

Detached EA candidate, P = 6.7120558 d, on a 0.35-arcsec Gaia pair (G = 13.60 and 13.88). Host component unknown.

- Aliases: Gaia DR3 2006128444581048320 and 2006128444569373824 (0.35 arcsec pair)
- Catalog type: EA candidate, host uncertain at TESS resolution
- Ephemeris (catalog): T0 (BJD_TDB) 2459675.68316; period 6.7120558 d ± 0.0000048 d; secondary phase 0.5100
- RA, Dec (deg, catalog): 333.914208, 55.870111
- Position (J2000, star page): 22h 15m 39.41s, +55° 52′ 12.4″
- Gaia DR3 source: 2006128444581048320
- Gaia G, BP-RP: 13.880, 0.965
- Parallax (mas), RUWE: 0.479 ± 0.137; RUWE 5.54
- Tmag (TIC v8.2): 12.763 ± 0.007
- V (catalog): 13.46
- Spectral type: none published; Gaia ESP-HS class B (no fitted temperature)
- Primary depth: 0.066 mag (5.89%)
- Secondary depth: 0.023 mag (2.10%) at phase 0.5096 ± 0.0002
- Primary duration: about 4.9 h first to last contact; about 3.0 h at half depth
- Eclipses counted: 20 primary minima
- TESS sectors: 16, 17, 56, 57, 77, 83, 84
- Pixel / host check: Ambiguous: on the 0.35-arcsec pair, component unknown. Difference-image centroid 7.0 and 6.6 arcsec from the pair in sectors 57 and 84 (S/N 53 and 43); sector 17 points 119 arcsec away and is not used.
- Neighbors and blending: Gaia DR3 2006128444569373824 (G = 13.602), 0.35 arcsec away. Next Gaia source G = 18.93, 4.6 arcsec away.
- Gaia RV, NSS, distance notes: ipd_frac_multi_peak 99%. Gaia RV 26.59 ± 8.06 km/s (2 transits), not tested for variability; no NSS solution.
- Spectroscopy: No LAMOST spectrum within 3 arcsec.
- Eclipse timing: Revised 21 Nov 2026: 20 minima scatter by 3.7 min rms; earlier third-body timing interpretation withdrawn.
- Alias or period notes: Secondary fold S/N 51 (research note). Period is twice the strongest periodogram peak.
- Out-of-eclipse residual signals: Unexplained 1.5452 d signal (2.71 ppt) on the pair; weaker signals at 2.6116 d and 2.0570 d.
- VSX: Not filed. Nearest VSX object Gaia DR3 2006128272782360064, 72 arcsec away.
- Catalog cross-matches: SIMBAD: no object within 10 arcsec. Not in the Villanova TESS EB catalog; nearest cataloged EB 1051 arcsec (TIC 330234754).
- Ground observing: Primary 0.066 mag, about 4.9 h; secondary 0.023 mag follows 3.42 d later. TESS cannot tell which component of the pair eclipses.
- Status on site: Not filed; not checked from the ground
- Research note date: 2026-11-20
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-330613879/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC330613879_research_note.pdf

## TIC 330614546

V-shaped EA candidate, P = 4.4679386 d, primary 3.69%, no secondary claimed. Host uncertain: neighbor 4.0 arcsec away.

- Aliases: Gaia DR3 2006113635533667584; UCAC4 729-081679
- Catalog type: EA candidate, host uncertain at TESS resolution
- Ephemeris (catalog): T0 (BJD_TDB) 2460161.6101; period 4.4679386 d ± 0.0000078 d
- RA, Dec (deg, catalog): 333.907625, 55.733361
- Position (J2000, star page): 22h 15m 37.83s, +55° 44′ 00.1″
- Gaia DR3 source: 2006113635533667584
- Gaia G, BP-RP: 12.905, 0.854
- Parallax (mas), RUWE: 0.185 ± 0.072; RUWE 5.51
- Tmag (TIC v8.2): 12.553 ± 0.167
- V (catalog): 13.01
- Spectral type: none published; Gaia ESP-HS label O is not a measured O type
- Primary depth: 0.041 mag (3.69%)
- Secondary depth: no secondary claimed (0.24% dip at phase 0.498, S/N 8, too weak)
- Primary duration: about 5.4 h first to last contact; about 3.7 h at half depth
- Eclipses counted: 6 sector times
- TESS sectors: 16, 17, 56, 57, 83, 84
- Pixel / host check: Ambiguous. Centroids 4.4 arcsec (sector 17) and 2.2 arcsec (sector 84) from the target, between target and neighbor; sector 57 centroid 26 arcsec away.
- Neighbors and blending: Gaia DR3 2006113635533667072 (G = 15.31), 4.0 arcsec away, same TESS pixel; a 37% eclipse of it would make the same dip.
- Gaia RV, NSS, distance notes: No Gaia RV. GSP-Phot 13577 K, log g 2.81 is not physical at this parallax and is not used (page). No NSS solution.
- Spectroscopy: No LAMOST spectrum within 3 arcsec.
- Eclipse timing: 6 sector times scatter by 3.0 min rms (range 8.7 min); no timing variation claimed.
- Out-of-eclipse residual signals: No out-of-eclipse signal survived the cuts.
- VSX: Not filed. Nearest VSX object Gaia DR3 2006114288368701056, 71 arcsec away.
- Catalog cross-matches: SIMBAD: no object within 10 arcsec. Not in the Villanova TESS EB catalog; nearest cataloged EB 928 arcsec (TIC 330234754).
- Ground observing: Primary 0.041 mag, about 5.4 h. Ground aperture resolving the G = 15.31 star 4 arcsec away is the decisive test.
- Status on site: Not filed; not checked from the ground
- Research note date: 2026-11-20
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-330614546/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC330614546_research_note.pdf

## TIC 330615780

G0 giant BD+54 2721, day-long fades on P = 100.84635 d; eccentric, secondary at phase 0.214.

- Aliases: BD+54 2721; TYC 3986-232-1; Gaia DR3 2006084017438486656
- Catalog type: EA, day-long fades
- Ephemeris (catalog): T0 (BJD_TDB) 2458759.785; period 100.84635 d; secondary phase 0.2138
- RA, Dec (deg, catalog): 333.796583, 55.487639
- Position (J2000, star page): 22h 15m 11.18s, +55° 29′ 15.5″
- Gaia DR3 source: 2006084017438486656
- Gaia G, BP-RP: 9.324, 0.866
- Parallax (mas), RUWE: 2.848 ± 0.014; RUWE 1.07
- Tmag (TIC v8.2): 8.856 ± 0.006
- V (catalog): 9.54
- Spectral type: G0III, G0III:, G5III (literature); SIMBAD G0III:
- TIC v8.2 Teff (K), radius (Rsun): 5869.0, 4.176
- Primary depth: about 1.0 mag (down to 40-42% of aperture light)
- Secondary depth: about 0.6 mag (down to 58%), 21.562 d after primary, phase 0.214
- Primary duration: about a day from full light back to full light
- Secondary duration: about a day
- Eclipses counted: 4 fades: 3 primaries and 1 secondary
- TESS sectors: 16, 17, 56, 57, 83, 84
- Pixel / host check: Centers of stars 47 and 71 arcsec away move away from the giant while it is faint: the missing light belonged to BD+54 2721.
- Neighbors and blending: Companion BD+54 2721B = TIC 330615753, 15 arcsec north, same Gaia distance; not the cause of a one-day fade.
- Gaia RV, NSS, distance notes: About 351 pc (page). No Gaia RV; no NSS solution. GSP-Phot distance 347 pc.
- Spectroscopy: No ground spectrum found.
- Eclipse timing: Clock errors on the three primaries about a minute.
- Alias or period notes: Half, a third, and a quarter of 100.8 d predict fades where the star is at full light.
- Out-of-eclipse residual signals: No extra periodic signal survived.
- VSX: Not filed. Not in VSX, the Gaia variable tables, or the ASAS-SN variable catalog (page).
- Catalog cross-matches: SIMBAD BD+54 2721, type *, 5 references. Not in the Villanova TESS EB catalog; nearest cataloged EB 790 arcsec (TIC 331069412).
- Ground observing: Deep minimum about a magnitude, about a day long; secondary about 0.6 mag, 21.6 d later. Start the night before.
- Status on site: Not filed; not checked from the ground
- Research note date: 2026-10-10
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-330615780/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC330615780_research_note.pdf

## TIC 330732812

Two smooth eclipses about 20% deep, about 10 h long, 1789 d apart; period not fixed. Gaia RV-variable.

- Aliases: TYC 3982-2982-1; Gaia DR3 2004594316625138048
- Catalog type: EA, period not fixed
- Ephemeris (catalog): T0 (BJD_TDB) not given; period not fixed d
- RA, Dec (deg, catalog): 334.030375, 53.934611
- Position (J2000, star page): 22h 16m 07.29s, +53° 56′ 04.6″
- Gaia DR3 source: 2004594316625138048
- Gaia G, BP-RP: 11.414, 0.503
- Parallax (mas), RUWE: 0.820 ± 0.033; RUWE 2.30
- Tmag (TIC v8.2): 11.175 ± 0.010
- V (catalog): 11.34
- Spectral type: A0 (literature and SIMBAD)
- TIC v8.2 Teff (K), radius (Rsun): 8588.0, 3.360
- TIC v8.2 contamination ratio: 2.1985
- Primary depth: to about 80% and 78% of normal light
- Primary duration: about 10 h each
- Eclipses counted: 2 eclipses (BTJD 1773.889 and 3563.079, 1789 d apart)
- Neighbors and blending: A V = 8.7 star 67 arcsec away does not fade.
- Gaia RV, NSS, distance notes: Gaia RV −23.91 ± 10.85 km/s (20 transits); RV-variable by the Gaia criterion (p = 8.5e-8); no NSS solution.
- Spectroscopy: No ground spectrum found.
- Alias or period notes: Many shorter periods still hide other eclipses in the TESS gaps; no period adopted.
- Out-of-eclipse residual signals: No out-of-eclipse signal survived the cuts.
- VSX: Not ready for VSX. Two eclipses do not pick a period.
- Catalog cross-matches: SIMBAD TYC 3982-2982-1, type *, 4 references. Not in the Villanova TESS EB catalog; nearest cataloged EB 1673 arcsec (TIC 329864959).
- Ground observing: No date to publish: period not fixed.
- Status on site: Not ready for VSX
- Research note date: 2026-11-21
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-330732812/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC330732812_research_note.pdf

## TIC 330734153

Flat-bottomed EA, P = 5.5709417 d, primary 3.56%, shallow secondary at phase 0.457. Pixel check puts the eclipse on this star.

- Aliases: Gaia DR3 2005034808470704000; UCAC4 722-090031
- Catalog type: EA, flat-bottomed
- Ephemeris (catalog): T0 (BJD_TDB) 2460095.98364; period 5.5709417 d ± 0.0000054 d; secondary phase 0.4570
- RA, Dec (deg, catalog): 334.002083, 54.229722
- Position (J2000, star page): 22h 16m 00.50s, +54° 13′ 47.0″
- Gaia DR3 source: 2005034808470704000
- Gaia G, BP-RP: 12.636, 0.821
- Parallax (mas), RUWE: 0.729 ± 0.011; RUWE 0.86
- Tmag (TIC v8.2): 12.214 ± 0.011
- V (catalog): 12.87
- Spectral type: LAMOST F0; Gaia ESP-HS class A (7575 K)
- TIC v8.2 Teff (K), radius (Rsun): 6804.0, 3.352
- TIC v8.2 contamination ratio: 0.5239
- Primary depth: 0.039 mag (3.56%)
- Secondary depth: 0.004 mag (0.36%) at phase 0.457
- Primary duration: about 7.0 h first to last contact; about 5.4 h at half depth
- Eclipses counted: 6 sector times
- TESS sectors: 16, 17, 56, 57, 83, 84
- Pixel / host check: Eclipse on TIC 330734153: difference image peaks on the target in sectors 57 and 84 (centroid 5.0 and 2.1 arcsec from the Gaia position, S/N 48 and 13); sector 17 S/N 2.8, not used.
- Neighbors and blending: No star brighter than G = 16.2 within 25 arcsec; closest G = 17.1 at 15 arcsec.
- Gaia RV, NSS, distance notes: Gaia RV −39.92 ± 8.89 km/s (25 transits); RV-variable by the Gaia criterion (amplitude 161 km/s); no NSS solution.
- Spectroscopy: LAMOST LRS obsid 836813064 (2020-09-18), F0, Teff 8205 ± 718 K, S/N g = 17.4.
- Eclipse timing: 6 sector times scatter by 2.6 min rms (range 6.6 min); no timing variation claimed.
- Alias or period notes: Secondary fold S/N 16. Flat-bottomed primary; secondary at phase 0.457 suggests slight eccentricity (e cos omega about −0.07).
- Out-of-eclipse residual signals: No out-of-eclipse signal survived the cuts.
- VSX: Not filed. Nearest VSX object Gaia DR3 2005034911550157952, 45 arcsec away.
- Catalog cross-matches: SIMBAD: no object within 10 arcsec. Not in the Villanova TESS EB catalog; nearest cataloged EB 1826 arcsec (TIC 329864959).
- Ground observing: Primary 0.039 mag, about 7.0 h; secondary 0.004 mag follows 2.55 d later.
- Status on site: Not filed; not checked from the ground
- Research note date: 2026-11-20
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-330734153/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC330734153_research_note.pdf

## TIC 330735422

Shallow EA, P = 28.239 d, 2.1-2.5% in the aperture, no secondary seen. Neighbor may be the fading star.

- Aliases: TYC 3986-864-1; Gaia DR3 2005042432021371392
- Catalog type: EA, shallow primary
- Ephemeris (catalog): T0 (BJD_TDB) 2459840.696; period 28.239 d
- RA, Dec (deg, catalog): 333.987208, 54.477417
- Position (J2000, star page): 22h 15m 56.93s, +54° 28′ 38.7″
- Gaia DR3 source: 2005042432021371392
- Gaia G, BP-RP: 11.790, 0.700
- Parallax (mas), RUWE: 1.569 ± 0.013; RUWE 0.90
- Tmag (TIC v8.2): 11.427 ± 0.009
- V (catalog): 11.78
- Spectral type: F0 (literature and SIMBAD)
- TIC v8.2 Teff (K), radius (Rsun): 6620.0, 1.955
- TIC v8.2 contamination ratio: 0.7519
- Primary depth: 2.1 to 2.5% in the TESS aperture
- Secondary depth: no secondary seen
- Primary duration: width below the 1.2% level 0.17 d, about four hours
- TESS sectors: 16, 17, 56, 57, 76, 77, 83, 84
- Pixel / host check: No centroid test has been done.
- Neighbors and blending: Gaia DR3 2005042401973253632, about 35 arcsec away, has its own 21-minute variation; an 8.4 arcsec neighbor also noted. Contamination ratio 0.75: a clear aperture should see about 4% if the fade belongs to this star.
- Gaia RV, NSS, distance notes: Gaia RV −15.29 ± 2.73 km/s (21 transits); RV-variable by the Gaia criterion; no NSS solution. GSP-Phot distance 616 pc.
- Spectroscopy: No ground spectrum found.
- Eclipse timing: Cycle-to-cycle scatter of the clean mid-times about 0.1 d.
- Out-of-eclipse residual signals: 0.8293 d and 1.0342 d signals on target (pulsation or rotation); 0.3273 d signal off target, 55-58 arcsec away.
- VSX: VSX draft saved, not public; it waits for TIC 330739083 to be accepted.
- Catalog cross-matches: SIMBAD TYC 3986-864-1, type *, 4 references. Not in the Villanova TESS EB catalog; nearest cataloged EB 2158 arcsec (TIC 329770815).
- Ground observing: Mid-time can be off by about two hours; fade lasts about four hours. Needs a camera.
- Status on site: VSX draft saved, not public
- Research note date: 2026-10-09
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-330735422/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC330735422_research_note.pdf

## TIC 330739083

Eclipses of a Gaia DR3 spectroscopic binary, P = 7.62189 d, depth 5.5-6.3%, primary only. Not previously cataloged as eclipsing.

- Aliases: TYC 3986-1685-1; Gaia DR3 2005897340986880640
- Catalog type: EA, primary only; Gaia DR3 SB1
- Ephemeris (catalog): T0 (BJD_TDB) 2459828.323; period 7.62189 d ± 0.00256 (Gaia) d
- RA, Dec (deg, catalog): 334.124458, 55.171111
- Position (J2000, star page): 22h 16m 29.87s, +55° 10′ 16.0″
- Gaia DR3 source: 2005897340986880640
- Gaia G, BP-RP: 11.375, 0.628
- Parallax (mas), RUWE: 0.900 ± 0.056; RUWE 3.53
- Tmag (TIC v8.2): 11.051 ± 0.016
- V (catalog): 11.31
- Spectral type: A2 (SIMBAD, 1955 luminous-star compilation); SIMBAD type SB*
- TIC v8.2 Teff (K), radius (Rsun): 7553.0, 3.144
- TIC v8.2 contamination ratio: 0.7446
- Primary depth: 5.5 to 6.3%
- Secondary depth: no secondary eclipse in the phase fold
- Primary duration: no measured duration quoted
- Eclipses counted: 18 eclipses
- TESS sectors: 56, 57, 76, 77, 83, 84 (sectors 16 and 17 do not show a clean eclipse)
- Pixel / host check: No centroid test has been done.
- Gaia RV, NSS, distance notes: About 1100 pc (research note). Gaia DR3 SB1 circular orbit: P = 7.62189 ± 0.00256 d, K1 = 47.95 ± 3.82 km/s, systemic velocity −23.39 ± 3.16 km/s; mass function 0.087 Msun (note). non_single_star = 2.
- Eclipse timing: Successive eclipses separated by 7.604 to 7.665 d; median spacing 7.625 d.
- Alias or period notes: Adopted period is the Gaia SB1 period.
- VSX: Submitted to VSX on 9 Oct 2026, in review under the name TIC 330739083.
- Catalog cross-matches: SIMBAD SB*, not EB*. Absent from VSX, GCVS, and the Prsa et al. (2022) TESS EB catalog at the time of the note.
- Ground observing: Treat predicted times as a window: the two period clocks disagree by about half a day by late 2026.
- Status on site: Submitted to VSX 2026-10-09, in review
- Research note date: 2026-10-09
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-330739083/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC330739083_research_note.pdf

## TIC 414274124

Lead object. Eccentric EA candidate, P = 7.5062619 d, primary 5.70%, secondary at phase 0.319. Pixel check puts the eclipse on this star.

- Aliases: TYC 3987-412-1; Gaia DR3 2005134829669184128
- Catalog type: EA, eccentric
- Ephemeris (catalog): T0 (BJD_TDB) 2460200.75779; period 7.5062619 d ± 0.0000025 d; secondary phase 0.3190
- RA, Dec (deg, catalog): 336.911958, 55.124639
- Position (J2000, star page): 22h 27m 38.87s, +55° 07′ 28.7″
- Gaia DR3 source: 2005134829669184128
- Gaia G, BP-RP: 11.539, 0.428
- Parallax (mas), RUWE: 0.538 ± 0.045; RUWE 2.78
- Tmag (TIC v8.2): 11.345 ± 0.013
- V (catalog): 11.55
- Spectral type: LAMOST A2V; literature A0 (SIMBAD A0)
- TIC v8.2 Teff (K), radius (Rsun): 8642.0, 4.631
- TIC v8.2 contamination ratio: 0.1362
- Primary depth: 0.064 mag (5.70%)
- Secondary depth: 0.017 mag (1.51%) at phase 0.319
- Primary duration: about 3.0 h first to last contact; about 2.0 h at half depth
- Secondary duration: secondary about three times wider than the primary (about eight hours, observing note)
- Eclipses counted: 6 sector times
- TESS sectors: 16, 17, 56, 57, 83, 84
- Pixel / host check: Eclipse on TIC 414274124: difference image peaks on the target in sectors 57 and 84; centroid 3.9 and 0.7 arcsec from the Gaia position (S/N 104 and 42); sector 17 S/N 1.9, not usable.
- Neighbors and blending: Brightest star within 25 arcsec: Gaia DR3 2005134829669185024 (G = 15.26, 6.3 arcsec), which would need an eclipse about 1.8 times its own light.
- Gaia RV, NSS, distance notes: Gaia RV −35.76 ± 13.00 km/s (20 transits); does not formally meet the RV-variability criterion (GoF 3.0). No NSS solution. RUWE 2.78.
- Spectroscopy: LAMOST LRS obsid 260914238 (2014-11-05), A2, Teff 10788 ± 14 K, S/N g = 232.7.
- Eclipse timing: 6 sector times scatter by 0.6 min rms (range 1.9 min); no eclipse-timing variation over 2019-2024.
- Alias or period notes: Secondary at phase 0.319, 2.39 d after primary, about three times wider: eccentric orbit, e cos omega about −0.28. Secondary fold S/N 72 (research note).
- Out-of-eclipse residual signals: No out-of-eclipse signal survived the cuts.
- VSX: Not filed. Nearest VSX object Gaia DR3 2005134069439960448, 51 arcsec away.
- Catalog cross-matches: SIMBAD TYC 3987-412-1, type *, 5 references. Not in the Villanova TESS EB catalog; nearest cataloged EB 2276 arcsec (TIC 63972389).
- Ground observing: Primary 0.064 mag, about 3 h; secondary wide and shallow, 0.017 mag. A ground secondary checks the eccentric orbit.
- Status on site: Not filed; not checked from the ground
- Research note date: 2026-11-20
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-414274124/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC414274124_research_note.pdf

### Gaia DR4 and archival follow-up (2026-12-24)

The Gaia values listed above are Gaia DR3. The notes below are from Gaia DR4 and archival catalogs, queried 2026-12-24.

- Gaia DR4 astrometry and distance: parallax 0.6854 ± 0.0252 mas (parallax over error 27.2, about 1,459 pc), compared with Gaia DR3 0.5384 ± 0.0450 mas (about 1,857 pc). The difference is +0.147 mas, or 2.85 sigma with the two uncertainties added in quadrature. DR4 proper motion pmRA = −1.728 ± 0.013, pmDE = −0.547 ± 0.014 mas/yr.
- Gaia DR4 radial-velocity variability: mean RV −17.98 ± 4.52 km/s from 26 RVS transits, rv_renormalized_gof = 3.50, rv_chisq_pvalue = 3.33e-16, rv_assumed_sb2 = false. Across 22 selected epochs in the DR4 RV variability table, the velocities span −68.40 to +66.27 km/s (range 134.7 km/s; median −22.35 km/s, standard deviation 38.90 km/s). The all-source RV statistics also contain a single outlier at −296.4 km/s. Gaia DR4 publishes no non-single-star orbit (non_single_star = 0). Epoch radial velocities are flagged as available (has_epoch_rv = true), but ESA's datalink server timed out on 2026-12-24, so they have not been downloaded or folded on P = 7.5062619 d. The RV swing has therefore not yet been shown to follow the TESS eclipse period.
- Elevated RUWE and a candidate third star: DR4 RUWE = 1.93 (down from 2.78 in DR3), with 0.403 mas of astrometric excess noise and strong scan-angle-dependent residuals (astro_scanangle_sig35 = 7.29, reduced chi-square 109.8). At about 1,459 pc, 0.403 mas corresponds to a photocenter displacement of about 0.59 AU, about five times wider (4.6–5.4 times) than the entire orbital separation of the 7.51-day eclipsing pair, about 0.074–0.088 mas (about 0.11–0.13 AU) for a total mass of 3–5 solar masses. The elevated RUWE is therefore consistent with a candidate wide, unresolved tertiary companion on an orbital period longer than Gaia's 5.5-year DR4 baseline, that is, a candidate hierarchical triple. This is a candidate interpretation, not a confirmed discovery: no third star has been detected, and it remains pending Gaia DR4 epoch astrometry and epoch RVs or high-resolution imaging. Scan-angle image interference remains an open alternative.
- Faint 2.65 arcsec neighbor: the DR4 multiplicity table links this source to Gaia DR3 2005134829656387328 at 2.65 arcsec (position angle 248.7 degrees), G = 18.31, about 6.75 mag fainter. Its parallax, 0.67 ± 0.26 mas, overlaps the target within that large uncertainty, but its proper motion, −3.60 and −1.26 mas/yr, differs by about 2.0 mas/yr. It is a likely chance alignment rather than a bound companion, so it does not account for the candidate tertiary.
- Infrared, NED, and Cep OB3 context: 2MASS J = 10.953, H = 10.839, K = 10.825 (quality AAA) and AllWISE W1 = 10.660, W2 = 10.698, W3 = 11.037 (quality AAAU), with W1 − W2 = −0.038 and K − W1 = 0.165, match a normal reddened hot photosphere with no mid-infrared excess. Gaia DR4 ESP-HS gives Teff = 11,498 ± 120 K, log g = 4.02, and A_G = 0.96 mag, and the DR4 H-alpha line is in absorption. The NED cross-match hit WISEA J222738.90+550728.6 (0.3 arcsec, blank object type, no redshift, AllWISE reference 2013wise.rept....1C) is the star's own AllWISE mid-infrared counterpart, not a background galaxy. SIMBAD's Cep OB3 association listing (Ward and Kruijssen 2018) relied on TGAS astrometry (parallax 1.52 ± 0.34 mas) that disagrees with both Gaia DR3 and Gaia DR4.

## TIC 415460747

One eclipse every 4.5335997 d on a 0.75-arcsec pair (TIC 415460747 and TIC 2015971564); host not assigned.

- Aliases: TYC 3987-764-1; Gaia DR3 2006430088714032000; TIC 2015971564 / Gaia DR3 2006430084414311168
- Catalog type: One eclipse, two stars 0.75 arcsec apart
- Ephemeris (catalog): T0 (BJD_TDB) 2459783.05096; period 4.5335997 d ± 0.0000006 d
- RA, Dec (deg, catalog): 337.282375, 54.935778
- Position (J2000, star page): 22h 29m 07.77s, +54° 56′ 08.8″
- Gaia DR3 source: 2006430088714032000
- Gaia G, BP-RP: 12.724, 0.349
- Parallax (mas), RUWE: 0.762 ± 0.179; RUWE 9.15
- Tmag (TIC v8.2): 12.228 ± 0.020
- V (catalog): 12.13
- Spectral type: A0 (literature), describing the unresolved pair
- Primary depth: about 0.13 mag in the TYC star's aperture; about 0.11 mag in the other
- Secondary depth: no secondary adopted
- Primary duration: 4.5 h below 98%; 3.4 h below half depth
- Eclipses counted: 36 minima
- TESS sectors: 16, 17, 56, 57, 76, 77, 83, 84
- Pixel / host check: Host not assigned: both apertures of the 0.75-arcsec pair fade on one clock. Research note: a centroid test cannot pick one of the pair; shifts under 0.3 arcsec in the 200 s sectors, inside a scatter of 0.4 to 0.9 arcsec.
- Neighbors and blending: TIC 2015971564, 0.75 arcsec apart (Gaia separation 0.66 arcsec). Companion Gaia DR3 2006430084414311168, G about 12.54, RUWE about 17.26.
- Gaia RV, NSS, distance notes: RUWE 9.15, ipd_frac_multi_peak 92%. Gaia RV −75.32 ± 6.57 km/s (2 transits), not tested. No NSS solution. No Gaia temperature for the target.
- Spectroscopy: No ground spectrum found.
- Eclipse timing: Revised 21 Nov 2026: 36 minima scatter by 0.9 min rms.
- Out-of-eclipse residual signals: No out-of-eclipse signal survived the cuts.
- VSX: Not filed. One page for the pair.
- Catalog cross-matches: SIMBAD type *, 0 references. Not in the Villanova TESS EB catalog; nearest cataloged EB 1278 arcsec (TIC 63972389).
- Ground observing: Fade about 4.5 h; middle good to a few minutes on the revised clock. Use two apertures, one on each star.
- Status on site: Not filed; host not assigned
- Research note date: 2026-10-28
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-415460747/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC415460747_research_note.pdf

## TIC 422108500

Eccentric EA candidate, P = 6.103105 d, primary 0.24 mag, secondary 0.036 mag at phase 0.739.

- Aliases: TYC 3986-1954-1; Gaia DR3 2006040414935614336
- Catalog type: EA candidate, eccentric
- Ephemeris (catalog): T0 (BJD_TDB) 2460560.80094; period 6.103105 d; secondary phase 0.7390
- RA, Dec (deg, catalog): 335.742667, 56.046583
- Position (J2000, star page): 22h 22m 58.24s, +56° 02′ 47.7″
- Gaia DR3 source: 2006040414935614336
- Gaia G, BP-RP: 11.427, 0.289
- Parallax (mas), RUWE: 0.711 ± 0.017; RUWE 0.92
- Tmag (TIC v8.2): 11.312 ± 0.016
- V (catalog): 11.82
- Spectral type: B8 (literature and SIMBAD)
- TIC v8.2 Teff (K), radius (Rsun): 9002.0, 2.826
- TIC v8.2 contamination ratio: 0.2047
- Primary depth: 0.24 mag
- Secondary depth: 0.036 mag at phase 0.739
- Primary duration: 4.0 h below 98% of normal light
- Secondary duration: 2.9 h below a 1.5% deficit
- Eclipses counted: 21 primary minima
- TESS sectors: 16, 17, 56, 57, 83, 84
- Pixel / host check: Research note: QLP centroid shifts during primary eclipse are 0.04 to 0.40 arcsec, direction changing from sector to sector, inside the out-of-eclipse scatter in every sector.
- Neighbors and blending: Stars 108 arcsec and farther stay at full light.
- Gaia RV, NSS, distance notes: Gaia RV −16.78 ± 12.33 km/s (26 transits), not RV-variable by the strict criterion; no NSS solution. GSP-Phot distance 1190 pc.
- Spectroscopy: LAMOST MRS obsid 690605134 (2018-11-17): blue- and red-arm velocities disagree by up to 436 km/s; not a validated velocity curve.
- Eclipse timing: Times scatter by 9.4 min rms; largest residual 14 min. Primary and secondary timing shifts move together: candidate timing variation, no third-body orbit measured.
- Alias or period notes: Secondary at phase 0.739: eccentric.
- Out-of-eclipse residual signals: No out-of-eclipse signal survived the cuts.
- VSX: Not filed. Nearest VSX star 49 arcsec away.
- Catalog cross-matches: SIMBAD TYC 3986-1954-1, type *, 4 references. Not in the Villanova TESS EB catalog; nearest cataloged EB 2134 arcsec (TIC 421782795).
- Ground observing: Primary 0.24 mag, about 4 h; secondary 0.036 mag follows 4.51 d later.
- Status on site: Not filed; not checked from the ground
- Research note date: 2026-10-28
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-422108500/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC422108500_research_note.pdf

## TIC 422108893

Candidate, period unsettled (41.2265 or 82.453 d), four eclipses about 23% deep and about 0.65 d long.

- Aliases: GSC 03986-01462; Gaia DR3 2006044022708105344
- Catalog type: Candidate, period unsettled (41.2265 or 82.453 d)
- Ephemeris (catalog): T0 (BJD_TDB) 2458771.08453; period 41.22652 d
- RA, Dec (deg, catalog): 335.721542, 56.135028
- Position (J2000, star page): 22h 22m 53.17s, +56° 08′ 06.1″
- Gaia DR3 source: 2006044022708105344
- Gaia G, BP-RP: 11.833, 0.455
- Parallax (mas), RUWE: 0.863 ± 0.015; RUWE 0.98
- Tmag (TIC v8.2): 11.621 ± 0.017
- V (catalog): 11.93
- Spectral type: B8 (literature and SIMBAD); Gaia GSP-Phot 9121 K, ESP-HS class A
- TIC v8.2 Teff (K), radius (Rsun): 8280.0, 2.444
- TIC v8.2 contamination ratio: 0.5273
- Primary depth: about 23% (0.29 mag)
- Secondary depth: no secondary deeper than about 0.15%
- Primary duration: about 0.65 d first to last contact; about 14 h below 98%
- Eclipses counted: 4 eclipses (BTJD 1771.0848, 2842.9734, 3420.1452, 3585.0515)
- TESS sectors: 17, 56, 77, 84 (sectors with the four eclipses)
- Pixel / host check: Dip on this star: difference-image centroid 0.9 arcsec (sector 56) and 6.9 arcsec (sector 84) from the target; simple centroid, not a full pixel model.
- Neighbors and blending: Brightest neighbor in the pixel TIC 422108875, G = 13.77, 14 arcsec away, about a sixth of the target light. Contamination ratio 0.527 (page).
- Gaia RV, NSS, distance notes: About 1.16 kpc (page). Gaia RV −37.70 ± 8.04 km/s (16 transits), not RV-variable by the Gaia criterion; no NSS solution.
- Spectroscopy: No ground spectrum found.
- Eclipse timing: The 41.2265 d clock fits all four eclipses to within a minute.
- Alias or period notes: P = 41.22652 d, or 82.45303 d if alternate eclipses fall in gaps. Scan periods 20.61 d and 27.49 d ruled out.
- Out-of-eclipse residual signals: No out-of-eclipse signal survived the cuts.
- VSX: Not filed. No cataloged variable within 44 arcsec.
- Catalog cross-matches: SIMBAD GSC 03986-01462, type *, 1 reference. Not in the Villanova TESS EB catalog; nearest cataloged EB 2070 arcsec (TIC 421782795).
- Ground observing: 4 Jan 2027 01:56 UTC is an eclipse on either period; 14 Feb 2027 07:25 UTC tests whether the period is 41.2265 d.
- Status on site: Not filed; not checked from the ground
- Research note date: 2026-11-18
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-422108893/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC422108893_research_note.pdf

## TIC 422224891

One minimum every 2.98922 d, about 0.08 mag; star not assigned because TIC 316948586, 38 arcsec away, fades on the same clock.

- Aliases: TYC 3986-2730-1; Gaia DR3 2005211898564062080
- Catalog type: One minimum every 2.99 d, star not assigned
- Ephemeris (catalog): T0 (BJD_TDB) 2459863.1503; period 2.98922 d
- RA, Dec (deg, catalog): 336.013458, 55.423222
- Position (J2000, star page): 22h 24m 03.23s, +55° 25′ 23.6″
- Gaia DR3 source: 2005211898564062080
- Gaia G, BP-RP: 12.292, 0.510
- Parallax (mas), RUWE: 0.106 ± 0.220; RUWE 19.57
- Tmag (TIC v8.2): 12.029 ± 0.006
- V (catalog): 12.38
- Spectral type: B8 (literature and SIMBAD)
- TIC v8.2 Teff (K), radius (Rsun): 8215.0, 2.110
- TIC v8.2 contamination ratio: 0.6253
- Primary depth: about 0.08 mag (down to 93% of aperture light)
- Secondary depth: no second minimum
- Primary duration: whole fade about 3.1 h; halfway width about 2.1 h
- Eclipses counted: 46 minima
- TESS sectors: 16, 17, 56, 57, 83, 84
- Pixel / host check: Eclipse-depth maps peak 0.15-0.32 TESS pixel from the target, favoring it over the star 38 arcsec away, without excluding closer unresolved neighbors. Star not assigned (page).
- Neighbors and blending: TIC 316948586, 38 arcsec away, V = 13.47, fades to the same 93%. TIC 422224775 (V = 9.56, 113 arcsec) stays at full light. Contamination ratio 0.63.
- Gaia RV, NSS, distance notes: RUWE 19.57; parallax 0.106 ± 0.220 mas, distance unreliable. No Gaia RV; no NSS solution.
- Spectroscopy: LAMOST MRS obsid 690601088 (2018-11-17), no valid combined velocity.
- Eclipse timing: Times scatter by 10 min rms; largest residual 25 min.
- Alias or period notes: Odd and even cycles have the same depth.
- Out-of-eclipse residual signals: 0.3195 d signal at 1.17 ppt on target in sector 83.
- VSX: Not filed.
- Catalog cross-matches: SIMBAD TYC 3986-2730-1, type *, 4 references. Not in the Villanova TESS EB catalog; nearest cataloged EB 873 arcsec (TIC 316660881).
- Ground observing: Fade about three hours. Separate apertures on this star and TIC 316948586.
- Status on site: Not filed
- Research note date: 2026-10-15
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-422224891/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC422224891_research_note.pdf

## TIC 428180639

Shallow candidate, P = 4.5865301 d, rounded 3.4% dip, no secondary adopted. Not a planet.

- Aliases: Gaia DR3 2007554713011699072
- Catalog type: Shallow candidate
- Ephemeris (catalog): T0 (BJD_TDB) 2459699.72483; period 4.5865301 d ± 0.0000024 d
- RA, Dec (deg, catalog): 336.235083, 56.405139
- Position (J2000, star page): 22h 24m 56.42s, +56° 24′ 18.5″
- Gaia DR3 source: 2007554713011699072
- Gaia G, BP-RP: 12.325, 0.549
- Parallax (mas), RUWE: 0.386 ± 0.012; RUWE 0.92
- Tmag (TIC v8.2): 12.090 ± 0.050
- V (catalog): 12.43
- Spectral type: none published; Gaia ESP-HS class B (10860 K)
- TIC v8.2 Teff (K), radius (Rsun): 9664.0, 5.197
- Primary depth: 0.038 mag (3.4%)
- Secondary depth: no secondary adopted (phase 0.5 down about 0.4%)
- Eclipses counted: 32 dips
- TESS sectors: 16, 17, 56, 57, 77, 83, 84
- Pixel / host check: Centroid moves by 0.006 pixel.
- Neighbors and blending: G = 16.5 star 11 arcsec away has about 2% of the light.
- Gaia RV, NSS, distance notes: Gaia RV −35.17 ± 10.90 km/s (23 transits); RV-variable by the Gaia criterion (amplitude 191 km/s); no NSS solution. TIC radius 5.2 Rsun (page).
- Spectroscopy: No ground spectrum found.
- Eclipse timing: Revised 21 Nov 2026: 32 dips scatter by 4.4 min rms.
- Alias or period notes: Rounded dip. Not a planet: a 3.4% eclipse of this large star implies a stellar companion.
- Out-of-eclipse residual signals: 2.2973 d, 2.48 ppt signal is half the period: ellipsoidal modulation.
- VSX: Not filed. Nearest VSX star 76 arcsec away.
- Catalog cross-matches: SIMBAD: no object within 10 arcsec. Not in the Villanova TESS EB catalog; nearest cataloged EB 2114 arcsec (TIC 415165528).
- Ground observing: Dip 0.04 mag and rounded; start about two hours before and keep going two hours after.
- Status on site: Not filed; candidate
- Research note date: 2026-11-05
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-428180639/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC428180639_research_note.pdf

## TIC 431027162

EA candidate with two equal minima, P = 2.0802532 d, 1.68%. Host uncertain: neighbor 8.7 arcsec away.

- Aliases: Gaia DR3 2001273207393243776; UCAC4 713-097947
- Catalog type: EA candidate, host uncertain at TESS resolution
- Ephemeris (catalog): T0 (BJD_TDB) 2460260.12654; period 2.0802532 d ± 0.0000099 d; secondary phase 0.4990
- RA, Dec (deg, catalog): 334.435875, 52.420778
- Position (J2000, star page): 22h 17m 44.61s, +52° 25′ 14.8″
- Gaia DR3 source: 2001273207393243776
- Gaia G, BP-RP: 12.788, 0.840
- Parallax (mas), RUWE: 1.055 ± 0.011; RUWE 0.98
- Tmag (TIC v8.2): 12.351 ± 0.009
- V (catalog): 12.98
- Spectral type: none published; Gaia ESP-HS class F
- TIC v8.2 Teff (K), radius (Rsun): 6189.0, 2.312
- TIC v8.2 contamination ratio: 0.3475
- Primary depth: 0.018 mag (1.68%)
- Secondary depth: 0.018 mag (1.65%) at phase 0.499
- Primary duration: about 6.8 h first to last contact; about 2.6 h at half depth
- Eclipses counted: 6 sector times
- TESS sectors: 16, 17, 56, 57, 83, 84
- Pixel / host check: Ambiguous. Difference-image centroid 5.5, 13.1, and 3.0 arcsec from the target in sectors 17, 57, and 84 (S/N −0.6, 36, 18). Eclipse-depth maps peak within about 0.3 pixel of the target; the G = 15.61 source 8.7 arcsec away is not excluded.
- Neighbors and blending: Gaia DR3 2001273104314028032 (G = 15.61), 8.7 arcsec away, same TESS pixel; a 24% eclipse of it would make the same dip.
- Gaia RV, NSS, distance notes: Gaia RV −28.83 ± 3.05 km/s (24 transits), no variability statistics published; no NSS solution.
- Spectroscopy: No LAMOST spectrum within 3 arcsec.
- Eclipse timing: 6 sector times scatter by 11.9 min rms (range 29.1 min); year means −21.4 (2019), +7.2 (2022), −2.3 min (2024). Allow ±30 min on predictions.
- Alias or period notes: Two nearly equal minima half a cycle apart; a 1.0401 d period with one eclipse per orbit cannot be excluded. Secondary fold S/N 80 (research note).
- Out-of-eclipse residual signals: 2.4347 d and 0.1741 d signals belong to a G = 12.87 star 46 arcsec away; 0.5201 d is P/4 leakage.
- VSX: Not filed. Nearest VSX object ZTF J221735.23+522436.8, 94 arcsec away.
- Catalog cross-matches: SIMBAD: no object within 10 arcsec. Not in the Villanova TESS EB catalog; nearest cataloged EB 2805 arcsec (TIC 430530755).
- Ground observing: Both minima about 0.018 mag, about 6.8 h. Allow about ±30 min.
- Status on site: Not filed; not checked from the ground
- Research note date: 2026-11-20
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-431027162/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC431027162_research_note.pdf

## TIC 431033666

Flat-bottomed eclipses every 68.12269 d, blended light to about half; host not assigned between this star and BD+53 2845, 6 arcsec away.

- Aliases: Gaia DR3 2004767798943260288, 6 arcsec from BD+53 2845 (TIC 431033672)
- Catalog type: EA, flat-bottomed primary
- Ephemeris (catalog): T0 (BJD_TDB) 2458752.337; period 68.12269 d
- RA, Dec (deg, catalog): 334.768792, 53.810194
- Position (J2000, star page): 22h 19m 04.51s, +53° 48′ 36.7″
- Gaia DR3 source: 2004767798943260288
- Gaia G, BP-RP: 11.044, 0.438
- Parallax (mas), RUWE: 2.082 ± 0.016; RUWE 0.87
- Tmag (TIC v8.2): 10.820 ± 0.006
- V (catalog): 11.10
- Spectral type: none published for this star; literature B8 belongs to BD+53 2845, 6.0 arcsec away
- TIC v8.2 Teff (K), radius (Rsun): 7686.0, 1.660
- TIC v8.2 contamination ratio: 2.6033
- Primary depth: blended TESS light falls to about half
- Primary duration: about 2% below normal for about 10.4 h; below 60% for about 3.8 h
- Eclipses counted: 3 flat-bottomed eclipses
- TESS sectors: 16, 56, 84 (sectors with the three eclipses)
- Pixel / host check: TESS does not assign the eclipse. The centroid does not move.
- Neighbors and blending: BD+53 2845 = TIC 431033672, V = 9.84, B8, 6 arcsec away; its extraction drops about 19% at the same three times.
- Gaia RV, NSS, distance notes: Gaia RV −18.70 ± 3.28 km/s (20 transits), not RV-variable by the Gaia criterion; no NSS solution. GSP-Phot distance 494 pc.
- Spectroscopy: No ground spectrum found.
- Eclipse timing: Middle good to about 20 min.
- Alias or period notes: Half-period and one-third-period aliases do not eclipse.
- Out-of-eclipse residual signals: No out-of-eclipse signal survived the cuts.
- VSX: VSX draft saved 15 Oct 2026, not public; it says TESS does not assign the eclipse.
- Catalog cross-matches: SIMBAD type *, 3 references. Not in the Villanova TESS EB catalog; nearest cataloged EB 2443 arcsec (TIC 430808126).
- Ground observing: Separate apertures on the two stars, a third comparison star, scale near one arcsecond per pixel.
- Status on site: VSX draft saved 2026-10-15, not public
- Research note date: 2026-10-10
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-431033666/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC431033666_research_note.pdf

## TIC 467474053

EA candidate, P = 3.316988 d, primary about 0.19 mag, secondary about 3.2% at phase 0.5. Gaia DR3 SB1 orbit matches the eclipses.

- Aliases: TYC 3982-755-1; Gaia DR3 2001807428293570816
- Catalog type: EA candidate, primary and secondary
- Ephemeris (catalog): T0 (BJD_TDB) 2458741.12066; period 3.316988 d; secondary phase 0.5000
- RA, Dec (deg, catalog): 336.539958, 53.648417
- Position (J2000, star page): 22h 26m 09.59s, +53° 38′ 54.3″
- Gaia DR3 source: 2001807428293570816
- Gaia G, BP-RP: 11.993, 0.641
- Parallax (mas), RUWE: 1.382 ± 0.009; RUWE 0.81
- Tmag (TIC v8.2): 11.663 ± 0.008
- V (catalog): 12.06
- Spectral type: B8: (literature); SIMBAD SB*, B8:; Gaia GSP-Phot 7602 K
- TIC v8.2 Teff (K), radius (Rsun): 6784.0, 1.992
- TIC v8.2 contamination ratio: 0.2857
- Primary depth: about 0.19 mag (down to 84% of the light)
- Secondary depth: about 3.2% at phase 0.5
- Primary duration: about 4 h
- Eclipses counted: 41 primary minima
- TESS sectors: 16, 17, 56, 57, 83, 84
- Pixel / host check: Centroid shift is inside the scatter (VSX note on page). Research note: QLP centroid shifts during primary eclipse are 5 to 17 millipixels (0.11 to 0.36 arcsec), direction changing from sector to sector.
- Neighbors and blending: Neighbors inside an arcminute are V = 14.5 or fainter; TIC 467473916, 114 arcsec away, stays at full light.
- Gaia RV, NSS, distance notes: Gaia DR3 SB1: P = 3.31718 ± 0.00019 d, e = 0.023 ± 0.026, K1 = 62.91 ± 2.18 km/s, systemic velocity −9.01 ± 1.46 km/s; agrees with the TESS period to 1.00 Gaia sigma. RV-variable. GSP-Phot distance 725 pc.
- Spectroscopy: No ground spectrum found.
- Eclipse timing: Times scatter by 4.6 min rms; largest residual 18 min; no timing variation claimed.
- Out-of-eclipse residual signals: 1.6591 d, 2.25 ppt signal is half the orbital period: ellipsoidal modulation.
- VSX: Not filed; waits while TIC 330739083 is in review.
- Catalog cross-matches: SIMBAD TYC 3982-755-1, type SB*, 5 references. Not in the Villanova TESS EB catalog; nearest cataloged EB 1005 arcsec (TIC 197755658).
- Ground observing: Primary 0.19 mag, about 4 h; secondary about 0.03 mag halfway between.
- Status on site: Not filed; not checked from the ground
- Research note date: 2026-10-27
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-467474053/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC467474053_research_note.pdf

## TIC 467546768

EA, P = 5.204252 d, primary 0.052 mag, secondary 0.042 mag at phase 0.502. Neighbor 13 arcsec away could still match a partial eclipse.

- Aliases: TYC 3983-1343-1; Gaia DR3 2001557293708235264
- Catalog type: EA
- Ephemeris (catalog): T0 (BJD_TDB) 2458739.6738; period 5.204252 d; secondary phase 0.5020
- RA, Dec (deg, catalog): 337.37275, 53.225083
- Position (J2000, star page): 22h 29m 29.46s, +53° 13′ 30.3″
- Gaia DR3 source: 2001557293708235264
- Gaia G, BP-RP: 11.634, 1.359
- Parallax (mas), RUWE: 0.673 ± 0.013; RUWE 0.87
- Tmag (TIC v8.2): 10.939 ± 0.008
- V (catalog): 12.27
- Spectral type: none published; Gaia GSP-Phot 4432 K, ESP-HS class K
- TIC v8.2 Teff (K), radius (Rsun): 4947.0, 10.711
- Primary depth: 0.052 mag (4.7% of aperture light)
- Secondary depth: 0.042 mag at phase 0.502
- Primary duration: 2.6 h below 98% of normal light; 2.0 h below half that depth (sector 77)
- Eclipses counted: 36 primary minima
- TESS sectors: 16, 17, 56, 57, 76, 77, 83, 84
- Pixel / host check: Centroid moves by 0.019 pixel, which does not decide the host.
- Neighbors and blending: Gaia DR3 2001557293708234752, G = 13.45, 13 arcsec away, inside one TESS pixel, about one sixth of the combined light; a partial eclipse of it could match a 4.7% dip.
- Gaia RV, NSS, distance notes: About 1480 pc (page). Gaia RV −14.95 ± 0.41 km/s (23 transits), not RV-variable; no NSS solution. Giant-like Gaia parameters (GSP-Phot radius 11.57 Rsun); TIC radius 10.71 Rsun.
- Spectroscopy: No ground spectrum found.
- Eclipse timing: Times scatter by 7.9 min rms; largest residual 16 min; no timing variation claimed.
- Alias or period notes: First fit at 2.602 d; minima alternate in depth, so the period is twice that.
- Out-of-eclipse residual signals: No out-of-eclipse signal survived the cuts.
- VSX: Not filed. Nearest VSX star ZTF J222923.36+531215.0, 93 arcsec away.
- Catalog cross-matches: SIMBAD TYC 3983-1343-1, type *, 1 reference. Not in the Villanova TESS EB catalog; nearest cataloged EB 1826 arcsec (TIC 197755658).
- Ground observing: Primary 0.05 mag, about 2.6 h below 98%; secondary 0.04 mag follows 2.62 d later. Keep the G = 13.45 star out of the aperture.
- Status on site: Not filed; not checked from the ground
- Research note date: 2026-11-10
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-467546768/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC467546768_research_note.pdf

## TIC 470019013

EA, P = 12.96069 d, depth changing from 0.44 mag in 2019 to 0.044 mag in 2024; secondary at phase 0.503.

- Aliases: TYC 3969-494-1; Gaia DR3 2005522201357433472
- Catalog type: EA, depth changing
- Ephemeris (catalog): T0 (BJD_TDB) 2458745.38795; period 12.96069 d; secondary phase 0.5030
- RA, Dec (deg, catalog): 331.092583, 53.999917
- Position (J2000, star page): 22h 04m 22.22s, +53° 59′ 59.7″
- Gaia DR3 source: 2005522201357433472
- Gaia G, BP-RP: 10.617, 0.549
- Parallax (mas), RUWE: 1.685 ± 0.022; RUWE 1.39
- Tmag (TIC v8.2): 10.336 ± 0.017
- V (catalog): 10.72
- Spectral type: none published; Gaia GSP-Phot 7944 K, ESP-HS class A
- TIC v8.2 Teff (K), radius (Rsun): 7597.0, 2.808
- TIC v8.2 contamination ratio: 0.0895
- Primary depth: 0.44 mag in 2019 (sector 16) to 0.044 mag in 2024 (sectors 83 and 84)
- Secondary depth: secondary fades the same way, from 0.802 to 0.977 of the sector median
- Primary duration: 6.3 h under 98% and 4.1 h under half depth (sector 56)
- Eclipses counted: 16 primary minima; 12 secondaries timed
- TESS sectors: 16, 17, 56, 57, 76, 77, 83, 84
- Pixel / host check: Centroid shifts by 0.014 pixel, and by 0.046 pixel in sector 16.
- Neighbors and blending: Nearest Gaia star G = 15.80 at 4.6 arcsec, about 5.2 mag fainter; cannot supply either depth. Contamination ratio 0.090.
- Gaia RV, NSS, distance notes: About 590 pc (page). No Gaia RV; no NSS solution.
- Spectroscopy: No ground spectrum found.
- Eclipse timing: Times scatter by 13 min rms; largest residual 32 min. Common primary/secondary timing shifts in 2024: candidate timing variation, not a detected third body.
- Alias or period notes: Secondary 6.522 d after primary, phase 0.503.
- Out-of-eclipse residual signals: No out-of-eclipse signal survived the cuts.
- VSX: Not filed. Nearest VSX star ZTF J220428.80+540114.8, 95 arcsec away.
- Catalog cross-matches: SIMBAD TYC 3969-494-1, type *, 0 references. Not in the Villanova TESS EB catalog; nearest cataloged EB 3290 arcsec (TIC 324596129).
- Ground observing: A ground night should not expect the 2019 depth.
- Status on site: Not filed; not checked from the ground
- Research note date: 2026-11-10
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-470019013/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC470019013_research_note.pdf

## TIC 64079704

Candidate, period unsettled (5.373966 or 10.74793 d), about 22% deep, about 5 h long.

- Aliases: Gaia DR3 2006670400733005696; UCAC4 728-090177
- Catalog type: Candidate, period unsettled (5.37397 or 10.74793 d)
- Ephemeris (catalog): T0 (BJD_TDB) 2458742.88248; period 5.373966 d ± 0.000004 d
- RA, Dec (deg, catalog): 337.7605, 55.529694
- Position (J2000, star page): 22h 31m 02.52s, +55° 31′ 46.9″
- Gaia DR3 source: 2006670400733005696
- Gaia G, BP-RP: 13.071, 0.772
- Parallax (mas), RUWE: 0.371 ± 0.011; RUWE 0.96
- Tmag (TIC v8.2): 12.690 ± 0.011
- V (catalog): 13.21
- Spectral type: LAMOST A2; Gaia ESP-HS class A (9517 K)
- TIC v8.2 Teff (K), radius (Rsun): 7682.0, 4.428
- TIC v8.2 contamination ratio: 0.2146
- Primary depth: about 22% (0.27 mag)
- Secondary depth: phase 0.5 flat to within 0.05%; 0.7% dip at phase 0.456 not confirmed
- Primary duration: about 5.0 h under 98%; about 2.9 h under half that depth
- Eclipses counted: 25 eclipses
- TESS sectors: 16, 17, 57, 76, 77, 83, 84
- Pixel / host check: Dip on this star: difference-image centroid 1.8 arcsec (sector 57) and 4.0 arcsec (sector 83) from the target; simple centroid, not a full pixel model.
- Neighbors and blending: Contamination ratio 0.215 (page).
- Gaia RV, NSS, distance notes: About 2.7 kpc (page). No Gaia RV; no NSS solution.
- Spectroscopy: LAMOST LRS obsid 260914131 (2014-11-05), A2, Teff 8764 ± 23 K, S/N g = 73.3.
- Eclipse timing: Times scatter by 4.0 min rms; largest residual 8.4 min. Sector 57 eclipses come 7 to 8 min early; follow-up suggested.
- Alias or period notes: P = 5.373966 d, or 10.74793 d if the stars are nearly equal. Odd and even cycles same depth (0.777 and 0.775).
- Out-of-eclipse residual signals: 0.5267 d signal belongs to a G = 14.28 star 119 arcsec away.
- VSX: Not filed. No VSX, SIMBAD, Gaia, ZTF, ATLAS, or TESS EB catalog entry within 60 arcsec.
- Catalog cross-matches: SIMBAD: no object within 10 arcsec. Not in the Villanova TESS EB catalog; nearest cataloged EB 3248 arcsec (TIC 63972389).
- Ground observing: Both periods put an eclipse at every listed time.
- Status on site: Not filed; not checked from the ground
- Research note date: 2026-11-18
- Star page: https://seansastronomyshop.com/tess-eclipses/tic-64079704/
- Research note: https://seansastronomyshop.com/wp-content/uploads/tess-lac345/TIC64079704_research_note.pdf
