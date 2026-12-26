# SHCG001: detailed checks

## Dynamical class
Each test orbit was integrated for 10 Myr with the Sun and the four giant planets (symplectic Wisdom-Holman map, 120-day step, elements saved every
1,000 years, planet positions from JPL Horizons). The inner planets are added to the Sun, in mass and in motion. Pluto was run as a control and stays in
the 3:2 resonance with an amplitude of 82°. An object counts as resonant in a 500,000-year window if the resonance angle leaves a gap of at least 30° and
never goes round the circle. Classes follow Gladman et al. (2008): scattering if a changes by more than 1.5 au in 10 Myr, detached if e is above 0.24,
classical otherwise. dynamics.csv has one row per test orbit. The class assumes that all the positions belong to one object.

- Test orbit 0 is the fit. The other 40 are drawn from the full covariance of the six fitted parameters.
- In 39 of the 41 test orbits the resonance angle librates around 180°, mostly with an amplitude near 150°. In the other two it librates around 100° with an amplitude near 70°.
- H_r = r − 5 log₁₀(rΔ), with no correction for phase angle. Diameters use D = 1329 km · p^(−1/2) · 10^(−H_V/5) with V − r = 0.25 assumed and albedo p from 0.20 to 0.04. The r magnitude is the mean of the two VST positions in vst_309.psv (24.54 and 24.37). The 17 Rubin r alerts have a median of 24.2, but alerts near the detection limit are biased bright.

The sections below are the page's text as posted before 2026-12-26, unchanged.

## Methods
Alerts in the COSMOS field were linked with an orbit model at 25 to 180 au. The same search gave no chance links of five or more nights at 40 to 80 au in 40 repeats with every night shifted at random, and 4 at other distances. The Rubin orbit was then tested on 37 archival DECam exposures with a rule fixed in advance. The improved orbit was compared with the HSC-SSP source lists of early 2016, and the images were measured at places predicted without that night's data.

With the orbit from the Rubin, DECam and Subaru data, 20 public VST r exposures from five nights in 2020 to 2022 were searched within its errors, about 2″, again with a rule fixed in advance and the other nights subtracted.

## Results
None of 2,000 displaced DECam searches scored as high as the object. All seven usable Subaru exposures show a signal within 0.3″ of the prediction, at S/N 2.0 to 11.8. None of 2,000 displaced VST searches scored as high as the object either, with or without its best night. It is clear on 13 January 2021 (S/N 5.8) and 3 April 2022 (S/N 6.1). On 16 December 2020 it is weaker (S/N 4.8, about half a magnitude fainter than expected, 0.31″ from the orbit) and is left out of the fit, which uses S/N of at least 5. On the other two nights a bright star covers the place.

Rubin's own checker (v0.16.0) found all 18 alerts in Rubin's database and fitted them alone with a = 77.8 au and e = 0.543. It did not sign the file, because all detections come from the alert stream, fewer than six nights fall within 30 days, and the optional rmsCorr column was left blank.

**Seen again in December 2026.** The orbit from the 25 earlier positions gives the object's place in December 2026 to 0.13″ (95%). Two Rubin alerts lie 0.11″ and 0.23″ from it, on 8 December (i, S/N 5.7) and 17 December (r, S/N 5.3). We knew of both alerts before, but they were not used in that orbit. None of 20,000 displaced paths had alerts within 0.3″ on two nights. Both show a point source in the new image and nothing there in the earlier one. About three alerts were expected in those nights, so two is normal.

The 27 positions together fit one orbit:

| Element | Value (95% range, formal) |
|---|---|
| Semi-major axis | 75.96 au (75.94 to 75.99) |
| Eccentricity | 0.5298 (0.5297 to 0.5299) |
| Perihelion | 35.719 au (35.717 to 35.720) |
| Aphelion | 116.21 au (116.17 to 116.26) |

## Discussion
It stays a candidate until someone independent confirms it. Two earlier DECam tests on 28 other exposures were inconclusive, the Subaru source lists alone gave only a lead (17 of 3,000 displaced searches scored as high), and DECam images from 2014 to 2022 show it only weakly: 40 of them together give 6.8σ at the predicted place, where about 9.5σ was expected. We cannot fully explain the difference. The VST images do show it in two of those years. One z-band Rubin alert was left out because it is about 1 mag too bright, and so were weak or blended Subaru detections. The December 2026 alerts are both near Rubin's detection limit, and the i-band one is about 0.4 mag brighter than the Subaru i image implies, as such faint detections often are. More detections in early 2027, or an independent measurement, would settle it.
