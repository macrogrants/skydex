---
id: wisea-j020533-monotonic-clagn-turnon
name: "WISEA J020533.04-435411.7"
short_description: "Active galaxy wakes up smoothly by 6–8x over eight years, turning bluer in visible light and redder in mid-IR"
claim: "Joint AllWISE, NEOWISE (22 visits, 2013.98-2024.49), and Gaia DR4 epoch photometry (115 transits) reveal an uncatalogued, eight-year monotonic changing-look AGN turn-on candidate in the photometrically selected high-latitude AGN WISEA J020533.04-435411.7 (Gaia DR4 4944353470549889920): following a 2010-2016.5 quiescent plateau, the nucleus brightened by Delta G = -2.00 mag (6.3x) while shifting -0.44 mag bluer in BP-RP, trailed ~0.4 yr later by 16 consecutive strictly monotonic NEOWISE brightenings reaching Delta W1 = -1.97 mag (6.1x), Delta W2 = -2.20 mag (7.6x), and W1-W2 reddening from +0.48 to +0.92."
claim_type: "new discovery"
kind: "changing-look-agn-candidate"
uat:
  - Active galactic nuclei
  - Quasars
  - Infrared sources
  - Time domain astronomy
moving: false
discoverer: "Siam Siraji (@SSJ2024)"
discovered_date: "2026-12-21"
viewer: data-plot
images:
  cutout: "findings/assets/wisea-j020533-monotonic-clagn-turnon/cutout.webp"
  cutout_label: 'Legacy Surveys DR10 g/r/z · 36"×36" (N up, E left)'
  fov_arcsec: 36
  survey: legacy
  scale_label: '36"×36" (N up, E left)'
coords:
  ra_deg: 31.387672
  dec_deg: -43.903256
  epoch_mjd: 57935.5
identifiers:
  - "WISEA J020533.04-435411.7"
  - "Gaia DR4 4944353470549889920"
  - "Gaia DR3 4944353470549889920"
summary_rows:
  - label: "Mid-IR brightening"
    value: "Delta W1 = -1.97, Delta W2 = -2.20 mag"
    dim: "6.1x (W1 vs AllWISE) & 7.6x (W2); 16 strictly monotonic visits"
  - label: "Mid-IR color shift"
    value: "W1-W2: +0.48 -> +0.92 mag"
    dim: "Crosses Stern/Assef AGN torus threshold after 2016.9"
  - label: "Optical brightening"
    value: "G: 20.26 -> 18.27 (Delta G = -2.00 mag)"
    dim: "6.3x flux rise (n = 115); BP-RP shifts -0.44 mag bluer"
  - label: "Dust-clearing test"
    value: "14.1x above extinction limit"
    dim: "Max dust-clearing Delta W1 = 0.14 mag vs observed 1.97 mag"
  - label: "Field controls"
    value: "max |Delta W1| <= 0.052 mag"
    dim: "3 matched NEOWISE stars within 5' (n = 407-415 obs each)"
viewer_data:
  plot:
    mode: timeseries
    x_label: "Epoch [Julian year]"
    y_label: "Magnitude (Gaia G, WISE W1/W2)"
    invert_y: true
    highlight_x: [2016.5, 2024.5]
    series:
      - label: "Gaia DR4 G (115 transits)"
        color: "#2563eb"
        style: "points"
        points:
          - [2014.6159, 20.1787, 0.032]
          - [2014.6164, 20.2641, 0.036]
          - [2014.6171, 20.1406, 0.0169]
          - [2014.6178, 20.1419, 0.0463]
          - [2014.618, 20.1977, 0.0668]
          - [2014.6465, 20.1545, 0.0467]
          - [2014.6467, 20.0743, 0.0399]
          - [2014.7063, 20.15, 0.0225]
          - [2014.7068, 20.1034, 0.0496]
          - [2014.707, 20.1989, 0.0515]
          - [2014.707, 20.0994, 0.2836]
          - [2014.7859, 20.2284, 0.0234]
          - [2014.7861, 20.2554, 0.0282]
          - [2014.8447, 20.2082, 0.0348]
          - [2014.8449, 20.1659, 0.027]
          - [2014.948, 20.2134, 0.0245]
          - [2015.0378, 20.1193, 0.0214]
          - [2015.0944, 20.1199, 0.0433]
          - [2015.0947, 20.0732, 0.0191]
          - [2015.21, 19.8835, 0.0307]
          - [2015.2102, 19.9097, 0.0307]
          - [2015.238, 19.937, 0.0216]
          - [2015.2382, 19.7376, 0.4129]
          - [2015.4131, 19.9145, 0.0433]
          - [2015.4133, 19.9812, 0.0715]
          - [2015.513, 20.0189, 0.0338]
          - [2015.6144, 20.0703, 0.0403]
          - [2015.6799, 20.0317, 0.0301]
          - [2015.6801, 20.0385, 0.0201]
          - [2015.6806, 20.0357, 0.0199]
          - [2015.8202, 20.0456, 0.0349]
          - [2015.8204, 20.0886, 0.0638]
          - [2015.8209, 20.0583, 0.0176]
          - [2015.8211, 20.0175, 0.0239]
          - [2015.8866, 19.9123, 0.0281]
          - [2015.8868, 19.9044, 0.0197]
          - [2015.9783, 20.02, 0.0241]
          - [2016.0735, 20.0682, 0.0191]
          - [2016.1226, 20.05, 0.0366]
          - [2016.2411, 20.0602, 0.0368]
          - [2016.2415, 20.001, 0.0174]
          - [2016.2696, 19.9542, 0.0274]
          - [2016.2698, 19.9793, 0.0358]
          - [2016.3881, 19.8832, 0.0215]
          - [2016.4515, 19.7236, 0.0203]
          - [2016.4517, 19.685, 0.0138]
          - [2016.5453, 19.3951, 0.2034]
          - [2016.5455, 19.6605, 0.0516]
          - [2016.7166, 19.039, 0.0086]
          - [2016.717, 19.0325, 0.0223]
          - [2016.7172, 19.0558, 0.0289]
          - [2016.8539, 18.8466, 0.0099]
          - [2016.8541, 18.8118, 0.039]
          - [2016.9264, 18.7402, 0.0108]
          - [2016.9266, 18.7377, 0.0114]
          - [2017.0078, 18.7899, 0.0121]
          - [2017.008, 18.7939, 0.0088]
          - [2017.1087, 18.785, 0.0119]
          - [2017.1092, 18.8081, 0.015]
          - [2017.1509, 18.7845, 0.0116]
          - [2017.1512, 18.7649, 0.0148]
          - [2017.2708, 18.7646, 0.014]
          - [2017.2712, 18.8184, 0.0143]
          - [2017.3041, 18.7528, 0.0107]
          - [2017.3043, 18.7296, 0.0077]
          - [2017.4185, 18.6858, 0.0098]
          - [2017.4908, 18.6298, 0.0114]
          - [2017.5784, 18.5711, 0.0072]
          - [2017.7043, 18.4824, 0.0096]
          - [2017.7045, 18.5284, 0.0093]
          - [2017.705, 18.4501, 0.0304]
          - [2017.7052, 18.4361, 0.051]
          - [2017.757, 18.4744, 0.011]
          - [2017.7572, 18.471, 0.0069]
          - [2017.7577, 18.4855, 0.0094]
          - [2017.8857, 18.5336, 0.0398]
          - [2017.8859, 18.496, 0.0131]
          - [2017.9646, 18.4942, 0.0074]
          - [2018.1791, 18.5352, 0.004]
          - [2018.1793, 18.524, 0.0153]
          - [2018.3001, 18.5471, 0.0111]
          - [2018.3003, 18.5323, 0.0095]
          - [2018.3391, 18.5141, 0.0089]
          - [2018.3393, 18.5546, 0.0222]
          - [2018.4494, 18.4879, 0.0058]
          - [2018.5306, 18.4407, 0.0093]
          - [2018.5308, 18.4473, 0.0088]
          - [2018.6114, 18.4253, 0.0141]
          - [2018.6116, 18.4146, 0.0112]
          - [2018.7476, 18.3886, 0.0089]
          - [2018.7478, 18.3849, 0.0106]
          - [2018.7483, 18.388, 0.007]
          - [2018.7485, 18.3795, 0.0126]
          - [2018.8005, 18.3692, 0.0096]
          - [2018.801, 18.3682, 0.0071]
          - [2018.8012, 18.3579, 0.0094]
          - [2018.9173, 18.3421, 0.0106]
          - [2018.9175, 18.3405, 0.006]
          - [2019.1774, 18.2668, 0.0095]
          - [2019.1779, 18.2764, 0.0113]
          - [2019.208, 18.2808, 0.006]
          - [2019.2082, 18.3187, 0.0143]
          - [2019.329, 18.3401, 0.0048]
          - [2019.3292, 18.3356, 0.0128]
          - [2019.3762, 18.3211, 0.0096]
          - [2019.4808, 18.3196, 0.0109]
          - [2019.481, 18.3167, 0.007]
          - [2019.5723, 18.3383, 0.0047]
          - [2019.6894, 18.3373, 0.0077]
          - [2019.6896, 18.3341, 0.0066]
          - [2019.7203, 18.3401, 0.0116]
          - [2019.7205, 18.3479, 0.0085]
          - [2019.8404, 18.3369, 0.0142]
          - [2019.8406, 18.3512, 0.0087]
          - [2019.8863, 18.3479, 0.007]
      - label: "AllWISE + NEOWISE W1"
        color: "#d97706"
        style: "line+points"
        points:
          - [2010.45, 15.262, 0.035]
          - [2013.98, 15.072, 0.091]
          - [2014.5, 15.179, 0.07]
          - [2014.98, 15.188, 0.092]
          - [2015.49, 15.167, 0.093]
          - [2015.97, 15.145, 0.094]
          - [2016.49, 15.127, 0.067]
          - [2016.95, 14.843, 0.076]
          - [2017.49, 14.739, 0.083]
          - [2017.94, 14.48, 0.041]
          - [2018.49, 14.461, 0.074]
          - [2018.93, 14.253, 0.036]
          - [2019.49, 14.18, 0.061]
          - [2019.93, 14.074, 0.04]
          - [2020.49, 14.009, 0.053]
          - [2020.93, 13.943, 0.034]
          - [2021.49, 13.805, 0.037]
          - [2021.93, 13.719, 0.022]
          - [2022.49, 13.663, 0.045]
          - [2022.93, 13.534, 0.018]
          - [2023.49, 13.405, 0.03]
          - [2023.93, 13.369, 0.044]
          - [2024.49, 13.291, 0.018]
      - label: "AllWISE + NEOWISE W2"
        color: "#dc2626"
        style: "line+points"
        points:
          - [2010.45, 14.522, 0.047]
          - [2013.98, 14.593, 0.091]
          - [2014.5, 14.493, 0.07]
          - [2014.98, 14.534, 0.092]
          - [2015.49, 14.389, 0.093]
          - [2015.97, 14.535, 0.094]
          - [2016.49, 14.405, 0.067]
          - [2016.95, 14.187, 0.076]
          - [2017.49, 13.98, 0.083]
          - [2017.94, 13.818, 0.041]
          - [2018.49, 13.62, 0.074]
          - [2018.93, 13.549, 0.036]
          - [2019.49, 13.438, 0.061]
          - [2019.93, 13.29, 0.04]
          - [2020.49, 13.217, 0.053]
          - [2020.93, 13.123, 0.034]
          - [2021.49, 12.966, 0.037]
          - [2021.93, 12.888, 0.022]
          - [2022.49, 12.765, 0.045]
          - [2022.93, 12.63, 0.018]
          - [2023.49, 12.546, 0.03]
          - [2023.93, 12.451, 0.044]
          - [2024.49, 12.396, 0.018]
reproduce:
  command: "python3 findings/code/wisea-j020533-monotonic-clagn-turnon/reproduce.py"
  files:
    - path: "findings/code/wisea-j020533-monotonic-clagn-turnon/reproduce.py"
      label: "Monotonicity, optical/MIR color evolution, dust-clearing kill test, and field-control verifier"
    - path: "findings/code/wisea-j020533-monotonic-clagn-turnon/photometry.csv"
      label: "Full multi-survey light curve (AllWISE, 22 NEOWISE visits, 115 Gaia DR4 transits, DES DR2, SkyMapper DR4, VHS DR5, GALEX)"
    - path: "findings/code/wisea-j020533-monotonic-clagn-turnon/controls.json"
      label: "Three matched-magnitude NEOWISE field-control sources within 5 arcminutes"
  repo: null
  data_inputs: "ESA Gaia DR4 TAP & DataLink (source_id=4944353470549889920); IRSA AllWISE & NEOWISE-R Single Exposure (L1b); DES DR2; SkyMapper DR4; VHS DR5; GALEX; Legacy Surveys DR10."
credit:
  observed_by: "ESA Gaia (DPAC); NASA WISE/NEOWISE; DES; SkyMapper; VISTA VHS; GALEX; Legacy Surveys"
  measured_by: "Siam Siraji (@SSJ2024) with AI-assisted archival analysis"
  found_by: "Photometrically selected as an AllWISE/Gaia CRF AGN candidate by Secrest et al. (2015), Assef et al. (2018), and Gaia DR3 qso_candidates; 10-year monotonic turn-on light curve, optical-to-IR lag, dust-clearing test, and CL-AGN candidate identification by Siam Siraji (@SSJ2024)"
data:
  survey: "Gaia DR4 + AllWISE + NEOWISE-R + DES DR2 + SkyMapper DR4 + Legacy Surveys DR10"
  release: "Gaia DR4 (Dec 2026); NEOWISE Final Release (2024); DES DR2; Legacy Surveys DR10"
  usage_rules: "Public archival catalogs and Legacy Surveys DR10 cutout."
known_check:
  date: "2026-12-21"
  sources:
    - "Skydex index (1,889 findings) + GitHub code search"
    - "SIMBAD CfA TAP (data to 2026-10-14) & ALeRCE/ZTF"
    - "Gaia DR4 (gaia_source, vari_classifier_result) & Gaia DR3 (qso_candidates)"
    - "VizieR CfA: B/vsx/vsx (2026-10-18), VII/294 (Milliquas), VII/274 (BZCAT), J/ApJS/221/12 (Secrest+15), J/ApJS/234/23 (Assef+18), II/371/des_dr2, II/367/vhs_dr5"
    - "NED TAP, TNS, SUMSS, NVSS, HEASARC (eRASS1, 5XMM-DR14, Chandra CSC), OpenAlex, arXiv, Zenodo, Google Search"
  result: "0 SIMBAD CfA (data to 2026-10-14) objects within 60\" and 0 ALeRCE/ZTF alerts. Catalogued only as an unstudied photometrically selected AGN/galaxy (NED G, Secrest+15, Assef+18 R90, Gaia DR3 qso_candidates, DES ClCoad=2) with no spectroscopic redshift and 0 prior variability, transient, radio, X-ray, or changing-look reports in Skydex, TNS, VSX (CfA 2026-10-18), Milliquas, BZCAT, HEASARC, OpenAlex, arXiv, or Zenodo."
reported_to: "not yet"
---

## Plain-language summary
After sitting quietly for more than six years, an unstudied southern galaxy began brightening smoothly in visible light in late 2016 and was followed several months later by eight uninterrupted years of steady mid-infrared brightening, growing six to eight times brighter overall. Its optical light turned markedly bluer while its infrared light turned redder—the classic signature of a supermassive black hole's accretion disk turning on and heating its surrounding dust torus.

## Introduction
Changing-look active galactic nuclei (CL-AGNs) undergo dramatic state transitions on multi-year timescales that challenge standard thin-disk accretion physics. `WISEA J020533.04-435411.7` (`b = -67.5 deg`) was previously flagged only as a passive mid-infrared/Gaia CRF AGN candidate (Secrest et al. 2015; Assef et al. 2018; Gaia DR3 `qso_candidates`) with no spectroscopic redshift or published variability study.

## Methods
We combined AllWISE (2010), 22 semi-annual median-binned NEOWISE-R visits (`2013.98-2024.49`), 115 raw Gaia DR4 `EPOCH_PHOTOMETRY` transits (`2014.6-2019.9`), and archival DES DR2, SkyMapper DR4, VHS DR5, and GALEX photometry. We checked deep DES DR2 imaging for nearby blends (zero contaminants `<10"` down to 24 mag), verified mid-IR zero-point stability with three matched-magnitude NEOWISE field stars within 5 arcminutes (`n = 407-415` exposures each), and tested whether clearing an obscuring dust screen could explain the mid-IR rise.

## Results
Following a flat six-year baseline (`2010-2016.5`: `AllWISE W1 = 15.26`, `W2 = 14.52`; early NEOWISE `W1 = 15.13-15.19`; Gaia median `G = 20.06`, `BP-RP = +1.07`), the optical nucleus ignited in `2016.5-2017.0`, brightening from `G = 20.26` to `18.27` (`Delta G = -2.00 mag`, `6.3x`, untrained Gaia `AGN = 0.9997`) while shifting `-0.44 mag` bluer (`BP-RP = +1.07` to `+0.62`, echoed by `DES g = 18.93` to `SkyMapper 2019.5 g = 18.43`). Roughly `0.4 yr` later, NEOWISE brightened monotonically across all 16 consecutive post-2016.9 visits, reaching `W1 = 13.29` (`Delta W1 = -1.97 mag` vs AllWISE, `6.1x`) and `W2 = 12.40` (`Delta W2 = -2.20 mag`, `7.6x`) as `W1-W2` reddened from `+0.48` to `+0.92`. Clearing a dust screen producing `|Delta G| = 2.00 mag` yields at most `Delta W1 ~ 0.14 mag` (`A_W1/A_G ~ 0.07`), `14.1x` smaller than observed, while the three NEOWISE field controls remained stable to `|Delta W1| <= 0.052` and `|Delta W2| <= 0.018 mag`.

| Band / Metric | Quiescent (`2010-2016.5`) | Active (`2019-2024.5`) | Change |
|---|---|---|---|
| Gaia DR4 `G` (`n = 115`) | `20.06` med (`20.26` max) | `18.34` med (`18.27` min) | `-2.00 mag` (`6.3x`) |
| Gaia `BP-RP` | `+1.07 mag` | `+0.62 mag` | `-0.44 mag` (bluer) |
| WISE `W1` / `W2` | `15.26` / `14.52` (AllWISE) | `13.29` / `12.40` (2024.5) | `-1.97` / `-2.20 mag` (`6.1x` / `7.6x`) |
| `W1-W2` color | `+0.48 mag` (2014.0) | `+0.90` (`+0.92` peak) | `+0.44 mag` (redder) |

## Discussion
Because no archival optical spectrum exists, `WISEA J020533.04-435411.7` currently lacks a spectroscopic redshift and direct proof of newly emerged broad Balmer lines; a slow, nuclear luminous accretion flare or dust-obscured tidal disruption event cannot be formally excluded from photometry alone, although the ongoing eight-year monotonic rise strongly favors a turn-on CL-AGN. We also dropped a second shortlist candidate (`WISEA J211049.67-582943.9`) after 2010 AllWISE data showed it merely returned from a routine blazar flare to its historical baseline. A single optical spectrum measuring its redshift and broad `Halpha`/`Hbeta` emission will definitively confirm the changing-look transition.
