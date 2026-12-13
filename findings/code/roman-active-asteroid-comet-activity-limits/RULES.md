# Pre-Registered Search Rules & Pass/Fail Cuts (`comets_new`)

- **Frozen Date (UTC)**: `2026-12-12T13:30:00Z`
- **Workspace**: `agy/comets_new/`
- **Scope**: Two novel cometary-activity searches across public Nancy Grace Roman Space Telescope WFI commissioning data (all 53 programs, 2026-09-14 to 2026-12-08):
  - **Channel A**: Active Asteroids (Main-Belt Comets), Centaurs, Cometary-Orbit Asteroids ($T_J < 2.8$), Near-Ecliptic Known Asteroids (`1083`, `1020`, `1086`, `1049`, `1053`, `1054`, `1060`, `1061`), and Blind Uncatalogued Moving Tracklets in multi-exposure ecliptic stares.
  - **Channel B**: Complete JPL SBDB comet catalog (~4,000+ comets, including all 2024–2026 discoveries, hyperbolic $e \ge 1.0$ / interstellar objects such as `3I/ATLAS = C/2025 N1`, and any updates/additions beyond the 983-row MPC `CometEls.txt` of 2026-12-11) + live MPC `CometEls.txt` across ALL 53 Roman commissioning programs.
- **Explicit Exclusion / Positive Control**: Known active comet **C/2024 R4 (PANSTARRS)** (already published on Skydex in `roman-commissioning-comet-activity-candidate`, PR 693) is **excluded from new claims** and used exclusively as a **blind positive control** to validate the motion-convolved coma & tail-wedge pipeline.

---

## 1. Ephemeris & Observer Geometry Rules

1. **Roman L2 Observer State**: Every prediction and known-object match MUST use Roman's actual heliocentric ICRF state `(R, V)` derived from L2 `_wcs.asdf` `meta.ephemeris` plus JPL Horizons Sun barycentric state (with light-time correction). Geocentric predictions are never used for matching (only as an optional diagnostic control).
2. **Stage-1 All-Program Screen (Channels A1 & B)**:
   - Daily Roman L2 trajectory (Earth + calibrated anti-sunward L2 offset, margin 1.8 deg around visit midpoint + intra-visit excursion + 60 s timing allowance) screens all ~4,000+ SBDB comets + live MPC comets + all Centaurs (`class=CEN`) + known Active Asteroids/MBCs + $T_J < 2.8$ cometary asteroids against all 7,524 `WFI_IMAGE` visit-boundary exposures across all 44 imaging programs.
   - Stage-2 exact intersection downloads the actual L2 `_wcs.asdf` files for every flagged visit and tests the light-time-corrected Roman-observer position (verified via JPL Horizons Sun-centered state vectors / `-211` ephemerides) against each detector's exact `wcsinfo.s_region` polygon.
3. **Channel A2 Near-Ecliptic Known-Asteroid & Tracklet Discovery**:
   - Query JPL `sb_ident.api` (two-pass, exact Roman heliocentric `xobs-hel`) on ecliptic pointings of `1083` (Capricornus, $|\beta| = 0.03^\circ$), `1020` ($|\beta| < 12^\circ$), `1086` ($|\beta| < 4^\circ$), `1049` (COSMOS, $|\beta| = 9^\circ$), and selected visits of `1053`, `1054`, `1060`, `1061`.
   - Independently run a blind linear moving-tracklet finder on L4 catalogs of multi-exposure ecliptic stares (`1083` Capricornus and `1020` ecliptic fields): $\ge 3$ detections, velocity $0.5\text{--}120\text{ arcsec/hr}$, linear RMS residual $< 0.35\text{ arcsec}$, $S/N \ge 15$.

---

## 2. Motion-Convolved PSF & Coma/Tail Metrics (Frozen Before Unblinding)

1. **Empirical Local Field-Star PSF ($P_0$)**:
   - For each `(prog, exp, det, filt)` containing a target, select $N_* \in [10, 40]$ isolated, unsaturated stars in the **same detector and same exposure** ($S/N \ge 30$, no neighbor within 18 px, detector edge margin $\ge 45\text{ px}$, matched within $\pm 3.0\text{ mag}$ where available).
   - Extract $61 \times 61\text{ px}$ cutouts, subtract local $3\sigma$-clipped median sky from $r \in [22, 29]\text{ px}$, shift-align via subpixel flux-weighted centroiding, normalize by $r = 4\text{ px}$ flux, and compute the sigma-clipped median PSF $P_0$.
2. **Exact Sky-Plane Motion Kernel Convolution ($P_{\text{mot}} = P_0 \otimes K_{\vec{v}}$)**:
   - Compute the target's exact intra-exposure detector pixel displacement $(\Delta x, \Delta y) = (v_x, v_y) \times t_{\text{exp}}$ using the local WCS Jacobian (`gwcs`) and JPL/tracklet sky-plane rate $(v_\alpha, v_\delta)$.
   - Build a $10\times$-oversampled unit-normalized line-segment kernel $K_{\vec{v}}$ of length $L = \sqrt{\Delta x^2 + \Delta y^2}$ pixels along the trail vector.
   - Convolve BOTH the median PSF ($P_{\text{mot}} = P_0 \otimes K_{\vec{v}}$) AND **every individual control star stamp** ($S_{i,\text{mot}} = S_i \otimes K_{\vec{v}}$) with $K_{\vec{v}}$ to establish the exact empirical null distribution of trailed point sources.
3. **Adaptive Core & Halo Apertures**:
   - Inner core radius $r_{\text{in}} = \max(4.0,\; 0.5 L + 2.5)\text{ px}$.
   - Outer coma aperture radius $r_{\text{out}} = \max(14.0,\; 0.5 L + 10.0)\text{ px}$ (capped at $20.0\text{ px}$).
   - Sky annulus: $r \in [r_{\text{out}} + 5.0,\; r_{\text{out}} + 11.0]\text{ px}$ (3$\sigma$-clipped median, with any catalogued neighbor $> 3\sigma$ masked).
   - Also record standard $G_{16/4} = F(16)/F(4)$ for direct comparison with PR 693.
4. **Activity Statistics**:
   - **Growth-Curve Excess**: $G = F(r_{\text{out}}) / F(r_{\text{in}})$,
     $$\Delta G_{\text{mot}} = G_{\text{obj}} - \text{median}_i\!\left(G(S_{i,\text{mot}})\right), \qquad Z_G = \frac{\Delta G_{\text{mot}}}{\sqrt{\sigma_{G,\text{phot}}^2 + \sigma_{G,\text{ctrl}}^2}}$$
     where $\sigma_{G,\text{ctrl}} = \max(1.4826\,\text{MAD}_i(G(S_{i,\text{mot}})),\; 0.015)$.
   - **Perpendicular-to-Trail Width Excess**: Second-moment Gaussian-weighted width $\sigma_\perp$ perpendicular to the velocity vector (immune to along-track trailing errors):
     $$\Delta \sigma_\perp = \sigma_{\perp,\text{obj}} - \text{median}_i\!\left(\sigma_\perp(S_{i,\text{mot}})\right), \qquad Z_\perp = \frac{\Delta \sigma_\perp}{\sigma_{\perp,\text{ctrl}}}$$
   - **PSF-Subtracted Tail-Wedge Excess**: Subtract scaled $P_{\text{mot}}$ (matched in $r \le r_{\text{in}}$) to obtain residual stamp $R = I_{\text{obj}} - \alpha P_{\text{mot}}$. Measure mean surface brightness in $r \in [r_{\text{in}}+1,\; r_{\text{out}}+3]\text{ px}$ across four $60^\circ$-wide azimuthal sectors:
     - `anti_solar`: $\text{PA}_{\text{anti-}\odot} \pm 30^\circ$
     - `neg_vel`: $\text{PA}_{-\vec{v}} \pm 30^\circ$
     - `perp_ctrl` (90°-rotated control): $\text{PA}_{\text{anti-}\odot} \pm 90^\circ$ ($\pm 30^\circ$)
     - `sunward_ctrl` (opposite-wedge control): $\text{PA}_{\odot} \pm 30^\circ$
     Compute $Z_{\text{anti}}$, $Z_{-\vec{v}}$, $Z_{\text{perp}}$, $Z_{\text{sun}}$ normalized by the robust pixel-to-pixel residual scatter scaled by $1/\sqrt{N_{\text{eff}}}$ (calibrated empirically on the control-star residuals!).

---

## 3. Frozen Candidate Pass/Fail Cuts

A moving object passes as a **cometary-activity candidate** iff it passes ALL of C1–C6:
- **C1 (Clean Detection & Isolation)**:
  - Core $S/N(r_{\text{in}}) \ge 15.0$.
  - Detector edge margin $\ge 45\text{ px}$; no saturated or bad-core DQ pixels inside $r \le 3\text{ px}$.
  - Isolated: no static source in L4 catalog (or off-epoch reference) within $r \le 18\text{ px}$ brighter than $0.15 \times F_{\text{obj}}$, and no bright star ($AB < 16$) within $35\text{ px}$.
- **C2 (Motion-Convolved Coma or Tail Excess)**:
  - **Path 2a (Symmetric/Radial Coma)**: $\Delta G_{\text{mot}} \ge 0.15$ AND $Z_G \ge 5.0$ AND $\Delta \sigma_\perp \ge 0.15\text{ px}$ ($Z_\perp \ge 3.0$); **OR**
  - **Path 2b (Directed Tail)**: ($Z_{\text{anti}} \ge 5.0$ OR $Z_{-\vec{v}} \ge 5.0$) AND exceeds BOTH `perp_ctrl` and `sunward_ctrl` by $\ge 3.0\sigma$.
- **C3 (Multi-Exposure Repeatability)**:
  - If observed in $\ge 2$ clean exposures: excess must repeat with consistent sign in $\ge 2$ exposures ($Z \ge 3.0$ individually, or combined $Z_{\text{comb}} \ge 5.0$ with individual exposures mutually consistent and free of cosmic-ray/diffraction-spike artifacts). Single-exposure-only candidates are flagged `SINGLE_EXP_UNCONFIRMED` and cannot be claimed as confirmed activity.
- **C4 (Background-Galaxy Overlap Veto)**:
  - Inspect the **exact target epoch sky coordinate** $(\alpha_{\text{ep}}, \delta_{\text{ep}})$ in (a) another Roman exposure taken when the moving object was $\ge 15''$ away (where available), AND (b) static public imaging (Legacy Survey DR10 / Pan-STARRS1 / Gaia DR4 / Roman L3 coadd).
  - If a static background galaxy or faint star lies within $3.0''$ and contributes $> 25\%$ of the excess annulus flux, **VETO (`FAIL_BG_GALAXY`)**.
- **C5 (Persistence / Latent-Image Veto)**:
  - Run `agy/common/latent_check_agy.py` on all surviving detection-exposure pairs. Any `FAIL_LATENT` exposure is rejected.
- **C6 (Novelty & Cross-Validation)**:
  - Check `agy/common/skydex_agy.py` (excluding C/2024 R4 from new claims) and `agy/common/crossval_registry.py` + JPL Horizons verification.

---

## 4. Controls, Positive Control, & Synthetic $Af\rho$ Injections

1. **Empirical Negative Controls**:
   - Matched-magnitude same-detector field stars convolved with the exact same motion kernel $K_{\vec{v}}$ (report false-positive rate under C2!).
   - 90°-rotated (`perp_ctrl`) and opposite-wedge (`sunward_ctrl`) azimuth controls on every measured moving object.
2. **Blind Positive Control**:
   - Run the EXACT frozen pipeline on **C/2024 R4 (PANSTARRS)** (program 1087, `r0108702036001001016_0001` det18 `f146` and `r0108702036001001017_0002` det16 `f146`) and verify C2 recovery.
3. **Synthetic $1/r$ Coma Injections ($Af\rho$ Calibration)**:
   - Inject synthetic point nucleus + $1/r$ dust coma ($\Sigma(r) \propto Af\rho / r$, truncated at $r_{\max} = 30\text{ px}$, convolved with empirical $P_0 \otimes K_{\vec{v}}$) into real empty-sky regions of Roman L2 `_cal.asdf` frames across:
     - $Af\rho \in \{1, 3, 10, 30, 100\}\text{ cm}$
     - Nucleus $AB \in \{17, 19, 21, 23\}$
     - Reference geometry ($r_h = 2.5\text{ au}, \Delta = 2.0\text{ au}$, plus velocity $v = 0, 20, 40\text{ arcsec/hr}$)
   - Report empirical recovery fraction $f_{\text{rec}}(Af\rho, m_{\text{nuc}})$ and per-object $5\sigma$ $Af\rho$ upper limits (cm) for all non-active movers!

---

## Amendments Log
- **Amendment 1 (`2026-12-13T01:53:00Z`, BEFORE unblinding science survivors)**: Initial synthetic $1/r$ coma injection calibration on deep `f146` Roman frames (294 s) revealed that brightness-matching PSF control stars down to $AB > 21$ admitted resolved faint background galaxies into the control-star pool, biasing $G_{\text{ctrl,med}}$ upward by $+0.11$ and inflating $\sigma_{G,\text{ctrl}}$ to $0.68$. Accordingly, the empirical PSF & motion-convolved control-star pool is restricted to the bright unsaturated stellar locus ($AB \in [16.5, 21.2]$, $S/N \ge 45$, nearest neighbor $\ge 24\text{ px}$, initial $0.85 < G_{14/4} < 1.35$, iterative $2.5\sigma$ clip on $G_{14/4}$ and $\sigma_\perp$), while target photometric noise is propagated directly from the L2 `err` + sky annulus variance. Zero science-target survivors were unblinded prior to this fix.
