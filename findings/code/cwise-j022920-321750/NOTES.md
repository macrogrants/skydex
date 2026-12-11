# Notes: ultracool companions to Gaia stars at 100–150 pc (CatWISE2020 x Gaia DR3)

Produced with AI assistance (Claude Code). All objects are candidates. Dates 2026-12-10 (times EST unless marked).

## What was run

Same matching code and `THRESHOLDS.txt` as the < 100 pc passes; shell-specific choices in `CRITERIA.md`, written
before any CatWISE data for this shell were fetched. Primaries: Gaia DR3, 6.667 < parallax <= 10 mas, parallax S/N
> 10, total proper motion > 80 mas/yr, 5/6-parameter solutions: 174,547 stars in 59 blocks of 3,000 by descending
proper motion. Cone radius 10,000 AU (67–100 arcsec). Blocks 0–46 (proper motion
>= 89 mas/yr; 137,834 with a usable CatWISE cone) were run first; the run stopped at the preset 2 GB disk limit. Blocks
47–58 (32,593 usable cones) were run later on a second machine with the same code, thresholds and control and gave zero
real and zero control matches. Totals over all 59 blocks: 170,427 usable cones; real 5 vs control 1.9 after follow-up.

## Real vs control

Control: each primary's motion, parallax and radius tested against the CatWISE cone of another primary 1–8 deg away
(3 per primary, 413,415 tests), area-weighted, divided by 3.

| Stage | Real | Control (per realisation) |
|---|---|---|
| Stage 1 | 216 | 233.1 |
| Final proper-motion cut | 82 | 80.7 |
| No Gaia DR3 source with G < 20 | 69 | 69.0 |
| Colour-magnitude test F1 | 19 | 15.9 |
| Second-epoch motion test F2 | 6 | 3.0 |
| F1 and F2 | 5 | 1.9 |

As in the 50–100 pc shell, the CatWISE motion match alone carries no signal at these motions; the excess appears only
after the follow-up tests. 20 of the 69 real survivors had no non-WISE epoch at all. Follow-up lookups that failed:
real 0, control 5.

## Outcome of the 5 real passes (`catalog.csv`)

- CWISE J233700.55-443838.5: El-Badry et al. 2021 pair (white-dwarf primary); also a Gaia DR4 GBMS pair. Known.
- CWISE J032853.32-112332.6: Rothermich et al. 2024 (L2). Known.
- CWISE J160658.67-163100.0: El-Badry et al. 2021 pair. Known.
- CWISE J002817.01+294259.9: rejected; the counterpart is extended (PS1 Kron minus PSF = 2.1 mag; UHS class galaxy)
  and lies 6 arcsec from a G = 16.4 primary.
- CWISE J022920.65-321750.0: reported as a candidate (`cwise-j022920-321750`).

## Blind recovery

Truth list: Rothermich et al. 2024 and Deacon et al. 2014 table 12 (as before), plus dal Ponte et al. 2020
(J/MNRAS/499/5302 table1) because the base list has few companions this far out. 19 published companions lie in the
cone of a Gaia star passing this shell's primary cuts; the pipeline run blind returns 3 of 19 (16%) through the
proper-motion stage (Rothermich 3 of 8, Deacon 0 of 5, dal Ponte 0 of 6). Reasons per object in `recall_reasons.csv`:
4 not in the CatWISE download, 7 fail the colour/M_W2 window (mostly earlier than ~M9 at the primary distance), 3
proper-motion mismatch, 1 motion error too large, 1 contamination flag. In the shell run itself, J0328-1123 passes both follow-up tests and J0110-5926 fails them.

## Novelty log for CWISE J022920.65-321750.0 (2026-12-11 UTC, ~00:30–01:00)

Positive controls: CWISE J032853.32-112332.6, CWISE J011003.61-592650.8 (Rothermich+2024), CWISE J160658.67-163100.0
(El-Badry+2021), LSPM J1336+2541B (UltracoolSheet).

| Path | Target | Controls | Verdict |
|---|---|---|---|
| SIMBAD, CfA mirror TAP: cone along the track 1995–2027 and identifier lookup; 0.1 deg cone round the primary | 0 objects; primary not in SIMBAD | 4 of 4 found | no match |
| VizieR, CfA mirror: 9 of 9 chunks answered, 274 catalogues / 796 tables named (incl. El-Badry+2021, Hartman & Lepine 2020 SUPERWIDE, Rothermich+2024, Kirkpatrick+2024, Deacon+2014, Best+2018) | rows only in 2MASS and AllWISE | 4 of 4 in literature tables | no match |
| Local lists: UltracoolSheet v2.1.0, Cepeda-Arroita & Rebolo 2026, Honaker+2026, Schneider+2026 table 1, 12 arXiv source texts | not found | UltracoolSheet control found | no match |
| Gaia DR4 gbms_multiples (ESA archive) | primary not listed; companion has only a 2-parameter DR4 solution | 1 of 2 control pairs listed | no match |
| arXiv API: "J022920.65", "J0229-3217", primary Gaia DR3 id | 0 | named-star control (Ross 458) found; designation control (LSPM J1336+2541) not found | no match (weak path) |
| Skydex findings (commit 23a0e89) and 222 pull requests, all states, titles and bodies | 0 | - | no match |

Not checked: NASA ADS full text, CDS Strasbourg (SIMBAD Strasbourg returned "Page unavailable"), unpublished Backyard
Worlds lists, Gaia DR4 wide-binary catalogues other than gbms_multiples.
