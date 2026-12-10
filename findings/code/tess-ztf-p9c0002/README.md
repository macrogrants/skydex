# P9c0002: supporting files

A candidate trans-Neptunian object found in NASA TESS full-frame images (sectors 20 and 47), followed in co-added
public ZTF r-band difference images from 2018 to 2025, and seen directly in one CFHT MegaCam exposure of 2017-12-26.
It is about r = 21.9, so no single ZTF exposure shows it; the ZTF numbers come from stacks.

| File | What it is |
|---|---|
| `p9c0002.py` | One script: N-body orbit fit, ephemeris, and a ZTF download-and-stack with controls |
| `cfht_measure.py` | CFHT frame: Gaia DR3 astrometric solution, source position and magnitude, count of sources without a Pan-STARRS1 counterpart |
| `astrometry.csv` | The CFHT single-exposure position and 27 ZTF stack positions (ICRS, topocentric) with errors, S/N, magnitudes and residuals |
| `ztf_season_stats.json` | Per-season stack S/N, odd/even split, per-exposure statistics and control results |

## Rebuild the numbers

```bash
pip install numpy scipy astropy rebound
python3 p9c0002.py fit astrometry.csv
python3 p9c0002.py eph 2026-12-11T06:00
python3 p9c0002.py stack 2020-11-20 2021-03-05
python3 cfht_measure.py
```

`stack` asks IRSA which ZTF r exposures cover the predicted track between the two dates, downloads a 100" cutout
of each science-minus-reference difference image, turns each into a matched-filter flux map, and co-adds the maps
along the orbit with inverse-variance weights. It prints:

- the S/N at the predicted position and the peak within 6";
- the same for odd and even exposures separately;
- the largest S/N elsewhere in the 61" map;
- a control in which every exposure is shifted by a random 9 to 20" before stacking (200 runs).

IRSA list queries take about 15 s each and sometimes fail. The script reports how many failed; a season with
fewer exposures gives a lower S/N.

## Columns of `astrometry.csv`

`jd_utc, date_utc` mid-exposure time (CFHT) or weighted mean time of the group of exposures (ZTF); `ra_deg, dec_deg`
measured position (for ZTF: the orbit's position at that time plus the measured sub-pixel offset of the stack peak);
`obs_code` 568 = Mauna Kea, I41 = Palomar; `sigma_arcsec` error used in the fit; `telescope`; `kind` single exposure
or stack; `snr`; `n_images`; `r_mag` (CFHT: calibrated with Gaia stars; ZTF: stack flux with each image's ZTF zero
point, not calibrated against field stars); `season`; `res_ra_arcsec, res_dec_arcsec` observed minus computed against
the fitted orbit.

The ZTF rows are not single-exposure measurements and are not in a form the Minor Planet Center accepts.

`cfht_measure.py` uses the final orbit, which includes the CFHT position, so it reports the source 0.04" from the
prediction. Against the orbit fitted to ZTF alone the offset is 0.18".

## Keys of `ztf_season_stats.json`

`snr` stack S/N at the peak; `dE, dN` peak offset from the prediction in arcsec; `snr_odd, snr_even` the two halves;
`mean_per, frac_pos` mean per-exposure S/N at the peak and the fraction of exposures where it is positive;
`ctl_mean_per, ctl_frac_pos, ctl_std_per` the same at four positions 15" away; `max_elsewhere` largest S/N more
than 8" from the peak; `scramble_max, scramble_median` largest and median peak S/N over the scrambled-offset runs.

## Not included

The TESS shift-and-stack search code and its stacks. The TESS detections are summarised in the finding page.
