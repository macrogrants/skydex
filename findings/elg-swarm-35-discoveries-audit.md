---
id: elg-swarm-35-discoveries-audit
name: Rechecking 35 AI-swarm sky discoveries (ELG-1 to ELG-35)
batch_count: 35
short_description: All 35 ELG discoveries re-derived one by one; 2 confirmed, 13 plausible, no black hole established
subtitle: F. Elghamry's agent-swarm list (Skydex ELG-1 to ELG-35, Dec 10-12 2026) · own Gaia DR4 refits, per-CCD period scans, parallax-bias kinematics, prior-art search
claim: 'An independent object-by-object re-derivation of the 35 ELG discoveries finds 2 confirmed (ELG-18, ELG-21), 13 plausible, 17 overstated and 3 refuted (ELG-2, 12, 29). No black hole is established: the 89.64 d, 2.57 Msun black-hole candidate ELG-27 has two equally good orbits in its own 618 per-CCD abscissae, the catalogue one and a 1,363 d orbit with a 0.19 Msun companion (delta chi2 0.68), related by a Gaia scan-law alias; at the short period the companion exceeds 1.53 Msun at 3 sigma. For ELG-29 a 476 d orbit with a 0.36 Msun companion is preferred by delta chi2 17-21. With the period free, none of the 17 compact-object candidates requires a companion above 1.38 Msun at 3 sigma (highest floor 1.23 Msun with the DR4 parallax bias, 1.34 without). The "0 prior catalog/lit hits" statement fails for 23 of 35: 14 were posted by other people 5-9 days before the Skydex entries, and 9 appear in earlier papers or catalogues.'
claim_type: audit of candidates found by others (independent re-derivation)
kind: compact-object-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 82.51959
  dec_deg: -63.63009
identifiers:
- ELG-1 to ELG-35 (Skydex, pharaouk; github.com/pharaouk/elg-discoveries)
- ELG-27 = Gaia DR4 4757064961993784576
- ELG-33 = Gaia DR4 4480561186576873856
- doi:10.5281/zenodo.25157475
images:
  figure: findings/assets/elg-swarm-35-discoveries-audit/figure.webp
  figure_caption: '(a) Our verdict on the headline claim of each of the 35 ELG objects, overall and by group. (b) What our prior-art search found dated before each Skydex entry: a third-party public claim of the same object, an earlier paper or catalogue listing it as that kind of source, or neither.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Verdicts (35)
  value: 2 confirmed, 13 plausible, 17 overstated, 3 refuted
  dim: 'confirmed ELG-21 (dark 0.48 Msun, 82 sigma) and ELG-18 (LoBAL quasar); plausible: NS candidates ELG-7, 8, 9, 30 (P(M2>1.38) 0.92-0.96), halo binaries ELG-23/24, fast stars ELG-15/17/19'
- label: Compact objects (17)
  value: no black hole established; no 3-sigma floor above 1.38 Msun with the period free
  dim: highest floor 1.23 Msun with the DR4 parallax bias (ELG-33), 1.34 over all variants (ELG-9); at catalogue periods only ELG-27 exceeds 1.38 with the bias
- label: ELG-27
  value: 89.54 d and 1,363 d fit equally (delta chi2 0.68)
  dim: 2.49-2.56 Msun (3-sigma low 1.53) or 0.19 Msun; alias 1/P = 1/1359 + 1/63.12 - 2/yr predicts 90.1 d; RVS "4.78 sigma" smearing is a 1.6-2.0 sigma tail against matched controls; first excluded for a scan-angle signal by Y. Fowdar (Dec 3)
- label: Fast stars (5)
  value: unbound status not established; ELG-15, 17, 19 unbound at any RV in a light halo
  dim: DR4 tentative parallax bias subtracted (their headline speeds use the raw parallax); minimum speeds 470-571 km/s; ELG-20 509 km/s at its measured RV; ELG-16 depends on its unknown RV
- label: Prior records
  value: 23 of 35
  dim: 14 GitHub/Zenodo/web postings 5-9 days earlier (Fowdar, ethanrjames3-afk, Myung, Novaes, Srivastava, Stahl, Kumar, Russell); 9 in papers or catalogues (Toba+2014, Jing+2025, DESI DR1, Kostov+2025, Gaia DR3, Vrijmoet+2020/2022)
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 (ESA archive) and the per-CCD epoch bundles in github.com/pharaouk/elg-discoveries (read as data); AllWISE/NEOWISE, LoTSS, DESI DR1, SPHEREx; SIMBAD, NED, VizieR; Zenodo. Per-object table elg35_verdicts.csv and code: doi:10.5281/zenodo.25157475.'
credit:
  observed_by: ESA Gaia (DPAC); WISE/NEOWISE; LOFAR (LoTSS); DESI; SPHEREx; TESS
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'All 35 objects were selected and documented by F. Elghamry (pharaouk) and an autonomous agent swarm (Skydex ELG-1 to ELG-35). Earlier public records: Y. Fowdar, ethanrjames3-afk, W. Myung, G. P. Novaes, A. Srivastava, S. Stahl, G. Kumar, S. Russell (who flagged ELG-27 as a scan-alias caution on 2026-12-06). Re-derivation, alias scans and prior-art search by Varun Mathur.'
data:
  survey: Gaia DR4 + WISE + DESI DR1 + LoTSS
  release: Gaia DR4 (Dec 2026); DESI DR1; LoTSS DR2; AllWISE
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - Skydex ELG-1 to ELG-35 and github.com/pharaouk/elg-discoveries (the claims audited)
  - Zenodo 24819951, 24810179, 24770894, 24863414, 24886963, 24883529, 24910217, 24969918, 25017476, 25017586, 25017589, 25017612, 25017614, 25017617
  - Jing et al. 2025 (arXiv:2505.03103); Toba et al. 2014; Vrijmoet et al. 2020, 2022; Kostov et al. 2025; slopdealer.com AS-012/014/020/026/040
---
