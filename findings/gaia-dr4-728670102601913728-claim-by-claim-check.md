---
id: gaia-dr4-728670102601913728-claim-by-claim-check
name: An independent check of Gaia DR4's dipper 728670102601913728
short_description: 'Claim-by-claim recheck of a deep dipper; dips recur in a 109.1 d window, are chromatic, and are a quasi-period'
subtitle: Gaia DR4 728670102601913728 = AllWISE J102546.80+270316.3 · new code · Gaia DR4 epoch photometry and astrometry, ZTF, PS1, ATLAS, ASAS-SN, Catalina, WISE
claim: 'A claim-by-claim check with new code of the dipper Gaia DR4 728670102601913728 (Jimenez Alba 2026). Its dips recur in a window every 109.1 d, as J. Wolk and D. Manastireanu reported. The dimming is chromatic, not grey, as D. Manastireanu found: BP lost more light than RP in all 9 Gaia DR4 dimming events, with reddening per magnitude of dimming 0.149 +- 0.008 (event bootstrap), 3.5 times below interstellar. Shifting whole seasons at random gives a false-alarm probability of 0.0005 over 20-400 d (100,000 trials); a second null agrees. Against an ephemeris fitted to the same seasons, the window kept its phase in 19 of 20 seasons from 2006 to 2025 (17 with clear contrast), and an ephemeris fitted through 2023 July matched the next two seasons (49% of nights dimmed in the window, 12% opposite). Since 2025 September all 3 episodes below half flux have fallen near the opposite phase while shallower dips continued in the original window, as C. Buccellato reported. The recurrence is a quasi-period, not a clock. Constant third light is below 11% (dip depth), and below 0.75% at 10 mas for an unresolved, stationary companion (Gaia astrometry). The 12 um flux in the WISE beam is about 8 times the photosphere, a colour shared by at most 1 of 15,436 field twins; a background source at this position has not been excluded. Most nights come from light curves compiled by Jimenez Alba (2026). A decision rule fixed in the paper tests the original (2027 January 13) and shifted (2027 March 7) windows through 2027 March. Paper and code: doi:10.5281/zenodo.25165545.'
claim_type: independent check of a community discovery and of community follow-ups (re-derivation with new code)
kind: dipper-star
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 156.444968
  dec_deg: 27.054524
identifiers:
- Gaia DR4 728670102601913728
- AllWISE J102546.80+270316.3
- doi:10.5281/zenodo.25165545
images:
  figure: findings/assets/gaia-dr4-728670102601913728-claim-by-claim-check/figure.webp
  figure_caption: 'Four checks of Gaia DR4 728670102601913728. (a) Nightly flux relative to the normal level from six public surveys (1682 nights, 2005-2026); dashed: 25% dimming. (b) BP-RP reddening against G dimming for the 60 Gaia DR4 transits with G, BP and RP; solid: fit (slope 0.149); dashed: interstellar dust (0.52). (c) Fraction of nights dimmed by more than 25%, folded on the full-span 109.1 d ephemeris; dashed: all-phase average. (d) Circular mean phase of the dimmed nights in each season (band: +-0.2 cycles); orange: seasons outside the window; open circles: seasons without clear contrast; triangles: nights below half the normal flux.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Recurrence
  value: dips in a window every 109.1 d; false-alarm probability 0.0005 over 20-400 d
  dim: phase kept in 19 of 20 seasons 2006-2025; an ephemeris fitted through 2023 July matched the next two seasons; a quasi-period, not a clock
- label: Colour
  value: chromatic, not grey; reddening 0.149 +- 0.008 per magnitude of dimming
  dim: 3.5 times below interstellar; BP lost more light than RP in all 9 Gaia DR4 dimming events
- label: Phase jump
  value: since 2025 September all 3 episodes below half flux near the opposite phase
  dim: shallower dips continued in the original window (as C. Buccellato reported)
- label: The star that dims
  value: constant third light < 11% (dip depth); < 0.75% at 10 mas (Gaia astrometry)
  dim: for an unresolved, stationary companion
- label: 12 um excess
  value: about 8 times the photosphere in the WISE beam
  dim: shared by at most 1 of 15,436 field twins; a background source not excluded
- label: Next windows
  value: 2027 January 13 (original) and 2027 March 7 (shifted)
  dim: decision rule fixed in the paper, through 2027 March
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch photometry, epoch astrometry and catalogue rows (ESA archive); ZTF (IRSA); Pan-STARRS1 DR2 (MAST); ATLAS, ASAS-SN and Catalina light curves from the public repository of Jimenez Alba (2026) at a pinned commit; AllWISE and 2MASS for the star and 15,453 Gaia DR3 twins. Code: gaia_dr4_dipper_check_code.zip at doi:10.5281/zenodo.25165545.'
credit:
  observed_by: ESA Gaia (DPAC); ZTF; Pan-STARRS1; ATLAS; ASAS-SN; Catalina Sky Survey; WISE; 2MASS
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'First listed as a dimming star with an infrared excess by Frostbyrne (2026); detailed report, data and scripts by David Jimenez Alba (Skydex gaia-dr4-728670102601913728). The 108.8 d recurrence and Gaia companion limits: J. Wolk; the 109.2 d window, chromatic extinction and NEOWISE pairing: D. Manastireanu; the fixed photocentre and the 2025 half-cycle jump: C. Buccellato. ATLAS listed the star as an irregular variable with a 103 d periodogram peak (Heinze et al. 2018). Independent re-derivation: Varun Mathur.'
data:
  survey: Gaia DR4 + ZTF + PS1 + ATLAS + ASAS-SN + Catalina + AllWISE
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - Skydex gaia-dr4-728670102601913728 (Jimenez Alba) and its follow-ups (Wolk, orbital period and audit; Buccellato; Lehmann; Shapley; amritaballurkar)
  - Skydex gaia-dr4-728670102601913728-small-grains-dipping-since-1930s (Mathur, dust and photographic history)
  - Public GitHub pull requests of D. Manastireanu and C. Buccellato to the repository of Jimenez Alba (2026 December 10); Heinze et al. 2018 (ATLAS variables)
  result: 'The star, the recurrence, the chromatic dimming and the 2025 phase jump were all reported first by others (credited above). This entry is an independent re-derivation with new code; it uses none of the earlier scripts or derived numbers, but most nights come from light curves compiled by Jimenez Alba (2026).'
reported_to: Zenodo preprint doi:10.5281/zenodo.25165545 (2026-12-13).
---

## Scope
- Tests five statements: the dips are real and deep; they are grey; the star that dims is the star that is seen; the dips are aperiodic; there is a 12 um excess.
- Results: real and deep (89% of the light blocked in the deepest Gaia transit; 29% of nights dimmed by more than 25%); not grey; constant third light below 11%; not aperiodic but a quasi-period; the 12 um flux in the WISE beam is about 8 times the photosphere, with a background source not excluded.
