---
parent: tyc-7182-1579-1-gaia-dr4-ellipsoidal-compact-companion
id: albireo-confirms-moving-second-spectrum
title: "albireo confirms the second spectrum moving opposite the giant (K2 = 16 km/s), but its Ca II line ratios do not match a star"
kind: follow-up
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-17
summary: "A template-free albireo scan of the 71 RVS spectra confirms extra cool light moving opposite the giant: K2 = 16 (12-22) km/s with K1 = 65.25 fitted. 4 of 6 control giants show none. Its Ca II line ratios match no star or injected star, so part of it may be gas."
coords:
  ra_deg: 152.29321
  dec_deg: -36.58114
evidence:
  - label: Extra light, no template
    value: "albireo faint-companion scan: D = 179.6 at the DR4 K1, where 30 companion-free resimulations peak at ≤ −228.4; matches ~7% of the light injected. Not an artifact of the second-star method"
  - label: Control giants
    value: "4 of 6 show no extra light (D < 0 at every K2), including the two that method flagged at 13–17σ; one looks like a real SB2 (K2 44 ≈ K1 42, D 481); one has a large near-still component (D 3462)"
  - label: Motion
    value: "K1 and K2 trade off. Fitted together: K1 65.25, K2 16 (12–22) km/s. Moving beats still by ln L 10.7; on a control at S/N 17 an injected moving star gives 6.4 and an injected still one 0.1"
  - label: Temperature
    value: "Templates of 4000–6500 K fit best (χ² 3261–3918; 7953 with no lines); 7000 / 9000 / 10000 K are worse by Δχ² 589 / 3218 / 3766. No Paschen lines, so not an A star"
  - label: Ca II triplet ratios
    value: "8500/8544 = 0.35 ± 0.03 and 8664/8544 = 0.70 ± 0.04. Templates: 0.52–0.56 / 0.88–0.89; six injected stars: 0.54–0.76 / 0.81–0.92; a control SB2's companion: 0.51 / 0.91; thin Ca II gas: 0.11 / 0.55"
  - label: Masses from the spectra alone
    value: "At the parent's i = 66.6°: giant 0.40–0.94, companion 2.19–2.80 M☉ (K2 12–22 km/s); f(M) = 1.208 M☉ with the fitted K1"
images:
  figure: findings/followups/tyc-7182-1579-1-gaia-dr4-ellipsoidal-compact-companion/assets/albireo-confirms-moving-second-spectrum/audit.webp
  figure_caption: "(a) albireo's evidence for extra light against its semi-amplitude K2, relative to the giant alone, at five values of the giant's K1: the preferred K2 falls from 28 to 2 km/s as K1 rises. (b) The best fit of each model against K1: giant alone, giant plus extra light moving opposite it (best K2), giant plus extra light standing still. (c) How much better the moving fit is than the still one, K1 fitted, for TYC 7182-1579-1 and for sources injected into a control giant's spectra at the same S/N. (d) The extra-light spectrum albireo recovers (K1 65.25, K2 16), with its 1σ band, as a share of the total flux; dotted: Ca II; triangles: Paschen lines that an A star would show. (e) Ca II triplet line ratios of the extra light (three solutions) against BOSZ templates, fake stars injected into control spectra, the companion of a control binary, and Ca II gas. (f) The same scan for the six control giants of the second-star follow-up (grey), each at its own K1."
plot:
  mode: scatter
  x_label: "Giant's K1 (km/s), held fixed in albireo's scan of the 71 Gaia DR4 RVS spectra"
  y_label: "2 ln L relative to the best giant-alone fit"
  legend_pos: top-left
  series:
    - label: "Giant + extra light moving opposite it (best K2)"
      color: "#c0392b"
      style: line+points
      points:
        - [63.5, 98.5]
        - [64.25, 174.5]
        - [64.5, 189.8]
        - [64.75, 200.4]
        - [65.0, 206.0]
        - [65.25, 206.7]
        - [65.5, 203.5]
        - [65.75, 195.0]
        - [66.0, 179.3]
        - [66.5, 136.6]
        - [67.5, -8.2]
    - label: "Giant + extra light standing still"
      color: "#2471a3"
      style: line+points
      points:
        - [63.5, 29.9]
        - [64.25, 124.6]
        - [64.5, 146.0]
        - [64.75, 163.5]
        - [65.0, 175.8]
        - [65.25, 183.0]
        - [65.5, 185.3]
        - [65.75, 181.9]
        - [66.0, 171.4]
        - [66.5, 134.5]
        - [67.5, -8.2]
reproduce:
  command: python3 -I findings/followups/tyc-7182-1579-1-gaia-dr4-ellipsoidal-compact-companion/code/albireo-confirms-moving-second-spectrum/audit.py
  files:
    - path: findings/followups/tyc-7182-1579-1-gaia-dr4-ellipsoidal-compact-companion/code/albireo-confirms-moving-second-spectrum/audit.py
      label: Offline audit (numpy; seconds) printing every quoted number; --figure draws the diagnostic plot
    - path: findings/followups/tyc-7182-1579-1-gaia-dr4-ellipsoidal-compact-companion/code/albireo-confirms-moving-second-spectrum/rebuild.py
      label: Rebuilds every table from the Gaia DR4 archive with albireo (about 20 minutes, plus 16 for the calibration)
    - path: findings/followups/tyc-7182-1579-1-gaia-dr4-ellipsoidal-compact-companion/code/albireo-confirms-moving-second-spectrum/stars.csv
      label: Target and six control giants, with circular orbits fitted to their DR4 epoch velocities
    - path: findings/followups/tyc-7182-1579-1-gaia-dr4-ellipsoidal-compact-companion/code/albireo-confirms-moving-second-spectrum/scan_controls.csv
      label: albireo's statistic D against K2 for all seven stars at their DR4-velocity K1
    - path: findings/followups/tyc-7182-1579-1-gaia-dr4-ellipsoidal-compact-companion/code/albireo-confirms-moving-second-spectrum/scan_k1_grid.csv
      label: Target, log marginal likelihoods on a grid of K1 and K2, and for the giant alone
    - path: findings/followups/tyc-7182-1579-1-gaia-dr4-ellipsoidal-compact-companion/code/albireo-confirms-moving-second-spectrum/subsets.csv
      label: Target, halves of the data and Ca II masked
    - path: findings/followups/tyc-7182-1579-1-gaia-dr4-ellipsoidal-compact-companion/code/albireo-confirms-moving-second-spectrum/extra_light_spectra.csv
      label: Recovered extra-light and giant spectra for three solutions
    - path: findings/followups/tyc-7182-1579-1-gaia-dr4-ellipsoidal-compact-companion/code/albireo-confirms-moving-second-spectrum/template_match.csv
      label: Recovered spectra matched against BOSZ templates (χ², velocity, light, v sin i)
    - path: findings/followups/tyc-7182-1579-1-gaia-dr4-ellipsoidal-compact-companion/code/albireo-confirms-moving-second-spectrum/cat_ratios.csv
      label: Ca II triplet line strengths and ratios
    - path: findings/followups/tyc-7182-1579-1-gaia-dr4-ellipsoidal-compact-companion/code/albireo-confirms-moving-second-spectrum/injections.csv
      label: Fake companions added to two control giants and recovered by the same scan
    - path: findings/followups/tyc-7182-1579-1-gaia-dr4-ellipsoidal-compact-companion/code/albireo-confirms-moving-second-spectrum/inject_profile.csv
      label: The moving-versus-still test with K1 fitted, on a control with injected sources
    - path: findings/followups/tyc-7182-1579-1-gaia-dr4-ellipsoidal-compact-companion/code/albireo-confirms-moving-second-spectrum/calibration.csv
      label: albireo's own injection-recovery calibration of the target's scan
  data_inputs: "ESA Gaia DR4 DataLink EPOCH_SPECTRUM_RVS and EPOCH_PARAMETERS_RVS_SINGLE of TYC 7182-1579-1 and the six control giants of second-star-in-the-spectra; Gaia DR4 TAP (source flags, nss_two_body_orbit). Tools: albireo commit 02dd285 with BOSZ 2024 R = 50,000 model spectra."
---

## Findings

**The second set of lines is real, and it moves opposite to the giant, as a companion's would.** albireo finds it with a method that shares nothing with the second-star follow-up and needs no template. The control giants that troubled that follow-up mostly come out clean. **One property doesn't fit a normal star: the relative strengths of its three Ca II lines.** So the spectra show something on the companion's orbit, but not yet that it is a star's surface.

### What I did

albireo's faint-companion scan disentangles the 71 epoch spectra into a giant and a second component, with both spectra free. The giant's orbit is held fixed, and the second component moves as −K2 times the giant's velocity curve. The statistic D compares the evidence for a second component at each K2 with that for the giant alone. A static source appears as K2 → 0. I ran the same scan on the six bright control giants of the second-star follow-up, and on fake stars added to two of them.

### Measured

- **Extra light is there.** At the giant's K1 from DR4 velocities (64.25 km/s), D = 179.6. In 30 albireo resimulations without a companion, D never exceeded −228.4. Companions injected at 2 / 4 / 7 / 11% of the light (with the giant's own line pattern) give median D of −230 / −105 / 140 / 781, so the signal matches about 7%.
- **Most controls are clean.** Four of the six controls have D < 0 at every K2, including the two that the second-star method flagged at 13–17σ (844176650958726144 and 486148348965519360). One (1272856855736663040) has a strong second spectrum at K2 = 44 ≈ K1 = 42 km/s, with photospheric line ratios; it looks like a real double-lined binary. One (5345306191114022272) has a very large component that barely moves (D = 3462 at K2 = 8), something else again. The target's detection is not a property of bright giants in general.
- **K1 and K2 must be fitted together.** With K1 held at 62.5, 64.25 or 67.5 km/s, the preferred K2 is 34, 24 or 2. Fitting K1 for each model:

| Model | Best K1 (km/s) | 2 ln L over giant alone |
|---|---|---|
| Giant alone | 63.50 | 0 |
| + extra light standing still | 65.50 | 185.3 |
| + extra light moving opposite | 65.25 (K2 = 16) | 206.7 |

- **The motion holds up against a calibration.** Moving beats still by ln L = 10.7, with K2 = 16 km/s (12–22 within Δln L = 2). I ran the same test on a control at the target's S/N with fake sources holding 8% of the light. A star moving at K2 = 16 gives 6.4 (K2 recovered as 16); a still star gives 0.1; nothing added gives 0.0. The target behaves like the moving case. All seven subsets of the data (each field of view, each half in time, alternate transits, no deblended transits) prefer motion, but halves do so only weakly (ΔD 1.0–15.7 at fixed K1), and their K2 ranges from 4 to 22 km/s.
- **This agrees with the second-star follow-up,** which found K1 = 65.4 ± 0.5 and K2 = 18 ± 4. The DR4 velocities (K1 = 64.25) are pulled low by the blend, so f(M) rises from 1.154 to 1.208 M☉.
- **The extra light is cool.** Templates of 4000–6500 K fit it best (χ² 3261–3918, against 7953 with no lines). 7000, 9000 and 10000 K are worse than the best of them by 589, 3218 and 3766. There are no Paschen lines, so this is not an A star. The implied share of the light is 5–10%, depending on the template.
- **It is seen only through Ca II, as any star would be here.** Masking ±4 Å around the three Ca II lines removes the detection (D = −119.0). A fake 8% star added to a control at S/N 17 disappears the same way (D 105.0, then −98.5 once masked).
- **Its centre-of-mass velocity is consistent with the giant's.** Its lines sit 6.0 km/s blue of the giant's (±2.4 from halves of the data). Fake companions with no offset come back 1.0–4.5 km/s blue, so the offset is not significant.

### The Ca II line ratios

The three Ca II lines of the extra light have strength ratios 8500 / 8544 = 0.35 ± 0.03 and 8664 / 8544 = 0.70 ± 0.04. The still solution and the one at the DR4 K1 give the same (0.31–0.37, 0.67–0.72). The same measurement gives:

| Spectrum | 8500 / 8544 | 8664 / 8544 |
|---|---|---|
| TYC 7182-1579-1 extra light | 0.35 ± 0.03 | 0.70 ± 0.04 |
| BOSZ templates, 4500–6500 K, giants to dwarfs | 0.52–0.56 | 0.88–0.89 |
| Fake 5750 K stars recovered from two controls (6) | 0.54–0.76 | 0.81–0.92 |
| Companion of the control binary 1272856855736663040 | 0.51 ± 0.03 | 0.91 ± 0.04 |
| Ca II gas, optically thin | 0.11 | 0.55 |

Both ratios are lower than in every star and every recovered fake star; 8664 / 8544 is 2.9σ below the lowest. They lie towards gas in which the Ca II lines are not saturated.

### Inferred

- **A companion orbits the giant with K2 ≈ 16 km/s,** so the giant has 0.18–0.34 of the companion's mass. From the spectra and the parent's i = 66.6° alone, the giant has 0.40–0.94 M☉ and the companion 2.19–2.80 M☉. The second-star follow-up's tighter values (giant 0.21–0.51, companion 1.78–2.36) add Roche-lobe, spin and radius constraints.
- **What carries the moving lines is less certain.** A cool star is the simplest reading. It also fits the ultraviolet excess and the colour dependence of the tidal signal in the second-star follow-up. But the line ratios don't look like a star's. Two explanations remain:
  - Part of the absorption could come from gas moving with the companion, such as a stream or disc fed by the tidally distorted giant. That would not need the companion to be luminous.
  - A fitting systematic specific to this strongly distorted giant could distort the extra light's lines. The fake stars test the method on other giants, not this one.
- **So the RVS spectra strengthen the case for a massive companion on the giant's orbit.** They do not yet show that its light is a star's.

### Caveats

- albireo's scan uses independent pixels, but the RVS spectra have a lag-one noise correlation of about 0.24. Formal likelihood differences are therefore too large. That is why the comparisons above are checked against fake sources added to real control spectra.
- The light fractions are assumed (0.89 / 0.11). Only light × line depth is observable, so the light shares quoted come from matching templates or injections.
- The line ratios come from three Gaussians fitted to a regularised, disentangled spectrum. Fake stars come back with 8500 / 8544 between 0.54 and 0.76, so that ratio carries about ±0.1 of method scatter. 8664 / 8544 is steadier (0.81–0.92).
- Only two control giants received fake companions. The line ratios could not be tested on fakes in the target's own spectra, which already contain the signal.
- The orbit is taken as circular, as the parent found it.

**Best next test.** Take a high-resolution spectrum near quadrature, ideally two at opposite quadratures. Cover Ca II H&K, Na D, Hα and the Ca II triplet. A stellar companion shows a full set of metal lines that shift by 2K2 ≈ 24–44 km/s between quadratures. Gas shows strong lines such as Ca II and Na D, possibly with emission, without the weak metal lines.

**Credit.** The system, its orbit and the stripped-giant reading are from the parent by @SinatrasC with Paradigma Discovery Well. The second spectrum, its speed and the control giants are from second-star-in-the-spectra by @carpati360. Analysis by Tharindu Jayasinghe with albireo, with Claude (Anthropic) as the analysis agent. Data: ESA Gaia DPAC; BOSZ 2024 model spectra.
