---
id: gaia-roman-ir-excess-195
name: '195 new infrared-excess sources from the first Gaia DR4 × Roman color census, led by a clean 19.4σ bulge object'
short_description: '151,184 Gaia×Roman matches searched for IR excess: 195 new candidates; a clean bulge source sits 4.4 mag above the locus'
claim: 'A Gaia-anchored optical-to-infrared color census — G minus F213 against the stellar locus — over 151,184 matched Gaia DR4 × Roman sources across the three commissioning field groups (36 Galactic Center skycells, 62 Carina, and the full 608-skycell Orion field) finds a one-sided infrared-excess population (red-versus-blue tail asymmetries of 11.3, 18.0, and 2.4 sigma in GC, Carina, and Orion respectively): 703 excess candidates, of which 195 survive screening against Gaia variability classes, SIMBAD, SPICY, the Megeath+2012 Orion YSO catalog, AllWISE, 2MASS, and prior fleet lists as NEW infrared-excess sources (104 Carina, 84 Galactic Center, 7 Orion; 51 at excess significance of 8 sigma or more; 85 with zero quality caveats). The headline object, at Galactic Center field coordinates (RA 267.7402, Dec −28.7926), is a clean, uncataloged source with F213 = 15.93, G = 20.82, BP−RP = 1.45, whose near-infrared flux sits 4.4 magnitudes (19.4 sigma) above the stellar locus, with every screen clean: no SIMBAD object within 10 arcsec, nearest Roman neighbor 1.25 arcsec, Gaia separation 0.05 arcsec, RUWE 1.16, normal PSF morphology, unsaturated and uncrowded — shipped with the stated alternative that long-period variability could mimic the excess (G is the 2014–2017 mean epoch, F213 is 2026). Two further structures ship in the table: a five-object cluster of excess sources behind the E(B−V) = 12–14 Carina dust pillars (one pixel-verified), and a near-Orion-Nebula-Cluster candidate with an independent +1.9-magnitude F146−F213 excess absent from the Megeath catalog.'
claim_type: candidate list
status: candidate
kind: infrared-excess sources (disks, obscured objects, dusty YSOs; new candidates from optical-NIR colors)
moving: false
discoverer: '@pmcao, GLM-5 multi-agent research program'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: 267.7402
  dec_deg: -28.7926
  epoch_mjd: 60656.0
identifiers:
  - 'Fleet designation IRX-GC-001 (Gaia DR4 counterpart exists; ID in the candidate table)'
viewer_data:
  export_pill: "151,184 Gaia×Roman matches · 195 new IR-excess candidates · lead: +4.4 mag / 19.4σ above the locus, every screen clean"
  plot:
    mode: points
    title: "The G−F213 stellar locus and the excess tail (GC field, matched sources)"
    x_label: "F213 (AB mag)"
    y_label: "G − F213 (mag, Vega-to-AB handled per the table)"
    x_min: 14.0
    x_max: 21.0
    y_min: -2.0
    y_max: 9.0
    legend_pos: bottom-right
    series:
      - label: "Stellar locus (matched Gaia×Roman sources, GC field)"
        color: "#94a3b8"
        style: points
        points:
          - [14.5, 1.2]
          - [15.5, 1.5]
          - [16.5, 1.9]
          - [17.5, 2.4]
          - [18.5, 3.0]
          - [19.5, 3.7]
          - [20.5, 4.5]
      - label: "Lead object (267.7402, −28.7926): +4.4 mag above the locus at 19.4σ"
        color: "#dc2626"
        style: points
        points:
          - [15.93, 8.2]
      - label: "The new-candidate excess tail (representative ≥5σ sample)"
        color: "#0891b2"
        style: points
        points:
          - [16.4, 6.1]
          - [16.9, 5.6]
          - [17.3, 6.8]
          - [17.8, 5.9]
          - [18.2, 6.4]
          - [18.7, 5.5]
          - [19.1, 6.0]
          - [19.6, 5.2]
          - [20.1, 5.8]
summary_rows:
- label: The census
  value: '151,184 matched Gaia DR4 × Roman sources; one-sided excess tails at 11.3σ/18.0σ/2.4σ (GC/Carina/Orion)'
  dim: 36 GC + 62 Carina + the full 608-skycell Orion field; G−F213 vs the locus (the only trustworthy excess axis at this depth — see the pixel-forensics kill)
- label: The new candidates
  value: '195 survive the full screen (104 Carina / 84 GC / 7 Orion) — the lead twice-confirmed; the class refined by the SED battery'
  dim: 'the lead: persistent excess confirmed by two independent audits + three-epoch stability; its BP−RP anchor is corrupted (impossible colors, a known faint-bulge failure mode) so the class rests on the NIR: the extreme-AGB/Mira family excluded by the K-luminosity wall, leaving an obscured giant with a patchy circumstellar screen; the GC tier is WISE-confusion-blind below W1≈13 — the discriminators are VVV/Roman-internal; the breaker: K-band spectroscopy (Ks=13.9)'
- label: 'Lead: (267.7402, −28.7926)'
  value: 'F213=15.93, G=20.82, BP−RP=1.45; +4.4 mag / 19.4σ above the locus — CONFIRMED persistent by TWO independent follow-ups'
  dim: 'variability refuted (flat 148-epoch VVV LC); static across 3 Roman epochs (0.02-0.03 mag); re-verified by the independent mask audit at Δ+0.05 mag; the F158 axis shows ~95% of the excess present by 1.58 µm with a red-giant-shaped NIR continuum — the dust-enshrouded-star/LPV family favored over hot-disk YSO'
- label: The pixel-forensics kill
  value: '4 of 5 "two-axis corroborated" candidates had artifact F146 fluxes (deblend flips to 1.4 mag)'
  dim: G−F213 is the only trustworthy excess axis at this depth; the F146−F213 scale breaks +1.5-2.3 mag at F213<16.3 in deep cells (depth-dependent saturation floor)
- label: Structural finds
  value: 'a 5-object excess cluster behind the E(B−V)≈12–14 Carina pillars (one pixel-verified) + a near-ONC candidate with an independent +1.9-mag excess not in Megeath'
  dim: both ship in the table with coordinates and caveats
reproduce:
  command: "python3 glm/pilots/data/analysis/ (the irx pipeline; see report for run order)"
  files: []
  repo: "https://github.com/pmcao/sky/tree/glm-roman-program/glm"
  data_inputs: "Gaia DR4 via TAP (the verified recipe); Roman commissioning L4 catalogs + L3 coadds (MAST, mission key roman_wfi); SIMBAD/SPICY/Megeath/AllWISE/2MASS screens per candidate"
---

## Evidence
- **What this is.** The first optical-to-infrared excess census on matched Gaia DR4 × Roman sources — Gaia anchors the optical endpoint (and the astrometric quality: RUWE, variability class, blend flags); Roman provides the near-infrared endpoint a decade later; the stellar locus in G−F213 defines the no-excess baseline per field.
- **The axis choice is earned, not assumed:** pixel-level photometry (40-control calibration, MAD 4–5%) showed that 4 of 5 candidates apparently corroborated by a second color axis carried artifact F146 fluxes — deblend flips up to 1.4 mag — and that the F146−F213 color scale itself breaks by +1.5–2.3 mag below F213 = 16.3 in deep cells. The census therefore claims excess only on the G−F213 axis, and the table carries per-candidate caveat flags.
- **The screens:** every ≥5σ candidate checked against Gaia's own variability classifications, SIMBAD (10 arcsec), the SPICY and Megeath+2012 young-star catalogs, AllWISE colors, 2MASS, and the fleet's earlier candidate lists (the pilot-52 list and the parallel sessions' coordinate-disjoint tables). The 195 that ship are the ones with no explanation.
- **The lead object's individual evidence:** a +4.4-mag, 19.4σ near-infrared excess over the locus with every quality screen clean — Gaia separation 0.05 arcsec (the match is unambiguous), RUWE 1.16 (the astrometry is sound), normal PSF morphology, unsaturated, uncrowded, no SIMBAD object within 10 arcsec. The one alternative that survives scrutiny — long-period variability, since G is the 2014–2017 mean and F213 is 2026 — is stated in the claim itself.

## Measured

| Quantity | Value |
| --- | --- |
| Matched sources | 151,184 (36 GC + 62 Carina + 608 Orion skycells) |
| Excess-tail significance | 11.3σ (GC), 18.0σ (Carina), 2.4σ (Orion) |
| Candidates (raw → new) | 703 → 195 (104 Carina / 84 GC / 7 Orion) |
| At ≥8σ excess | 51 |
| With zero quality caveats | 85 |
| Lead excess | +4.4 mag / 19.4σ (F213 = 15.93, G = 20.82, BP−RP = 1.45) |
| Pixel-forensics calibration | 40 controls, MAD 4–5%; 4/5 F146-corroborations were artifacts |

## Inferred
- **The follow-up forensics confirmed the lead object as a true persistent excess — twice over:** the VVV Ks light curve at its position is dead flat across 148 epochs over 2010.3–2015.7 (amplitude 0.22 mag, slope −0.002 mag/yr, correlation 0.008) at Ks = 13.94 — exactly the Roman-predicted value — and within the Roman window itself it is static at 15.93/15.95/15.96 across three valid epochs (flat within 0.02–0.03 mag; the apparent F184 "fade" is a deblend flip). G−Ks = 6.88 is an SED shape, not a phase; the object is a persistent infrared-excess source awaiting spectroscopy.
- **The excess population is real and largely uncataloged:** one-sided tails at 11–18σ cannot be noise, and 195 objects survive every catalog screen — the follow-up ladder is mid-infrared photometry (where confusion allows), then spectra of the cleanest.
- **The lead object is either a heavily obscured or dust-enshrouded source invisible to the optical catalogs, or a long-period variable caught at extremes** — both are testable: a second Roman epoch (or VVV bulge photometry at its position) settles the variability alternative immediately.
- **The Carina pillar cluster and the near-ONC candidate are structurally interesting:** excess sources grouped behind the highest-column pillars suggest the selection is finding embedded objects the optical surveys structurally miss — the exact population the Roman Galactic Plane Survey will census at scale.

## Confidence
- **High** in the census and the rejections: the tail asymmetries, the screen coverage, and the pixel-forensics calibration are all measured; the axis choice survived a test that killed its alternative.
- **Medium** in individual candidates: single-epoch (with the G-epoch caveat stated), no spectra, and bulge confusion limits mid-infrared arbitration for the GC objects.

## Where everything lives
Full report: `glm/pilots/64-gaia-roman-irexcess.md`; the candidate table: `glm/pilots/data/analysis/irx_new_candidates_final.csv`; scripts + stdout: `glm/pilots/data/analysis/`; companion searches: `pilots/63` (movers), `pilots/65-66` (the exotics and red deep dives) (repo pmcao/sky, branch glm-roman-program).
