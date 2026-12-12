---
id: two-nearby-wd-ns-candidate-orbits-confirmed-from-ground
name: Ground telescopes confirm two nearby white dwarf + neutron star candidate orbits
batch_count: 2
short_description: Old ground images see two nearby white dwarfs wobble around hidden 1.2-1.4 Sun partners
subtitle: WDJ060042.75-293041.36 (84 pc) and WDJ020915.51+380425.92 (88 pc) · Gaia DR4 orbits seen from the ground at S/N 9.4 and 5.9-10
claim: 'Archival DECam, Pan-STARRS1, SkyMapper, VHS and ZTF positions detect the Gaia DR4 photocentre orbits of both white dwarf + neutron star candidates of Nelemans et al. (2026) at signal-to-noise 9.4 and 5.9-10 (the second across two pipelines and colour treatments; 3.9 in one poorly fitting variant with no refraction term, 9.7 near the top of the range in the calibrated filter; both beyond every null trial) with the predicted phase, orientation and amplitude, including S/N 3.3 and 7.5 from epochs outside the DR4 window. The dark companions weigh 1.39 and 1.24-1.32 Msun (conservative floors 1.19 and 1.16): each is a neutron-star candidate or an ultramassive white dwarf, P(NS) about 0.40 and 0.62 (prior-dominated).'
claim_type: confirmation (independent confirmation of the orbits of two published candidates; new companion analysis)
kind: compact-object-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-12'
viewer: figure
coords:
  ra_deg: 32.31460
  dec_deg: 38.07371
identifiers:
- Gaia DR4 332248057157474176 (WDJ020915.51+380425.92; Nelemans et al. 2026 id 3)
- Gaia DR4 2909342818326298112 (WDJ060042.75-293041.36, RA 90.17794 Dec -29.51167; Nelemans et al. 2026 id 10)
- doi:10.5281/zenodo.25128776
images:
  figure: findings/assets/two-nearby-wd-ns-candidate-orbits-confirmed-from-ground/figure.webp
  figure_caption: 'Archival ground-based positions of the two white dwarfs, folded on the Gaia DR4 period and projected on the direction of largest predicted motion, against the DR4 photocentre orbit (blue, s = 1) and no orbit (dashed). Orange: phase-binned means inside (filled) and outside (open) the DR4 data window. (a) WDJ0600-2930, DECam+PS1+SkyMapper+VHS, s = 0.90 ± 0.10 (S/N 9.4); (b) WDJ0209+3804, PS1+ZTF, s = 1.03 ± 0.11 (S/N 5.9-10 across analyses; 9.7 in the calibrated filter shown).'
summary_rows:
- label: ground detection
  value: S/N 9.4 and 5.9-10
  dim: s = 0.90 ± 0.10 (DECam+PS1+SkyMapper+VHS) and 1.03 ± 0.11 (PS1+ZTF); second star 3.9 in one poorly fitting variant without refraction; s = 1 is the Gaia orbit
- label: outside DR4 window
  value: S/N 3.3 and 7.5
  dim: out-of-sample prediction of the orbit from epochs before 2014.56 or after 2020.05
- label: raw-transit refit
  value: f(M) 0.631 ± 0.016 and 0.540 ± 0.013 M☉
  dim: Keplerian fits to DR4 epoch astrometry (plus a colour term for WDJ0209+3804); every element within 0.5σ / 1.2σ of DR4
- label: companion mass
  value: 1.39 (+0.08/−0.07) and 1.24–1.32 M☉
  dim: dark companion; conservative floors 1.19 and 1.16 M☉ (3σ-low f(M), host 2σ low), below the 1.38 M☉ white-dwarf limit
- label: P(NS)
  value: about 0.40 and 0.62
  dim: prior-dominated, not a measurement (priors alone 0.40 and 0.52); 0.18-0.79 and 0.31-0.86 across priors
- label: NIRI (WDJ0209+3804)
  value: no IR excess
  dim: companion < 4.5% (H), < 5.8% (K) of the flux, 2σ; unresolved
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 nss_two_body_orbit and epoch astrometry (ESA archive); NOIRLab DECam instcal (target CCD); Pan-STARRS1 DR2 detections (MAST); SkyMapper DR4 photometry (TAP); VHS (VizieR II/367); ZTF light curves (IRSA); Gemini NIRI GN-2018B-Q-406. Method, numbers and code list: doi:10.5281/zenodo.25128776.'
credit:
  observed_by: ESA Gaia (DPAC); Pan-STARRS1; ZTF; DECam (NOIRLab); SkyMapper; VISTA/VHS; Gemini-North NIRI (program GN-2018B-Q-406)
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'Both candidates were identified by Nelemans, Groot, Brown, Munday, Jones & Sowicka (2026, arXiv:2611.36976) from Gaia DR3, with a NOT spectrum of WDJ0209+3804. S. Rehwaldt (Zenodo 24958648) refit the DR4 transits of WDJ0600-2930 as a control; Srivastava (Zenodo 24886963) listed WDJ0600-2930 from his own epoch re-fit; Myung (Zenodo 24807017) listed WDJ0600-2930; both Russell deposits (Zenodo 25017612, AS-012; 25017614, AS-020) list both stars. Ground-based confirmation, refit of WDJ0209+3804, NIRI analysis and NS-vs-WD evidence by Varun Mathur.'
data:
  survey: Gaia DR4 + archival ground surveys
  release: Gaia DR4 (Dec 2026); PS1 DR2; ZTF; SkyMapper DR4; NOIRLab archive; Gemini archive
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-12'
  sources:
  - Nelemans et al. 2026, arXiv:2611.36976 (discovery of both as WD+NS candidates from Gaia DR3; ids 3 and 10; NOT spectrum of id 3)
  - Rehwaldt 2026, Zenodo 24958648 (raw-transit refit of WDJ0600-2930 as a literature control)
  - Srivastava 2026, Zenodo 24886963 (lists WDJ0600-2930 as an NS/mass-gap candidate from epoch re-fits)
  - Myung 2026, Zenodo 24807017 (candidate list includes WDJ0600-2930)
  - Russell 2026, Zenodo 25017614 (AS-020) and 25017612 (AS-012) (DR4 white-dwarf censuses; both list both stars)
  - arXiv and ADS full text, Zenodo (records and attachments) and Skydex, searched to 2026-12-12
  result: 'Both objects are known candidates (Nelemans et al. 2026). No earlier detection of either orbit from outside Gaia, and no earlier raw-transit refit of WDJ0209+3804, was found. This entry is an independent confirmation of the orbits, not a discovery of the objects.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25128776 (2026-12-12).
---

## Evidence
- Matched filter: ground positions modelled as survey offsets + Gaia DR4 proper motion and parallax + s × the DR4 photocentre orbit (shape, phase, orientation fixed). s = 1 confirms the orbit; s = 0 is no orbit.
- WDJ0600-2930: 38 DECam, 71 PS1, 14 SkyMapper, 2 VHS detections; s = 0.90 ± 0.10 (Δχ² 88.2, χ² 56.5/55). DECam alone S/N 8.9, PS1 alone 3.4; survives free proper motion, no g band, 30/90-d bins. 61 control stars in the same images: z = −0.01 ± 0.95, −0.35 ± 1.07, +0.08 ± 0.95; none above |z| = 2.3. With the ZTF/PS1-calibrated width 1.10 it is S/N 8.5; wrong-orbit and permutation nulls p < 0.001.
- WDJ0209+3804: calibrated filter (24 known Gaia orbits recover s = 1.013 ± 0.039; 43 null stars give width 1.10; 0.26% false alarms at nominal 3σ). 1,328 nights of PS1+ZTF: s = 1.03 ± 0.11 (S/N 9.7 in this filter, 6.2-10 across its colour and error-floor treatments and without ZTF g; beyond all 43 matched and 532 reference null stars); S/N 5.9-10 across both pipelines with refraction modelled (lowest: the year-by-year jackknife error, 0.18), 3.9 for a second-pipeline variant with no refraction term (poor fit); in the second pipeline dropping any one year gives s = 0.92-1.14 and the two ZTF halves give 1.17 ± 0.20 and 0.98 ± 0.20; ZTF g and r give 1.33 ± 0.18 and 0.87 ± 0.15 in the calibrated filter (1.9σ apart; unexplained, not a companion given the near-infrared limits); without ZTF g s = 0.88 ± 0.13 (S/N 6.7); ZTF alone 1.05 ± 0.11; second pipeline on the same detections 1.03 ± 0.13 (S/N 8.1, needs a 15-mas annual term); ground-only blind period search peaks at 274.1 d. An earlier report quoted about 4σ from a configuration that was not preserved; its origin is unexplained. Largest systematic: colour correction for this blue star (no correction: S/N 7.0).
- Out of sample: epochs outside the DR4 window alone give S/N 3.3 and 7.5.
- Raw DR4 transits refit with no NSS input reproduce both orbits (ΔBIC 45,572 and 39,895 over a single star).

## Measured
- WDJ0600-2930: P 921.1 ± 1.2 d, e 0.056 ± 0.009, a0 19.00 ± 0.10 mas, i 65.7 ± 0.3°, f(M) 0.631 ± 0.016 M☉.
- WDJ0209+3804: P 274.27 ± 0.13 d, e 0.029 ± 0.011, a0 7.73 ± 0.05 mas, i 66.2 ± 0.3°, f(M) 0.540 ± 0.013 M☉.
- NIRI (2018-12-11): J 16.67 ± 0.05, H 16.62 ± 0.06, K 16.77 ± 0.11; no excess; two neighbours at 5.4″ and 8.9″ explain a reported WISE excess.

## Inferred
- Dark-companion masses 1.39 (+0.08/−0.07) M☉ and 1.24 / 1.32 M☉ for the photometric / spectroscopic host of WDJ0209+3804 (host-mass mixtures: non-DA host 0.64-0.78 M☉; DA host 0.648-0.751 M☉). Conservative floors 1.19 and 1.16 M☉.
- P(NS) 0.40 (68% 0.24-0.71) and 0.62 (0.43-0.88) from a joint model with La Plata ultramassive-WD cooling; prior-dominated. WDJ0209+3804's young system age (0.65 Gyr with binary-truncated progenitor evolution, 2.0 Gyr single-star; P(NS) 0.37-0.42 with single-star clocks) disfavours a hidden massive white dwarf; WDJ0600-2930 is old and could hide one.
- If either is a neutron star, it is nearer than RX J1856.5-3754 (123 pc), the nearest neutron star with a measured distance.

## Confidence
The orbits are confirmed (computed significances with measured nulls). The companion nature is undecided; P(NS) values are model-based and prior-dominated. AI agreement is not independent confirmation.

## Left out
SkyMapper alone is uninformative for WDJ0600-2930 (s = −2.2 ± 2.3). The third white dwarf 4480561186576873856 (first listed by S. Russell in two Zenodo deposits, 2026-12-09; publicised 2026-12-12 as ELG-33 by F. Elghamry, Skydex elg-33-j183527) is refit in an appendix (M2 = 1.50 +0.14/-0.12 Msun, P(NS) = 0.53) but has no ground detection.

## Open questions
- Radial velocities: K1 = 17.1 km/s (WDJ0600-2930; extrema 2027-12-04, 2029-03-10) and 24.4 km/s (WDJ0209+3804; 2027-07-26, 2027-12-11, 2028-09-11, 2029-01-25).
- A classification spectrum of WDJ0600-2930 (DC vs DQ vs He) fixes most of its mass uncertainty.
- HST/COS far-UV of WDJ0209+3804 for a hidden hot white dwarf; FAST / MeerKAT pulsar searches; deep X-ray imaging.

## Reproduce
Full method, numbers and code list in the Zenodo record: https://doi.org/10.5281/zenodo.25128776.

## Corrections
