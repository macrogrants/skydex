## Evidence

{{LEAD}}

**What was searched.** Roman program 1018 observed one field of the Large Magellanic Cloud in F146 on two dates: {{n_exp_A}} exposures over {{span_h_A}} h on 2026-11-17 and {{n_exp_B}} over {{span_h_B}} h on 2026-11-29/30, one exposure every 2 minutes, with the pointing stepped by 1 to 4 pixels between exposures. From the per-exposure catalogues of the release, {{n_stars_A}} stars on the first date and {{n_stars_B}} on the second pass the quality cuts (F146 between 15.5 and 25, not at a detector edge, not saturated, not dominated by a neighbour, enough valid exposures) on all 18 detectors: {{star_hours_raw_million}} million star-hours, or {{star_years_raw}} star-years, before efficiency. The median searched star has F146 {{mag_p50_B}} and a single-exposure scatter of {{sig_p50_B}} percent. The light-curve tables were built by the first short-event search of this field (entry `roman-j052226-692032-hour-long-brightening`) and are reused unchanged; the search, the controls and the efficiency are new.

**What counts as an event.** The selection is the one frozen for the M13 search (entry `roman-m13-short-brightening-event-null`), with no threshold changed: a brightening that rises and falls symmetrically and is fitted by a point-lens curve, trigger significance of at least 8, an improvement in chi-square of at least 80 over a constant, a resolved run of points, a flat baseline before and after, an acceptable in-event fit, no flare-like asymmetry, the same bump in a second flux measure of the catalogue, and no cluster of simultaneous events on the detector. Only the detrending was chosen for this field, on one detector with the real sample switched off. The rules were frozen at {{frozen_utc}}, together with the vetting tests applied to whatever survived and with one positive control named in advance: the published hour-long brightening of the entry above.

**Result.**

{{TABLE_CUTFLOW}}

"Inverted" is the same data with the sign of the flux changes flipped, so its survivors are symmetric dimmings in the real light curves. Eclipses are the obvious source; that is an inference, and the dimmings were not classified one by one. "Scrambled" is the real data with the time order shuffled.

{{RESULT_TEXT}}

{{TABLE_SURVIVORS}}

{{VETTING_TEXT}}

**Efficiency, at catalogue level.** Point-lens events were added to the catalogue fluxes of real light curves (impact parameter uniform between 0 and 1, all magnitudes) and passed through the whole pipeline:

{{TABLE_EFF}}

**Efficiency, at image level.** Crowding is the main worry in this field: the catalogue splits blended light between neighbours, so a brightening put into catalogue fluxes may not behave like one that happens on the sky. For {{img_n_events}} events on stars inside strips of two detectors the same event was therefore also added to the calibrated pixels with an empirical point-spread function, measured with aperture and PSF-weighted estimators at the catalogue's own centroids, and run through the same selection; those that passed were then put through the pixel tests used on real survivors.

{{TABLE_IMG}}

{{IMG_TEXT}}

## Measured

{{MEASURED}}

## Inferred

What the search says about lenses is a model calculation, not a measurement. Assumptions are stated with their sources; the papers are listed in `LITERATURE.txt` and only those opened are cited.

- **A Milky Way dark halo made of compact objects of one mass.** Model S of Alcock et al. 2000 (local density 0.0079 solar masses per cubic parsec, core radius 5 kpc, isothermal velocities) gives an optical depth of 4.7 × 10⁻⁷ toward the LMC; the same integral computed here gives {{tau_check}}, and a mean Einstein-diameter crossing time of {{that_check}} days × √(M / solar mass) against about 130 in Alcock et al. 1998. Folding the event rate of that halo with the efficiency and exposure above:

{{TABLE_LENS}}

  "Finite-source cut" sets the efficiency to zero whenever the source star (1.5 solar radii assumed) is larger than the Einstein ring projected on it, which is the cautious choice: the OGLE high-cadence analysis finds that efficiency holds up to a source of about one Einstein radius and falls beyond two to three (Mróz et al. 2024, ApJL 976, L19).
{{LENS_TEXT}}
- **Known stellar lenses** (stars of the Milky Way disc and of the LMC itself). OGLE measures an event rate of (0.74 ± 0.25) × 10⁻⁷ per star per year toward the LMC from 20 years of data (Mróz et al. 2024, ApJS 273, 4). Over {{star_years_raw}} star-years that is {{stellar_expected}} events even at perfect efficiency, and those events last tens to hundreds of days, not hours. Self-lensing by LMC stars and lensing by disc stars are therefore not expected to contribute a single event to this search.
- **A warning from the LMC.** An hour-long symmetric brightening of an LMC star found in high-cadence ground-based data and published as a lunar-mass lens candidate was later shown to have brightened at least three times: an ordinary variable star (Udalski and Mróz 2026). A single symmetric brightening of an LMC star in one filter is not by itself evidence of lensing, and nothing in this entry is claimed as a lens.

## Confidence

{{CONFIDENCE}}

**Blinding and what was known beforehand.** The cuts were frozen at {{frozen_utc}} (`{{frozen_file}}`). They are the M13 cuts, tuned on the M13 controls and injections; for this field only the detrending was chosen, on one detector with the real sample neither evaluated nor written. This field was not unseen, however: the first short-event search of the project had already published one event here and attached the list of the other light curves that passed its cuts, and that was known when these rules were written. The published event was named as the positive control before unblinding. Three things were changed after the freeze, none of them a selection threshold: the number of injections per set was reduced for 28 of the 36 sets to fit the shared machine; a test against latent images of saturated stars (V10) was added on a project-wide instruction after 8 sets had been unblinded and before anything was vetted; {{AMENDMENTS_EXTRA}}. All are dated in the history of `cuts.json`.

## Left out

{{LEFT_OUT}}

## Open questions

{{OPEN}}

## Reproduce

Code and tables are in `findings/code/{{ID}}/`; `run_all.sh` lists the steps in order. `03_search.py` runs the search, the controls and the injections for each detector and date; `04_select.py` applies the frozen cuts; `05_efficiency.py` makes the efficiency tables; `strip.py`, `imginj.py` and `06_imgeff.py` are the image-level injections; `07_vet.py` and `latent.py` are the pixel-level vetting; `08_crossmatch.py` and `08b_event_lists.py` the catalogue checks; `09_lens_expect.py` the expected events; `10_candidates.py` applies the vetting rules. The light-curve matrices (38 GB) are rebuilt from the public bucket by the scripts attached to the entry `roman-j052226-692032-hour-long-brightening` and are not attached here.

## Corrections

None.
