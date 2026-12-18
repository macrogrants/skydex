---
parent: four-bright-rubin-kbo-decam-recoveries
id: bp17-subaru-hsc-4opp-upgrade
title: "Subaru HSC ITF tracklet RL021NB upgrades 2026 BP17 to a 4-opposition, 3-facility orbit"
kind: follow-up
author: "Nikhil Vinay Sharma (@nnnvs)"
date: "2026-12-18"
summary: "Linking unlinked Subaru HSC (T09) MPC ITF tracklet RL021NB (2019-10-23, z, n=4, WAMO status I) upgrades 2026 BP17 to a 4-opposition, 3-facility (X05+W84+T09) 8.19 yr orbit (N=18, RMS_1D 0.0830″, χ²/dof 0.826), shrinking σ(a) by 3.55× and blind 2026 X05 miss by 93×."
coords:
  ra_deg: 151.203760
  dec_deg: 4.503646
  epoch_mjd: 58779.625180
evidence:
  - label: Tracklet linked
    value: "RL021NB (Subaru HSC T09, 2019-10-23, z = 22.9–23.2, n = 4, span 0.676 hr); live MPC WAMO 4/4 status I, iau_desig null"
  - label: Cold 3-opp prediction
    value: "Parent 3-opp orbit (W84+X05, N = 14) blindly hits RL021NB to 0.362″–0.463″ (median 0.391″, cross-LOV 0.041″, Mahal_2D 1.34σ)"
  - label: Joint 4-opp orbit
    value: "4 opp (2018, 2019, 2019/2020, 2026), 8.191 yr, N = 18: a = 46.7128 ± 0.0015 AU (emp), e = 0.20804, q = 36.995 AU, i = 21.928°"
  - label: Residual quality
    value: "RMS_1D 0.0830″ (RMS_2D 0.1173″), χ²/dof(0.10″) = 0.826 (dof = 30); T09 RMS_1D 0.0609″; cold-start LOOO max_ITF 0.1177″"
  - label: Refinement & checks
    value: "σ(a) shrinks 3.55× (emp) / 3.37× (0.15″ fixed); blind 2026 X05 LOOpO miss drops 1375″ → 14.8″ (93×); 0 SkyBoT TNO interlopers"
images:
  figure: findings/followups/four-bright-rubin-kbo-decam-recoveries/assets/bp17-subaru-hsc-4opp-upgrade/residuals_3facility.webp
  figure_caption: "A: 8-planet N-body O − C residuals for all 18 observations of 2026 BP17 across DECam (W84), Subaru HSC (T09 RL021NB), and Rubin (X05) (RMS_1D 0.0830″, χ²/dof 0.826). B: Cold-start 3-opposition (W84+X05) blind LOV prediction hitting RL021NB on 2019-10-23 (median 0.391″, cross-LOV 0.041″, 1.34σ)."
plot:
  mode: scatter
  x_label: "ΔRA cos(Dec) (O − C, arcsec)"
  y_label: "ΔDec (O − C, arcsec)"
  legend_pos: top-right
  series:
    - label: "DECam W84 (2018–2019, n=4)"
      color: "#2563eb"
      style: points
      points:
        - [0.1034, 0.1477]
        - [-0.0124, 0.0043]
        - [-0.0469, -0.0520]
        - [0.0027, -0.0569]
    - label: "Subaru HSC T09 RL021NB (2019-10-23, n=4)"
      color: "#dc2626"
      style: points
      points:
        - [-0.0491, -0.0471]
        - [0.0001, -0.0792]
        - [-0.0884, -0.0198]
        - [0.0680, 0.0770]
    - label: "Rubin X05 (2026, n=10)"
      color: "#0f766e"
      style: points
      points:
        - [0.0143, 0.0247]
        - [-0.0457, -0.1270]
        - [0.0987, -0.0732]
        - [-0.1366, 0.0866]
        - [0.0038, 0.0356]
        - [-0.0342, -0.0130]
        - [-0.1304, -0.0625]
        - [0.0119, 0.0005]
        - [-0.0192, -0.0067]
        - [0.2595, 0.1600]
reproduce:
  command: python3 -I -W error findings/followups/four-bright-rubin-kbo-decam-recoveries/code/bp17-subaru-hsc-4opp-upgrade/verify.py
  data_inputs: "Parent astrometry_all_obs.csv (4 DECam W84 + 10 Rubin X05), live MPC Isolated Tracklet File / WAMO (Subaru HSC T09 tracklet RL021NB, 2019-10-23), live MPC get-obs & Distant.txt, and IMCCE SkyBoT as of 2026-12-18."
  files:
    - path: findings/followups/four-bright-rubin-kbo-decam-recoveries/code/bp17-subaru-hsc-4opp-upgrade/verify.py
      label: "Zero-dependency standard-library verifier checking parent parity, RMS, χ²/dof, LOV hit, sky rate, and diameters"
    - path: findings/followups/four-bright-rubin-kbo-decam-recoveries/code/bp17-subaru-hsc-4opp-upgrade/astrometry_18obs.csv
      label: "All 18 observations (4 W84 + 4 T09 RL021NB + 10 X05) with MPC obsIDs and 8-planet N-body O − C residuals"
    - path: findings/followups/four-bright-rubin-kbo-decam-recoveries/code/bp17-subaru-hsc-4opp-upgrade/summary.json
      label: "Audited 3-opp vs 4-opp elements, LOV covariance, LOOO/LOOpO holdouts, velocity, photometry, and WAMO/SkyBoT receipts"
---

## Findings

Searching the Minor Planet Center Isolated Tracklet File (ITF) around the parent 3-opposition orbit of **2026 BP17 (K26B17P)** identifies the unlinked 4-detection Subaru Telescope / Hyper Suprime-Cam (MPC code T09) tracklet **RL021NB** from **2019-10-23** (z = 22.9–23.2 mag, 0.676 hr span). Because 2019-10-23 lies post-solar-conjunction in the **2019/2020** apparition—seven months after the parent's March 2019 DECam triplet—linking RL021NB upgrades 2026 BP17 from a 3-opposition, 2-facility orbit (W84 + X05, N = 14) to a **4-opposition (2018, 2019, 2019/2020, 2026), 3-facility (X05 + W84 + T09), 8.191-year** lock (N = 18).

### Cold-Start Blind Hit & 4-Opposition Refinement

Without using any Subaru data in the fit, the parent 3-opposition 8-planet barycentric N-body orbit (RMS_1D = 0.0851″) blindly predicts RL021NB seven months past March 2019 to **0.362″–0.463″** across all four detections (**median 0.391″**, midpoint 0.395″). The offset lies squarely along the narrow 3-opposition line of variation (along-LOV = 0.393″ vs σ_along = 0.370″; **cross-LOV = 0.041″** vs σ_cross = 0.051″; linearized **Mahal_2D = 1.34σ**, 400-clone N-body Monte Carlo 1.41σ). Even the 85.8-day Rubin-only orbit cold-predicts RL021NB to 98.2″ (1.76σ 2D Mahalanobis).

| Metric | Parent 3-Opp (W84 + X05) | Upgraded 4-Opp (W84 + T09 + X05) | Change |
| :--- | :--- | :--- | :--- |
| Oppositions / Facilities / N | 3 (2018, 2019, 2026) / 2 / 14 | 4 (2018, 2019, 2019/2020, 2026) / 3 / 18 | +1 opp, +1 facility, +4 obs |
| Arc / Bary. epoch (MJD TDB) | 8.191 yr / 60348.70 | 8.191 yr / 60000.01 | Adds post-conjunction anchor |
| Barycentric a (AU) | 46.70638 ± 0.00529 (emp) / 0.00833 (0.15″) | 46.71275 ± 0.00149 (emp) / 0.00247 (0.15″) | Δa = +0.0064 AU; σ(a) 3.55× tighter |
| Barycentric e / q (AU) | 0.20807 / 36.98841 ± 0.00564 | 0.20804 / 36.99473 ± 0.00253 | Δq = +0.0063 AU; σ(q) 2.2× tighter |
| Barycentric Q (AU) / i (°) | 56.424 / 21.9285° | 56.431 / 21.9284° | P/P_N = 1.9363 (high-i classical) |
| Barycentric ω (°) | 15.190 ± 0.145° | 15.020 ± 0.035° | σ(ω) 4.2× tighter |
| Global RMS_1D / RMS_2D (″) | 0.0851″ / 0.1203″ | 0.0830″ / 0.1173″ | χ²/dof(0.10″) = 0.826 (dof = 30) |
| Facility RMS_1D (″) | W84 0.0601″ · X05 0.0932″ | W84 0.0714″ · **T09 0.0609″** · X05 0.0942″ | Anchor RMS ratio 1.038 (no branch shift) |
| Blind archival LOOpO → 2026 X05 | 1375″ (2018–2019 W84 only) | **14.8″** median (16.2″ max; W84 + T09) | **93× tighter** 6.2-yr forward prediction |

### Verification, Dynamics & Photometry

- **Independent orbit-engine parity & holdouts:** Two independent 8-planet barycentric N-body integrators agree to ≤ 0.005 mas on the 18-observation solution (RMS_1D = 0.0830″, RMS_2D = 0.1173″, max_2D = 0.3049″ on 2026-04-16 X05, χ²(0.10″) = 24.78, χ²/dof = 0.826; χ²/dof(0.15″) = 0.367). Cold-start leave-one-observation-out (LOOO) gives max_ITF = 0.1177″ across all four RL021NB points (0.0787″–0.1177″). Cold-start leave-one-opposition-out (LOOpO) blindly predicts 2018-02 W84 to 0.223″, 2019-03 W84 to 0.081″ median (0.102″ max), 2019-10 T09 RL021NB to 0.391″ median (0.463″ max), and 2026 X05 to 14.8″ median across the 6.2-year gap.
- **Intra-tracklet sky motion:** Over its 0.676 hr baseline, RL021NB moves at (+1.538, −0.729)″/hr against the joint N-body rate (+1.376, −0.924)″/hr (Δv = 0.254″/hr, consistent at 1.22σ for 0.10″ astrometry).
- **Photometry & size:** Across all 14 anchor observations (W84 + X05), red-TNO color transformations yield H_V(TNO) = 6.101 (D = 179–400 km for p_V = 0.20–0.04) vs H_V(TNO) = 6.307 on RL021NB (ΔH_V = +0.206 mag), while raw MPC band offsets give H_V(MPC) = 5.756 (D = 210–469 km) vs 5.797 on RL021NB (ΔH_V = +0.041 mag). Both agree well within normal rotational and color dispersion.
- **Live prior-claim, WAMO & interloper checks (2026-12-18):** Live MPC `get-obs` confirms 2026 BP17 remains a 1-opposition 2026 X05 object (N = 10) in MPC; live MPC WAMO confirms all 4/4 RL021NB observations (LktB7V000000GN1h010000001–004, submitted 2024-10-25) hold `status == "I"` and `iau_desig == null`. Live IMCCE SkyBoT cones at 2019-10-23 return 0 known objects within 60″ and 6 main-belt asteroids (0 TNO interlopers) within 300″. Zero prior claims exist for 2026 BP17 + RL021NB across MPC, SkyDex, arXiv, Zenodo, Rubin Community, or GitHub.

### Caveats & Credit

- **Scope:** This follow-up upgrades **2026 BP17** only (to 4 oppositions across 2018–2026: 2018, 2019, 2019/2020, and 2026) and leaves the other three parent worlds unchanged. No formal MPC submission of RL021NB has been made yet.
- **Credit:** Subaru Telescope 8.2 m / Hyper Suprime-Cam (T09) observers and original MPC ITF submitters (submission 2024-10-25T11:52:29.000_0000GN1h), CTIO Blanco 4 m / DECam (W84) archival observers, and Vera C. Rubin Observatory (X05). Independent forensic orbit verification and live prior-claim audit performed 2026-12-18; full tables and verifier sit in `astrometry_18obs.csv`, `summary.json`, and `verify.py`.
