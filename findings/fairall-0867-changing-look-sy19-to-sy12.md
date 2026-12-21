---
id: fairall-0867-changing-look-sy19-to-sy12
name: Fairall 0867
batch_count: null
short_description: "Changing-look turn-on of Fairall 0867 from Seyfert 1.9 to 1.2, matching mid-IR brightening and a 2023 Gaia alert."
claim: "Fairall 0867 transitioned from a Seyfert 1.9 in 2004 (6dFGS) to a Seyfert 1.2 in 2023 (WiFeS/OzSSy1), with broad Halpha luminosity rising ~8.3x (Halpha_br/Halpha_nr 2.16 to 21.7, ~10x) and broad Hbeta/Hgamma/He I prominent alongside recurring two-episode mid-IR brightening (1.17 mag brighter in W2, 2014-2024) and X-ray variability spanning 2010-2021."
claim_type: link
kind: changing-look-agn
uat:
  - Seyfert galaxies
  - X-ray active galactic nuclei
  - Active galactic nuclei
  - Time domain astronomy
moving: false
discoverer: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
discovered_date: "2026-12-20"
viewer: data-plot
images:
  cutout: null
  fov_arcsec: 36
  survey: legacy
  blink_surveys:
    - dss2
    - legacy
    - unwise
coords:
  ra_deg: 290.810361
  dec_deg: -49.417116
  epoch_mjd: null
identifiers:
  - "Fairall 0867"
  - "Fairall 867"
  - "FRL 867"
  - "PGC 63157"
  - "LEDA 63157"
  - "6dFGS g1923145-492501"
  - "SMSS 480173095"
  - "2MASS J19231448-4925015"
  - "WISEA J192314.48-492501.6"
  - "Gaia DR3 6658977498278088832"
  - "1eRASS J192314.3-492502"
  - "3eRASS J192314.3-492501"
  - "XMMSL1 J192314.2-492507"
  - "XMMSL2 J192314.2-492510"
  - "XMMSL3 J192314.2-492510"
  - "AT 2023svq"
  - "Gaia23ckf"
  - "GLADE+ 1174471"
summary_rows:
  - label: redshift
    value: "0.0592"
    dim: "d_L = 274 Mpc"
  - label: spectral shift
    value: "Sy 1.9 -> Sy 1.2"
    dim: "2004 -> 2023"
  - label: Halpha_br / Halpha_nr
    value: "2.16 -> 21.7"
    dim: "~10x"
  - label: W2 surge (2014-2024)
    value: "-1.17 mag"
    dim: "two episodes"
  - label: eRASS:1 / XMMSL (2011)
    value: "3.51x"
    dim: "1.4-1.6x vs 2010"
viewer_data:
  plot:
    mode: scatter
    title: "Fairall 0867 mid-infrared W2 light curve, 2010 and 2014-2024"
    x_label: "Year"
    y_label: "W2 (Vega mag, brighter downward)"
    y_invert: true
    annotations:
      - {x: 2010.258, y: 11.155, text: "WISE 2010, W2 = 11.16", align: left}
      - {x: 2014.764, y: 11.8498, text: "Oct 2014 trough, W2 = 11.85", align: left}
      - {x: 2024.261, y: 10.6788, text: "Apr 2024 peak, W2 = 10.68", align: right}
    series:
      - label: "WISE 2010 single epoch, W2"
        color: "#6b7280"
        style: points
        points:
          - [2010.258, 11.155]
      - label: "NEOWISE-R 3-star differential W2, 20 visits (2014-2024)"
        color: "#257de0"
        style: line
        points:
          - [2014.764, 11.8498]
          - [2015.256, 11.7935]
          - [2015.747, 11.5938]
          - [2016.261, 11.5605]
          - [2016.73, 11.5705]
          - [2017.257, 11.4785]
          - [2017.717, 11.3628]
          - [2018.255, 11.0137]
          - [2018.704, 11.0615]
          - [2019.26, 11.255]
          - [2019.709, 11.109]
          - [2020.257, 11.1418]
          - [2020.706, 11.175]
          - [2021.255, 11.214]
          - [2021.707, 11.1355]
          - [2022.259, 11.3218]
          - [2022.708, 11.3187]
          - [2023.256, 11.0478]
          - [2023.705, 10.9558]
          - [2024.261, 10.6788]
reproduce:
  command: "python3 findings/code/fairall-0867-changing-look-sy19-to-sy12/verify.py"
  files:
    - path: findings/code/fairall-0867-changing-look-sy19-to-sy12/verify.py
      label: Standard-library script that recomputes every number quoted in the claim and summary rows
    - path: findings/code/fairall-0867-changing-look-sy19-to-sy12/neowise_w1w2.csv
      label: WISE 2010 epoch and 20 NEOWISE-R differential W1/W2 visits (2014-2024)
    - path: findings/code/fairall-0867-changing-look-sy19-to-sy12/xray_fluxes.csv
      label: XMM-Newton Slew and eROSITA DR1/DR2 0.2-2.3 keV fluxes (2010-2021)
    - path: findings/code/fairall-0867-changing-look-sy19-to-sy12/spectral_inputs.csv
      label: Published 6dFGS (2004) and OzSSy1 (2023) line measurements used for the line ratios
    - path: findings/code/fairall-0867-changing-look-sy19-to-sy12/searches.json
      label: Literature and catalogue cross-check log
  repo: null
  data_inputs: "Public 6dFGS DR3, OzSSy1 (2026MNRAS.tmp.2113A), WISE/NEOWISE-R, XMM-Newton Slew (XMMSL1/2/3), eROSITA DR1/DR2, and Gaia DR3 archives."
credit:
  observed_by: "6dFGS, ANU 2.3m WiFeS (OzSSy1), XMM-Newton, SRG/eROSITA, WISE/NEOWISE, Gaia"
  measured_by: "Hon et al. (2025), Amrutha et al. (2026), and this entry"
  found_by: "Josh Ludan (@JMRLudan), with AI agents (Claude, Gemini)"
data:
  survey: "eROSITA DR1/DR2, XMM-Newton Slew, WISE/NEOWISE-R, 6dFGS, OzSSy1, Gaia DR3"
  release: "Public archival releases"
  usage_rules: "Standard public-archive acknowledgements apply."
known_check:
  date: "2026-12-20"
  sources:
    - "ADS full-text and bibcode search"
    - "OzSSy1 catalogue and paper text (Amrutha+2026)"
    - "Amrutha+2024, Hon+2022, Hon+2025, Sazonov+2024, eRO-ExTra (SIMBAD unavailable: CDS 404, CfA timeout)"
    - "OzSSy1 sect. 6.4.4; 2026NatCo..17.2385A text and source data; changing-look database arXiv:2607.25839; NED reference list; public bright-transient tracker (Gaia23ckf)"
  result: "Hon+2025 (2025MNRAS.536.3611H) classifies the 2004 6dFGS spectrum as AGN1.9 and OzSSy1 (arXiv:2606.27675) the 2023 WiFeS spectrum as Sy 1.2; OzSSy1 expects its atlas to hold most type 1.9 to 1.x changing-look AGN but names none. The 6dFGS turn-on search 2024MNRAS.535.2322A covers only -45 < Dec < 0 deg and 2026NatCo..17.2385A excludes type 1.9 Seyferts; neither lists this object, nor do Hon+2022, Wolf+2020, the changing-look database of arXiv:2607.25839, NED (8 catalogue refs), ADS full text (0 hits) or Skydex. Gaia23ckf/AT 2023svq (2023TNSTR2302....1H) is listed as type \"CV\" on a public transient tracker (2026-12-20); TNS and SIMBAD were not queried. Full log: findings/code/fairall-0867-changing-look-sy19-to-sy12/searches.json."
reported_to: "not yet"
---

## Plain-language summary
Combining two southern spectroscopic surveys shows that Fairall 0867 turned on from a Seyfert 1.9 in 2004 into a bright Seyfert 1.2 in 2023, a changing-look active galactic nucleus (CL-AGN) not previously reported individually. The brightened nucleus is consistent with a 2023 Gaia alert (AT 2023svq / Gaia23ckf) that a public transient tracker still lists as a cataclysmic variable ("CV").

## Introduction
Changing-look AGNs switch between obscured and broad-line states on multi-year timescales, probing accretion instabilities and circumnuclear dust. Fairall 0867 (z = 0.0592, d_L = 274 Mpc) appears in both 6dFGS and OzSSy1; OzSSy1 expects its atlas to contain most type 1.9 to 1.x transitions but names none, and neither paper reports this object's 2004-to-2023 change or links it to its multi-epoch X-ray and mid-IR variability.

## Methods
We combined 6dFGS DR3 (2004-09-04; Hon et al. 2025) and WiFeS/OzSSy1 (2023-08-09; Amrutha et al. 2026) spectra with XMMSL1/2/3, eROSITA DR1/DR2, 3-star differential NEOWISE-R photometry (2014–2024, checked with matched apertures), and 2010 WISE/AllWISE baseline photometry (low-quality single frames consistent with AllWISE). Because OzSSy1 references equivalent widths to the AGN-only continuum while Hon et al. (2025) uses the total continuum, we rely on continuum-matched and narrow-line ratios, and set a 2004 broad Hbeta limit by fitting a fixed-width (3622 km/s) Gaussian to the public 6dFGS spectrum.

## Results
Over 18.9 yr, narrow [O III] 5007 stayed steady to +0.05 dex while broad Halpha luminosity rose ~8.3x, broad Hbeta emerged, and broad Hgamma and He I became prominent (OzSSy1 log M_BH/M_sun = 7.41–7.74 across seven virial estimators). WISE/NEOWISE-R and X-rays show recurring, two-episode activity rather than a single rise from quiescence: bright in 2010 (W2 = 11.16; XMMSL 1.50–1.76×10^-12 erg cm^-2 s^-1, 0.2–2.3 keV-scaled), fainter in Oct 2011 (XMMSL 0.70±0.25×10^-12) and Oct 2014 (W2 = 11.85), recovering in Mar 2017 (1.27±0.47×10^-12) to peak in Apr 2020 (eRASS:1 2.46±0.17×10^-12), dipping in 2020–2022 (eRASS:2+3 0.76x, 2.8σ; W2 = 11.32), and peaking in Apr 2024 (W2 = 10.68).

| Quantity | 2004 / Early | 2020–2024 | Change |
|---|---:|---:|---:|
| Optical type | AGN 1.9 | Sy 1.2 | Turn-on |
| Halpha_br/Halpha_nr | 2.16±0.95 | 21.7±0.9 (lum) | ~10x |
| log L(Halpha_br) [erg s^-1] | ~41.10±0.19 | 42.02±0.004 | +0.92 dex |
| Hbeta_br/[O III] | 0.20±0.08 | 3.29 (+0.25/-0.02 dex) | >7.3x vs 3σ UL |
| W2 [mag] | 11.16 (2010) / 11.85 (2014) | 10.68 (Apr 2024) | −1.17 vs 2014 |
| F_0.2-2.3 [10^-12 erg cm^-2 s^-1] | 1.50±0.51, 1.76±0.56 (2010) / 0.70±0.25 (2011) / 1.27±0.47 (2017) | 2.46±0.17 | 3.51x vs 2011 |

## Discussion
OzSSy1 extracts its spectra in a 6.7″ aperture matching the 6dFGS fibre, and with [O III] steady to +0.05 dex, the ~10x rise in broad-to-narrow Halpha and the >7x rise in broad Hbeta/[O III] far exceed the aperture, seeing and detection-threshold effects OzSSy1 cautions about for type 1.9 transitions; PSF/matched-aperture mid-IR photometry also excludes a G = 17.96 star 6.65″ north. Caveats are the 3.4-yr age and recurring nature of the activity (eRASS:1 sits only 1.4–1.6x above 2010) and OzSSy1's broad-Hbeta fit flag (its primary broad Hbeta component hit the width limit and was dropped, leaving a +0.25 dex upper error), although broad Hgamma, He I and Halpha confirm the broad-line state. A new optical spectrum covering Hbeta–Halpha would test whether the Sy 1.2 state persists past the April 2024 mid-IR peak.
