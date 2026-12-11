---
id: gaia-dr4-compact-object-claims-audit
name: '63 community "new black holes" from Gaia DR4''s first week: none established'
short_description: 'Audit of Gaia black-hole and neutron-star claims: no new black hole among 63 community candidates'
subtitle: 23 arXiv papers + 48 Zenodo/Skydex records re-derived against Gaia DR3/DR4 · 63 first-week black-hole claims · 251 neutron-star claims
claim: 'An audit of the 2022-2026 Gaia black-hole and neutron-star companion claims, re-derived from the authors'' own tables against the Gaia DR3/DR4 orbits, finds that none of the 63 black-hole claims posted by the community in Gaia DR4''s first week establishes a new black hole (2 had already been published by Gaia''s team, 41 have doubtful orbits, visible companions or lower masses, 20 are undecided) and that 205 of 251 community neutron-star claims have Gaia-only 3-sigma mass floors below 1.38 solar masses with the tentative DR4 parallax bias; most published masses reproduce.'
claim_type: audit
kind: black-hole-and-neutron-star-claims-audit
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: data-plot
identifiers:
- doi:10.5281/zenodo.25103966
summary_rows:
- label: first-week black-hole claims
  value: 0 of 63 established
  dim: 2 already published by Gaia's team · 22 spurious or marginal orbits · 13 luminous or not excluded · 6 in the NS/massive-WD range · 20 undecided
- label: community neutron-star claims
  value: 205 of 251 below 1.38 M☉ at 3σ
  dim: Gaia-only floors with the tentative DR4 parallax bias; about 155 without it; 189-230 allowing for screening errors
- label: published masses
  value: most reproduce
  dim: 177/177 Shahaf et al. (2022) rows; 118/119 mass functions of the DR4 black-hole catalogue of Gaia's team; Gaia NS1 1.93 vs 1.90 M☉
- label: classifications changed
  value: 4, and a fifth if the DR4 parallax bias holds
  dim: in published candidate lists; per-claim details and author credits in the paper
- label: Gaia-only impostor tests
  value: no false flags among 6-10 accepted objects per test
  dim: 95% upper limits 0.26-0.39; miss 3 of 9 testable impostors, including LB-1
- label: checklist
  value: 12 items, 28 automated checks
  dim: one per failure mode found
viewer_data:
  export_pill: 251 community neutron-star claims · claimed mass vs Gaia-only 3σ floor (DR4 parallax bias applied)
  plot:
    mode: scatter
    x_label: Companion mass as claimed (M☉)
    y_label: Gaia-only 3σ mass floor, DR4 parallax bias applied (M☉)
    y_ref: 1.38
    legend_pos: bottom-right
    series:
    - label: floor below 1.38 M☉ (205)
      color: '#e8823a'
      style: points
      points:
      - [1.424, 1.247]
      - [1.424, 1.247]
      - [1.474, 1.299]
      - [1.387, 0.735]
      - [1.424, 1.247]
      - [1.917, 1.087]
      - [1.762, 1.286]
      - [1.729, 1.16]
      - [1.71, 1.15]
      - [1.707, 1.198]
      - [1.668, 1.29]
      - [1.647, 1.282]
      - [1.587, 1.311]
      - [1.56, 1.147]
      - [1.511, 1.225]
      - [1.51, 1.213]
      - [1.509, 1.206]
      - [1.507, 1.108]
      - [1.492, 1.198]
      - [1.482, 1.144]
      - [2.71, 1.332]
      - [1.721, 1.299]
      - [1.528, 1.199]
      - [1.573, 1.161]
      - [1.501, 1.198]
      - [1.499, 1.236]
      - [1.402, 1.143]
      - [1.44, 1.173]
      - [1.72, 1.343]
      - [1.85, 1.175]
      - [2.27, 1.361]
      - [2.116, 1.25]
      - [1.947, 1.046]
      - [1.651, 1.143]
      - [1.893, 1.223]
      - [1.796, 1.052]
      - [1.702, 1.166]
      - [2.054, 1.244]
      - [1.566, 1.191]
      - [1.739, 1.311]
      - [1.687, 1.236]
      - [1.712, 1.344]
      - [2.27, 1.359]
      - [2.103, 1.25]
      - [1.951, 1.046]
      - [1.438, 1.172]
      - [1.473, 1.185]
      - [1.569, 1.191]
      - [1.881, 1.165]
      - [1.63, 1.2]
      - [1.527, 1.115]
      - [1.548, 1.222]
      - [1.68, 1.236]
      - [1.784, 1.31]
      - [1.657, 1.031]
      - [1.544, 1.087]
      - [1.536, 1.15]
      - [1.474, 1.299]
      - [1.471, 1.311]
      - [1.48, 1.282]
      - [1.407, 1.218]
      - [1.511, 1.29]
      - [1.598, 1.269]
      - [1.59, 1.286]
      - [1.471, 1.198]
      - [1.464, 1.16]
      - [1.482, 1.15]
      - [1.453, 1.113]
      - [1.568, 1.245]
      - [1.459, 1.19]
      - [1.612, 1.178]
      - [1.721, 1.344]
      - [1.507, 1.177]
      - [1.515, 1.195]
      - [1.516, 1.11]
      - [1.477, 1.12]
      - [1.51, 1.049]
      - [1.47, 1.297]
      - [1.411, 1.248]
      - [1.395, 1.216]
      - [1.55, 1.141]
      - [2.52, 1.251]
      - [2.37, 1.251]
      - [1.581, 1.125]
      - [2.19, 1.274]
      - [2.271, 1.359]
      - [1.474, 1.299]
      - [1.471, 1.311]
      - [1.442, 1.091]
      - [1.598, 1.308]
      - [1.438, 1.172]
      - [1.569, 1.191]
      - [1.473, 1.185]
      - [1.454, 1.127]
      - [1.65, 1.143]
      - [2.276, 1.355]
      - [2.074, 1.253]
      - [2.627, 1.251]
      - [2.112, 1.251]
      - [2.193, 0.978]
      - [2.246, 0.881]
      - [2.207, 0.799]
      - [2.905, 0.66]
      - [1.514, 1.198]
      - [2.84, 1.359]
      - [2.628, 1.053]
      - [2.492, 0.922]
      - [2.48, 0.953]
      - [2.397, 1.251]
      - [2.396, 0.844]
      - [2.383, 0.941]
      - [2.292, 0.979]
      - [2.284, 0.885]
      - [2.276, 0.973]
      - [2.258, 1.176]
      - [2.228, 1.001]
      - [2.22, 0.919]
      - [2.186, 1.1]
      - [2.181, 1.223]
      - [2.174, 1.311]
      - [2.148, 1.01]
      - [2.128, 0.973]
      - [2.127, 1.066]
      - [2.118, 0.876]
      - [2.106, 0.906]
      - [2.102, 0.88]
      - [2.089, 1.062]
      - [2.089, 1.165]
      - [2.083, 0.805]
      - [2.066, 0.775]
      - [2.033, 1.031]
      - [2.024, 1.11]
      - [2.021, 0.872]
      - [2.021, 0.985]
      - [2.012, 1.015]
      - [2.01, 0.931]
      - [2.006, 0.948]
      - [2.005, 0.869]
      - [1.998, 0.913]
      - [1.995, 1.083]
      - [1.992, 1.052]
      - [1.982, 1.118]
      - [1.981, 1.066]
      - [1.978, 1.074]
      - [1.978, 1.014]
      - [1.975, 0.909]
      - [1.947, 0.791]
      - [1.93, 1.008]
      - [1.925, 1.236]
      - [1.917, 0.811]
      - [1.903, 0.854]
      - [1.898, 0.952]
      - [1.895, 0.978]
      - [1.873, 0.816]
      - [1.856, 0.91]
      - [1.852, 0.838]
      - [1.84, 1.201]
      - [1.837, 1.166]
      - [1.831, 0.719]
      - [1.828, 1.308]
      - [1.826, 0.797]
      - [2.866, 1.251]
      - [2.148, 0.951]
      - [2.058, 1.046]
      - [1.854, 0.867]
      - [1.655, 0.867]
      - [1.581, 0.687]
      - [1.554, 0.845]
      - [1.521, 0.88]
      - [1.516, 0.73]
      - [1.509, 0.839]
      - [1.494, 0.795]
      - [1.465, 1.13]
      - [1.457, 0.982]
      - [1.434, 0.865]
      - [1.423, 0.677]
      - [1.422, 0.617]
      - [1.416, 0.847]
      - [1.415, 1.02]
      - [1.405, 1.05]
      - [1.392, 0.988]
      - [1.672, 1.125]
      - [1.63, 0.864]
      - [1.54, 0.685]
      - [1.514, 1.127]
      - [1.472, 0.651]
      - [1.43, 1.117]
      - [1.414, 0.671]
      - [1.674, 1.125]
      - [1.513, 1.127]
      - [1.469, 0.651]
      - [1.431, 1.117]
      - [1.685, 1.092]
      - [1.435, 1.198]
      - [1.532, 0.952]
      - [1.524, 1.342]
      - [1.512, 1.176]
      - [1.502, 1.26]
      - [1.49, 0.727]
      - [1.585, 1.075]
      - [1.945, 0.866]
      - [1.45, 0.611]
      - [1.528, 1.146]
      - [1.456, 0.63]
      - [1.63, 1.201]
    - label: floor at or above 1.38 M☉ (46)
      color: '#4da6c9'
      style: points
      points:
      - [1.682, 1.408]
      - [2.134, 1.382]
      - [1.808, 1.408]
      - [3.1, 2.748]
      - [1.78, 1.402]
      - [1.878, 1.425]
      - [1.814, 1.691]
      - [1.68, 1.408]
      - [2.13, 1.38]
      - [1.586, 1.429]
      - [1.677, 1.408]
      - [2.137, 1.382]
      - [1.584, 1.429]
      - [1.679, 1.408]
      - [1.564, 1.444]
      - [2.141, 1.382]
      - [2.134, 1.382]
      - [1.682, 1.408]
      - [1.678, 1.409]
      - [1.56, 1.457]
      - [2.86, 2.299]
      - [2.64, 1.815]
      - [2.11, 1.423]
      - [2.104, 1.423]
      - [2.134, 1.382]
      - [1.682, 1.409]
      - [2.433, 1.562]
      - [2.524, 1.695]
      - [2.045, 1.697]
      - [4.29, 1.926]
      - [2.409, 1.434]
      - [2.905, 1.856]
      - [3.071, 2.107]
      - [4.193, 2.311]
      - [12.565, 7.659]
      - [1.74, 1.525]
      - [2.517, 1.382]
      - [2.168, 1.775]
      - [1.853, 1.486]
      - [1.815, 1.409]
      - [12.995, 4.96]
      - [2.267, 1.825]
      - [2.653, 1.597]
      - [10.368, 8.674]
      - [10.342, 7.985]
      - [1.525, 1.395]
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR3 and DR4 non-single-star orbits, epoch astrometry and RVS epochs (ESA Gaia archive); the audited papers'' own tables; public Zenodo and Skydex records. Full method, per-claim tables and numbers: doi:10.5281/zenodo.25103966.'
credit:
  observed_by: ESA Gaia (DPAC)
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'Claims audited: 23 arXiv papers (2022-2026), 48 Zenodo and Skydex community records, 63 first-week community black-hole claims and 251 community neutron-star claims; the DR4 black-hole catalogue is by Gaia''s team (DPAC). Builds on the DR4 re-vetting of Wen & Liao (2026) and An et al. (2026). Re-derivations, impostor calibration and checklist by Varun Mathur.'
data:
  survey: Gaia DR3 + DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Wen & Liao 2026, arXiv:2612.06390 (DR4 revisit of black-hole claims)
  - An et al. 2026, arXiv:2612.09953 (reassessment of DR4 candidates)
  - Gaia DR4 black-hole catalogue (Gaia Collaboration 2026, arXiv:2612.04279)
  - The 23 audited arXiv papers and 48 audited Zenodo/Skydex records (listed in the paper)
  - Skydex existing findings
  - 'Skydex entries tested (36; verdicts in the body): alpha-circini-dark-orbit-rv, 2m0508-gaia-dark-orbit-phase, cd40-5690-hermes-orbit, gaia-dr4-2025509879656895616, gaia-dr4-dark-4132804144256105216, gaia-dr4-dark-4504502502541695104, gaia-dr4-dark-5472171347404545152, gaia-dr4-dark-6699674615509460352, gaia-dr4-ns-candidates-10, tyc-5538-1204-1, elg-6-j201328, elg-7-j110718, elg-9-j132144, gaia-bh-4041396, gaia-dr4-3529448096281322368, gaia-dr4-5805568321200905728, gaia-dr4-dark-1507664470155950464, gaia-dr4-dark-1587694829164720256, gaia-dr4-dark-2682965155260322688, gaia-dr4-dark-4621487687849776768, gaia-dr4-dark-5794629451816819840, gaia-dr4-dark-6866819590026820736, gaia-dr4-hr-9107, gaia-dr4-pi-sculptoris, gaia-dr4-wd-dark-companions, hd-241325, ogle-2017-blg-0074, gaia-dr4-hr-6266, gaia-dr4-23-lyn, gaia-dr4-mass-gap-bh-pair, gaia-dr4-paper17-mass-gap-bh-pair, gaia-dr4-16762089125252736, gaia-dr4-45715567475322496, gaia-dr4-ns-3761967700017684736, elg-8-j113057, gaia-dr4-class3-dark-companions'
  result: 'Wen & Liao (2026) and An et al. (2026) re-vetted subsets of the DR4 candidates; this audit builds on them and extends the check to the first-week community claims and the community neutron-star claims. Several audited papers and deposits flagged the caveats quantified here themselves. Of the Skydex entries tested (36), 10 are supported, 16 partly supported, and the rest undecided, not established or not supported as dark companions; per-entry verdicts are in the body. This is an audit, not a discovery claim.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25103966 (2026-12-11).
---

## Evidence
- Each claim was re-derived from its own published table against the Gaia DR3/DR4 orbit of the same source; most masses reproduce (177 of 177 rows of one published sample; 118 of 119 mass functions of the DR4 black-hole catalogue of Gaia's team; Gaia NS1 at 1.93 against 1.90 solar masses).
- The 63 black-hole claims posted in DR4's first week were classified one by one: 2 are black holes Gaia's team had already published; 22 have spurious, likely spurious or marginal orbits; 13 have luminous or variability-induced companions, or cannot exclude one; 6 fall to the neutron-star or massive-white-dwarf range on recomputation; 20 remain undecided. None establishes a new black hole.
- A battery of Gaia-only impostor tests, calibrated on 26 known objects (13 impostors, 3 contested systems, 10 compact-object controls including the black hole Gaia BH27), catches the Unicorn, HR 6819 and spurious orbits with no false flags among 6-10 accepted objects per test, but misses 3 of 9 testable impostors, including LB-1.

## Measured
- 205 of 251 community neutron-star claims (148 sources) have Gaia-only 3-sigma mass floors below 1.38 solar masses with the tentative DR4 parallax bias applied (about 155 without it; 189-230 allowing for screening errors). The plot shows all 251: claimed mass against that floor.
- Four classifications in published candidate lists change, and a fifth does if the DR4 parallax bias holds; the per-claim numbers are in the paper.
- Two DR4 column traps: mass_function_spectro is already deprojected, and nss_masses runs a median 1.07 times a direct recomputation.

## Inferred
- Most published masses hold; what fails most often is not the mass function but the word "dark" and the error budget. The 12-item checklist (28 automated checks) turns each failure mode into a test anyone can run.

## Confidence
Computed from the claims' own tables and public Gaia data. The parallax bias is labelled tentative by DPAC, so the neutron-star result is conditional on it (stated with and without). AI agreement is not independent confirmation.

## Left out
Claims without a Gaia orbit or without reproducible inputs are listed in the paper as not re-derived.

## Open questions
- Two ground RVs near opposite quadratures per survey candidate (survey K against Gaia K).
- Gaia DR5 parallaxes for the neutron-star claims.
- For giants, UV photometry or a blue spectrum that excludes a hidden inner pair.

## Skydex entries tested
Verdicts from the paper's re-derivations (Skydex scorecard as of 2026-12-10, the tables of community claims, and the census of community neutron-star claims). Masses are for a dark companion; floors are Gaia-only 3σ lower limits.
- `alpha-circini-dark-orbit-rv`: supported: the entry's HARPS test is reproduced (K on the Gaia waveform 1.6 ± 16.3 m/s against 250 m/s for the dark model).
- `2m0508-gaia-dark-orbit-phase`: supported: the dark-model K of 0.415 km/s against the observed blended 7.7 km/s is reproduced; the Gaia-only 3σ floor stays below 1.4 M☉.
- `cd40-5690-hermes-orbit`: supported: the HERMES phase check is reproduced (GALAH RV +47.33 against 45.87 km/s predicted); the companion carries about 5-6% of the G light, so it is not dark.
- `gaia-dr4-2025509879656895616`: supported: M2 1.85 [1.80, 1.90] M☉ with the parallax bias (3σ floor 1.69) against the claimed 1.92.
- `gaia-dr4-dark-4132804144256105216`: supported: the hedged claim is reproduced (M2 1.48 M☉ after the parallax zero point; P(>1.38) 0.72).
- `gaia-dr4-dark-4504502502541695104`: supported: raw refit M2 1.29 M☉; RVS K 13.71 ± 0.62 km/s against 12.91 predicted.
- `gaia-dr4-dark-5472171347404545152`: supported: orbit reproduced on raw epochs; M2 1.40 M☉ after the zero point (3σ ≥ 1.15), a massive white dwarf allowed, as the entry says.
- `gaia-dr4-dark-6699674615509460352`: supported: M2 1.43 M☉ reproduced exactly after the parallax zero point.
- `gaia-dr4-ns-candidates-10`: supported for the lead object (M2 1.71 [1.65, 1.78] M☉, luminous companion excluded); member 5805568321200905728 see below; other members not checked.
- `tyc-5538-1204-1`: supported: M2,min 1.55 M☉ reproduced (1.47 with the parallax bias, 3σ 1.28): neutron star or massive white dwarf.
- `elg-6-j201328`: partly supported: M2 1.93 M☉ reproduced, but the 3σ floor (1.37) is below 1.38; already listed in earlier deposits.
- `elg-7-j110718`: partly supported: M2 1.89 M☉ reproduced; 3σ floor 1.22; already listed in earlier deposits.
- `elg-9-j132144`: partly supported: M2 1.63 M☉ reproduced; 3σ floor 1.20; already listed in earlier deposits.
- `gaia-bh-4041396`: partly supported: the orbit is real, but the parallax is degenerate with scan-angle harmonics; 3σ floor 0.58-0.76 M☉, so a black hole is not established.
- `gaia-dr4-3529448096281322368`: partly supported: M2 2.47 M☉ with the bias (3σ floor 1.28); dark, but white dwarf, neutron star or black hole remain open; first posted in a Zenodo deposit.
- `gaia-dr4-5805568321200905728`: partly supported: orbit confirmed (M2 1.75 against 1.78 M☉), but the 3σ floor is 1.33 with the bias and the RVS phase test is inconclusive: neutron star not established.
- `gaia-dr4-dark-1507664470155950464`: partly supported: luminous companion excluded; M2 1.52 [1.48, 1.56] M☉ with M1 0.65 (claim 1.36); the 2547-d period exceeds the DR4 span.
- `gaia-dr4-dark-1587694829164720256`: partly supported: core holds (M2 1.42 M☉ after the zero point; 3σ ≥ 1.23-1.31, massive white dwarf allowed); already listed in earlier deposits.
- `gaia-dr4-dark-2682965155260322688`: partly supported: core holds (M2 1.30 [1.28, 1.33] M☉; RVS K ratio 0.94); first listed in an earlier Zenodo deposit.
- `gaia-dr4-dark-4621487687849776768`: partly supported: M2 1.55 M☉ reproduced; 3σ floor 1.22; already listed in earlier deposits.
- `gaia-dr4-dark-5794629451816819840`: partly supported: M2 1.68 M☉ reproduced; 3σ floor 1.07; already listed in earlier deposits.
- `gaia-dr4-dark-6866819590026820736`: partly supported: a dark ~1.65 M☉ companion is reproduced, but 'above the Chandrasekhar limit' is not secure (Gaia-only 3σ floor 0.71-1.25 M☉).
- `gaia-dr4-hr-9107`: partly supported: the orbit is real, but M2 is 1.26 [1.10, 1.45] M☉ for the evolved host (claim ≥ 1.631) and a luminous companion is not excluded.
- `gaia-dr4-pi-sculptoris`: partly supported: orbit and mass are real (M2 1.53 [1.42, 1.65] M☉), but darkness is not established: an inner K-dwarf pair fits the light.
- `gaia-dr4-wd-dark-companions`: partly supported: one companion is a massive white dwarf (M2 0.95 M☉), consistent; 3893966162580541184 fails the release-history test; one object unchecked.
- `hd-241325`: not supported as a dark companion: M2 3.14-3.90 M☉ if dark (3σ 2.54-2.74), but the DR4 XP excess makes a hidden A-star pair most likely (see the companion paper on this class).
- `ogle-2017-blg-0074`: partly supported: the headline lens's deflection is real and M 1.1-1.4 ± 0.2 M☉ is reproduced, but never 3σ above 1.4 and lens light is not excluded.
- `gaia-dr4-hr-6266`: not supported as a dark companion: a luminous companion is most likely (M2 2.91 M☉ if dark; astrometry-only 3σ floor 1.84).
- `gaia-dr4-23-lyn`: undecided: a massive companion is real (M2 sin i ≥ 0.99-1.35 M☉), but neither its mass nor its darkness can be decided from Gaia (period > 3× the DR4 window).
- `gaia-dr4-mass-gap-bh-pair`: not established: 5270815309109405696 likely spurious (scan-angle alias; M2 3.14, 3σ 1.75 M☉) and 65932871892708480 marginal (M2 2.80, 3σ 0.86).
- `gaia-dr4-paper17-mass-gap-bh-pair`: not established: same two sources as gaia-dr4-mass-gap-bh-pair (one likely spurious, one marginal).
- `gaia-dr4-16762089125252736`: neutron star not established by Gaia alone: in the paper's census of community claims the 3σ floor is 0.98 M☉ with the parallax bias (M2 1.40); the entry's double-white-dwarf alternative stays open.
- `gaia-dr4-45715567475322496`: neutron star not established by Gaia alone: 3σ floor 0.88 M☉ with the parallax bias (M2 1.49); the entry's white-dwarf alternatives stay open.
- `gaia-dr4-ns-3761967700017684736`: neutron star not established by Gaia alone: 3σ floor 1.11 M☉ with the parallax bias (M2 1.68).
- `elg-8-j113057`: neutron star not established by Gaia alone: for Gaia DR4 5382685703794320768 the 3σ floor is 1.12 M☉ with the parallax bias (M2 1.70).
- `gaia-dr4-class3-dark-companions`: for member 407317999522242944, Gaia-only 3σ floor 1.12 M☉ with the parallax bias (M2 1.48): neutron star or massive white dwarf, as the entry allows; other members not in the census.

## Reproduce
Full method, per-claim tables and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25103966.

## Corrections
