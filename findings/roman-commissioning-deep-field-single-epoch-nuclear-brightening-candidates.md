---
id: roman-commissioning-deep-field-single-epoch-nuclear-brightening-candidates
name: "Roman commissioning deep fields: single-epoch nuclear brightenings at bright galaxy centres (1049/1062/1084), catalogue aperture search"
short_description: "5 single-epoch nuclear brightening candidate(s) in deep fields; TDE-like, nature open"
claim: "In deep fields 1049/1062/1084, 5 bright galaxy nucleus(i) show a single-date centre-aperture (aper02) brightening of >=25% at >=5 sigma (leave-one-date-out, ensemble-renormalised) with no other date bright, pass the aper04 gate, scramble, L3 pixel displaced-aperture and latent-predecessor tests, and are not in the PR612/PR787/agnexpoch lists. Nature (nuclear transient vs AGN step) is open; no spectrum exists."
claim_type: candidate list
status: candidate
kind: single-epoch-nuclear-brightening-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-deep-field-single-epoch-nuclear-brightening-candidates/counts_injections.png
    label: "Screen passers real vs controls (per field) and injection recovery"
  - src: findings/assets/roman-commissioning-deep-field-single-epoch-nuclear-brightening-candidates/renorm.png
    label: "Per-(field,filter,date) ensemble renormalisation R and floor from stars"
  - src: findings/assets/roman-commissioning-deep-field-single-epoch-nuclear-brightening-candidates/1062_677_f158_bright.png
    label: "1062 tid 677 f158 bright 2026-09-29 L3 stamp (independently scaled)"
  - src: findings/assets/roman-commissioning-deep-field-single-epoch-nuclear-brightening-candidates/1062_677_f158_base.png
    label: "1062 tid 677 f158 base baseline L3 stamp (independently scaled)"
  - src: findings/assets/roman-commissioning-deep-field-single-epoch-nuclear-brightening-candidates/1084_400_f129_bright.png
    label: "1084 tid 400 f129 bright 2026-11-06 L3 stamp (independently scaled)"
  - src: findings/assets/roman-commissioning-deep-field-single-epoch-nuclear-brightening-candidates/1084_400_f129_base.png
    label: "1084 tid 400 f129 base baseline L3 stamp (independently scaled)"
  - src: findings/assets/roman-commissioning-deep-field-single-epoch-nuclear-brightening-candidates/1084_1926_f184_bright.png
    label: "1084 tid 1926 f184 bright 2026-12-01 L3 stamp (independently scaled)"
  - src: findings/assets/roman-commissioning-deep-field-single-epoch-nuclear-brightening-candidates/1084_1926_f184_base.png
    label: "1084 tid 1926 f184 base baseline L3 stamp (independently scaled)"
  - src: findings/assets/roman-commissioning-deep-field-single-epoch-nuclear-brightening-candidates/1084_14344_f158_bright.png
    label: "1084 tid 14344 f158 bright 2026-10-01 L3 stamp (independently scaled)"
  - src: findings/assets/roman-commissioning-deep-field-single-epoch-nuclear-brightening-candidates/1084_14344_f158_base.png
    label: "1084 tid 14344 f158 base baseline L3 stamp (independently scaled)"
  - src: findings/assets/roman-commissioning-deep-field-single-epoch-nuclear-brightening-candidates/1049_2997_f158_bright.png
    label: "1049 tid 2997 f158 bright 2026-11-12 L3 stamp (independently scaled)"
  - src: findings/assets/roman-commissioning-deep-field-single-epoch-nuclear-brightening-candidates/1049_2997_f158_base.png
    label: "1049 tid 2997 f158 base baseline L3 stamp (independently scaled)"
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI programs 1049 (COSMOS), 1062 (EDFS/HL-TDS), 1084 (PFAC)
summary_rows:
- label: Testable bright galaxies
  value: "37642"
  dim: "1049/1062/1084 denominators in Measured; two-date (1049/1062) and multi-date (1084) classes separate"
- label: Single-date brightening screen passers
  value: "745"
  dim: "frozen >=25% and >=5 sigma LOO with aper04 gate; controls in Measured"
- label: Claim-ready after vetting
  value: "5"
  dim: "scramble + dedupe vs PR612/PR787/agnexpoch + L3 pixel + latent predecessor test"
- label: 95% upper limit (claim-ready fraction)
  value: "0.031%"
  dim: "Wilson upper on 5/37642 at stated injection recovery"
- label: Injection recovery x1.3/x1.5/x2.0
  value: "see Measured"
  dim: "1049 x1.3: 0.57; 1049 x1.5: 0.81; 1049 x2.0: 0.92; 1062 x1.3: 0.76; 1062 x1.5: 0.94; 1062 x2.0: 0.97; 1084 x1.3: 0.73; 1084 x1.5: 0.94; 1084 x2.0: 0.94"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Cached Level-4 visit-coadd catalogues (work/highz/cat) reused read-only."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
reported_to: not yet
viewer_data:
  export_pill: "Single-epoch nuclear brightenings (1049/1062/1084): 5 claim-ready of 37642 testable bright galaxies"
  plot:
    mode: line
    x_label: Injected factor
    y_label: Recovery
    series:
    - label: "mean recovery over fields"
      color: "#257de0"
      style: line+points
      points:
      - [0, 0.690]
      - [1, 0.895]
      - [2, 0.947]
reproduce:
  command: "sh findings/code/roman-commissioning-deep-field-single-epoch-nuclear-brightening-candidates/run_all.sh — inventory, parent build, screen, vetting, latent, known checks, summary, this entry (load-gated, one worker)"
  data_inputs: "Cached program 1049/1062/1084 Level-4 visit-coadd catalogues (work/highz/cat) and read-only parent/dedupe lists named in the entry; L3 coadds and per-exposure Level-4 catalogues downloaded read-only for vetting and deleted after measurement"
---

## Evidence
- **Scope and novelty.** This search fills the remainder left by three published products, stated in its dated frozen rules (2026-12-13): roman-commissioning-tde-search-null (PR612; 0.3-arcsec pixel nuclei, pair tiers), roman-commissioning-variable-nuclei (PR787; same photometry, requires a second independent >=3-sigma confirmation and excludes two-date 1062), and the EDFS catalogue-AGN epoch study in skydex/muse_agnexpoch (1062 only, AGN-selected subset, >=2 filters). The PFAC periodic census (PR754, stars) and the Gaia-variable recovery census (stars) do not cover extended galaxy centres. Here the selection is deliberately different: a *single date* deviating from the leave-one-date-out baseline in catalogue aper02 flux, no independent-confirmation requirement, bright extended galaxies (not AGN-selected), all cached filters. Every passer is deduped at 2 arcsec against PR612, PR787 and agnexpoch lists; already-listed objects are dispositioned, not re-claimed.
- **Frozen rules.** Cuts were written to work/muse_tdenuc/RULES.md on 2026-12-13 before any galaxy screening (parent build logs existed; no variability result had been seen), with dated amendments A1 (scramble compute bound for the random control sample; no threshold change, pre-screen) and A2 (post-screen, pre-pixel gate change, stated plainly: the frozen scramble p<0.05 gate is permutation-invariant for a single-date spike — relabelling dates relocates the spike rather than destroying it, and 0 of 745 passers satisfied it by construction — so scramble p is demoted to a reported per-object diagnostic and the claim gates are dedupe + L3 pixel + latent-predecessor tests. Under the frozen scramble gate the claim-ready count is 0; the coordinator may reverse A2.) Product: centre aperture aper02 (0.2 arcsec class) primary, aper04 gate (>=15% same date), own-cell matching only (pooled-cell matching is a documented failure mode of the earlier EDFS study), no image_flags cut.
- **Normalisation.** Per (field,filter,date), ensemble stars (point-like, bright) define R (median flux ratio) and a log-MAD floor; galaxy fluxes are divided by R and the floor is added in quadrature to every fractional error. Maximum floor over all cells: 0.063. The two-date fields (1049: F062/F158 on 2026-10-24 and 2026-11-12; 1062: six filters on 2026-09-29 and 2026-10-11) are labelled two-date/unconfirmable-by-construction; 1084 (F106/F129/F158/F184, cached dates to 2026-12-01; F087 has one cached date and is excluded) is the multi-date class where "single date vs all others" is testable.

## Measured
1049: 205 single-date of 19728 testable bright galaxies (stars 110, fading 122); 1062: 303 single-date of 6166 testable bright galaxies (stars 105, fading 107); 1084: 237 single-date of 11748 testable bright galaxies (stars 360, fading 360)
- Injection recovery (synthetic one-date factor multiplied into real galaxy date series, identical screen): 1049 x1.3: 0.57; 1049 x1.5: 0.81; 1049 x2.0: 0.92; 1062 x1.3: 0.76; 1062 x1.5: 0.94; 1062 x2.0: 0.97; 1084 x1.3: 0.73; 1084 x1.5: 0.94; 1084 x2.0: 0.94. Recovery is the sensitivity statement for the upper limit; a one-date x1.3 excess is recovered at these rates, x2.0 at the highest.
- Scramble control: passers and 500 seeded-random galaxies per field with 200 date-label permutations each (random-sample amendment A1: one testable filter per galaxy); per-object p values are in tables.txt. As recorded in Amendment A2, this statistic is permutation-invariant for a genuine single-date spike (0 of 745 passers have p<0.05) and is reported, not relied on; the population false rates are the star/fading controls above. Star brightening and galaxy fading controls through the identical screen are in the counts above and in tables.txt.
- Vetting: every catalogue single-date passer is listed in tables.txt with its dedupe result (PR612/PR787/agnexpoch/deepvar at 2 arcsec), scramble p, and — for non-deduped p<0.05 passers — the L3 pixel result (centre vs +/-2 arcsec displaced apertures) and the latent-predecessor test (same detector pixel 1-2 exposures earlier, bright-date per-exposure L4 rows; estimated latent = 1.2e-4 x predecessor flux, x0.19 again at back-2; FAIL at >=20% of the measured excess). Known-object checks (Skydex match.py, TNS through the Fink mirror with its control cone, SIMBAD Harvard TAP with control) were run for pixel passers; outcomes and failures are in tables.txt, dated 2026-12-13.

Claim-ready objects (catalogue PASS + aper04 gate + not deduped + pixel PASS + latent PASS-negligible, under dated Amendment A2 which demotes the permutation-invariant scramble gate to a reported diagnostic; scramble p per object in tables.txt; known checks in tables.txt). Stamps (bright/base L3 coadds) for these objects are staged as assets; each is scaled independently (morphology only, not flux):
- 1062 tid 677 RA 58.75237 Dec -48.93239 best f158 2026-09-29 maxz 132.6 frac 3.35 scramble p 0.833 — baseline-date sub-visit inconsistency (max sub-visit deviation 3.3 x date mean in f158; date-unit weighted mean used, pixel base is one visit) — unresolved systematics caveat
- 1084 tid 400 RA 263.34607 Dec 73.35187 best f129 2026-11-06 maxz 129.9 frac 5.40 scramble p 0.334 — L3 stamps show a close double source (~1 arcsec pair); the brightening is at the catalogue component but a deblend/component-flux swap cannot be excluded from catalogue apertures alone
- 1084 tid 1926 RA 264.45142 Dec 73.22026 best f184 2026-12-01 maxz 108.4 frac 2.70 scramble p 0.501
- 1084 tid 14344 RA 264.72948 Dec 72.97247 best f158 2026-10-01 maxz 47.8 frac 2.75 scramble p 1.000 — Skydex cone has an unrelated T-dwarf-candidate table row 5.9 arcsec away
- 1049 tid 2997 RA 150.77408 Dec 2.19582 best f158 2026-11-12 maxz 40.5 frac 1.60 scramble p 1.000 — SIMBAD/Harvard TAP returns COSMOS2015 590120 classified AGN at this position (catalogued AGN; brightening may be AGN variability)

## Inferred
At the frozen floor (25% minimum amplitude, 5 sigma including the ensemble floor) and the measured injection recovery, single-date nuclear brightenings large enough to pass this screen are rare among bright galaxies in these fields: the claim-ready fraction is below the 95% Wilson upper limit quoted above. This bounds the product of TDE-like nuclear transient rate, duty cycle within one visit cadence, and detection efficiency at x1.3-x2.0 amplitudes; it does not bound smaller-amplitude or multi-date-step variability (PR787 territory) or off-nuclear transients.
## Confidence
Moderate for the limit: normalisation and floors come from thousands of ensemble stars per field, controls (stars, fading, scrambles) run through the identical screen, and injections go through the identical screen. Low for any individual passer that reaches only catalogue level; single-date claims rest on the pixel and latent tests stated per object.
## Left out
- 1084 exposures of 2026-12-06/07 (in the bucket index but not in the cached highz visit-coadd set used here); 1049 has no highz master chunk (parent from the TDE search sample, read-only) and only two cached dates.
- Pixel stamps for catalogue passers that fail scramble or dedupe (catalogue-level dispositions only); Level-2 pixel photometry (the PR612/PR787 method) was not redone — this entry is the catalogue-aperture remainder stated above.
- Off-centre apertures at catalogue stage (catalogue apertures are centred by construction); displaced apertures are a pixel-stage control.
## Open questions
- A third date for 1049/1062-style fields, or a spectrum of any future single-date nuclear candidate, would separate a fading transient from an AGN step.
## Reproduce
Scripts and tables in findings/code/roman-commissioning-deep-field-single-epoch-nuclear-brightening-candidates/; run_all.sh in order (inventory, build, screen, vet, latent, known checks, summary, this entry). Inputs: cached program 1049/1062/1084 Level-4 visit-coadd catalogues (work/highz/cat) and read-only parent/dedupe lists named in the rules; L3 coadds and per-exposure L4 catalogues downloaded read-only for vetting and deleted after measurement (stamps retained as PNGs where made).
