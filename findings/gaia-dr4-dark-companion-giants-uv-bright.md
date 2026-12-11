---
id: gaia-dr4-dark-companion-giants-uv-bright
name: Giants that look like hosts of small black holes often glow ultraviolet
batch_count: 89
short_description: 89 Gaia giants with apparently dark, heavier partners; most observed in UV are UV-bright
subtitle: Gaia DR4 AstroSpectroSB1 giants with κ ≥ 0.9 · 12 of 16 UV-bright vs 17 of 193 controls · flagship HD 241325
claim: 'Among 89 Gaia DR4 giants whose astrometry limits companion light to a few per cent and whose companions would outweigh them if dark (for giants up to 3 solar masses), 12 of 16 in a common colour-magnitude cut are UV-bright in GALEX against 17 of 193 comparable giants (p = 6.4e-9), pointing to hidden hot companions: looking dark at DR4 precision does not establish a black hole. For the flagship HD 241325, a community candidate, an A/early-F blue excess in its DR4 XP spectrum favours hidden stars (likelihood ratio about 16; P(BH) 0.060 at equal prior odds).'
claim_type: new population result; independent test of a community candidate
kind: dark-companion-candidates
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
identifiers:
- HD 241325
- Gaia DR4 180549365585406848
- doi:10.5281/zenodo.25104068
images:
  figure: findings/assets/gaia-dr4-dark-companion-giants-uv-bright/figure.webp
  figure_caption: '(a) HD 241325''s Gaia DR4 XP spectrum against 400 single giants, with an A-star pair carrying 2.9% of the G light. (b) Fraction UV-bright in GALEX (NUV excess > 1 mag): the class against matched control giants.'
summary_rows:
- label: class
  value: 89 giants
  dim: Gaia DR4 AstroSpectroSB1, P 300-3000 d, f/sin³i ≥ 0.75, κ ≥ 0.9 (median κ error 0.08)
- label: UV-bright (common cut)
  value: 12 of 16 vs 17 of 193 controls
  dim: dereddened GALEX NUV excess > 1 mag; Fisher p = 6.4×10⁻⁹; 9 vs 3 above 2 mag
- label: all observed members
  value: 57-92% UV-bright
  dim: 49 GALEX-observed; 17 covered members undecided, 40 not covered
- label: dark at 2σ
  value: 11 of 89
  dim: κ ≥ 0.9 at DR4 precision does not establish darkness
- label: wider class (257)
  value: NUV excess grows as κ falls
  dim: Spearman ρ = -0.54; 38 of 43 matched members UV-bright
- label: HD 241325
  value: M2 3.51 [3.14, 3.90] M☉ if dark
  dim: blue XP excess ~3% of the flux; LR(pair:BH) ≈ 16 (2-70); P(BH) 0.060 at equal prior odds
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 nss_two_body_orbit, epoch RVs and XP spectra (ESA Gaia archive); GALEX (MAST); TESS; ROSAT; Swift/UVOT archive; 2MASS. Full method, the table of the 89 and numbers: doi:10.5281/zenodo.25104068.'
credit:
  observed_by: ESA Gaia (DPAC); GALEX; TESS; ROSAT; Swift; 2MASS
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'Class defined in this work; most members lie below the DPAC black-hole search threshold, so it is not a claim by Gaia''s team. HD 241325: orbit by Gaia DR4 (DPAC); joint orbit fit, astrometric/RV size ratio and hidden-pair test by B. Rush (Zenodo 24752647, 24785335); first written analysis by the DeepTrain Gaia DR4 sprint (Skydex hd-241325, A. Panigrahi); automatic label by P. P. Devine (Zenodo 24903799). UV test, XP analysis and likelihood ratios by Varun Mathur.'
data:
  survey: Gaia DR4 + GALEX
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Skydex hd-241325 (DeepTrain Gaia DR4 sprint, A. Panigrahi, 2026-12-04)
  - Rush 2026, Zenodo 24752647 and 24785335 (joint fit; 47 giant binaries with apparently dark companions)
  - Devine 2026, Zenodo 24903799
  - Parsons & Ake 1998; Parsons 2004; Griffin & Griffin 2020 (hot companions of cool giants)
  - Bashi et al. 2026, arXiv:2612.02782 (LIA dark systems)
  - Gaia DR4 black-hole table (Gaia Collaboration 2026, arXiv:2612.04279)
  - 'Skydex entries tested (1; verdict in the body): hd-241325'
  result: 'HD 241325 was first analysed in writing by the DeepTrain sprint (Skydex hd-241325), after B. Rush fitted its orbit and ran a hidden-pair test; this entry tests that candidate and its DR4 siblings. Hot companions of cool giants are known from UV and composite spectra (Parsons & Ake 1998; Parsons 2004; Griffin & Griffin 2020); as far as I can find, the ultraviolet brightness of the DR4 class of apparently dark, heavy companions is new. Rush''s 47 giants overlap the class (17 of 47).'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104068 (2026-12-11).
---

## Evidence
- Method: the class is every Gaia DR4 AstroSpectroSB1 giant with P = 300-3000 d and f/sin³i ≥ 0.75 whose photocentre-to-RV ratio κ (parallax-calibrated) is ≥ 0.9, so the astrometry limits companion light to a few per cent and the companion would outweigh a giant of up to 3 solar masses if dark.
- Control test: in a common colour-magnitude cut (BP-RP < 2, G < 11), 12 of 16 class members have a dereddened GALEX NUV excess above 1 mag, against 17 of 193 control giants without such orbits (Fisher p = 6.4×10⁻⁹); 10 against 4 exceed 1.5 mag and 9 against 3 exceed 2 mag.
- Across the wider class of 257, the NUV excess grows as κ falls (Spearman ρ = -0.54), which places the UV light on the astrometric companions.

## Measured
- 57-92% of the 49 GALEX-observed members are UV-bright (17 non-detections are uninformative); only 11 of the 89 are dark-looking at 2σ (κ - 2σ ≥ 0.9).
- HD 241325 (1.03 kpc): 943-d orbit, f(M) = 1.058 ± 0.022 (stat) ± 0.06 (sys) M☉, giant 2.87 [2.28, 3.58] M☉, companion 3.51 [3.14, 3.90] M☉ if dark; DR4 XP blue excess shaped like A- to early-F-type light at about 3% of the flux, found in only 1 of 41 to 2 of 466 luminosity-matched giants.

## Inferred
- Hidden hot companions are the common explanation for the class; the source of the hot light is not established for the low-mass members.
- HD 241325: allowing a black hole plus an unrelated A-type tertiary, LR(pair:BH) ≈ 16 (2-70; 5-15 over XP evidence strengths); P(BH) = 0.060 (median; mean 0.100) at equal prior odds and 7.2×10⁻⁶ to 1.2×10⁻³ over population-prior variants.

## Confidence
The class statistic is computed (Fisher test against matched controls). P(BH) for HD 241325 depends on the assumed tertiary fraction and priors, stated as ranges. The heavier-than-the-giant condition rests on host masses that are not measured for most members. AI agreement is not independent confirmation.

## Skydex entries tested
- `hd-241325`: not supported as a dark companion: orbit and mass function confirmed (M2 3.51 [3.14, 3.90] M☉ if dark), but the DR4 XP blue excess favours a hidden A/early-F pair (LR ≈ 16, 2-70; P(BH) 0.060 at equal prior odds), the alternative the entry itself left open.

## Left out
Members without GALEX coverage (40) are untested in the UV.

## Open questions
- Blue spectra of HD 241325 (R ≥ 5000, S/N ≥ 100 at 380-450 nm), three or more over 2-6 weeks and more at the Oct 2027 / Oct 2028 velocity extremes: A-star lines that shift on the orbit would confirm a hidden pair; their absence would reopen a dark companion.
- Swift/UVOT UV for the undecided and uncovered members; four UV-normal members remain dark-companion candidates.

## Reproduce
Full method, the table of the 89 and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104068.

## Corrections
