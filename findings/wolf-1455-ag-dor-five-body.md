---
id: wolf-1455-ag-dor-five-body
name: "Wolf 1455 and AG Dor: a fifth body each from Gaia DR4"
batch_count: 4
short_description: "Two nearby four-star systems turn out to hold five"
claim: "Gaia DR4 orbits add a fifth body to two catalogued quadruples, Wolf 1455 (a 2.81 d SB1 inside component B) and AG Dor (a 193.9 d astrometric companion to B at the hydrogen-burning limit), and make BD-17 5510 and an uncatalogued pair five-body candidates."
claim_type: new discovery
kind: "multiple star systems (quintuples)"
moving: false
discoverer: "Jack Wallner (@4Jackle4), with Claude (Anthropic)"
discovered_date: "2026-12-09"
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 60
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: 83.78954198437
  dec_deg: -7.42524633169
  epoch_mjd: null
identifiers: ["Wolf 1455", "AG Dor", "BD-17 5510", "Gaia DR4 3016443153609702912", "Gaia DR4 4780401202923934720", "Gaia DR4 4087682008126083200", "Gaia DR4 630045249619800448"]
summary_rows:
  - label: "Wolf 1455"
    value: "40.2 pc; new 2.8076 d SB1 in B, K1 22.6 km/s"
  - label: "AG Dor"
    value: "34.5 pc; new 193.92 d orbit of B, companion 0.069 Msun if dark"
  - label: "candidates"
    value: "BD-17 5510; Gaia DR4 630045249619800448 pair"
  - label: "search"
    value: "1,570 comoving pairs within 250 pc with DR4 solutions on both stars"
reproduce:
  command: "Download code.zip from https://doi.org/10.5281/zenodo.25025609 and follow its README"
  files:
    - path: findings/code/wolf-1455-ag-dor-five-body/dr4_orbital_elements.csv
      label: "Gaia DR4 orbital elements for every orbit used, mapped to MSC components"
  repo: "https://doi.org/10.5281/zenodo.25025609"
  data_inputs: "Gaia DR4 NSS solutions, RVS epoch velocities and epoch astrometry (public DR4 tile archives); MSC; WDS"
credit:
  observed_by: "ESA Gaia"
  measured_by: "Gaia DPAC (DR4 NSS, RVS epochs, epoch astrometry)"
  found_by: "Jack Wallner, with Claude (Anthropic) and OpenAI models as analysis agents"
data:
  survey: "Gaia"
  release: "Gaia DR4"
  usage_rules: "Public data; no proprietary pixels used"
known_check:
  date: "2026-12-09"
  sources: ["Tokovinin Multiple Star Catalog (MSC)", "WDS", "SIMBAD", "Skydex tyc-4192-01243-1 (Paliwal, 2026-12-03)", "Skydex index (2026-12-11; later entries that list some of these stars are noted under Open questions)"]
  result: "Wolf 1455 and AG Dor are catalogued quadruples in the MSC; the fifth bodies are new. BD-17 5510 A was already posted as a wide triple by Advait Paliwal (skydex.org/tyc-4192-01243-1, 2026-12-03); our record adds B's 2.935 d SB1."
reported_to: "Zenodo doi:10.5281/zenodo.25025610 (v1, 2026-12-09), 10.5281/zenodo.25026675 (v1.1)"
---

## Evidence
- Competing DR4 astrometric models for one star were treated as one measurement; acceleration terms were never counted; a second astrometric period counted only when significant and competing with the preferred model.
- Each short orbit was refitted on the DR4 RVS epoch velocities on top of the long orbit's reflex. Wolf 1455 B's 2.8076 d orbit is the strongest period in 24 RVS epochs; AG Dor B's 193.92 d orbit is secure in epoch astrometry (chi-square 15,558 to 70 over 71 transits).
- Boundness, systemic RV agreement, Mardling and Aarseth stability, image flags and DR3 vs DR4 consistency were checked for each system. Null control: none of 4,196,349 Gaia CRF4 quasars carries an orbit or acceleration solution under the same cuts.

## Measured
- Full elements with errors in dr4_orbital_elements.csv.
- BD-17 5510 (136 pc): A SB1 6.670 d inside a 1,238 d astrometric orbit; B SB1 2.935 d; both SB1 confirmed in RVS epochs (K1 37.0 and 36.7 km/s). The 1,238 d orbit is in the epoch astrometry but A's velocities show no matching reflex.

## Inferred
- AG Dor B's companion: 0.069 +/- 0.002 Msun if dark (formal error), at the hydrogen-burning limit.

## Confidence
Secure vs tentative per signal is stated in the tables of the Zenodo README; no odds are given.

## Left out
- 20 pairs hold five components under the count; only those surviving the epoch check are reported.

## Open questions
- Later Skydex entry gaia-dr4-sextuple-and-new-quintuples (posted 2026-12-11) lists BD-17 5510 as a new five-star system; this record reported it as a five-body candidate on 2026-12-09.

## Corrections
