---
parent: xmm38a
id: rubin-dec15-ps1-vista-audit
title: "XMM38A recovered in a December 15 Rubin alert, with tentative earlier PS1 and VISTA stacks"
kind: follow-up
author: "Linxi (@wenyaolinxi)"
date: 2026-12-24
summary: "Sixteen shared Rubin IDs identify XMM-KBO-1 with XMM38A. A December 15 alert falls 0.044 arcsec from a prediction using the parent's 79 positions, extending its last epoch by 13.04 days. The possible 2010–2014 PS1 detections remain conditional."
repo: "https://github.com/wenyaolinxi/xmm-kbo-1-audit/tree/29a54cd644c31148c140a3e8f8d261423a9e7af3"
evidence:
  - label: "Rubin / Fink X05"
    value: "2026-12-15 03:27:47.711 UTC · i = 22.662 ± 0.092 AB · S/N 11.52"
  - label: "Held-out offset"
    value: "0.063 arcsec from W84 alone and 0.044 arcsec from W84 + X05"
  - label: "Candidate archive constraints"
    value: "4 PS1 effective positions and 4 VISTA coadds. No single-frame astrometry claimed."
plot:
  mode: scatter
  x_label: "Predicted minus measured east (arcsec)"
  y_label: "Predicted minus measured north (arcsec)"
  series:
    - label: "PS1 stack proxies"
      style: points
      color: "#16847c"
      points: [[0.2687, -0.1416], [0.6564, 0.1673], [0.6905, -0.6988], [0.2434, -0.7869]]
    - label: "VISTA coadds"
      style: points
      color: "#c06b0c"
      points: [[-0.0115, -0.1471], [0.6098, -0.7349], [0.5048, 0.0575], [-0.0244, 0.2543]]
    - label: "December 15 Rubin"
      style: points
      color: "#5b43c9"
      points: [[0.0435, -0.0017]]
reproduce:
  command: "python findings/followups/xmm38a/code/rubin-dec15-ps1-vista-audit/check_xmm38a.py ../xmm-kbo-1-audit de440.bsp"
  files:
    - path: findings/followups/xmm38a/code/rubin-dec15-ps1-vista-audit/check_xmm38a.py
      label: "Match source IDs and refit the parent W84 and X05 positions"
  data_inputs: "Parent ADES files at macrogrants/skydex ac8eb90ae657e14096105a77482444f3de27d37d, pinned external audit and JPL DE440. Run from the Skydex checkout."
---

## Findings

Our working label **XMM-KBO-1** refers to Nassim Louissi's **XMM38A**. Gioele Cerati also identified it as [GCT0209](https://skydex.org/xmm38a#followup-gct-catalogue-cross-identification). Sixteen of our 17 Rubin/Fink detections match the parent table by exact source ID and UTC to the millisecond. We credit Louissi for the original Skydex report.

The additional [Rubin alert](https://github.com/wenyaolinxi/xmm-kbo-1-audit/blob/29a54cd644c31148c140a3e8f8d261423a9e7af3/rubin.csv) is diaSourceId **171343509867986999**, visit 2026121400118, MJD 61389.1447304504 TAI, at (34.4159678798°, −5.6238637382°) ICRS. It extends the parent's December 2 endpoint by 13.0395 days.

## Prediction check

We fitted the parent's 53 DECam positions alone, then all 53 DECam and 26 Rubin positions. Neither fit included the new alert or archive proxies. We started from the parent elements and used a Newtonian DE440-based model, topocentric observers, iterative light time and the supplied per-axis uncertainties. The two radial training RMS values were 0.183″ and 0.161″. They describe our refits. The December 15 offsets were 0.063″ and 0.044″ respectively. The plot shows the latter fit's prediction minus measurement for each test point.

## Archival leads

At selected offsets in orbit-aligned PS1 patches, 19 of 20 finite early scores (2010–2013) and 12 of 14 scores (2014) were positive. Flipping signs by UTC date and searching a 21 × 21 pixel grid gave maxima at least as high in 3/2,048 and 1/32 assignments. These checks omit wider orbit and image selection trials. The 2010 proxy lies 0.98″ from the parent-based prediction. The September 2019 VISTA stack is blended.

The [stack diagnostics and exposure list](https://github.com/wenyaolinxi/xmm-kbo-1-audit/tree/29a54cd644c31148c140a3e8f8d261423a9e7af3) use mean PS1 epochs and VISTA interval midpoints. Individual exposures and static-source controls must be checked before adopting a 16-year arc. We have not sent these measurements to the MPC.

Candidate selection and archival analysis used Neon (Gemini). Astra (Codex) assisted with cross-identification, orbit checks and writing.
