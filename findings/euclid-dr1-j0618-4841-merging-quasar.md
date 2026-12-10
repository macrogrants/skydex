---
id: euclid-dr1-j0618-4841-merging-quasar
name: J0618−4841 (Euclid DR1 / Gaia DR4 Merging Quasar Pair)
batch_count: null
short_description: "Colliding z=1.55 quasar and glowing companion galaxy (~9.5 Gly away) rescued from Gaia's Class C reject bin"
claim: "Candidate same-redshift colliding quasar and glowing companion galaxy pair (J0618−4841, z ≈ 1.55, 3.344 arcsec / ~29.1 kpc separation) rescued from Gaia's 2024 Class C contaminant reject bin using brand-new ESA Euclid DR1 VIS/H images and dual-orientation SIR slitless spectra."
claim_type: new discovery
kind: merging-quasar-pair-candidate
moving: false

discoverer: "Bo / Project Aletheia (@0100001001101111)"
discovered_date: "2026-12-09"

viewer: figure

images:
  cutout: "findings/assets/euclid-dr1-j0618-4841-merging-quasar/cutout.webp"
  cutout_label: "ESA Euclid DR1 NIR-H (red) + VIS (blue) composite · 12\" (N up, E left)"
  fov_arcsec: 12
  survey: auto
  blink_surveys: ["dss2", "unwise"]
  scale_label: "3.34\" (~29.1 kpc at z=1.55)"
  figure: "findings/assets/euclid-dr1-j0618-4841-merging-quasar/figure.webp"
  figure_caption: "Four-panel ESA Euclid DR1 VIS optical, NIR-H infrared (showing stretched red host starlight bridging Partner A toward Quasar B), composite color, and SIR slitless spectra confirming matched H-alpha emission at z=1.55 in both components."

coords:
  ra_deg: 94.6985
  dec_deg: -48.6931
  epoch_mjd: null

identifiers:
  - "WISEA J061847.55-484135.2"
  - "Gaia DR4 5553569735100383616"
  - "Gaia DR4 5553569735104017920"
  - "Euclid DR1 -946977938486931786"
  - "Euclid DR1 -946991745486929996"
  - "DR3Gaia061847.472-484135.44"

summary_rows:
  - label: redshift (H-alpha)
    value: "1.5503 / 1.5517"
    dim: "Δv ≈ 167 km/s"
  - label: separation
    value: "3.344\""
    dim: "~29.1 kpc (Planck18)"
  - label: grism flip check
    value: "18.6 ± 15.3 Å"
    dim: "vs 70–295 Å bleed"
  - label: Gaia FPR 2024
    value: "Class C (0.00)"
    dim: "discarded contaminant"

reproduce:
  command: "python3 findings/code/euclid-dr1-j0618-4841-merging-quasar/fit_lines.py"
  files:
    - path: findings/code/euclid-dr1-j0618-4841-merging-quasar/fit_lines.py
      label: Independent SIR emission-line and RGS000/RGS180 dispersion-flip fitting script
    - path: findings/code/euclid-dr1-j0618-4841-merging-quasar/results.json
      label: Exact measured astrometry, line fits, and dispersion-flip summary table
    - path: findings/code/euclid-dr1-j0618-4841-merging-quasar/CHECKSUMS.json
      label: SHA-256 manifest for raw ESA Euclid DR1 VIS, H, and SIR FITS files
  repo: "https://github.com/0100001001101111/aletheia-j0618-euclid-merging-quasar/tree/379f587"
  data_inputs: "ESA Euclid DR1 Foundation (IRSA TAP + s3://nasa-irsa-euclid-dr1/ VIS, NIR-H, SIR_COMBINED_SPECTRA) and ESA Gaia DR4 (gaiadr4.gaia_source, gaiadr4.grav_lens_combination)."

credit:
  observed_by: "ESA Euclid Consortium & ESA Gaia Collaboration"
  measured_by: "Project Aletheia (independent dual audit: Codex Astra + Claude Opus 5.5)"
  found_by: "Bo / Project Aletheia (@0100001001101111)"

data:
  survey: "ESA Euclid DR1 Foundation + ESA Gaia DR4"
  release: "Euclid DR1 Foundation (2026-11-12) & Gaia DR4 (2026-12-02)"
  usage_rules: "Public ESA/NASA-IPAC IRSA archival data; ESA Euclid and Gaia acknowledgements retained."

known_check:
  date: "2026-12-09"
  sources:
    - "Gaia Focused Product Release: Gravitational lens candidates (A&A 685, A130, Table 2)"
    - "SIMBAD (CDS)"
    - "NASA/IPAC Extragalactic Database (NED)"
    - "Milliquas v8"
    - "VizieR (GraL, Lenscat, Dawes+23, Chen+22, Lemon+23)"
    - "ADS / arXiv (through 2026-12-09)"
  result: "Listed only in Gaia FPR 2024 Table 2 as discarded Class C contaminant (lens score 0.00); zero prior identification in SIMBAD, NED, Milliquas, ADS, or arXiv as a same-redshift colliding quasar pair or dual-quasar candidate."

reported_to: "not yet"
---

## Evidence

- **Parent blind sweep & null control:** Identified during a cross-match of 117,664 Gaia DR4 multiplet component pairs across ~2,018 deg² of Euclid DR1 Foundation (`0/124` false positives on held-out shuffle-sky controls; later recovered independently across all three arms of a 1,139-pair Euclid Wide+Deep spectroscopic sweep where 62/62 independent foreground quasar–star controls failed preselection and 4/4 synthetic controls passed).
- **Slitless spillover ruled out via 180-degree dispersion flip (`RGS000` vs `RGS180`):** Free emission-line fits on the 7 individual unflagged Euclid SIR exposures for each component give H-alpha center offsets `A − B = +3.1 ± 12.5 Å` in `RGS000` and `−15.5 ± 8.8 Å` in `RGS180` — a measured swing of `18.6 ± 15.3 Å` (independent audit: `21.9 ± 12.4 Å`), compared to `70–105 Å` predicted along the actual pointing dispersion angles (up to `295 Å` full projected separation). A scaled Component B spectral template fails Component A by `Δχ² = +187`.
- **Foreground star projection ruled out:** Component A displays a `19σ` H-alpha emission line and `4.3σ` `[O III] 5008` at `z = 1.5503`, plus an extended `0.63"` NIR-H host galaxy with red starlight stretching `~1.5"` toward Component B across the `3.344"` gap.
- **Simple gravitational-lens mirage disfavored:** Component B's `[O III] 5008 / H-alpha` ratio (`0.321 ± 0.025`) is roughly `2–3×` stronger than Component A's (`0.173 ± 0.046`), and Component B shows a clear broad-line quasar profile (`FWHM ≈ 6,535 km/s` single-Gaussian; `~10,400 km/s` broad component) while Component A is narrower (`~2,247 km/s` blended slitless H-alpha+[N II]).
- **Independent dual audit (`PASS_WITH_CAVEATS`):** An independent second auditor directly downloaded raw ESA Euclid VIS, H, and SIR FITS files, recomputed all line fits and orientation flips from scratch, and verified the novelty search.

## Measured

- **Pair sky midpoint (ICRS):** `RA = 94.6985°`, `Dec = −48.6931°`, angular separation `3.344"`.
- **Component A (companion / dual-AGN candidate):** `Gaia DR4 5553569735104017920`, `Euclid DR1 -946991745486929996`, `RA = 94.6991745°`, `Dec = −48.6929997°`; H-alpha `z = 1.550294` (`19σ`), `[O III] 5008` (`4.3σ`), intrinsic blended H-alpha+[N II] `FWHM = 2,247 km/s` (slitless), `[O III] 5008 / H-alpha = 0.173 ± 0.046`; extended NIR-H host `0.63"` stretching `1.5"` toward B.
- **Component B (confirmed broad-line quasar):** `Gaia DR4 5553569735100383616`, `Euclid DR1 -946977938486931786`, `RA = 94.6977938°`, `Dec = −48.6931787°`; H-alpha `z = 1.551712`, narrow `[O III]` `z = 1.5533`, single-Gaussian `FWHM = 6,535 km/s` (two-component broad `~10,400 km/s`), `[O III] 5008 / H-alpha = 0.321 ± 0.025`.
- **Infrared color:** Nearest AllWISE entry within `3.2"` has `W1 − W2 = 1.19 mag` (blended across the pair).
- **Per-grism H-alpha centers:** `RGS000`: A `16,746.7 Å`, B `16,743.6 Å` (`A − B = +3.1 ± 12.5 Å`); `RGS180`: A `16,740.4 Å`, B `16,755.9 Å` (`A − B = −15.5 ± 8.8 Å`).

## Inferred

- **Cosmic distance & lookback time (Planck18 flat ΛCDM):** At `z = 1.551`, lookback time is `~9.5 billion years`.
- **Projected physical separation (Planck18):** `3.344"` corresponds to `~29.1 kpc` (`~95,000 light-years`) on the sky.
- **Rest-frame line-of-sight velocity offset:** `Δv ≈ 167 km/s` from H-alpha line centers (consistent with a gravitationally interacting galaxy pair; true 3D orbital velocity is unmeasured).

## Confidence

- **Same-redshift colliding quasar + glowing companion galaxy (`z ≈ 1.55`):** High (judgment call backed by independent dual-audit reproduction on raw ESA Euclid VIS/H/SIR FITS, `19σ` H-alpha + `4.3σ` `[O III]`, `Δχ² = +187` template rejection, and `18.6 ± 15.3 Å` dispersion-flip check).
- **True dual-quasar (two active supermassive black holes) status:** Open / unconfirmed (slitless `R ~ 450` dispersion blurs H-alpha and `[N II]` together and cannot yet separate a second active black hole from a bright star-forming or Type-2 companion galaxy).

## Left out

- Masked SIR pixels and individual exposures where the partner source was flagged as a spectral contaminant were excluded from clean per-orientation stacks (`7` clean exposures retained per component).
- Raw multi-megabyte FITS cutouts and spectra are hosted in the pinned public GitHub repository (`aletheia-j0618-euclid-merging-quasar`, commit `379f587`) rather than committed directly into Skydex, per Skydex repository size rules.

## Open questions

- **Decisive follow-up observation:** Roughly 30 minutes of ground-based near-infrared long-slit spectroscopy (such as VLT/X-shooter or Magellan/FIRE) aligned along the pair position angle (`PA ≈ 82°`) to resolve clean `H-alpha`, `[N II]`, `H-beta`, and `[O III]` line widths and BPT ionization ratios in Component A. This will decisively distinguish a true `z = 1.55` dual quasar (two feeding supermassive black holes) from a quasar + starburst/Type-2 companion merger.

## Reproduce

- **Pinned public repository (raw ESA Euclid VIS/H/SIR FITS + scripts + independent audits + reveal media):** `https://github.com/0100001001101111/aletheia-j0618-euclid-merging-quasar` (commit `379f587`).
- **Command (inside cloned repo):** `python3 scripts/fit_lines.py` (verifies SHA-256 checksums in `data/CHECKSUMS.json` and recomputes all emission-line and `RGS000`/`RGS180` dispersion-flip measurements).

## Corrections

- `2026-12-09`: Initial candidate submission prepared after independent dual audit (`PASS_WITH_CAVEATS`) and novelty verification across Gaia FPR Table 2, SIMBAD, NED, Milliquas v8, VizieR, ADS, and arXiv.
