---
id: roman-1026-bright-star-saturated-flux-recovery
name: 'Roman saturated-flux recovery for bright Gaia DR4 stars in program 1026 (single F146 epoch)'
short_description: 1026 single 101s F146 epoch, 65 bright G<13 stars measured vs Gaia prediction, 61 gated outliers
claim: 'Program 1026 is a single 101.19905 s F146 exposure (2026-10-23T04:04:01-04:05:45 UTC, 18 detectors). For the 65 measured Gaia DR4 G<13 stars inside its footprint (66 in footprint, 1 edge-excluded; see Evidence), L2 aperture fluxes (headline radius 30 px = 3.3 arcsec) are compared with F146 fluxes predicted from Gaia G and BP-RP by a quadratic fit to unsaturated controls (141 control stars measured on the same L2 images, fit scatter 0.042 mag). 61 bright stars pass ALL frozen gates for a saturated-flux-recovery outlier (predicted F146 <= 15.0, R30 recovery < 0.80, at least one DQ-SATURATED pixel within 0.8 arcsec, growth F65/F12 > 1.15, isolated, prediction-validity gate passed); they are tabled below and nowhere else are outliers claimed. This is a single-epoch measurement only: it cannot distinguish saturation loss from a star being faint at that instant by timing, and no variability is claimed for any star.'
claim_type: measurement
status: candidate
kind: bright-star-saturation-recovery
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutouts: []
  cutout_label: null
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-1026-bright-star-saturated-flux-recovery/saturation_recovery.webp
  figure_caption: 'Top left: L2 R30 recovery ratio (measured/predicted) against Gaia-predicted F146 magnitude for unsaturated controls (grey), the G 13-16.5 mid band (orange) and bright G<13 stars (blue); red crosses are the frozen-gate outliers and the dashed line the 0.80 gate. Top right: aperture growth curves normalised by predicted flux (median per sample; red lines individual gated outliers). Bottom: L2 stamps (+DQ counted in the table) for gated outliers (cap 12 shown, 49 further outliers in tables.txt), red circle R30, blue circle 0.8 arcsec. Single epoch: no time axis exists in this figure.'
coords:
  ra_deg: 282.25
  dec_deg: 38.333335
  epoch_mjd: 61336.17006
identifiers:
- Roman program 1026 (CAR-174: Dark Attenuation), F146, target 282.25000 +38.33334
- r0102601001001001001_0001 (the single exposure; 18 detector L2 cal files and L4 catalogues)
- Gaia DR4 gaiadr4.gaia_source 0.80 deg cone on the 1026 target (ESA TAP)
summary_rows:
- label: bright G<13 stars measured on L2
  value: 65
  dim: 'of 66 G<13 Gaia DR4 stars inside the 1026 footprint (497 in the 0.80 deg cone); apertures centred on the Gaia polynomial projection (Amendment A4: catalogue centroids of saturated stars are offset a median 12.9 px from the sky position, vs 0.12 px for controls); 1 bright star excluded because its projected centre falls off the detector edge'
- label: gated saturated-flux-recovery outliers
  value: 61
  dim: 'ALL frozen gates (RULES sec.4): pred F146 <=15.0, ratio R30 <0.80, DQ-SATURATED within 0.8 arcsec, F65/F12 >1.15, isolated, no bright neighbour within 7.2 arcsec'
- label: unsaturated controls
  value: '141 fit / 141 measured'
  dim: 'G 16.5-19 catalogue-unsaturated controls measured on L2; quadratic (F146-G) vs BP-RP fit scatter 0.042 mag, median ratio 0.997, fraction with ratio <0.80: 0.000'
- label: prediction validity gate
  value: PASS
  dim: 'frozen: control scatter <=0.06 mag and median control ratio in [0.97,1.03]; if FAIL no outlier is tabled'
- label: planted test
  value: PASS
  dim: 'synthetic clean star recovered 1.000 at R30 (gate 2%); synthetic saturated+bleed star: R30 recovery 0.663, F65/F12 1.68 (gate fires)'
- label: displaced controls
  value: '1 of 66'
  dim: 'bright Gaia positions shifted +60 arcsec matching bright (aper16 AB<17) catalogue rows within 2 arcsec (real: 51); L2 shifted-pixel apertures median ratio 0.0 (n=117)'
viewer_data:
  export_pill: 'Program 1026: 65 bright stars measured once, 61 gated saturation outliers'
  plot:
    mode: scatter
    x_label: Gaia-predicted F146 AB magnitude
    y_label: L2 F(R30) / predicted flux
    legend_pos: top-right
    series:
    - label: bright G<13 stars (B)
      color: '#2166ac'
      style: points
      points:
      - - 8.79
        - 0.068,
      - - 8.79
        - 0.082,
      - - 8.88
        - 0.092,
      - - 8.90
        - 0.080,
      - - 9.10
        - 0.096,
      - - 9.33
        - 0.097,
      - - 9.71
        - 0.110,
      - - 9.97
        - 0.117,
      - - 9.97
        - 0.129,
      - - 9.98
        - 0.117,
      - - 10.43
        - 0.119,
      - - 10.58
        - 0.117,
      - - 10.59
        - 0.129,
      - - 10.67
        - 0.130,
      - - 10.95
        - 0.126,
      - - 10.95
        - 0.109,
      - - 10.98
        - 0.131,
      - - 11.02
        - 0.147,
      - - 11.14
        - 0.185,
      - - 11.15
        - 0.143,
      - - 11.38
        - 0.150,
      - - 11.43
        - 0.178,
      - - 11.46
        - 0.137,
      - - 11.52
        - 0.205,
      - - 11.54
        - 0.174,
      - - 11.66
        - 0.173,
      - - 11.71
        - 0.156,
      - - 11.76
        - 0.149,
      - - 11.78
        - 0.143,
      - - 11.79
        - 0.153,
      - - 11.86
        - 0.145,
      - - 11.90
        - 0.162,
      - - 11.90
        - 0.149,
      - - 11.92
        - 0.100,
      - - 11.95
        - 0.194,
      - - 12.07
        - 0.147,
      - - 12.13
        - 0.134,
      - - 12.13
        - 0.157,
      - - 12.20
        - 0.170,
      - - 12.21
        - 0.228,
      - - 12.24
        - 0.149,
      - - 12.29
        - 0.230,
      - - 12.35
        - 0.193,
      - - 12.36
        - 0.229,
      - - 12.37
        - 0.149,
      - - 12.37
        - 0.203,
      - - 12.37
        - 0.203,
      - - 12.37
        - 0.209,
      - - 12.39
        - 0.201,
      - - 12.43
        - 0.228,
      - - 12.44
        - 0.164,
      - - 12.45
        - 0.161,
      - - 12.49
        - 0.188,
      - - 12.53
        - 0.162,
      - - 12.62
        - 0.160,
      - - 12.65
        - 0.280,
      - - 12.69
        - 0.185,
      - - 12.78
        - 0.195,
      - - 12.80
        - 0.176,
      - - 12.88
        - 0.173,
      - - 12.91
        - 0.187,
      - - 13.05
        - 0.205,
      - - 13.08
        - 0.164,
      - - 13.10
        - 0.169,
      - - 13.13
        - 0.173
reproduce:
  command: sh findings/code/roman-1026-bright-star-saturated-flux-recovery/run_all.sh
  files:
  - path: findings/code/roman-1026-bright-star-saturated-flux-recovery/RULES.md
    label: 'Frozen rules dated 2026-12-13 (samples, gates, controls, planted test) with amendments A1-A3'
  - path: findings/code/roman-1026-bright-star-saturated-flux-recovery/HANDOFF.md
    label: Handover note with counts, gates, staging and validator results
  - path: findings/code/roman-1026-bright-star-saturated-flux-recovery/run_all.sh
    label: Commands in order, with the load gate (1 worker, start <40, never >=48)
  - path: findings/code/roman-1026-bright-star-saturated-flux-recovery/00_gaia.py
    label: Gaia DR4 canary + cone, PM propagation, L4 catalogue rebuild, sample definitions
  - path: findings/code/roman-1026-bright-star-saturated-flux-recovery/01_plantedtest.py
    label: Synthetic clean/saturated planted test of the aperture-growth pipeline
  - path: findings/code/roman-1026-bright-star-saturated-flux-recovery/02_l2growth.py
    label: Range-request L2 cutouts and aperture growth curves for B/M/C plus shifted controls
  - path: findings/code/roman-1026-bright-star-saturated-flux-recovery/02b_retry.py
    label: One retry pass for the two stars whose first cutout fetch failed on a bucket connection error
  - path: findings/code/roman-1026-bright-star-saturated-flux-recovery/02c_remeasure.py
    label: 'Amendment A4 re-measurement: B/M re-centred on the Gaia polynomial projection (catalogue centroids of saturated stars are offset a median 12.9 px)'
  - path: findings/code/roman-1026-bright-star-saturated-flux-recovery/03_ratios.py
    label: Control-calibrated prediction, validity gate, frozen outlier gates, ratio bins, displaced control
  - path: findings/code/roman-1026-bright-star-saturated-flux-recovery/04_fig_entry.py
    label: Figure, tables bundle and this entry text
  - path: findings/code/roman-1026-bright-star-saturated-flux-recovery/growthlib.py
    label: Aperture-growth and DQ-count library shared by the planted test and the measurement
  - path: findings/code/roman-1026-bright-star-saturated-flux-recovery/calcut.py
    label: L2 range-request cutout reader copied from the LMC search (DQ cache added, Amendment A1)
  - path: findings/code/roman-1026-bright-star-saturated-flux-recovery/common.py
    label: HTTP range helper copied with calcut.py (docstring local path removed)
  - path: findings/code/roman-1026-bright-star-saturated-flux-recovery/tables.txt
    label: 'Fit summary, ratio-by-magnitude bins, all bright-star measurements with gate booleans, Skydex check'
  - path: findings/assets/roman-1026-bright-star-saturated-flux-recovery/saturation_recovery.webp
    label: 'Recovery ratio vs predicted magnitude, growth curves, and L2 stamps for gated outliers'
  repo: null
  data_inputs: 'Roman program 1026 public products (L2 cal range requests and L4 per-detector catalogues via the STScI public bucket, anonymous HTTPS; one 101.19905 s F146 exposure): Gaia DR4 gaiadr4.gaia_source 0.80 deg cone including G<20 (ESA TAP, Sirius-cone canary passed, queried 2026-12-13); Skydex index checked with the project match.py --program 1026 (no 1026 rows in the local index commit a43b032).'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1026 (CAR-174: Dark Attenuation, F146), public products via STScI; Gaia DR4 via ESA TAP'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman WFI commissioning (public release) + Gaia DR4
  release: program 1026 L2/L4 as listed 2026-12-13; Gaia DR4 gaiadr4.gaia_source cone queried 2026-12-13
  usage_rules: Public NASA mission data via STScI; Gaia DR4 via ESA; cite the missions and the archives
known_check:
  date: '2026-12-13'
  sources:
  - 'Skydex index (local build, commit a43b032dac01865d3bb791e4756f8179c93bd615): match.py --program 1026 returned no rows'
  - 'Gaia DR4 phot_variable_flag / ruwe where present were used only to exclude flagged stars from the unsaturated control fit; outlier stars are not dispositioned against Gaia variability tables in this measurement entry (see Left out)'
  result: 'No existing Skydex entry tags program 1026 in the index checked. No SIMBAD or Gaia DR4 vari_summary disposition is claimed per outlier: a flux deficit in one epoch with a saturation signature is a detector measurement, not a new-object claim, so there is no candidate position to disposition beyond the Gaia DR4 source already named in the table.'
reported_to: not yet
---

## Evidence
Program 1026 contains exactly one exposure, so everything below is a single-epoch measurement (see Limits). The measurement chain is: Gaia DR4 bright stars in the footprint; L2 aperture growth curves at those positions; a Gaia-to-F146 prediction calibrated only on unsaturated controls measured on the same L2 images; frozen gates for calling a deficit a saturation-recovery outlier.

**Samples.** The DR4 cone (0.80 deg, G<20) returned 39672 rows; 497 have G<13, of which 66 lie inside the 1026 detector footprint. 65 of those were measured on L2. Aperture centres matter for saturated stars: the catalogue PSF centroid of a saturated B star sits a median 12.9 px (1.4 arcsec) from the Gaia sky position projected through a per-detector quadratic polynomial fit to that detector's catalogue rows (median residual 0.05-0.07 px), whereas for unsaturated controls the same offset is a median 0.12 px - the saturated catalogue centroid is pulled off the core. B and M apertures are therefore centred on the Gaia polynomial projection (Amendment A4, recorded after stamp QA; the earlier catalogue-centred measurements are superseded and not used), and controls keep their catalogue centroids (offset <0.36 px, negligible at R30). One B star and two M stars are excluded because their projected centre falls outside the detector (catalogue centroid within ~10 px of an edge). The mid band (G 13-16.5, 727 in footprint) was measured on the stratified subsample of Amendment A2. Unsaturated controls: 201 provisional catalogue-unsaturated G 16.5-19 stars, 141 measured on L2, 141 passing the DQ-saturated-pixel cut used for the fit.

**Prediction.** On controls, F146(R30) - G is fit as a quadratic in BP-RP (iterative 3.5-sigma clipping, 133 of 141 kept): scatter 0.042 mag, median control recovery 0.997, and 0.0% of controls fall below 0.80. Even/odd-detector split fits are in tables.txt (03_ratios.py): the prediction is a same-image, same-exposure calibration, so a global zeropoint error cancels in the ratio; what remains is colour-term and per-star systematics, bounded by the control scatter. A secondary catalogue-aper16 prediction (scatter 0.033 mag on controls) is reported per star in tables.txt as a cross-check.

**Why the gates are the claim.** A low ratio alone would be ambiguous (a genuinely faint epoch, a colour-term failure for an extreme star, a blend). A star is tabled only if the deficit coincides with the saturation signature (>=1 DQ-SATURATED pixel within 0.8 arcsec) AND the missing flux reappears at larger radius (F65/F12 > 1.15, the bleed/wings growth signature), at a predicted magnitude deep in the saturation regime, with isolation and neighbour cuts, under a passing prediction-validity gate, and after the planted test passed (a planted clean star is recovered at 1.000; a planted saturated star with a bleed column gives R30 recovery 0.663 and growth 1.68, i.e. the gate logic fires on saturation and not on a clean star).

## Saturated-flux-recovery outliers (frozen gates, single epoch)

| Gaia DR4 source_id | RA (deg) | Dec (deg) | det | G | BP-RP | Pred F146 | Ratio R30 | Ratio R65 | F65/F12 | DQ sat (<0.8") | aper16 ratio |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2097109389635827456 | 282.75137 | 38.35752 | 9 | 8.73 | 0.77 | 8.79 | 0.068 | 0.081 | 3.67 | 167 | 0.007 |
| 2097121690422078592 | 282.60443 | 38.37411 | 5 | 9.49 | 1.39 | 8.79 | 0.082 | 0.096 | 4.06 | 166 | 0.010 |
| 2097299570786462080 | 282.06916 | 38.50365 | 14 | 9.96 | 1.75 | 8.88 | 0.092 | 0.107 | 4.13 | 170 | 0.005 |
| 2097119938075404800 | 282.43710 | 38.43691 | 2 | 9.96 | 1.53 | 9.10 | 0.096 | 0.111 | 3.18 | 168 | 0.005 |
| 2097307988922087552 | 282.43164 | 38.45806 | 2 | 9.71 | 1.11 | 9.33 | 0.097 | 0.109 | 2.51 | 171 | 0.012 |
| 2097122961732442368 | 282.77050 | 38.45089 | 9 | 10.23 | 1.24 | 9.71 | 0.110 | 0.124 | 2.22 | 168 | 0.015 |
| 2097117017497611904 | 282.40508 | 38.30786 | 1 | 9.96 | 0.81 | 9.97 | 0.117 | 0.128 | 1.88 | 167 | 0.019 |
| 2097108874241695616 | 282.71628 | 38.32176 | 8 | 10.84 | 1.55 | 9.97 | 0.129 | 0.144 | 2.06 | 175 | 0.016 |
| 2097117017497610112 | 282.39765 | 38.30360 | 1 | 9.94 | 0.79 | 9.98 | 0.117 | 0.131 | 1.93 | 168 | 0.017 |
| 2097126054108858752 | 282.54069 | 38.46638 | 6 | 10.95 | 1.23 | 10.43 | 0.119 | 0.142 | 3.43 | 167 | 0.016 |
| 2097309225872674432 | 282.40918 | 38.52488 | 3 | 10.26 | 0.59 | 10.58 | 0.117 | 0.128 | 1.85 | 167 | 0.024 |
| 2097101761773489536 | 282.68858 | 38.23892 | 8 | 11.05 | 1.18 | 10.59 | 0.129 | 0.143 | 1.78 | 170 | 0.020 |
| 2097302697522602240 | 281.86898 | 38.54004 | 18 | 10.95 | 1.04 | 10.67 | 0.130 | 0.154 | 3.10 | 169 | 0.023 |
| 2097310531542710400 | 282.22604 | 38.49179 | 11 | 10.85 | 0.75 | 10.95 | 0.126 | 0.137 | 1.76 | 166 | 0.043 |
| 2097290499815396864 | 281.90936 | 38.29944 | 13 | 11.01 | 0.86 | 10.95 | 0.109 | 0.131 | 2.52 | 168 | 0.021 |
| 2097287338720490368 | 282.15118 | 38.45863 | 11 | 10.28 | 0.33 | 10.98 | 0.131 | 0.142 | 1.74 | 168 | 0.038 |
| 2097300734718372736 | 282.04916 | 38.56231 | 15 | 11.73 | 1.40 | 11.02 | 0.147 | 0.160 | 1.73 | 171 | 0.052 |
| 2097313795719525248 | 282.29253 | 38.62759 | 12 | 11.60 | 1.18 | 11.14 | 0.185 | 0.218 | 3.21 | 167 | 0.056 |
| 2097294348106064768 | 281.77946 | 38.33422 | 16 | 10.80 | 0.57 | 11.15 | 0.143 | 0.157 | 1.62 | 167 | 0.030 |
| 2097097432446379264 | 282.69860 | 38.07488 | 7 | 11.42 | 0.85 | 11.38 | 0.150 | 0.159 | 1.54 | 167 | 0.047 |
| 2097313108523493120 | 282.29452 | 38.59529 | 12 | 11.44 | 0.82 | 11.43 | 0.178 | 0.207 | 2.55 | 167 | 0.001 |
| 2097100318664383360 | 282.58495 | 38.14301 | 7 | 11.21 | 0.64 | 11.46 | 0.137 | 0.151 | 1.63 | 170 | 0.101 |
| 2097323549584648192 | 282.21260 | 38.58302 | 12 | 12.09 | 1.28 | 11.52 | 0.205 | 0.236 | 2.41 | 170 | 0.070 |
| 2097301593711834624 | 281.92369 | 38.49068 | 18 | 12.14 | 1.31 | 11.54 | 0.174 | 0.198 | 2.37 | 168 | 0.057 |
| 2097107736067068288 | 282.73977 | 38.27100 | 8 | 12.48 | 1.50 | 11.66 | 0.173 | 0.191 | 1.65 | 167 | 0.082 |
| 2097118215789965184 | 282.40150 | 38.36909 | 2 | 12.24 | 1.24 | 11.71 | 0.156 | 0.168 | 1.65 | 167 | 0.020 |
| 2097108633721504128 | 282.71743 | 38.29993 | 8 | 11.40 | 0.56 | 11.76 | 0.149 | 0.162 | 1.56 | 164 | 0.061 |
| 2097306816392068736 | 282.25210 | 38.41614 | 11 | 12.02 | 1.01 | 11.78 | 0.143 | 0.154 | 1.63 | 162 | 0.074 |
| 2097114543596478464 | 282.60096 | 38.27941 | 8 | 11.78 | 0.81 | 11.79 | 0.153 | 0.168 | 1.74 | 161 | 0.059 |
| 2097115780547070080 | 282.57757 | 38.35671 | 5 | 11.73 | 0.72 | 11.86 | 0.145 | 0.156 | 1.59 | 156 | 0.000 |
| 2097109076099568256 | 282.74149 | 38.34145 | 9 | 12.33 | 1.16 | 11.90 | 0.162 | 0.175 | 1.57 | 158 | 0.035 |
| 2097307606666050304 | 282.42301 | 38.45268 | 2 | 11.83 | 0.77 | 11.90 | 0.149 | 0.161 | 1.63 | 152 | 0.094 |
| 2097118117009238528 | 282.36130 | 38.34026 | 1 | 11.72 | 0.67 | 11.92 | 0.100 | 0.106 | 1.44 | 102 | 0.089 |
| 2097311768493651584 | 282.20306 | 38.56959 | 12 | 11.86 | 0.76 | 11.95 | 0.194 | 0.237 | 2.30 | 169 | 0.099 |
| 2097114474877106560 | 282.61430 | 38.26308 | 8 | 11.79 | 0.62 | 12.07 | 0.147 | 0.169 | 1.62 | 151 | 0.010 |
| 2097281012228557184 | 282.13511 | 38.28585 | 10 | 12.23 | 0.90 | 12.13 | 0.134 | 0.151 | 1.80 | 170 | 0.044 |
| 2097312386968601344 | 282.34149 | 38.55065 | 3 | 12.58 | 1.17 | 12.13 | 0.157 | 0.171 | 1.64 | 143 | 0.001 |
| 2097109183477397120 | 282.74862 | 38.35196 | 9 | 12.65 | 1.17 | 12.20 | 0.170 | 0.185 | 1.56 | 147 | 0.115 |
| 2097301975968055808 | 281.82897 | 38.47503 | 17 | 12.79 | 1.28 | 12.21 | 0.228 | 0.258 | 2.01 | 169 | 0.074 |
| 2097280874789604352 | 282.10244 | 38.27100 | 10 | 12.61 | 1.11 | 12.24 | 0.149 | 0.161 | 1.72 | 167 | 0.036 |
| 2097325100072153984 | 282.20172 | 38.60932 | 12 | 12.95 | 1.36 | 12.29 | 0.230 | 0.259 | 2.01 | 171 | 0.107 |
| 2097298054658784640 | 281.91052 | 38.43078 | 17 | 12.39 | 0.85 | 12.35 | 0.193 | 0.237 | 2.28 | 171 | 0.078 |
| 2097313349041655424 | 282.27012 | 38.60016 | 12 | 12.77 | 1.14 | 12.36 | 0.229 | 0.262 | 1.98 | 168 | 0.067 |
| 2097287579237774592 | 282.12175 | 38.46409 | 11 | 11.93 | 0.51 | 12.37 | 0.149 | 0.160 | 1.59 | 122 | 0.001 |
| 2097295580757622656 | 281.75023 | 38.41131 | 17 | 12.98 | 1.32 | 12.37 | 0.203 | 0.229 | 2.00 | 170 | 0.125 |
| 2097301078315760256 | 281.88663 | 38.45937 | 17 | 12.32 | 0.79 | 12.37 | 0.203 | 0.235 | 1.93 | 168 | 0.097 |
| 2097295516337187840 | 281.76413 | 38.39989 | 17 | 12.94 | 1.27 | 12.37 | 0.209 | 0.239 | 1.97 | 168 | 0.072 |
| 2097100657960967168 | 282.55294 | 38.17968 | 4 | 12.27 | 0.73 | 12.39 | 0.201 | 0.218 | 1.73 | 167 | 0.027 |
| 2097102788267448704 | 282.65287 | 38.26883 | 8 | 12.15 | 0.61 | 12.44 | 0.164 | 0.176 | 1.48 | 119 | 0.001 |
| 2097299742585108608 | 281.99450 | 38.44696 | 14 | 12.57 | 0.91 | 12.45 | 0.161 | 0.172 | 1.56 | 114 | 0.000 |
| 2097295069660597120 | 281.79988 | 38.38642 | 17 | 12.45 | 0.79 | 12.49 | 0.188 | 0.214 | 1.90 | 168 | 0.065 |
| 2097117425515983744 | 282.36193 | 38.29538 | 1 | 12.28 | 0.64 | 12.53 | 0.162 | 0.176 | 1.63 | 170 | 0.062 |
| 2097120659629933696 | 282.68233 | 38.33454 | 8 | 12.71 | 0.83 | 12.69 | 0.185 | 0.197 | 1.43 | 98 | 0.000 |
| 2097301116974585856 | 281.83755 | 38.43231 | 17 | 12.67 | 0.73 | 12.78 | 0.195 | 0.227 | 1.90 | 170 | 0.071 |
| 2097126599566131840 | 282.57632 | 38.51292 | 6 | 12.87 | 0.88 | 12.80 | 0.176 | 0.192 | 1.71 | 166 | 0.083 |
| 2097094065192360320 | 282.29631 | 38.28425 | 1 | 12.77 | 0.74 | 12.88 | 0.173 | 0.186 | 1.53 | 166 | 0.015 |
| 2097302388286086144 | 281.83689 | 38.52034 | 18 | 12.56 | 0.57 | 12.91 | 0.187 | 0.205 | 1.67 | 167 | 0.080 |
| 2097294829142433408 | 281.83309 | 38.37013 | 17 | 12.85 | 0.67 | 13.05 | 0.205 | 0.230 | 1.71 | 167 | 0.128 |
| 2097312421328342400 | 282.36059 | 38.56372 | 3 | 12.89 | 0.68 | 13.08 | 0.164 | 0.175 | 1.53 | 80 | 0.000 |
| 2097299536426715520 | 282.05936 | 38.49511 | 14 | 12.78 | 0.58 | 13.10 | 0.169 | 0.185 | 1.53 | 85 | 0.005 |
| 2097115780547069056 | 282.58324 | 38.34709 | 5 | 12.85 | 0.62 | 13.13 | 0.173 | 0.185 | 1.48 | 78 | 0.001 |

61 rows pass every frozen gate in RULES sec.4. Every other bright star fails at least one gate; per-gate failure counts and the full per-star measurements (including every failing star) are in tables.txt. Growth ratios above 1 at large radius do not by themselves prove the full predicted flux is recovered: R65 (7.2 arcsec) can still miss a long bleed trail, and the background annulus (70-85 px) can contain trail flux, so ratio R65 is reported as measured, not corrected.

## Measured
- One exposure: F146, 101.19905 s, 2026-10-23T04:04:00.853-04:05:45.215 UTC, 18 detectors (r0102601001001001001_0001). No second epoch exists in program 1026.
- Gaia DR4 cone: 39672 rows G<20 within 0.80 deg; 66 G<13 stars in the footprint; 65 measured on L2. Catalogue rows rebuilt: 160795 across 18 detectors.
- Controls: 141 measured, 141 in the fit; scatter 0.042 mag; median ratio 0.997; aper16 cross-check scatter 0.033 mag.
- Recovery by predicted-magnitude bin (controls, mid band, bright band) is in tables.txt (ratio_bins.csv): the transition from full recovery to deficit occurs where the frozen gates expect saturation, which is the population-level evidence; individual outliers additionally require the per-star DQ and growth signatures.
- Negative controls: displaced (+60 arcsec) bright Gaia positions match 1 of 66 bright-catalogue rows within 2 arcsec (real positions: 51); L2 apertures shifted by 182 px in y from each bright star give median shifted/predicted flux 1.127949947827655e-05 over 117 placements (background-level, as required).
- Planted test: clean synthetic recovered 1.000 at R30 (frozen tolerance 2%); saturated synthetic 0.663 at R30 with F65/F12 1.68. PASS.
- Skydex index program check (--program 1026): no rows (local index commit a43b032).

## Inferred
- For the gated outliers, the flux missing inside 3.3 arcsec at this epoch is consistent with saturation in the 101 s F146 exposure, with additional flux recovered in the wings/bleed at larger radius. The recovery fraction at R30 (and R65) is a measured single-epoch quantity for this exposure time and filter; it is not a general Roman saturation correction and no correction is applied to any catalogue flux here.
- The unsaturated-control calibration transfers to bright stars only through the fitted colour term; stars with extreme BP-RP outside the control range (0.0-2.5) or with missing BP/RP are excluded from the outlier table by the frozen colour gate, however large their deficit.

## Confidence
High for the measurement chain (same-image control calibration, planted-test pass, per-star DQ + growth signatures, displaced/shifted negative controls at background level). The weak points are stated in Limits: single epoch, colour-term extrapolation, and bleed flux beyond R65 / inside the background annulus.

## Limits (single epoch, stated throughout)
- Program 1026 has one 101 s epoch. A deficit at that instant cannot be separated by timing from intrinsic variability (e.g. an eclipsing or spotted star caught faint, or Gaia mean G being unrepresentative): the outlier label rests on the co-located saturation signature (DQ pixels + growth), not on repeatability. No period, amplitude or variability claim is made, and gated outliers must not be read as variable stars.
- Gaia G/BP/RP are mission-mean magnitudes; a variable bright star can produce a ratio outlier that the DQ/growth gates would only pass if it also saturated - and a bright variable that saturated is exactly the population this entry tables as a detector measurement, with cause beyond the signature not asserted.
- Edge exclusion: stars whose Gaia-projected centre falls off the detector (1 of 66 B stars, 2 of the measured M subsample) are not measured; their catalogue rows sit within ~10 px of an edge and a centred aperture would be mostly off-chip. They are counted in the samples paragraph, not silently dropped.
- Bleed trails longer than the stamp/annulus (half 90 px, background annulus 70-85 px) are not fully recovered by R65; ratios at large radius are lower bounds on recovered flux in that sense. Neighbour flux inside large apertures is controlled by the isolation/neighbour gates, not by modelling.
- progress-muse.md and PLAN_BACKGROUND.md: not present on this host (checked 2026-12-13); dedup is by program/observable plus the Skydex program check above.

## Left out
- Catalogue PSF/aper fluxes as the headline measurement: used only as the aper16 cross-check column. The headline is L2 pixel aperture growth, per the task.
- SIMBAD and Gaia DR4 vari_summary per-outlier dispositions: not queried. These stars are known Gaia DR4 sources with a single-epoch detector measurement; there is no new object to disposition. (Gaia variability flags were used only to keep flagged stars out of the control fit.)
- A second epoch, other programs, and unsaturated short-exposure recalibration: program 1026 has no second epoch; cross-program recovery curves are outside this task.
- Mid-band (G 13-16.5) individual outliers: the mid band is reported as population bins only (Amendment A2 subsample); the frozen outlier table is for G<13 by task definition.
- Rectangular bleed-trail photometry and trail-length modelling: growth curves to R85 are reported; a dedicated trail aperture would be a follow-up measurement, not retro-fitted here.

## Open questions
- Do other Roman commissioning programs show the same R30 recovery fraction at the same predicted F146 in exposures of other lengths? That comparison would turn this single-exposure measurement into a saturation curve; it is not made here.
- For gated outliers with ratio R65 still well below 1, how much flux lies beyond 7.2 arcsec in the bleed trail? A trail-masked large-aperture sum on wider stamps would answer it for this epoch.

## Reproduce
Code and rules are staged under findings/code/roman-1026-bright-star-saturated-flux-recovery/ (run_all.sh lists the commands in order; RULES.md is the dated frozen rule set with amendments). Inputs: program 1026 L2/L4 public products from the STScI bucket (anonymous HTTPS; L2 read by range requests, L4 catalogues fetched one detector at a time and deleted after extraction), Gaia DR4 cone via ESA TAP (canary-gated), and the Skydex index. Python 3.12 with numpy, pandas, scipy, matplotlib, Pillow, requests and pyarrow. The script chain is 00_gaia.py, 01_plantedtest.py, 02_l2growth.py, 02b_retry.py, 02c_remeasure.py, 03_ratios.py, 04_fig_entry.py; the planted test runs before any L2 measurement in run_all.sh order, and 03 re-checks the planted verdict before any outlier is marked. 02c supersedes the B/M rows of 02 at Gaia-projected centres (Amendment A4); controls are measured once by 02.

## Corrections
None yet.
