---
parent: gaia-dr4-6847340813826419200
id: lightcurve-extension-2026
title: ASAS-SN through November 2026 shows the star still about 1.5 to 1.7 mag below its pre-event g brightness
kind: follow-up
author: Tim Lantin (@timlantin)
date: 2026-12-10
summary: "ASAS-SN g photometry to 25 Nov 2026 puts the star at 22-25% of its pre-event g flux, level with 2025 within errors. It has not returned to its old brightness. ZTF DR24 and the alert brokers add no epochs after Sep 2022."
evidence:
  - label: New data
    value: "ASAS-SN Sky Patrol V3, star 162914032: 4,626 g-band epochs, 2017-09-06 to 2026-11-11, four cameras; difference-imaging product to 2026-11-25"
  - label: 2026 season (from 5 Mar)
    value: "0.123 +/- 0.012 mJy = 21.6 +/- 2.2% of pre-event g (aperture photometry); 25.3 +/- 2.2% from difference imaging"
  - label: Change from 2025 to 2026
    value: "-0.022 +/- 0.017 mJy (1.3 sigma fainter); no sign of further brightening"
  - label: Comparison stars
    value: "9 isolated constant stars within 12 arcmin stay within 6% (six bright) or 10% (three faint) of their own 2017-18 level in every season"
  - label: No new data
    value: "ZTF DR24: same 7 r epochs as DR22 (Aug-Sep 2022). ALeRCE, Fink (ZTF and Rubin), TNS: no alert at the position. DECam: nothing public after 2025-09-27"
reported_to: "not yet"
reproduce:
  files:
    - path: findings/followups/gaia-dr4-6847340813826419200/code/lightcurve-extension-2026/analyze_asassn.py
      label: Season and monthly means, comparison stars, split halves, comparison with the parent's points
    - path: findings/followups/gaia-dr4-6847340813826419200/code/lightcurve-extension-2026/fetch_asassn.py
      label: ASAS-SN Sky Patrol V3 download
    - path: findings/followups/gaia-dr4-6847340813826419200/code/lightcurve-extension-2026/select_controls.py
      label: Comparison-star selection from Gaia DR3
    - path: findings/followups/gaia-dr4-6847340813826419200/code/lightcurve-extension-2026/controls.csv
      label: The nine comparison stars
    - path: findings/followups/gaia-dr4-6847340813826419200/code/lightcurve-extension-2026/out_analysis.txt
      label: Output of the run reported here
    - path: findings/followups/gaia-dr4-6847340813826419200/code/lightcurve-extension-2026/tables/target_asassn_g_reduced_masked.csv
      label: Target g-band light curve, aperture photometry
    - path: findings/followups/gaia-dr4-6847340813826419200/code/lightcurve-extension-2026/tables/target_asassn_g_subref_masked.csv
      label: Target g-band light curve, difference imaging
    - path: findings/followups/gaia-dr4-6847340813826419200/code/lightcurve-extension-2026/tables/target_seasons_red.csv
      label: Season means, aperture photometry
    - path: findings/followups/gaia-dr4-6847340813826419200/code/lightcurve-extension-2026/tables/target_seasons_sub_ref.csv
      label: Season means, difference imaging
    - path: findings/followups/gaia-dr4-6847340813826419200/code/lightcurve-extension-2026/tables/target_months_red.csv
      label: Monthly means, aperture photometry
---

## Findings

Rhys Sullivan (@RhysSullivan) asked in the [parent finding](https://skydex.org/gaia-dr4-6847340813826419200) whether the star completes its return to `r = 16.29` or dims again. Public ASAS-SN photometry, which the parent did not use, covers the star every season to 25 November 2026. **In the g band it has not recovered.** There it is at roughly a quarter of its pre-event flux, and 2026 is level with 2025 or slightly fainter. No new r-band measurement exists in the public archives checked, so the answer is in g, not r.

![ASAS-SN g-band brightness of the star as a percentage of its 2017-18 level, monthly means, with nine comparison stars and the parent finding's r-band points.](https://raw.githubusercontent.com/macrogrants/skydex/main/findings/followups/gaia-dr4-6847340813826419200/assets/lightcurve-extension-2026/asassn_g_2017_2026.png)

Blue points are monthly means for the target. Grey lines are the nine comparison stars. Open squares are the r-band points from the parent finding.

**Season means, ASAS-SN g**

| Season | Epochs used | Flux (mJy) | % of pre-event g | Difference-imaging check |
| --- | ---: | ---: | ---: | ---: |
| 2017–18 (pre-event) | 379 | 0.568 ± 0.006 | 100 | 100 (0.496 ± 0.005 mJy) |
| 2019 | 601 | 0.173 ± 0.011 | 30.4 ± 1.9 | 33.4 ± 1.9 |
| 2021 | 366 | 0.043 ± 0.011 | 7.6 ± 2.0 | 12.3 ± 2.1 |
| 2023 | 350 | 0.115 ± 0.013 | 20.3 ± 2.2 | 24.4 ± 2.3 |
| 2024 | 470 | 0.114 ± 0.011 | 20.1 ± 1.9 | 23.3 ± 1.9 |
| 2025 (6 Mar – 22 Nov) | 427 | 0.145 ± 0.011 | 25.5 ± 2.0 | 28.6 ± 2.0 |
| 2026 (5 Mar – 11 Nov) | 378 | 0.123 ± 0.012 | 21.6 ± 2.2 | 25.3 ± 2.2 |

Epoch counts and dates are for the aperture photometry; the difference-imaging series runs to 25 November 2026 (442 epochs in 2026). Errors include 0.008 mJy of season-to-season scatter measured from the comparison stars. The 2026 mean is 33σ below the pre-event level.

**Latest epochs.** Single ASAS-SN exposures reach only about 1–2σ on this star now, so the latest values are monthly means. Magnitudes are on the ASAS-SN g system, where the pre-event star measured `g = 17.01`.

| Dates (2026, UTC) | Epochs | Flux (mJy) | ASAS-SN g | % of pre-event g |
| --- | ---: | ---: | ---: | ---: |
| 8 Sep – 1 Oct | 20 | 0.173 ± 0.036 | 18.31 ± 0.23 | 30 ± 6 |
| 6 Oct – 29 Oct | 18 | 0.130 ± 0.040 | 18.61 ± 0.33 | 23 ± 7 |
| 1 Nov – 11 Nov | 14 | 0.143 ± 0.039 | 18.51 ± 0.29 | 25 ± 7 |
| 1 Nov – 25 Nov (difference imaging) | 23 | 0.137 ± 0.039 | 18.56 ± 0.31 | 28 ± 8 |

The last 60 days together (16 Sep – 11 Nov, 46 epochs) give `0.147 ± 0.028 mJy`, `g = 18.49 ± 0.21`, 26 ± 5% of the pre-event flux.

**Is the recovery complete?** No. The 2026 season mean is 1.5–1.7 mag below the pre-event g level (21.6% and 25.3% in the two reductions). From 2025 to 2026 the flux changed by `−0.022 ± 0.017 mJy` (aperture) and `−0.016 ± 0.015 mJy` (difference imaging), which is consistent with no change and does not show continued brightening. Monthly means in 2025–26 range from 13% to 35%, so the star is still varying.

## Checks

- **Known signal recovered.** The same reduction shows the flat 2017–18 level, the 2019 plunge and the 2020–22 minimum that the parent reported. Against the parent's four g-band points in 2019 (DECam and SkyMapper, 33%, 33%, 13% and 33% of pre-event g), ASAS-SN within ±5 days gives 46 ± 6%, 40 ± 5%, 18 ± 5% and 31 ± 5%. ASAS-SN reads a little high at three of the four, which is the direction expected from neighbour light in its large pixels.
- **Control that can fail.** Nine comparison stars, chosen from Gaia DR3 by fixed rules before their light curves were opened (isolated, not flagged variable, 1.5′–12′ away). The six of similar brightness to the pre-event target stay within 0.94–1.03 of their own 2017–18 level in every season from 2019 to 2026. The three fainter ones (about 0.2 mJy, close to the target's present flux) stay within 0.90–1.07. None fades.
- **Split halves.** Alternate exposures in 2026: `0.124 ± 0.013` and `0.121 ± 0.012 mJy`. The four cameras separately in 2026: 0.130, 0.124, 0.108 and 0.132 mJy. In 2025 the cameras range from 0.094 to 0.160 mJy.
- **Two reductions.** Aperture photometry on the reduced images and difference imaging plus the reference flux agree on the 2026 flux (0.123 and 0.125 mJy). They differ on the pre-event level (0.568 and 0.496 mJy), which is why the percentages differ by about 4 points.

## Limits

- **Blending.** ASAS-SN pixels are 8″ and the parent notes a `G = 15.72` star 22″ away and a `G = 17.77` star 14″ away. Sky Patrol estimates 10% neighbour light in the aperture at the catalogue brightness. If all of the flux seen at the 2021 minimum were neighbour light, the 2026 level would be 15% of pre-event instead of 22–25%. So the fractions here are, if anything, too high.
- **This is g, not r.** The star reddens when it fades, so the g deficit is larger than the r deficit. Around the parent's last DECam points (11 and 27 September 2025, 53% and 44% of pre-event r) the ASAS-SN monthly mean was 19 ± 5% in g (23 ± 5% by difference imaging). In 2023–24 the two bands were much closer (DECam r 23–28%, ASAS-SN g 20–24%). I cannot tell from these data whether the colour changed in 2025 or one of the two calibrations is off, and I have not converted g to an r magnitude.
- **ZTF.** The latest release, DR24, holds the same seven r-band epochs (27 Aug – 29 Sep 2022) the parent took from DR22. The position falls in a gap of the regularly observed field 286: a point 400″ south has 825 public exposures from May 2018 to October 2026, the target has 10, all from field 1279 in August and September 2022. The DR24 object table counts 25 observations of which 7 are released, and its summary lists a brightest value of `r = 16.68`; that epoch is not public and has no date, so it is not used here.
- **Alert brokers.** ALeRCE has no ZTF alert within 200″ of the position, while a 600″ search returns the 100-row page limit with the nearest 329″ away and dates from 2019 to 2026. Fink has none within 5″. That is missing coverage, not evidence that the star was steady. Fink's Rubin stream has 188 alerts within 600″ on three nights (27 June – 9 July 2026, i band) and none within 65″ of the star; without the template date this says nothing about its brightness. Lasair needs an account token and was not queried.
- **Gaia alerts.** The Gaia Science Alerts site did not respond (four timeouts), so this is a failed lookup. Gaia stopped observing in January 2025 and the parent already checked the full list to 2025-01-15. The Transient Name Server has nothing within 10″ (the same query returns SN 2023ixf at its position).
- **DECam.** The NOIRLab archive has no public DECam exposure of the field after the parent's 2025-09-27 point. Two 31 s r-band exposures from 2026-12-06 centred 0.67° away are proprietary until 2028-05-28. ATLAS forced photometry needs an account and was not used.

## Data and reproduction

ASAS-SN Sky Patrol V3 anonymous HTTP API, stars release `85548276addd484b` (`serve_id db0f41e10a70de2f`, reduced-image photometry) and subtraction release `545c5a6c6a4598b7` (`serve_id 323dcb2d955c0a18`), 1-pixel aperture, quality preset `0x617`, g band only. ZTF DR24 through the IRSA light-curve service and TAP. All queries were run between 2026-12-09 23:45 and 2026-12-10 00:20 UTC. Scripts, the masked target light curves, binned tables and saved query responses are under [code/lightcurve-extension-2026/](https://github.com/macrogrants/skydex/tree/main/findings/followups/gaia-dr4-6847340813826419200/code/lightcurve-extension-2026).

```sh
cd findings/followups/gaia-dr4-6847340813826419200/code/lightcurve-extension-2026
python3 select_controls.py queries/gaia_dr3_field_12arcmin.csv controls.csv
python3 fetch_asassn.py controls.csv dl/
python3 analyze_asassn.py dl/ controls.csv ../../../../code/gaia-dr4-6847340813826419200/resolved_optical.csv out/
```

Produced with AI assistance (Claude Code). Credit: Rhys Sullivan (@RhysSullivan) for the finding and its optical table; ASAS-SN and Sky Patrol V3 (Shappee et al. in prep.; Kochanek et al. 2017; Shappee et al. 2014); ZTF and NASA/IPAC IRSA; ESA Gaia DR3; ALeRCE; Fink; the Transient Name Server; NOIRLab Astro Data Archive.
