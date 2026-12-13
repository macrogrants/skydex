---
id: nsc-dr2-planet-nine-reference-orbit-exclusion
name: The NOIRLab Source Catalog rules out more of Planet Nine's hiding places
short_description: 'No Planet Nine in 772 deg2 of NSC DR2; about 0.62% of the reference orbits left by ZTF, DES and PS1 excluded'
subtitle: NSC DR2 single-night detections 2012-2019 · exact-parallax linking at 200-1200 au · injection of Brown & Batygin reference orbits · Eris and Gaia DR4 controls
claim: 'A search of 772 deg2 of the NOIRLab Source Catalog DR2 (NSC DR2) finds no Planet Nine and removes about 0.62% of the Planet Nine reference orbits of Brown & Batygin that ZTF, DES and Pan-STARRS1 had left open (90% interval 0.52-0.76%; 0.94% before calibration; about 0.13% of the full population). Single-night NSC DR2 detections across 2012-2019 were linked with an exact parallax model at 200-1200 au in 71 sky units chosen where the 21,740 remaining reference orbits are densest. The five-night rule found 0 links in the real data and 0 in each of five null realisations. Injecting the reference orbits into the real exposure list gives 205 of the 21,740 remaining orbits excluded (0.94%, 90% interval 0.65-1.28%); the injections do not model detections lost by blending and over-predict coverage for faint bodies. Transferring a night-survival factor measured on 66 known trans-Neptunian objects in the searched sky gives 135 equivalent orbits (0.62%); this estimate depends on the transfer model, because no known body there is seen on five nights. A looser four-night rule excludes 1.78%, but admits 10 real links against 11.8 per null realisation, so it is an upper value. The fraction is small because NSC DR2 rarely saw one spot on five nights: the linker recovers 87% of injected orbits that give usable detections on five or more nights, but only 7% do. Fitting the NSC DR2 positions of Eris gives r = 96.2767 au against 96.2771 au (barycentric) from JPL; the same linker finds Eris blind in Gaia DR4 on-board detections, and one 4.46 deg2 Gaia DR4 test box excludes 43 of 56 remaining orbits (V <= 20.4), adding about 42 that NSC DR2 does not exclude. Paper and code: doi:10.5281/zenodo.25166951.'
claim_type: search null and exclusion limit (fraction of a published reference population)
kind: planet-nine-search-limits
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 70.31250
  dec_deg: 14.47751
identifiers:
- Planet Nine reference population v3.0 (Brown 2023; CaltechDATA 10.22002/8fjad-x7y61)
- NSC DR2 71 search units in 59 HEALPix Nside=16 pixels (coords = centre of the unit with the most remaining orbits)
- Eris (positive control)
- doi:10.5281/zenodo.25166951
images:
  figure: findings/assets/nsc-dr2-planet-nine-reference-orbit-exclusion/figure.webp
  figure_caption: '(a) Positions on 2016.5 of the 21,740 reference orbits of Brown & Batygin (2021) not excluded by ZTF, DES or Pan-STARRS1 (grey) and the 71 searched NSC DR2 units (blue, 772 deg2); orange square: the Gaia DR4 test box. (b) Fraction of injected reference orbits recovered inside the units against V, for the strict five-night rule R3 (blue) and the loose rule R2 (orange). (c) V of the 4,077 remaining orbits inside the units (grey) and the equivalent number excluded by R3: 205 as run (light blue, 0.94% of all 21,740 remaining orbits) and 135 after calibration (blue, 0.62%).'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Detections
  value: 0 Planet Nine candidates; R3 gives 0 real and 0 null links
  dim: R2 (four nights) gives 10 real links against 6-16 (mean 11.8) in the nulls; 8 contain known main-belt asteroids
- label: Excluded (adopted)
  value: about 0.62% of the 21,740 remaining orbits (90% 0.52-0.76%)
  dim: night-survival factor transferred from 66 known TNOs (rests on the transfer model); 0.94% (0.65-1.28%) with the injection model as run
- label: Full population
  value: 78.3% excluded by ZTF, DES and Pan-STARRS1 becomes 78.4%
  dim: about 0.13% of the full reference population
- label: Why so little
  value: only 7% of injected remaining orbits give usable detections on five or more nights
  dim: of those, 87% are recovered; the searched units hold 18.8% of the remaining orbits
- label: Controls
  value: Eris at r = 96.2767 au from NSC DR2 positions (JPL 96.2771 au); found blind in Gaia DR4 on-board detections
  dim: one Gaia DR4 4.46 deg2 test box excludes 43 of 56 remaining orbits (V <= 20.4), adding about 42 not excluded by NSC DR2
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'NSC DR2 object, exposure and chip tables (Astro Data Lab TAP); Planet Nine reference population v3.0 (CaltechDATA 10.22002/8fjad-x7y61); JPL Horizons; IMCCE SkyBoT; JPL SBDB; Gaia DR4 on-board detections. Search code as run, per-unit outputs and recomputation scripts: planet_nine_nsc_limits_code.zip at doi:10.5281/zenodo.25166951.'
credit:
  observed_by: DECam, Mosaic3 and 90Prime exposures in the NOIRLab Source Catalog DR2 (D. Nidever and the NSC team; Astro Data Lab at NSF NOIRLab); ESA Gaia (DPAC)
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'Planet Nine hypothesis and public reference population: K. Batygin and M. E. Brown (Brown & Batygin 2021, 2022; Brown 2023). Earlier exclusions: ZTF (Brown & Batygin 2022), DES (Belyakov et al. 2022; Bernardinelli et al. 2022), Pan-STARRS1 (Brown et al. 2024). Earlier NSC DR2 analyses: F. M. Giorgi, G. Cerati, A. T. Mat. This search: Varun Mathur.'
data:
  survey: NOIRLab Source Catalog DR2 + Gaia DR4
  release: NSC DR2 (Nidever et al. 2021); Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - Brown & Batygin (2022), Belyakov et al. (2022), Bernardinelli et al. (2022), Brown et al. (2024) (exclusion flags in the reference population)
  - Giorgi (2026), Cerati (2026a,b), Mat (2026), Fasbender & Nidever (2021) (NSC DR2 searches; none states the excluded reference-population fraction)
  - SkyBoT for the 10 R2 links
  - Skydex findings list (2026-12-13), incl. planet9-galactic-plane-exclusion-2026-12-11 (Coll; Galactic-plane PS1, NSC DR2, ITF and WISE null) and iras-planet-nine-source-stayed-put; not compared in the paper
  result: 'No Planet Nine candidate. The excluded fraction refers to one reference population only (it does not transfer to other proposed orbits such as Siraj et al. 2025), and the units were chosen where the remaining orbits are densest, so the fraction per square degree is not representative of the remaining sky.'
---

## Evidence
- 228,556 single-night NSC DR2 transients (static-source test passed) in 71 units; linking over trial distances 200-1200 au with a five-parameter parallax fit; nulls with reversed Earth position and permuted season epochs.
- 6,120 injected reference orbits (two seeds) through real chip footprints, depths and seeing, and the same linking and cuts: 205 excluded (seeds give 204 and 205).
- Night-survival factor from 66 known TNOs crossing the searched pixels: 0.61 (90% bootstrap 0.47-0.76).

## Confidence
Computed limit, with the R3 five-night regime resting on a thinned model, because no known body in the searched sky reaches five nights.

## Reproduce
Code, per-unit outputs and scripts recomputing every number: https://doi.org/10.5281/zenodo.25166951. All inputs are public.
