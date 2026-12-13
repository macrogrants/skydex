---
id: roman-gaia-dr4-spec-crossmatch
name: "Gaia DR4 galaxy/quasar classifications and redshifts cross-matched to Roman candidate lists (PFAC/COSMOS)"
short_description: "DR4 spec cross-match: linesynth 32 and redcompact 10 verdicts tabulated; catalogue facts only"
claim: 'Catalogue cross-identification only; no new redshift is measured here. Gaia DR4 galaxy/quasar specification tables (galaxy_candidates redshift_ugc, qso_candidates redshift_qsoc, gum_galaxy/gum_qso, grav_lens_redshift; TAP_SCHEMA inventory and must-return controls on 3C 273 and M31 passed 2026-12-13) are matched at 1 arcsec (2 arcsec ring separately) to the 32-object linesynth joint catalogue (PR 816 synthesis of PR 726/PR 763), the 10 unique redcompact pixel passers in program 1084 (PR 745), and as a positive control the 8 unique PR 745 program-1049 pixel passers (known COSMOS2015 galaxies). List A verdicts: 2 CONFIRM-QSO, 3 CONTRADICT-STELLAR, 27 NO-DR4-ENTRY. List B verdicts: 10 NO-DR4-ENTRY. List B2 (control) verdicts: 8 NO-DR4-ENTRY. Shifted-position (+60 arcsec) controls give A 0, B 0, B2 0 spec matches within 1 arcsec, against real A 2/32, B 0/10, B2 0/8. DR4 classes/redshifts below are catalogue facts quoted from the named DR4 tables; agreement labels apply the frozen rules in the attached RULES.md (written 2026-12-13 before matching, parent results disclosed there).'
claim_type: measurement
status: candidate
kind: gaia-dr4-spec-crossmatch
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
batch_count: 5
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
credit:
  observed_by: "Nancy Grace Roman Space Telescope WFI commissioning programs 1084/1049/1062 (parent products PR 726, PR 763, PR 745, PR 816); ESA Gaia DR4 TAP (gaiadr4.*), read-only sequential queries"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman commissioning (parents) + Gaia DR4
  release: First public Roman commissioning release; Gaia DR4 (2026-12)
images:
  cutouts: []
  figure: findings/assets/roman-gaia-dr4-spec-crossmatch/fig_verdicts.png
  figure_caption: "Left: objects with a DR4 spec entry within 1 arcsec, real vs +60 arcsec Dec-shifted control, per list. Right: DR4 catalogue redshift vs Roman parent-wave tentative/hypothetical branches for matched objects (dashed = equality)."
reproduce:
  command: "sh findings/code/roman-gaia-dr4-spec-crossmatch/run_all.sh"
  files:
    - path: findings/code/roman-gaia-dr4-spec-crossmatch/run_all.sh
      label: "Gated pipeline in order: TAP inventory+controls (01), footprint/cone queries (02, 02b), A/B matching and verdicts (03), list-C catalogue (04), this draft builder (06), staging (30_stage.py)"
    - path: findings/code/roman-gaia-dr4-spec-crossmatch/tables_bundle.txt
      label: "Per-object verdict table (A/B/B2), summary counts real vs shifted, list-C counts, TAP logs"
    - path: findings/code/roman-gaia-dr4-spec-crossmatch/RULES.md
      label: "Frozen rules (2026-12-13, before matching; amendment A1 on TAP timeouts)"
    - path: findings/code/roman-gaia-dr4-spec-crossmatch/01_inventory.py
      label: "TAP_SCHEMA inventory + must-return controls C1-C4"
    - path: findings/code/roman-gaia-dr4-spec-crossmatch/02_footprint.py
      label: "First footprint box queries (408 timeouts logged; amendment A1)"
    - path: findings/code/roman-gaia-dr4-spec-crossmatch/02b_cones.py
      label: "Per-object 70arcsec cones + gum boxes + PFAC tiles (amendment A1)"
    - path: findings/code/roman-gaia-dr4-spec-crossmatch/03_match.py
      label: "A/B/B2 matching, PM propagation, shifted controls, verdicts"
    - path: findings/code/roman-gaia-dr4-spec-crossmatch/04_listC.py
      label: "List-C catalogue, Roman PFAC counterpart check, Skydex novelty screen"
    - path: findings/code/roman-gaia-dr4-spec-crossmatch/05_pixel.py
      label: "Roman L3 F158 pixel check of 5 brightest list-C novelty candidates"
    - path: findings/code/roman-gaia-dr4-spec-crossmatch/06_make_draft.py
      label: "This entry + figure + tables bundle builder"
    - path: findings/code/roman-gaia-dr4-spec-crossmatch/30_stage.py
      label: "Staging script with limits and leftover-path checks"
  data_inputs: "work-parent joint_catalog.csv (PR 816) and redcompact pixel_passed_unique.csv (PR 745) read-only; Gaia DR4 ESA TAP sequential read-only queries (UA sky-gaia4spec/1.0); Skydex index via match.py"
viewer: figure
---

## What this is

A catalogue cross-identification of already-published Roman candidate lists against Gaia DR4
galaxy/quasar classification and redshift tables. No Roman spectrum is re-extracted and no new
redshift is measured here: every DR4 class/redshift quoted is a catalogue value from the named
DR4 table, and every agreement label is the frozen comparison defined in the attached RULES.md
(written 2026-12-13 before any matching; parent-wave results seen by then are disclosed there,
including that only pfac_032769 in list A carries a tentative Roman identification and that
list B classes are colours-only alternatives with no Roman redshift).

Parents: PR 726 (grism candidates), PR 763 (prism test), PR 816 (linesynth joint catalogue,
list A = its 32 objects), PR 745 (redcompact; list B = its 10 unique program-1084 pixel
passers, list B2 = its 8 unique program-1049 known-galaxy pixel passers used here only as a
positive control). DESI validation limits from the photo-z wave (PFAC DESI training z<~0.5)
are inherited from the parents and are not re-used as redshift evidence here.

## DR4 tables and controls

TAP_SCHEMA inventory (ESA TAP, sequential, generic UA) 2026-12-13 lists gaiadr4.gaia_source,
galaxy_candidates, qso_candidates, grav_lens_redshift, gum_galaxy, gum_qso, ap_class and
vari_agn; gaiadr4.astrophysical_parameters is absent (not checked). Must-return controls all
passed before any footprint query: gaia_source cone on 3C 273, qso_candidates join on 3C 273
(source 3700386905605055360, redshift_qsoc 0.157, quasar probability 0.999), galaxy_candidates
join on M31, and a 2-arcsec round-trip. Full-box joins in galaxy/qso candidates timed out at
the TAP sync limit (HTTP 408); per amendment A1 in RULES.md, A/B matching therefore uses
per-object 70-arcsec cone queries (covering the 1/2-arcsec match discs and both
+60-arcsec shifted controls), and list C uses tiled cones plus direct gum_galaxy/gum_qso
box queries. Tables/boxes that still failed are recorded NOT CHECKED in the bundle; no
scraping was used. Match radius 1.0 arcsec primary (2.0 arcsec ring reported separately);
galaxies/quasars are stated to have ~0 proper motion/parallax, so no epoch propagation is
applied except where a matched Gaia source itself has |PM|>10 mas/yr (flagged in the bundle).

## List A verdicts (32 linesynth objects)

Counts: 2 CONFIRM-QSO, 3 CONTRADICT-STELLAR, 27 NO-DR4-ENTRY.

| id | RA | Dec | DR4 class | DR4 z | sep (arcsec) | verdict |
|---|---|---|---|---|---|---|
| pfac_004661 | 264.087619 | +73.120979 | NONE | nan | nan | NO-DR4-ENTRY |
| pfac_018176 | 264.176909 | +73.044260 | NONE | nan | nan | NO-DR4-ENTRY |
| pfac_007237 | 264.393773 | +73.403323 | STELLAR | nan | nan | CONTRADICT-STELLAR |
| pfac_026233 | 264.396201 | +73.397169 | NONE | nan | nan | NO-DR4-ENTRY |
| pfac_010943 | 264.157887 | +72.997928 | NONE | nan | nan | NO-DR4-ENTRY |
| pfac_030258 | 264.066818 | +73.037648 | NONE | nan | nan | NO-DR4-ENTRY |
| pfac_019373 | 264.254230 | +73.359038 | NONE | nan | nan | NO-DR4-ENTRY |
| pfac_001786 | 264.360327 | +73.403800 | NONE | nan | nan | NO-DR4-ENTRY |
| pfac_032769 | 264.337561 | +73.396072 | NONE | nan | nan | NO-DR4-ENTRY |
| pfac_001507 | 264.104895 | +73.335513 | STELLAR | nan | nan | CONTRADICT-STELLAR |
| pfac_012527 | 264.138131 | +73.211735 | NONE | nan | nan | NO-DR4-ENTRY |
| pfac_035670 | 264.228804 | +73.074420 | NONE | nan | nan | NO-DR4-ENTRY |
| pfac_026848 | 264.181841 | +73.312845 | NONE | nan | nan | NO-DR4-ENTRY |
| pfac_005605 | 264.338555 | +73.324550 | NONE | nan | nan | NO-DR4-ENTRY |
| pfac_037719 | 264.087050 | +73.320836 | NONE | nan | nan | NO-DR4-ENTRY |
| pfac_000014 | 264.368870 | +73.403214 | NONE | nan | nan | NO-DR4-ENTRY |
| pfac_001139 | 264.280601 | +73.332651 | STELLAR | nan | nan | CONTRADICT-STELLAR |
| pfac_021166 | 263.918150 | +73.071122 | NONE | nan | nan | NO-DR4-ENTRY |
| pfac_036296 | 264.051834 | +73.345010 | NONE | nan | nan | NO-DR4-ENTRY |
| pfac_004970 | 264.340521 | +73.345357 | NONE | nan | nan | NO-DR4-ENTRY |
| pfac_003398 | 264.008601 | +73.222233 | QSO | 3.053874 | 0.0128958283269425 | CONFIRM-QSO |
| pfac_011820 | 264.287837 | +73.338466 | NONE | nan | nan | NO-DR4-ENTRY |
| pfac_011833 | 264.349321 | +73.342040 | NONE | nan | nan | NO-DR4-ENTRY |
| pfac_030798 | 264.523677 | +73.374606 | NONE | nan | nan | NO-DR4-ENTRY |
| pfac_032485 | 264.418119 | +73.367753 | NONE | nan | nan | NO-DR4-ENTRY |
| pfac_033626 | 263.903808 | +73.163673 | NONE | nan | nan | NO-DR4-ENTRY |
| prism_022898 | 264.766570 | +73.417628 | QSO | 1.1778096 | 0.0119922697371503 | CONFIRM-QSO |
| prism_043865 | 264.016219 | +73.318659 | NONE | nan | nan | NO-DR4-ENTRY |
| prism_065465 | 264.404935 | +73.451886 | NONE | nan | nan | NO-DR4-ENTRY |
| prism_079687 | 263.578269 | +73.314110 | NONE | nan | nan | NO-DR4-ENTRY |
| prism_021570 | 265.650607 | +73.283435 | NONE | nan | nan | NO-DR4-ENTRY |
| prism_052727 | 264.763801 | +73.428253 | NONE | nan | nan | NO-DR4-ENTRY |

## List B verdicts (10 redcompact 1084 passers)

Counts: 10 NO-DR4-ENTRY. B classes are colours-only (obscured AGN / dusty compact galaxy / late dwarf
alternatives from PR 745), so a DR4 galaxy, quasar or stellar entry confirms the corresponding
stated alternative and is labelled as such; it is not a new Roman classification.

| id | RA | Dec | DR4 class | DR4 z | sep (arcsec) | verdict |
|---|---|---|---|---|---|---|
| B01 | 262.722032 | +73.269039 | NONE | nan | nan | NO-DR4-ENTRY |
| B02 | 263.436398 | +73.139771 | NONE | nan | nan | NO-DR4-ENTRY |
| B03 | 263.648652 | +72.905626 | NONE | nan | nan | NO-DR4-ENTRY |
| B04 | 263.733944 | +72.830769 | NONE | nan | nan | NO-DR4-ENTRY |
| B05 | 263.763170 | +73.238024 | NONE | nan | nan | NO-DR4-ENTRY |
| B06 | 264.471109 | +72.836680 | NONE | nan | nan | NO-DR4-ENTRY |
| B07 | 264.576706 | +73.436100 | NONE | nan | nan | NO-DR4-ENTRY |
| B08 | 265.465982 | +73.342036 | NONE | nan | nan | NO-DR4-ENTRY |
| B09 | 265.691478 | +72.911537 | NONE | nan | nan | NO-DR4-ENTRY |
| B10 | 265.806330 | +73.122971 | NONE | nan | nan | NO-DR4-ENTRY |

## List B2 positive control (8 known COSMOS galaxies)

Counts: 8 NO-DR4-ENTRY.

| id | RA | Dec | DR4 class | DR4 z | sep (arcsec) | verdict |
|---|---|---|---|---|---|---|
| 1049_149p03x44y66_9 | 150.055754 | +2.469555 | NONE | nan | nan | NO-DR4-ENTRY |
| 1049_149p03x38y67_14 | 150.105278 | +2.070762 | NONE | nan | nan | NO-DR4-ENTRY |
| 1049_149p03x46y68_2 | 150.148312 | +2.641397 | NONE | nan | nan | NO-DR4-ENTRY |
| 1049_149p03x39y68_17 | 150.164552 | +2.142066 | NONE | nan | nan | NO-DR4-ENTRY |
| 1049_149p03x44y68_4 | 150.184807 | +2.507936 | NONE | nan | nan | NO-DR4-ENTRY |
| 1049_149p03x42y73_22 | 150.554654 | +2.316386 | NONE | nan | nan | NO-DR4-ENTRY |
| 1049_152p03x41y27_10 | 150.610090 | +2.307827 | NONE | nan | nan | NO-DR4-ENTRY |
| 1049_152p03x41y27_1 | 150.616704 | +2.263445 | NONE | nan | nan | NO-DR4-ENTRY |

## Real vs shifted controls

Real spec-entry matches within 1 arcsec: A 2/32, B 0/10, B2 0/8.
Shifted +60 arcsec in Dec: A 0, B 0, B2 0 (RA-shift counts in
the bundle summary). The known separated pair pfac_004661-pfac_001139 gives the expected
~788 arcsec separation in this search's separation arithmetic.

## List C (catalogue exercise)

List-C novelty criterion (frozen): 10 PFAC DR4 qso_candidates entries satisfy all pre-pixel criteria (quasar probability>=0.5, finite redshift_qsoc and qsoc probability, Roman extended counterpart within 1 arcsec at F158 19-25, no Skydex match within 5 arcsec, not within 1 arcsec of A/B/B2). Pixel check (Roman L3 F158 stamps, range-read, arrays deleted): the 5 brightest (truncation stated) all PASS-CENTRED (peak offset <=1.5 px, r5 aperture S/N 391-1170): Gaia DR4 1652300341410720256 z=0.644359 RA 264.843534 Dec +73.011329 Roman F158 19.82 offset 1px S/N 650.27 single_visit=False; Gaia DR4 1651542129360844672 z=0.286028 RA 264.505331 Dec +72.759395 Roman F158 20.03 offset 0px S/N 1026.11 single_visit=False; Gaia DR4 1652292271166756480 z=0.850982 RA 263.692808 Dec +73.010535 Roman F158 20.28 offset 0px S/N 732.99 single_visit=False; Gaia DR4 1651905376217556864 z=0.862923 RA 262.054940 Dec +72.667773 Roman F158 20.73 offset 1.41px S/N 391.15 single_visit=True; Gaia DR4 1652394525749831040 z=0.870115 RA 265.026356 Dec +73.614402 Roman F158 20.76 offset 0px S/N 1170.18 single_visit=True; The remaining 5 novelty candidates were not pixel-checked (frozen cap of 5). Latent-image test was not run: the two single-visit rows among the five are pixel-present but latent NOT CHECKED and are not fully claim-ready on that basis. These are DR4-classified quasars with Roman counterparts (catalogue cross-ids), not new Roman redshift measurements; novelty here means only no prior Skydex entry within 5 arcsec in the current index.

DR4 spec rows inside the frozen footprint boxes (PFAC 1084, COSMOS 1049, EDFS 1062) excluding
A/B/B2 within 1 arcsec are tabulated as counts/cross-ids in the bundle (listC_summary.txt).
No novelty is claimed for list C unless the frozen criterion in RULES.md is met in full
(DR4 quasar probability and redshift, no Skydex match within 5 arcsec, Roman extended
counterpart within 1 arcsec in the existing PFAC photo-z sample, pixel check for any
claimed subset); the bundle states per-box NOT CHECKED rows where TAP tables failed.

## Limits and not checked

- No new redshift measured; DR4 redshift_ugc/redshift_qsoc uncertainties are inherited from
  the DR4 tables (lower/upper columns in the bundle where present).
- Tables/boxes failing TAP after cones/tiles are NOT CHECKED (see logs in bundle), never
  treated as absences.
- Roman counterpart characterisation for list C is PFAC-only (existing photo-z extended
  sample); COSMOS/EDFS Roman-counterpart checks are recorded as not checked where no ready
  parent sample was used.
- Parent-wave latent results are inherited (linesynth catalogue); this cross-match adds no
  single-date Roman source, so no new latent test applies to A/B verdicts.
