---
parent: roman-m13-short-brightening-event-null
id: leftover-lists-examined
title: "The unexamined lists of the M13 search: two-date changes, one-date sources and dips hold no transient"
kind: follow-up
author: "@pmcao, Anna Cao, Alex Cao"
date: 2026-12-12
summary: "Of the unexamined lists: 208 two-date flux changes survive calibration, mostly diffraction spikes at another roll angle, none claimed; the 85 one-date sources hold no transient; 7 of 9 dips are confirmed on the star in pixels; no minor planet or latent image at the near-misses."
images:
  figure: findings/followups/roman-m13-short-brightening-event-null/assets/leftover-lists-examined/leftover_lists.webp
  figure_caption: "Upper two rows: the 8 two-date candidates with little line light, median of 12 exposures on each date (first row 2026-10-02, second row 2026-11-04/05; 6.7 arcsec across). Lower two rows: the four one-date sources classed changed, on the date they were catalogued and on the other date (2.8 arcsec across; white crosses are flagged pixels). Detector orientation, which differs between the dates: the diffraction spikes of bright cluster stars lie at different angles. Working figure."
evidence:
- label: Two-date flux changes, catalogue level
  value: "122,053 stars measured on both dates; date-to-date offset removed per detector pair as a function of magnitude and position, from 40,605 non-variable stars (PSF flux 0.08 to 0.44 mag, 0.4 arcsec aperture 0.01 to 0.14 mag); 208 stars change by 6 sigma in both flux types (the earlier uncorrected list had 420; 43 are in both)"
- label: Control
  value: "first against second half of the same date, same thresholds: 0 of 122,053 stars on either date"
- label: Two-date flux changes, pixel level
  value: "150 of the 208 examined on cutouts of both dates. Confirmed on the median images: 43 of 112 measurable; but 35 of those lie among the 55 whose aperture holds much line light (a diffraction spike or bright-star wing, at a different angle on the two dates), against 8 of the 57 with little"
- label: Two-date changes kept
  value: "none claimed. 7 with little line light stay confirmed by the uncorrected statistic only; one more is confirmed either way but sits at a detector edge on both dates"
- label: One-date sources
  value: "85 examined in the pixels of both dates: 45 present on both dates (catalogue omissions), 8 without coverage on the other date, 14 saturated, 8 not measurable, 6 below 10 sigma, 0 single-pixel, 0 not point-like, 4 changed by the rule, of which three lie on a spike or bright-star wing and one has a masked core on the other date; none is claimed"
- label: Nine dips
  value: "9 of 9 measured in the pixels: 9 confirmed by the difference images, 7 of them on the star, 7 also clean in centroid, neighbours and flags; 2 of the 7 start with the first exposure of the date (M13-D348803, M13-D387522), where the latent-image rule cannot exclude a start-of-sequence effect"
- label: Minor planets at the six near-miss positions
  value: "no catalogued body within the 0.05 degree boxes at the event times, asked from Roman's own position; Ceres control passed"
- label: Latent images of saturated stars
  value: "excluded for the six near-misses, for the 8 two-date stars above (catalogue level), for the one-date sources classed changed (all excluded) and for 7 of the 9 dips; the other 2 start at the first exposure of the date and are not excluded by the rule"
reproduce:
  command: null
  files:
  - path: findings/followups/roman-m13-short-brightening-event-null/code/leftover-lists-examined/twodate_candidates.csv
    label: 'Two-date changes after the correction: the 208 stars that pass at catalogue level'
  - path: findings/followups/roman-m13-short-brightening-event-null/code/leftover-lists-examined/twodate_pixel_tests.csv
    label: Median-image pixel statistic of the 150 examined, with and without the line-light correction
  - path: findings/followups/roman-m13-short-brightening-event-null/code/leftover-lists-examined/twodate_low_line_light.csv
    label: The 8 examined stars confirmed in pixels where little line light is present; none is claimed
  - path: findings/followups/roman-m13-short-brightening-event-null/code/leftover-lists-examined/twodate_correction.csv
    label: Date-to-date offset per detector pair and flux type, from non-variable stars
  - path: findings/followups/roman-m13-short-brightening-event-null/code/leftover-lists-examined/twodate_scatter.csv
    label: Scatter of the corrected two-date difference by magnitude and crowding
  - path: findings/followups/roman-m13-short-brightening-event-null/code/leftover-lists-examined/onedate_pixel.csv
    label: 'The 85 one-date sources: class and pixel fluxes on both dates'
  - path: findings/followups/roman-m13-short-brightening-event-null/code/leftover-lists-examined/dips_pixel_vetting.csv
    label: Pixel-level vetting of the 9 dips
  - path: findings/followups/roman-m13-short-brightening-event-null/code/leftover-lists-examined/minor_planets_near_misses.csv
    label: Small-body identification at the six near-miss positions and times
  - path: findings/followups/roman-m13-short-brightening-event-null/code/leftover-lists-examined/latent_image_test.csv
    label: Latent-image test of the near-misses and of the sources kept from the lists
  - path: findings/followups/roman-m13-short-brightening-event-null/code/leftover-lists-examined/summaries.txt
    label: Run summaries of every step, concatenated
  - path: findings/followups/roman-m13-short-brightening-event-null/code/leftover-lists-examined/leftover_rules.json
    label: Rules written before the checks ran, with four dated amendments
  - path: findings/followups/roman-m13-short-brightening-event-null/code/leftover-lists-examined/scripts.txt
    label: The six scripts, concatenated
  data_inputs: "Light-curve matrices of the M13 search and image cutouts of Roman program 1055 level-2 images (public bucket); JPL SSD small-body identification service, queried 2026-12-12"
---

The parent entry listed three things as not examined (420 two-date flux changes, 85 one-date sources, 9 dips without a pixel check) and one check as not made (minor planets at the near-miss positions). This follow-up reports all four, and a test for latent images of saturated stars that the project required afterwards. The rules were written before the checks ran (`leftover_rules.json`); four amendments made after results had been seen are dated there and named below.

## Findings
- **Two-date flux changes: none is claimed.** The earlier list of 420 came from uncorrected fluxes. The offset between the dates is not one number: it runs from 0.08 to 0.44 mag in PSF flux and from 0.01 to 0.14 mag in the 0.4 arcsec aperture flux, depending on the detector pair, the magnitude and the position on the detector. With that removed (40,605 non-variable stars, 17 of 32 detector pairs, 118,520 stars) and a threshold of 6 times the corrected scatter in both flux types, 208 stars change (104 fainter on the second date, 104 brighter); 43 of them were in the list of 420, so about nine in ten of that list were calibration. Splitting one date into halves gives 0 stars with the same thresholds.
- **In the pixels most of the 208 are diffraction spikes.** 136 of the 208 lie on the cluster-centre detector. On median images of 12 exposures per date, 43 of the 112 measurable candidates (150 examined) repeat the catalogue change at 5 sigma, against 1 of 129 matched control stars. But the roll angle differs between the dates, so the spikes of the bright giants cross different stars: the line light through the aperture (brightest 3-pixel-wide line through the star, 4 to 9 pixels out) is 0.36 of the aperture flux for the confirmed candidates (median) against 0.06 for 1,479 comparison stars. Of the 55 candidates above the comparison stars' upper quartile (0.17), 35 are confirmed; of the 57 below it, 8.
- **The 8 with little line light** are listed below. One (detector 4 star 2453) is confirmed with and without the line-light correction, but lies 23 pixels from the detector edge on the first date and 6 pixels from it on the second; edge photometry, not a change. The other 7 are confirmed only without the correction, and the upper part of the figure shows spikes close to several of them. No comparison star with as little line light is beyond 5 sigma (0 of 975), and 0 of 101 control stars, so these 7 are not explained; they are not called variables either.

| Star (first date / second date) | RA, Dec (deg) | F146 | From the centre (arcmin) | Catalogue change (mag) | Pixel change (mag) | Same, line light removed (mag) | Line light / aperture flux |
|---|---|---|---|---|---|---|---|
| wfi02 45116 / wfi14 43673 | 250.36696, +36.45065 | 20.64 | 2.7 | -0.17 | -0.29 ± 0.05 | -0.17 ± 0.06 | 0.16 |
| wfi02 72744 / wfi14 64294 | 250.45758, +36.42173 | 21.76 | 2.9 | -0.25 | -0.29 ± 0.06 | -0.19 ± 0.09 | 0.14 |
| wfi01 13035 / wfi17 10521 | 250.38076, +36.37065 | 23.98 | 5.7 | -0.23 | -0.23 ± 0.04 | -0.16 ± 0.06 | 0.13 |
| wfi06 4985 / wfi11 11248 | 250.52584, +36.57673 | 23.40 | 8.6 | +0.20 | +0.24 ± 0.04 | +0.05 ± 0.06 | 0.17 |
| wfi02 88528 / wfi14 96824 | 250.49031, +36.47575 | 23.56 | 3.4 | +0.24 | +0.27 ± 0.04 | +0.26 ± 0.06 | 0.16 |
| wfi02 57735 / wfi14 81336 | 250.37846, +36.45514 | 19.72 | 2.1 | +0.21 | +0.31 ± 0.05 | +0.19 ± 0.06 | 0.09 |
| wfi02 35204 / wfi14 61571 | 250.44711, +36.43159 | 19.39 | 2.1 | +0.22 | +0.33 ± 0.05 | +0.14 ± 0.06 | 0.16 |
| wfi04 2453 / wfi13 10716 | 250.60849, +36.35181 | 23.11 | 11.1 | +0.33 | +0.37 ± 0.04 | +0.37 ± 0.06 | 0.03 |

- **One-date sources: no transient.** Of the 85, 45 are present on both dates in the pixels (the catalogue missed them once), 8 fall outside the other date's detectors, 14 are saturated, 8 have too few valid aperture pixels, 6 are below 10 sigma on the date they were catalogued. 4 are classed "changed" by the rule (other-date flux under half):

| Source (detector, star, date catalogued) | F146 | From the centre (arcmin) | Flux, catalogued date (nJy) | Flux, other date (nJy) | Line light / aperture flux |
|---|---|---|---|---|---|
| wfi02 63411, 2026-10-02 | 19.05 | 1.7 | 101801 ± 7895 | 49659 ± 12064 | 0.63 |
| wfi02 91508, 2026-10-02 | 18.43 | 0.4 | 112550 ± 10019 | 54130 ± 10554 | 0.27 |
| wfi02 104595, 2026-10-02 | 20.93 | 2.0 | 21358 ± 878 | 4241 ± 1638 | 0.53 |
| wfi14 43686, 2026-11-04/05 | 20.43 | 2.4 | 33114 ± 2903 | 8241 ± 3541 | 1.34 |

  All 4 are within 2.4 arcmin of the cluster centre. 3 of them hold more line light in the aperture than three quarters of the 42 sources seen on both dates (median 0.13, upper quartile 0.41): on the date they were catalogued they sit on a diffraction spike or on the wing of a saturated star 9 to 20 pixels away, which lies at another angle on the other date; for two of them a fainter source is still visible at the position on the other date. The remaining one (detector 2 star 91508) has 18 percent of its aperture, including the core, on flagged pixels on the other date, where a star is plainly present. So none of the four appeared or disappeared: three are spike light added to a faint source, one is a masked core. The lower part of the figure shows them.
- **The nine dips.** 9 of 9 could be measured in the pixels; 9 are confirmed by the difference images and 7 of those are centred on the star.

| Dip | Detector, date, star | F146 | Catalogue depth (nJy) | Difference-image depth (nJy) | Pixels confirm | On the star | Centroid, neighbours, flags |
|---|---|---|---|---|---|---|---|
| M13-D062111 | wfi02, 2026-10-02, 42984 | 18.22 | 34460 ± 742 | 33922 ± 439 | yes | no | ok, ok, ok |
| M13-D070621 | wfi02, 2026-10-02, 51494 | 19.01 | 3898 ± 166 | 4137 ± 131 | yes | yes | ok, ok, ok |
| M13-D106852 | wfi02, 2026-10-02, 87725 | 22.11 | 1184 ± 19 | 1282 ± 23 | yes | yes | ok, ok, ok |
| M13-D137663 | wfi03, 2026-10-02, 4026 | 21.43 | 3031 ± 24 | 3273 ± 29 | yes | yes | ok, ok, ok |
| M13-D348803 | wfi10, 2026-11-04/05, 3922 | 22.77 | 144 ± 31 | 179 ± 24 | yes | yes | ok, ok, ok |
| M13-D349805 | wfi10, 2026-11-04/05, 7922 | 24.56 | 196 ± 6 | 175 ± 7 | yes | yes | ok, ok, ok |
| M13-D366473 | wfi13, 2026-11-04/05, 14996 | 24.40 | 203 ± 26 | 231 ± 13 | yes | yes | ok, ok, ok |
| M13-D376606 | wfi14, 2026-11-04/05, 38901 | 23.12 | 645 ± 21 | 820 ± 35 | yes | no | ok, a neighbour shows it too, ok |
| M13-D387522 | wfi15, 2026-11-04/05, 3050 | 20.80 | 7470 ± 25 | 8439 ± 33 | yes | yes | ok, ok, ok |

  The latent-image test, run on the dips after this list was vetted, excludes a latent for 7 of the 9. The other 2 (M13-D348803, M13-D387522) begin with the first exposure of the date, so the rule as written cannot exclude them. A latent adds light and cannot by itself make a dip, but other effects at the start of a sequence (for example a first exposure that is trailed or settling) were not tested. So 5 dips are confirmed in the pixels, centred on the star and not at a sequence start; each is most simply a single eclipse, but no dip is claimed. None changes the null result, which concerns brightenings.
- **No catalogued minor planet** was within the 0.05 degree boxes around the six near-miss positions at their event times, asked from Roman's own position (the field-wide queries of the same run found no catalogued body anywhere in the field on either date). The Ceres control passed.
- **Latent images of saturated stars are excluded** for the six near-misses of the parent entry: no saturated or bright (AB < 18) catalogued star and no saturated pixel within the reach of a latent (5.6 to 9.1 pixels) in the cached cutouts, which hold every exposure of the first-date events and 230 to 728 exposures of the second-date ones. The upper bounds on latent flux are 0.1 to 13.6 nJy against changes of 578 to 8,358 nJy. The same holds at catalogue level for the 8 two-date stars above and for the one-date sources classed changed (all excluded).

## Amendments made after results were seen
- One-date sources (04:11 UTC): a class for flux that is not point-like was added after the first two "changed" sources were seen to lie on spikes. As coded (concentration of the aperture flux and position of the brightest pixel) it does not remove them, which is why they still appear as "changed" above; the line-light fraction and the inspection are what attribute them to spikes.
- Two-date pixel test (04:47 UTC): the test as written needed five isolated comparison stars within 4.5 arcsec and could be applied to 2 of 150 candidates; it was replaced by a zero point and scatter from 1,047 calibrator stars inside the cutouts (31 candidates testable on single exposures, 14 confirmed; controls 1 of 82).
- Two-date pixel test (04:53 UTC): median images and the line-light statistic were added after the 14 confirmed stars were seen to be crossed by spikes.
- Image-level injections (04:30 UTC) are a separate follow-up.

## Limits
- 58 of the 208 two-date candidates (the least significant) were not examined in the pixels.
- The line-light correction is crude: with it, 64 of 1,301 comparison stars are beyond 5 sigma, against 11 without it, so "confirmed after correction" (22 candidates) is not by itself evidence of a change.
- A proper answer for the cluster core needs difference imaging that models the spikes at both roll angles. Long-period variables of the cluster are brighter than the saturation limit and are not in this sample at all.
- Two of the dips begin at the start of a sequence, where neither the latent rule nor any other test here can exclude an instrumental start-up effect.
- The latent test of the two-date and one-date sources is at catalogue level only (their cutouts hold 12 exposures per date); the latent fractions are those measured elsewhere in the project (Roman program 1084).
