# Testing recovery of the Kwon dark galaxy sample

Wentao Li (@VictorLiwentao), with AI assistance from GPT-Astra 6.3.

## Reproduction

Run from this directory with Python 3.12. Tested with numpy 2.3.5, pandas 2.2.3, scipy 1.17.0, requests 2.34.2, matplotlib 3.10.8 and Pillow 13.0.0.

```sh
python3 audit.py
```

The offline replay reads `audit_sample.csv`, checks pair balance and regenerates `counts.csv` and the figure. For a full reconstruction in a fresh copy, run the commands below. The first command downloads public data and replaces the derived sample and input manifest. Live services can fail, time out or change the order of rows. A retrieval error stops the run.

```sh
python3 build.py survey_cache
python3 verify.py survey_cache
python3 audit.py
```

`sources.csv` lists URLs and hashes. VizieR includes a dynamic request timestamp. For comparisons, check data rows and derived values. Validation uses an independent haversine implementation on the original tables. The public claim concerns detection lists. No raw FAST or Arecibo spectra were available to this analysis.

## Sample and position test

Match the 344 [Kwon et al. (2025) Table 1 rows](https://doi.org/10.26093/cds/vizier/bb-8q-16) by AGC identifier. These are precisely the ALFALFA code 1 sources without a listed optical position. Q=0 gives 142 dark galaxy candidates. Other Q values represent sources filtered out of their candidate set. Q=1 includes 83 likely tidal clouds, of which 81 have a reciprocal radio match. Q=2 includes 13 sources with optical counterparts identified later, all 13 matched. These are internal positive controls with different selection functions.

The radio association uses all 31,502 ALFALFA and 156,411 FASHI DR2 positions. It requires angular separation ≤180 arcsec and absolute difference in heliocentric optical velocity ≤100 km/s. Each source must be the other's nearest angular neighbor after the cuts. Pairing is independent of the authors' crossmatch table. The full run recovers the parent counts of 28,438 associations and 9,079 ties. In the Kwon Q=0 sample, DR2 Table 3 selects exactly the same 56 AGC–FASHI ID pairs. It selects the same 119 control AGCs with one different FASHI ID for AGC 203324. Exact ties mean both published radio coordinates agree to all five decimals in degrees. Excluding the 13 exact candidate and 33 exact control matches leaves 43 and 86 matches with distinct positions. Counting distinct positions alone would penalize a source for survey metadata conventions. We keep all matches in the headline count.

Using the looser 3 arcmin, 300 km/s gate without reciprocity reproduces the [Monaci et al.](https://arxiv.org/abs/2609.39152) total of 13 candidate associations in the 41,741-source first release. AGC 322753 matches in both releases. The same radius and velocity cut in DR2 gives 57 candidate AGCs with just 56 distinct FAST IDs. AGC 323114 and 323115 both select FASHI 20260169991 at 37.25 and 159.05 arcsec. Only AGC 323114 is reciprocal. The 13 DR1 associations and the 13 identical DR2 positions are different selections. DR1 and DR2 share FAST observations.

## Design and limitations

`plan.md` records our decisions after the initial Q=0 count and before calculating matched controls or checking DESI spectra. This is an exploratory analysis. The one-to-one assignment minimizes the sum of five squared terms using all 25,089 eligible optically identified, code 1 ALFALFA entries with positive flux, signal-to-noise and width. We use angular distance divided by 5 degrees, velocity difference divided by 1,500 km/s, and log ratios of signal-to-noise, W50 and integrated flux divided by log(1.2), log(1.4) and log(1.4). The tighter subset requires every absolute term ≤1. The primary candidate and control medians are respectively 7.3 and 7.4 in signal-to-noise, 56 and 64.5 km/s in W50, and 0.68 and 0.695 Jy km/s in flux. Median separation within control pairs is 3.06 degrees and median absolute velocity difference is 401 km/s.

Eight 15-arcmin offsets per source with directions 45 degrees apart return 8/1,136 candidate and 12/1,136 control matches under the primary gate before reciprocity. The conditional two-sided binomial calculation assumes independent exchangeable pair labels. Neither assumption is guaranteed. For the interval, group pairs by the candidate's right ascension into fixed 15-degree bins starting at zero. Draw 17 occupied bins with replacement 20,000 times, keep pairs together and compute the control minus candidate fraction in each draw. The 95% percentile interval describes spatial sensitivity only. Dropping one bin at a time gives a 42.1–47.8 percentage point gap. These checks cannot account for all selection differences.

Further exploratory checks include excluding pairs with either source in the 22–23 hour right ascension strip described by [Zhang et al.](https://arxiv.org/abs/2606.31539), varying local density and velocity gates, dropping exact ties, matching a new control sample without qualifying optical spectra, and splitting by signal-to-noise. Local catalog density and neighboring noise provide only rough proxies for exposure at a specific frequency and position. In particular, imposing ±6 arcmin in each *coordinate* and ±100 km/s without reciprocity gives 66/142 vs 123/142. Blends can enter this wide box. The recovered fraction is conditional on sky coverage, line selection and optical guidance. The [FASHI paper](https://doi.org/10.1007/s11433-026-3072-1) already discusses missing ALFALFA sources in section 5.2 and reports no method flag separating optically guided detections from blind detections.

## Spectroscopic check

We independently queried 410,355 primary DESI DR1 galaxy redshifts at 0 ≤ z < 0.07 with ZWARN=0, Δχ² >40 and declination from −16 to 68 degrees, in three parts with row-count checks. We also used 499,038 SDSS DR18 galaxy redshifts with zWarning=0 from −0.015 to 0.12. No Q=0 source passed either the primary optical test (90 arcsec, |cz−Vhel| ≤100 km/s) or the wider one (180 arcsec, 300 km/s). The strict search finds 37 DESI and 47 SDSS control fields with overlap. The wider gate finds at least one spectrum for 73 distinct controls. Both surveys also enter aspects of FASHI source selection. Applying the wide veto before matching controls leaves a pool of 6,759. Repeating the assignment gives 116 matches out of 142, versus the same 56 candidates. A source can have a listed optical position while lacking a spectrum in these selections. The tests do not measure completeness for diffuse starlight.

## Field checks and attribution

The five `VETTED_STARLESS_HALO` identifiers come from [the Skydex ALFALFA study by SinatrasC with Paradigma Discovery Well](https://skydex.org/alfalfa-lsdr10-hi-udgs-and-dark-halos). Only AGC 219134 has a DR2 match even with the wide coordinate box. FASHI 20260103623 shares the position but differs in velocity by 25.81 km/s and in W50 (186.53 vs 298 km/s). AGCs 198513, 208312, 219809 and 228065 lack that match. No statement about the validity of the optical surface brightness limits follows.

[Joshua Wolk's interferometric study](https://skydex.org/hi-dark-apertif-fashi-wallaby-census) reports Apertif detections of AGCs 311353 and 311323 at offsets of 26.5 and 14.3 arcsec. Only the latter has a DR2 catalog association in our search. These are literature checks. Attempts to retrieve the underlying two Apertif cubes failed with HTTP 503. Neither provides a new measurement here. This contrast illustrates why no one should treat an absent DR2 entry as a refutation.

Prior-work checks included the Skydex index, arXiv, OpenAlex, Kwon et al., Monaci et al. and Zhang et al. We did not identify this matched comparison in the sources reviewed. No priority claim is made.

## Derived table guide

Each of the 486 rows contains the ALFALFA quantities and AGC identifier. Coordinates are in degrees, velocity and widths in km/s, integrated flux in Jy km/s. Q=−1 denotes a control and `pair` is the candidate AGC identifier. `maxdiff` is the largest absolute matching term. `fid`, `sep` (arcsec), `dv` (FAST minus ALFALFA), `DR2_ra`, `DR2_dec` and `f_*` describe the reciprocal FAST match. `f_S_bf` uses mJy km/s. `t3` holds the published DR2 Table 3 ID. DR1 and DR2 relaxed columns give nearest matches in the wide velocity gate. `local` counts FASHI sources from 6 to 30 arcmin, `near_rms` is their median noise per beam in mJy, and `local_v` counts sources from 6 to 60 arcmin and within 500 km/s. `box6` is the wide coordinate test, `any3` and `any6` use circular windows of 3 and 6 arcmin within 100 km/s. Shift flags give control directions. Optical columns provide the closest spectrum within the wide gate and a separate identifier for the strict gate. `other_*` fields give the rematched control without a qualifying spectrum. Empty entries mean no match in the specified catalog selection or a non-applicable column.
