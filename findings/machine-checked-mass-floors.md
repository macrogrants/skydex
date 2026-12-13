---
id: machine-checked-mass-floors
name: Machine-checked (Lean 4) dark-companion mass floors
batch_count: 19
short_description: Lean 4 proofs certify or refute companion-mass floors, catching errors in public claims and in our own papers
subtitle: Method + audit of public claims · Lean 4 / Mathlib, exact rational constants · Gaia DR4 orbits · 372 theorems, standard axioms only
claim: 'A Lean 4 generator, with Kepler''s law and the dark-companion photocentre relation as premises, either proves a companion-mass floor over the stated input box or proves the box contains an orbit that violates it, giving the sharpest bound to 0.001 Msun. A ~2.1 Msun estimate from an X post (our match: Gaia DR4 209900519252045696) is excluded by the 1-sigma DR4 box (M2 < 1.722 Msun proved); ELG-27''s 2.196 Msun floor holds at the catalogue parallax (2.482) but not with the bias-corrected parallax (2.063) or any radius-3 error ellipsoid (M2 < 2.136). It also caught two rounded-up floors and four unsupported floors in our own papers; Gaia BH1 passes (8.614). Certificates check arithmetic and physics given the inputs, not the data. Paper and code: doi:10.5281/zenodo.25140110.'
claim_type: method + audit of public claims (formal verification)
kind: compact-object-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 82.51959
  dec_deg: -63.63009
identifiers:
- Gaia DR4 209900519252045696 (~2.1 Msun estimate from an X post; our identification)
- ELG-27 = Gaia DR4 4757064961993784576
- Gaia BH1 = Gaia DR3 4373465352415301632
- HD 165353 = Gaia DR3 6706374111666408960
- doi:10.5281/zenodo.25140110
images:
  figure: findings/assets/machine-checked-mass-floors/figure.webp
  figure_caption: 'Claimed companion-mass floor (black tick) against the largest floor Lean proves from the stated inputs, for a selection of the public checks (all are listed in the paper''s Table 1). Blue circles: PASS (the claim is a theorem). Orange diamonds: FAIL (Lean proves an orbit in the input region with a lighter companion). Bars: proved range of M2 in a value test (orange: excluded; grey: the box contains an orbit with exactly that mass). Open circle: conditional on a host-mass bound the source does not establish. "box" = every parameter independently at its n-sigma interval; "disc" = the joint region stated in the source paper.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Posted ~2.1 Msun estimate
  value: excluded by the 1-sigma box (M2 < 1.722 Msun); a 2-sigma box contains an orbit with exactly 2.1
  dim: Gaia DR4 209900519252045696, host 0.78 Msun as posted
- label: ELG-27
  value: 2.482 Msun at the catalogue parallax (PASS); 2.063 bias-corrected (FAIL); < 2.136 at a0 -3 sigma
  dim: claimed floor 2.196 Msun; the 3-sigma floor admits a neutron star
- label: Our own errors caught
  value: 2 floors rounded up (8.48 vs 8.477; 1.354 vs 1.353); 4 floors in papers #09 and #30 not implied by their printed bounds
  dim: 372 theorems, standard axioms only; 21 certificates re-check in 4-13 s each
reproduce:
  command: 'cd lean/AstroCert && lake exe cache get && lake build AstroCert AstroCert.Extended.All && for f in Certs/*.lean; do lake env lean $f; done'
  files: []
  repo: null
  data_inputs: 'Gaia DR4 nss_two_body_orbit (public), the source papers and posts cited in the paper. Lean project, generator, claim files and certificates: code.zip at doi:10.5281/zenodo.25140110.'
credit:
  observed_by: ESA Gaia (DPAC)
  measured_by: Varun Mathur (core library and generator with Claude via Claude Code; extended modules by a Gemini agent)
  found_by: 'Claims tested: @realwill_t (X post, 2026-12-12); F. Elghamry (ELG-27); K. El-Badry et al. (Gaia BH1, BH27); our papers #02, #09, #30. Certificates by Varun Mathur.'
data:
  survey: Gaia DR4
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - arXiv and web search (2026-12-12) for machine-checked mass inference in astronomy; none found
  - Lean formalisations in physics/chemistry (Tooby-Smith 2025; Ugwuanyi et al. 2025; Bobbin et al. 2025)
---
