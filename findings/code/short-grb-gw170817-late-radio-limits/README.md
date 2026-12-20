# ASKAP RACS and VLASS late-time radio limits at 28 short-GRB and GW170817 positions: verification bundle

Run `python3 -I verify.py` (Python 3, standard library only, no network). It recomputes `members.csv` from the two
input tables, checks every number quoted in the entry, and exits 0 only if all checks pass. `--write` rewrites
`members.csv`.

## Files
- `members.csv`: the product. One row per event (28), including the three events with no valid post-trigger epoch
  (status "no valid post-trigger epoch (pre-trigger images only)"). Columns: position, trigger time, epoch counts,
  dated post-trigger Δt range, the deepest post-trigger RACS limit (`ul3cons` = max(0, peak) + 3 × rms) with the
  epoch's peak and rms, band, frequency, Δt and image, the earliest dated post-trigger limit, the best limit per
  band, the deepest pre-trigger limit, maximum S/N, redshift, luminosity distance, L_ν and νL_ν limits, the deeper
  published late-time limit (if any) with its reference, and the VLASS columns (`vlass_status`, `vlass_ul90_mJy`,
  `vlass_epoch`, `vlass_dt_d`, `vlass_n_epochs`, `vlass_n_post`).
- `racs_epochs_independent.csv`: every independent RACS measurement (411 rows: one image per ASKAP observation at
  each position). `image` is the CASDA image or survey-mosaic name; `casda_imagecube_id` the CASDA image-cube id
  of the cutout; `obs_mjd` the observation date; `date_source` is `casda_obscore_sbid` (CASDA ObsCore t_min of the
  scheduling block), `casda_obscore_cutout`, `image_header` (DATE-OBS) or `none`. `validity` / `class`: epochs
  with `validity = valid` and a non-empty `class` are used (354); `NA_off_image` and `NA_error` rows are listed but
  not used, and two valid-flagged rows whose blank-sky calibration failed at the target pixel are dropped.
- `vlass_epochs.csv`: the 75 VLASS 3 GHz epochs at the 22 events inside the VLASS footprint: `vlass_epoch`, `obs_mjd`,
  `loc_err90_arcsec` (position radius) and `comp_ul90_3sig_ujy`, the 90%-completeness flux limit in microjansky
  (blank where 90% completeness is never reached, here GRB 230217A, radius 4.7″). The six events south of the survey
  have no VLASS epoch. The plain point-source 3σ value is deliberately not included.
- `racs_events.csv`: per-event inputs: position and its source, 90% error radius, trigger time, redshift and its
  reference, luminosity distance (Planck18, or the NGC 4993 distance for GW170817), and the deeper published
  late-time limit (instrument, frequency, last epoch, quoted value, value type).
- `searches.json`: the literature, ADS and Skydex checks, with what was not checked.

## Method
- Fixed-position measurement: the value of the pixel nearest the position, in mJy/beam; rms = 1.4826 × MAD in a
  20–60″ annulus; S/N = peak / rms; per-epoch 3σ upper limit = max(0, peak) + 3 × rms (point source), so a positive
  measurement raises the limit; the plain 3 × rms value is in `racs_epochs_independent.csv` (`ul3sig_mJy_beam`) only. The same measurement at 200 random
  blank positions per image gives the per-image blank-sky S/N distribution (`blank_snr_max`, `blank_snr_std`).
- Bands: RACS-low 887.5 and 943.5 MHz (`low`), RACS-mid 1367.5 MHz (`mid`), RACS-high 1655.5 MHz (`high`).
- Phase: Δt = obs_mjd − t0. Undated RACS-low DR1 mosaic cutouts are built from RACS-low epoch-1 data, so they are
  counted as post-trigger only when the trigger precedes the earliest dated RACS-low epoch among these measurements
  (MJD 58594.54); the other undated cutouts are not placed and not used for any limit.
- Deepest limit: the minimum max(0, peak) + 3 × rms over post-trigger epochs (first in file order on ties).
  Choosing by plain 3 × rms instead changes the deepest epoch for 7 events.
- VLASS (3 GHz): forced photometry at the same positions in VLASS Quick Look images. The quoted limit is
  `comp_ul90_3sig_ujy`: the true flux that is measured at ≥ max(3, S/N)σ in 90% of injection trials that include the
  position uncertainty (radius / 2.146 per axis), the beam sampling, a 10% flux-scale error and per-epoch astrometric
  scatter. It is the only VLASS limit we quote: a plain 3σ value applies only to a source exactly at the nominal
  position and is about 12 times too deep at X-ray positions. Per event the deepest post-trigger epoch (Δt > 0) is
  chosen; epochs with a blank limit are skipped; an event with no limit gets "—". VLASS1.1 epochs (assumed −10% flux
  bias, 0.75″ astrometric scatter) are not among the selected limits.
  GRB 231117A gets no VLASS limit: its afterglow lies about 3″ outside the XRT 90% circle (GCN 35083, 35163).
- L_ν = 4π d_L² F / (1+z) (rest frame at ν_obs(1+z), no k-correction); νL_ν = 4π d_L² ν_obs F.
- Published limits are context only. `ratio_racs_ul3cons_to_prior_3sig_equiv` divides the RACS limit by the published
  3σ limit, or by 3 × the published 1σ rms; the frequencies differ (1.3, 3, 5.5 or 6 GHz).

## Caveats
- RACS is noise-calibrated only: there is no positive detection control and no flux injection, so the limits are
  statistical (peak + 3 × rms) values. They do not include the ~10% flux-scale uncertainty or nearest-pixel sampling losses.
- The DR1 mosaics reuse RACS-low epoch-1 data but are treated as separate epochs; none sets a deepest limit or a
  maximum S/N.
- Redshifts for GRB 170428A, GRB 210919A and GRB 250322A are candidate- or likely-host redshifts.
- Relative to the internal table this bundle was cross-checked against, the "earliest post-trigger epoch" columns
  now include epochs dated from the image header (nine events had a header-dated earlier epoch that the internal
  table skipped), and the earliest-epoch L_ν is computed from the unrounded flux limit. All other overlapping
  columns agree exactly.
