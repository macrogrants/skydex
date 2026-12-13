---
id: ztf-tess-czev1667-secondary-periods
name: CzeV1667
batch_count: 2
short_description: Gaia supports a second brightness cycle recovered in six TESS sectors.
  A seventh test was inconclusive.
claim: Candidate secondary photometric periods in two known Delta Scuti stars, with
  the strongest evidence for CzeV1667.
claim_type: candidate additional periods
kind: variable star
moving: false
discoverer: "Logan Jacobs, Tampa Florida (archival analysis and audit only)"
github: [thelifeoflogn]
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  fov_arcsec: 60
  survey: auto
  figure: findings/assets/ztf-tess-czev1667-secondary-periods/czev.webp
  figure_caption: CzeV1667 residuals at the frequency selected in ZTF r. Sector 72
    was reserved.
coords:
  ra_deg: 87.12292
  dec_deg: 29.79228
identifiers:
- CzeV1667
- Gaia DR3 3443560711847598592
- ZTF J054829.50+294732.2
- TIC 76542426
- ATO J087.1229+29.7922
- VSX 1544427
viewer_data: {}
reproduce:
  command: python findings/code/ztf-tess-czev1667-secondary-periods/reproduce.py
  files:
  - path: findings/code/ztf-tess-czev1667-secondary-periods/audits.py
    label: audits.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/catalog.csv
    label: catalog.csv
  - path: findings/code/ztf-tess-czev1667-secondary-periods/design.md
    label: design.md
  - path: findings/code/ztf-tess-czev1667-secondary-periods/fifth_robust.py
    label: fifth_robust.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/inputs.json
    label: inputs.json
  - path: findings/code/ztf-tess-czev1667-secondary-periods/joint.py
    label: joint.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/joint.txt
    label: joint.txt
  - path: findings/code/ztf-tess-czev1667-secondary-periods/lead_plot.py
    label: lead_plot.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/modes.py
    label: modes.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/phases.txt
    label: phases.txt
  - path: findings/code/ztf-tess-czev1667-secondary-periods/pixels.py
    label: pixels.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/plot.py
    label: plot.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/replay-final.txt
    label: replay-final.txt
  - path: findings/code/ztf-tess-czev1667-secondary-periods/reproduce.py
    label: reproduce.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/requirements.txt
    label: requirements.txt
  - path: findings/code/ztf-tess-czev1667-secondary-periods/results.txt
    label: results.txt
  - path: findings/code/ztf-tess-czev1667-secondary-periods/robust.py
    label: robust.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/spatial.py
    label: spatial.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/verify.py
    label: verify.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/asassn.csv
    label: Follow-up asassn.csv
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/catalog_checks.txt
    label: Follow-up catalog_checks.txt
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/comb.py
    label: Follow-up comb.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/combination.csv
    label: Follow-up combination.csv
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/controls.json
    label: Follow-up controls.json
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/design.md
    label: Follow-up design.md
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/diff.csv
    label: Follow-up diff.csv
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/dr4.csv
    label: Follow-up dr4.csv
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/dr4.py
    label: Follow-up dr4.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/manifest.json
    label: Follow-up manifest.json
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/new.py
    label: Follow-up new.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/new.txt
    label: Follow-up new.txt
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/pixels.py
    label: Follow-up pixels.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/plot3.py
    label: Follow-up plot3.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/ps.py
    label: Follow-up ps.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/ps.txt
    label: Follow-up ps.txt
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/replay.py
    label: Follow-up replay.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/robust4.py
    label: Follow-up robust4.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/robust4.txt
    label: Follow-up robust4.txt
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/scores.csv
    label: Follow-up scores.csv
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/sensitivity.py
    label: Follow-up sensitivity.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/sensitivity.txt
    label: Follow-up sensitivity.txt
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/sky.py
    label: Follow-up sky.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/sub.py
    label: Follow-up sub.py
  - path: findings/code/ztf-tess-czev1667-secondary-periods/third/test.py
    label: Follow-up test.py
  data_inputs: IRSA ZTF and MAST TESScut. Exact requests, times and SHA-256 in inputs.json.
credit:
  observed_by: ZTF, TESS, Gaia, ASAS-SN and Pan-STARRS1
  measured_by: Codex archival analysis
  found_by: "No discovery credit claimed by Logan Jacobs. Tested possible additional periods in two known stars. Priority remains open."
data:
  survey: ZTF, TESS, Gaia, ASAS-SN and Pan-STARRS1
  release: IRSA snapshot 2026-12-13, CzeV1667 verified against DR24. TESScut FFIs,
    sectors listed below. Gaia DR3 and DR4, Sky Patrol V3, PS1 DR2.
  usage_rules: Acknowledge ZTF, NASA TESS and MAST. Derived measurements only. See
    original archive terms.
known_check:
  date: '2026-12-13'
  sources:
  - VSX
  - SIMBAD
  - CzeV
  - Gaia DR3 and DR4
  - Jia 2024
  - Chan 2022
  - SkyDex
  - ATLAS
  - ASAS-SN
  - Olmschenk et al.
  - Singh et al.
  - Hanasoge et al.
  - Zhou 2025
  result: Known stars. Secondary-period priority remains open.
reported_to: not yet
---

## Evidence

CzeV1667 was already a known high-amplitude Delta Scuti variable. The candidate finding is a shorter clock in its light curve. After fitting the known variation and three higher harmonics in ZTF r, the strongest residual predicted a second oscillation in ZTF g. I then tested the same frequency in TESS pixels. The two frequencies peak on the same detector pixel in the initial six sectors, even as the field moves around the detector.

**A reserved test.** After examining five sectors, I set a test for Sector 72 before extracting it. For a sine in positive flux, using TESS BTJD, the expected phase was −0.18566 cycles with a tolerance of 0.15. I required a secondary-to-primary amplitude ratio of 0.10–0.21, peak separation at most one pixel and a secondary amplitude above five times the day-block jackknife scatter. The 9,045 retained cadences gave −0.18904 cycles, a ratio of 0.1371, identical peak pixels, and an amplitude of 1.385 electron/s against 0.172 electron/s jackknife scatter. The holdout is another sector on the same spacecraft. TESS is independent of the discovery instrument, ZTF.

## Measured

| Known star | Primary and candidate secondary, cycles/day | ZTF r and g secondary semi-amplitude | TESS sectors |
|---|---|---|---|
| [CzeV1667](https://www.aavso.org/vsx/index.php?view=detail.top&oid=1544427), TIC 76542426 | 10.395208 and 12.925145 | 14.17 and 18.79 mmag | 19, 43, 44, 45, 71, 72 |
| [ZTF J040137.25+582822.7](https://www.aavso.org/vsx/index.php?view=detail.top&oid=1613287), TIC 72793972 | 10.235967 and 10.182142 | 14.28 and 22.21 mmag | 19, 59, 86 |

Frequencies above are the selection values. A separate fit including sum, difference and mirror frequencies gave CzeV1667 secondary frequencies of 12.925129 ± 0.000015 in r and 12.925168 ± 0.000017 in g. For J040137 they were 10.182132 ± 0.000015 and 10.182143 ± 0.000014. Errors are local scatter from 120 seven-day block bootstraps per band, conditional on the peak. They omit alias selection and instrument systematics. CzeV1667 shows the second signal in three ZTF object IDs per band. The TESS secondary amplitude divided by day-block scatter ranged from 6.1 to 9.9 across its six sectors. The brightest comparable Gaia neighbor is about 22 arcsec away. TESS amplitude centroids lie closer to CzeV1667 than to that neighbor in the initial six sectors. At the same frequency the neighbor gave 0.94 and 2.88 mmag in ZTF r and g, against 14.17 and 18.79 mmag at CzeV1667.

**J040137 is weaker.** Its two periods differ by 44.6 seconds. ZTF r and g show similar secondary phase in both halves. TESS phases of 0.384, 0.418 and 0.313 cycles agree with the r prediction of 0.394 within 0.081 cycle. The day-block ratios were 3.87, 4.03 and 2.07. The strict two-sector test did not pass. In Sector 19 the strongest pixels are diagonally adjacent, 1.41 pixels apart. Sector 59 passes both pixel and nominal amplitude cuts. Sector 86 misses the amplitude threshold. Phase-projected centroids and the joint test favor the signal but were examined afterwards.

## Search and controls

The five [Chen et al. catalog](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/ApJS/249/18) rows came from RA 50–140 degrees, DSCT, r 13–16.8, Ng >250, Nr >300, rAmp >0.16. ZTF PSF data used a 1.26 arcsec cone, zero catflags, errors between 0 and 0.06 mag, one row per exposure and median subtraction per object ID with at least 20 points. The r search used four harmonics near the catalog frequency, clipped residuals, then scanned 5–40 cycles/day. Selection required residual power above 0.08 and fixed g amplitude above six nominal errors. The same algorithm recovered the injected peaks in five synthetic two-tone controls on the real cadences. None of 50 residual permutations passed the power cut. These controls do not capture all correlated noise.

Four passed both ZTF criteria, including the published two-frequency J035445.50+435946.7 in [Jia et al.](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/ApJS/273/7). J034702 missed the power cut. J042434 remains unverified because its separation is close to two cycles/day. The two reported targets received TESS checks. Fits used quality-zero 7×7 TESScut pixels, perimeter median subtraction, a central 3×3 sum, half-day intercepts, and fixed frequencies. ZTF HJD was shifted by 0.0008 day for approximate comparison with BTJD after matching time origins. The absolute phase comparison is approximate. Error bars in the figure are within-bin standard errors. For display, sectors 19, 45 and 72 show the first, highest day-block ratio and reserved tests.

In an exploratory coherence test the projected secondary signal exceeded all 100,000 sign reversals of daily block contributions for each target, also with three-day blocks. This test excludes Sector 72 and assumes independent symmetric blocks. It is not a survey false-alarm probability.

## Inferred

The data favor a recurrent second photometric signal, especially for CzeV1667. The shorter-to-longer period ratio there is 0.80426. Mode assignment, unresolved blends and physical coupling remain open. The close pair in J040137 could also reflect modulation.

## Known checks and open questions

Checked on 2026-12-13 against VSX, SIMBAD, Gaia classifier data, [CzeV](https://var.astro.cz/en/Stars/CzeV1667), [Chan et al.](https://arxiv.org/abs/2112.03306), Jia et al. and the local SkyDex snapshot. Both stars are known. No corresponding secondary period was identified in the records examined. Jia has a restricted mode selection. Gaia classifier features give a dominant frequency, not a full list. Indexed alias searches miss unindexed tables. Priority remains open. A prior frequency table or resolved photometry placing the signal elsewhere would change the assessment.

## Independent archival tests, 13 December 2026

**CzeV1667 remains the strongest candidate.** Gaia G independently recovers the 1 h 51 min 25 s signal at the frequency selected from ZTF. ZTF i also recovers it. A short seventh TESS observation was inconclusive. For J040137, Gaia and Pan-STARRS strengthen the case for the second signal, with greater sensitivity to modeling choices. These are candidate additional periods of known stars. First publication and physical mode assignments remain open.

### Gaia epoch photometry

We used [Gaia DR3 transit photometry](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/355/epphot) and Gaia DR4 via [Sky Patrol V3](https://asassn-v3.ifa.hawaii.edu/docs/data-stars.html#gaia-products). We converted DR3 BJD TCB to TDB, used DR4 BJD TDB directly, and fit three primary harmonics plus the secondary at the original frequencies. Phase is in sine cycles for increasing brightness, relative to BJD TDB 2457000. Counts exclude flagged visits. Quoted uncertainties are local least-squares errors, conditional on the chosen frequencies. The day-level sign test uses 50,000 draws under a symmetric residual assumption.

| Star and G series | Visits | Secondary semi-amplitude, mmag | Offset from prediction, cycles | Day sign test |
|---|---:|---:|---:|---:|
| CzeV1667 DR3 | 41 | 5.63 ± 1.28 | −0.074 | 0.00080 |
| CzeV1667 additional DR4 | 22 | 6.50 ± 1.94 | −0.044 | 0.0312 |
| CzeV1667 full DR4 | 64 | 6.97 ± 1.06 | −0.058 | 0.00002 |
| J040137 DR3 | 56 | 10.78 ± 3.49 | +0.114 | 0.0090 |
| J040137 additional DR4 | 38 | 14.54 ± 3.85 | +0.094 | 0.0062 |
| J040137 full DR4 | 89 | 10.63 ± 2.52 | +0.089 | 0.00036 |

DR4 contains 42 and 51 accepted visits with transit IDs also in the respective raw DR3 tables. Changes in quality selection explain why DR3 accepted counts differ. The rows above cannot be added. The date cutoff alone would have retained 31 and 23 shared visits, so the additional samples explicitly exclude all matching IDs.

CzeV1667 passed the prespecified DR3 criteria. J040137 missed the four-error cutoff. The additional DR4 visits alone missed it for both. Both full DR4 series meet the amplitude and phase tests. Control J031043.30+651308.8 recovered its published secondary at 12.3 formal errors, while J030807.62+581939.2 reached 3.64. Five further control queries had no usable epoch rows. CzeV1667 falls below threshold with only two primary harmonics in DR3, and keeping one point per day moves the phase outside tolerance. Robust full DR4 fits give 6.66 and 9.32 mmag. Removing the largest J040137 outlier leaves 9.28 ± 2.27 mmag. No single visit determines either result.

### Other archives and counterevidence

- In 118 ZTF i measurements of CzeV1667, the secondary is 12.77 ± 2.12 mmag, with phase offset −0.038 cycle. This is another band of the same survey.
- The [January 2026 TESS Sector 1751](https://heasarc.gsfc.nasa.gov/docs/tess/sector1751_summary.html) observation failed the reserved criteria. Its 1,821 clean cadences give a secondary-to-primary amplitude ratio of 0.041, phase offset +0.099 and only 0.46 times the day-block scatter. The primary was strong. Alternative apertures gave ratios from 0.092 to 0.120 but did not pass the scatter requirement. Replacing the fitted secondary by the Sector 72 ratio of 0.137 and reversing residual signs over all 128 combinations of seven time blocks gave zero passes even before checking pixels. This conditional sensitivity check does not model all possible noise. The short series cannot distinguish fading from low sensitivity.
- ASAS-SN g shows the expected phase within 0.06 cycle for both targets. Amplitude divided by day-block scatter was 3.20 and 2.10, below four. The difference images gave 3.17 and 2.12, with most exposures shared. Pan-STARRS1 provided no convincing CzeV1667 recovery. For J040137 the predicted component was 19.48 ± 4.01 mmag, falling to 9.66 ± 4.16 when g was omitted. Both surveys provide partial checks.
- CzeV1667 ZTF linear flux shows peaks at the sum and difference frequencies. Neither reached the required four TESS sectors including 72 above three day-block errors. There is insufficient evidence for physical coupling or a change of mode.

### Prior work and credit

The ASAS-SN and Olmschenk catalog matches for CzeV1667 give 0.096198 and 0.096203 days, respectively. Gaia DR4 short-timescale records give the dominant frequencies of both stars. The further tables examined did not establish prior publication of the secondary signals. Selection limits and unindexed tables prevent a priority claim.

Gaia credit goes to ESA and DPAC, including Prusti et al. (2016) and Gaia Collaboration (2026), DR4 sources 3443560711847598592 and 469991644075321600. ASAS-SN Sky Patrol V3 credit goes to Shappee et al. (in preparation), Kochanek et al. (2017), and Shappee et al. (2014), releases 85548276addd484b and 545c5a6c6a4598b7. Pan-STARRS1 DR2 photometry comes from the PS1 Science Consortium via MAST. The attached manifest records individual requests and hashes.

## Reproduce

Use the attached Python files together. Run reproduce.py in a fresh working copy to fetch and verify the listed observations, refit both ZTF bands and all nine TESS series and rebuild the plots. Add --search to replay selection, injection, bootstrap and control diagnostics. The input hashes guard against changed services. For TESS the internal FITS payload is checked because archive wrappers may change. No raw survey products are included.

For the follow-up run python third/replay.py --fetch from a separate fresh copy of the code directory. This includes the seventh sector and the Gaia, PS1 and ASAS-SN tests. The two replay scripts have separate input manifests. Both stop on changed archive content. Original snapshots were retained locally.

## Corrections

2026-12-13. Updated the report byline from Project Skywatch to Logan Jacobs, Tampa Florida.

2026-12-13. Clarified the byline in response to [#1276](https://github.com/macrogrants/skydex/issues/1276). Logan Jacobs contributed archival analysis and auditing with OpenAI Codex assistance. Logan Jacobs claims no original observations, discovery credit, or priority. The scientific results are unchanged.
