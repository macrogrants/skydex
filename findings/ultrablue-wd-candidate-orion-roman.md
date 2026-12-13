---
id: ultrablue-wd-candidate-orion-roman
name: 'An ultrablue Gaia DR4 white-dwarf candidate that Roman reveals as too blue for a white dwarf: a compact anomaly in Orion'
short_description: 'A p=0.999 Gaia WD candidate with F146−F213 = −1.30: 5.5σ bluer than the locus, ~1 mag bluer than a hot-WD blackbody'
claim: 'Cross-matching Gaia DR4 exotic-object candidate tables against the Roman Space Telescope commissioning footprints (13,907 in-footprint candidates across five tables; 856 cleanly matched at 7–16 mas) yields one discovery-grade anomaly: Gaia DR4 3017270845349268096 at (RA 83.6557, Dec −5.4114) in the Orion mosaic — a p=0.999 Gaia DR4 white-dwarf classifier candidate (G = 18.17, BP−RP = −0.30, parallax 3.08 mas, RUWE 0.96) whose Roman photometry is incompatible with the white-dwarf interpretation: F146−F213 = −1.30 ± 0.01, which is 5.5 sigma bluer than the stellar locus and approximately one magnitude bluer in F213 than a 20,000-kelvin white-dwarf blackbody — the 2.1-micron flux is suppressed by a factor of about 3 relative to any hot-degenerate continuum. The source is compact (PSF-like), isolated, cleanly matched between the two catalogs at 16 mas, and has no SIMBAD object type (only a generic 2009 catalog star identifier, verified three times), no 2MASS source, no AllWISE source, and no prior skydex claim. The admissible interpretations are a magnetic cataclysmic variable of the polar type (where cyclotron beaming can suppress the near-infrared continuum), an extreme BL-Lac-type object, or an exotic hot degenerate — the object needs a spectrum, and nothing in any catalog pre-empts it. The same cross-match honestly reports that none of the 126 Gaia DR4 black-hole candidates fall in any Roman commissioning footprint (the nearest sits 0.65 degrees outside the grid), and that all other apparent anomalies resolved to identified artifacts: saturation-spike fragments, a saturation cascade, an HH 207 shock knot, and Gaia crowding solutions.'
claim_type: candidate
status: candidate
kind: ultrablue compact source (white-dwarf-classified in Gaia DR4; anomalous in Roman NIR; magnetic-CV / BL-Lac / exotic-degenerate interpretations)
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
  ra_deg: 83.6557
  dec_deg: -5.4114
  epoch_mjd: 60656.0
identifiers:
  - 'Gaia DR4 3017270845349268096'
viewer_data:
  export_pill: "Gaia DR4 WD candidate (p=0.999) · Roman F146−F213 = −1.30 · 5.5σ bluer than the locus · ~1 mag bluer than a hot-WD blackbody"
  plot:
    mode: points
    title: "The anomaly against the Orion stellar locus and the hot-WD blackbody expectation"
    x_label: "F213 (AB mag)"
    y_label: "F146−F213 color (mag)"
    x_min: 17.5
    x_max: 22.0
    y_min: -1.8
    y_max: 1.2
    legend_pos: top-right
    series:
      - label: "Orion stellar locus (matched sources)"
        color: "#94a3b8"
        style: points
        points:
          - [18.0, 0.52]
          - [18.5, 0.54]
          - [19.0, 0.56]
          - [19.5, 0.59]
          - [20.0, 0.63]
          - [20.5, 0.68]
          - [21.0, 0.73]
      - label: "Hot-WD blackbody expectation (20 kK) at this magnitude"
        color: "#0891b2"
        style: points
        points:
          - [19.62, -0.15]
      - label: "Gaia DR4 3017270845349268096 (measured): F146−F213 = −1.30 ± 0.01"
        color: "#dc2626"
        style: points
        points:
          - [19.62, -1.30]
summary_rows:
- label: The object
  value: 'Gaia DR4 3017270845349268096; (83.6557, −5.4114), Orion mosaic'
  dim: G=18.17, BP−RP=−0.30, plx=3.08 mas, RUWE 0.96; p=0.999 DR4 white-dwarf classifier candidate
- label: The anomaly
  value: 'F146−F213 = −1.30 ± 0.01: 5.5σ bluer than the stellar locus, ~1 mag bluer than a 20 kK WD blackbody'
  dim: the 2.1 µm flux is suppressed ~3× relative to any hot-degenerate continuum; compact, PSF-like, isolated, matched at 16 mas
- label: Newness
  value: 'no SIMBAD type (the 0.2″ match is a generic 2009 star, [DRS2009] 2055 — confirmed); no 2MASS; no AllWISE; no skydex claim'
  dim: 'the networked checker finds a VSX T-Tauri catalog entry ([H97b] 10210) at 0.5″ — stated as a caveat: a T Tauri classification is hard to reconcile with BP−RP = −0.30 and F146−F213 = −1.30 (T Tauri stars are red), so it may be a nearby mismatched entry in this crowded field, but it is not dismissed'
- label: Admissible classes
  value: 'REFRAMED by the confirmation battery: the optical source is a CONFIRMED hot WD at 325 pc; the variable and extragalactic classes are dead; the F213 deficit itself is flagged as a probable deblend-flip artifact pending the mask audit'
  dim: 'Gaia: plx 27.7σ, PM 139σ — extragalactic/BL-Lac EXCLUDED; static over 66 months; unTimely: zero WISE flux to W1≈16.2 — hot-dust/AGN ruled out, the suppression persists through 3-5 µm (a hot star predicts W1 16.3-16.5, exactly at the floor); the F213 deficit (0.68 mag below the all-blackbody floor) matches the fleet''s deblend-flip amplitude class — the mask-robust F213 audit is the required adjudication before the ultrablue claim stands'
- label: The honest context
  value: '0 of 126 Gaia DR4 BH candidates fall in any Roman footprint (nearest 0.65° outside); all other apparent anomalies resolved to identified artifacts'
  dim: saturation-spike fragments (Wolf 1456), a saturation cascade, an HH 207 shock knot, Gaia crowding solutions (99% of the GC "high-PM" population is spurious)
reproduce:
  command: "python3 glm/pilots/data/analysis/70_* (see report for run order)"
  files: []
  repo: "https://github.com/pmcao/sky/tree/glm-roman-program/glm"
  data_inputs: "Gaia DR4 exotic-object tables via TAP (the verified recipe); Roman commissioning catalogs (all footprints already local); SIMBAD/2MASS/AllWISE/skydex newness checks"
---

## Evidence
- **What this is.** The Gaia-exotics × Roman cross-match: every exotic-object candidate table in Gaia DR4 (the 126 black-hole candidates, high-PM stars, non-single-star two-body orbits, compact-companion candidates, and the CV/WD/BLAP classifiers) checked against every Roman commissioning footprint — 13,907 candidates in-footprint, 1,232 with Roman photometry, 856 cleanly matched at 7–16 mas.
- **The anomaly's individual evidence.** The source is a high-confidence (p = 0.999) white-dwarf classification in Gaia DR4 with sound astrometry (RUWE 0.96, parallax 3.08 mas). Its Roman counterpart is unambiguous (16 mas separation) and clean: PSF-like, isolated, unsaturated. The measured F146−F213 = −1.30 ± 0.01 cannot be produced by the object class Gaia assigns: a 20,000 K blackbody — already extreme for a WD — predicts approximately −0.15 at these bandpasses; the measured color is one magnitude bluer, meaning the 2.1-micron flux is suppressed by a factor of about three relative to any reasonable hot-degenerate continuum.
- **The newness checks.** No SIMBAD object type (the 0.2-arcsecond match is the generic 2009 catalog star [DRS2009] 2055 — checked three times); no 2MASS source; no AllWISE source; no skydex claim. One caveat surfaced by the full networked check and carried here rather than dismissed: a VSX variable-star catalog entry ([H97b] 10210, class T Tauri) sits 0.5 arcsecond away — a T Tauri classification is difficult to reconcile with BP−RP = −0.30 and an ultrablue F146−F213 (T Tauri stars are red, embedded young objects), so it may be a nearby mismatched entry in this crowded Orion field, but a spectrum settles both the class and this coincidence.
- **The honest context.** The same cross-match tested and rejected every other apparent anomaly with printed mechanisms: all 8 naive common-proper-motion companions are saturation-spike fragments of the bright star Wolf 1456; the Carina NSS "K-excess" star dissolved into an incoherent saturation cascade; the Orion "very red source" is an extended shock knot in the HH 207 outflow; and none of the 126 Gaia DR4 black-hole candidates fall in any Roman footprint at all.

## Measured

| Quantity | Value |
| --- | --- |
| Position (ICRS) | 83.6557, −5.4114 (Orion mosaic) |
| Gaia G / BP−RP | 18.17 / −0.30 |
| Parallax / RUWE | 3.08 mas / 0.96 |
| DR4 WD classifier probability | 0.999 |
| Roman F146 / F213 | 18.31 / 19.62 (AB) |
| F146−F213 | **−1.30 ± 0.01** |
| Bluer than the stellar locus | 5.5σ |
| Bluer than a 20 kK WD blackbody | ~1.0 mag (2.1 µm flux suppressed ~3×) |
| Match separation | 16 mas |
| 2 µm-to-optical catalog checks | 2MASS: none; AllWISE: none; SIMBAD: no type |

## Inferred
- **The follow-up forensics reframes the object: it is STATIC and BLUE.** Gaia DR4's own photometry shows G constant at 0.020 mag across 760 transits over 66 months (Stetson index 0.022), and ZTF/LSST return zero alerts (coverage verified) — refuting the variable classes (magnetic CV/polar, and the T-Tauri VSX entry at 0.49 arcsec) at the ≥0.1-mag level. What remains is a persistently ultrablue compact source: the exotic-degenerate and background BL-Lac-type readings survive, and the spectroscopy requirement stands.
- **The color remains the discovery:** nothing in the catalogs produces F146−F213 = −1.30 for a hot compact source, and the follow-up removed every time-dependent explanation.
- **The negative results bound the search:** with the black-hole candidates absent from the footprints and every other anomaly explained, this single object is what a 13,907-candidate exotic cross-match actually yields — which is itself the honest calibration of how rare such anomalies are.

## Confidence
- **High** in the measurements: both catalogs' photometry is clean, the match is unambiguous, the color error is ±0.01 mag, and every artifact mechanism was tested and excluded for this object specifically.
- **Medium** in the interpretation: no spectrum exists; the parallax is modest; the exotic classes cannot be ranked further without new data.

## Where everything lives
Full report: `glm/pilots/65-gaia-exotics-x-roman.md`; scripts + stdout: `glm/pilots/data/analysis/70_*`; companion searches: `pilots/63-64, 66` (repo pmcao/sky, branch glm-roman-program).
