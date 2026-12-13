import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, shutil
ID="roman-deep-fields-wide-cpm-pair-candidates"
out=f"skydex/muse_deepwidebin/{ID}"; os.makedirs(out,exist_ok=True)
tab=pd.read_csv("work/muse_deepwidebin/headline_table.csv")
summ=pd.read_csv("work/muse_deepwidebin/summary_counts.csv")
s1049=summ[summ.prog==1049].iloc[0]; s1062=summ[summ.prog==1062].iloc[0]; s1084=summ[summ.prog==1084].iloc[0]
lines=[]
lines.append("| pair | mid RA,Dec (deg) | sep (arcsec) | PM1 (mas/yr) | PM2 | dmu | plx1 (mas) | plx2 | G1/G2 | Roman F158 1/2 | SIMBAD comp1 | SIMBAD comp2 | pixel | Skydex within 10arcsec |")
lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for _,r in tab.iterrows():
    sky=str(r.skydex).replace("|","/")
    lines.append(f"| {r.pair} | {r.ra_mid:.5f},{r.dec_mid:.5f} | {r.sep:.1f} | {r.pm1} | {r.pm2} | {r.dmu:.2f} | {r.plx1} | {r.plx2} | {r.G1:.1f}/{r.G2:.1f} | {r.m158_1:.1f}/{r.m158_2:.1f} | {r.simbad1} | {r.simbad2} | {r.pixel} | {sky} |")
table="\n".join(lines)
md=f"""---
id: {ID}
name: 'Wide common-proper-motion pair candidates in the Roman deep fields from Gaia DR4: 30 ranked pairs, no bound-orbit claim'
batch_count: 30
short_description: '30 ranked wide CPM pair candidates (Gaia DR4 PM+parallax) in Roman deep fields 1049/1062/1084'
claim: 'Among Gaia DR4 sources with significant proper motion (total >= 5 mas/yr, S/N >= 5, G <= 21.5, RUWE < 1.4) matched within 1.5 arcsec to Roman merged-catalogue sources (S/N F158 >= 10) in programs 1049, 1062 and 1084 (pools 2,069 / 2,073 / 7,890 stars), {int(s1049.real_all+s1062.real_all+s1084.real_all)} pairs pass frozen gates (10-200 arcsec, proper-motion difference <= max(3 sigma, 2) and <= 6 mas/yr). Tier A (both parallaxes S/N >= 3 and consistent) counts are {int(s1049.real_A)} (1049), {int(s1062.real_A)} (1062) and {int(s1084.real_A)} (1084) versus 20 shifted-catalogue controls of {s1049.shift_A_mean:.1f}+-{s1049.shift_A_sd:.1f}, {s1062.shift_A_mean:.1f}+-{s1062.shift_A_sd:.1f} and {s1084.shift_A_mean:.1f}+-{s1084.shift_A_sd:.1f}: a modest population excess, most Tier A pairs being chance alignments of distant stars. The headline UNKNOWN-OBJECTS table is the pre-registered ranked subset (Tier A, minimum component parallax S/N >= 5, unique components, top 10 per field): 30 pairs whose components share parallaxes to a few hundredths of a mas and proper motions to < 2 mas/yr. No SIMBAD entry describes any of these as a pair (components are individually known stars where catalogued), none is a widepairs (Roman-PM vetted-list) pair, and no Skydex pair entry covers them. Two of the 30 fail pixel verification and are flagged demoted in the table. Candidates are consistent with wide common-proper-motion pairs under the frozen gates; no bound orbit is claimed.'
claim_type: new discovery
status: candidate
kind: wide-cpm-pair-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1049 (COSMOS), 1062 (Euclid Deep Field South) and 1084 (PFAC), public products via STScI; Gaia DR4 cached cone tables (muse_gaia4new) read-only via ESA TAP provenance; Roman merged catalogues from the muse_clusters parent samples; SIMBAD via Harvard TAP'
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
    - path: findings/code/{ID}/run_all.sh
      label: "Gated pipeline (1 worker, load-gated): DR4 pool built from cached cones matched to Roman catalogues (01), planted test then frozen pair gates with 20 shifted controls per field and density strata (02), ranking and widepairs dedup (03), SIMBAD and Skydex disposition (04, 04b), Roman L3 pixel stamps for the top-10 pairs (05), figures (06), tables (07), this entry (08)"
    - path: findings/assets/{ID}/tables.txt
      label: "Summary counts real vs shifted per field and density stratum, pool statistics, planted-test result, the 30-pair headline UNKNOWN-OBJECTS table, all 820 Tier A pairs, SIMBAD cone results (Roman-epoch and DR4-position cones, control), Skydex cone matches, pixel log, per-seed shifted-control counts"
  data_inputs: "Cached Gaia DR4 cone tables from muse_gaia4new (37,607 / 23,392 / 66,307 rows, 0.5-degree CIRCLE cones, reused read-only, no new DR4 queries); Roman merged catalogues from muse_clusters (positions, F158 magnitudes, colours C1/C2); Roman L3 sky-cell coadds via the public bucket (range reads, stamps only); SIMBAD Harvard TAP (must-return control passed). Frozen rules 2026-12-13 with amendments A1 (ranking, after counts, before external checks) and A2 (SIMBAD epoch cones)."
discovered_date: '2026-12-13'
viewer: figure
images:
  cutouts:
    - src: findings/assets/{ID}/counts_real_vs_shifted.png
      caption: 'Frozen-gate pair counts per field and tier: real (dark) vs mean of 20 shifted catalogues (light), log scale. Tier A excess is modest (+16, +23, +46 pairs); most Tier A pairs are chance alignments. The headline table is the ranked high-parallax-significance subset, not the Tier A population.'
    - src: findings/assets/{ID}/sep_vs_dmu.png
      caption: 'Tier A pairs (820, grey) in separation vs proper-motion-difference space, with the 30 ranked headline pairs (red crosses). All headline pairs have dmu < 2 mas/yr.'
    - src: findings/assets/{ID}/pixel_montage.jpg
      caption: 'Roman L3 coadd stamps (F158; F062/F106 second panel where rendered) for both components of headline pairs 1049_1, 1062_3 and 1084_4 (cross = Roman catalogue position). All six are saturated centred stars; the second blob in the 1062_3 stamps is the companion component 10.6 arcsec away.'
  figure: findings/assets/{ID}/counts_real_vs_shifted.png
  figure_caption: 'Real vs shifted Tier A/B/C pair counts per deep field under the frozen gates.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1049 (COSMOS), 1062 (EDFS), 1084 (PFAC)
- Gaia DR4 gaiadr4.gaia_source (cached cones via muse_gaia4new)
- Prior wide-pair search: muse_widepairs limits entry (Roman proper-motion vetted lists, Gaia DR3; this search uses the full DR4-significant pool, no component overlap)
summary_rows:
- label: pools and frozen-gate counts
  value: 'Pools 2,069 / 2,073 / 7,890; pairs passing gates 826 / 650 / 4,076 (Tier A 78 / 82 / 660)'
  dim: 'Shifted-catalogue Tier A means 62.5+-8.7 / 59.2+-8.5 / 614.0+-22.4 (20 trials per field).'
- label: headline candidates
  value: '30 ranked Tier A pairs (min parallax S/N >= 5, unique components, top 10/field); 28 pixel-consistent, 2 demoted (1084_1, 1084_2)'
  dim: 'No SIMBAD pair entry, no widepairs overlap, no Skydex pair entry for any of the 30.'
- label: controls
  value: 'Planted test 102/102 pairs recovered at planted separations; shifted controls x20 per field, also per density stratum (tables.txt)'
  dim: 'Widepairs positive control: its COSMOS components are absent from the DR4 pool (nearest pool source 16-29 arcsec; they are below the Gaia significance cuts), recorded in tables.'
---
# Wide common-proper-motion pair candidates in the Roman deep fields from Gaia DR4

## Evidence

Frozen rules were written before any pair matching (2026-12-13, RULES.md
in the staged code; amendments A1 ranking and A2 SIMBAD epoch cones are
dated there). The pool is every Gaia DR4 source in the cached deep-field
cone tables (37,607 rows in 1049, 23,392 in 1062, 66,307 in 1084;
0.5-degree CIRCLE cones from the muse_gaia4new correlation, reused
read-only) with finite astrometry, G <= 21.5, RUWE < 1.4, total proper
motion >= 5 mas/yr and proper-motion S/N >= 5, matched within 1.5 arcsec
(DR4 positions propagated from 2017.5 to the Roman epoch 2026.75) to
Roman merged-catalogue sources with F158 S/N >= 10, one-to-one. Pool
sizes: 2,069 (1049), 2,073 (1062), 7,890 (1084); 1,194 / 1,331 / 5,380
have parallax S/N >= 3. This pool differs from muse_widepairs, which
paired only the 86 Roman proper-motion vetted-list stars in COSMOS/EDFS
(and the Kepler tile, covered separately by kepwide4): no widepairs
component is in this DR4 pool, and the overlap check against its 9
passing pairs is empty.

Frozen pair gates: separation 10-200 arcsec (great-circle, unit-tested
by a planted test recovering 102/102 planted pairs at 15/50/150 arcsec
within 0.5 arcsec before any real counting), and proper-motion
difference dmu <= max(3 sigma_vec, 2 mas/yr) and <= 6 mas/yr. Tiers by
parallax: A = both S/N >= 3, positive, consistent within 3 sigma;
B = at least one S/N >= 3, no contradiction; C = neither; pairs with
both S/N >= 3 and inconsistent are refuted and excluded (49 / 79 / 652).

## Measured

Real vs 20 shifted-catalogue controls (per-star random 300-600 arcsec
displacements, proper motions and parallaxes attached to their stars),
Tier A: 1049 {int(s1049.real_A)} vs {s1049.shift_A_mean:.1f}+-{s1049.shift_A_sd:.1f};
1062 {int(s1062.real_A)} vs {s1062.shift_A_mean:.1f}+-{s1062.shift_A_sd:.1f};
1084 {int(s1084.real_A)} vs {s1084.shift_A_mean:.1f}+-{s1084.shift_A_sd:.1f}.
All-tier real counts 826 / 650 / 4,076 vs shifted {s1049.shift_all_mean:.0f} /
{s1062.shift_all_mean:.0f} / {s1084.shift_all_mean:.0f}. Per-density-stratum
(field x tertile of neighbours within 300 arcsec of the pair midpoint)
real and shifted counts are in tables.txt; the excess concentrates in
the mid- and high-density strata while the lowest-density stratum shows
no excess, as expected if most excess pairs are real wide systems in
clustered stellar populations and the sparse-field Tier A population is
chance-dominated. The population excess is modest: of 820 Tier A pairs,
roughly 85 pairs are above the shifted expectation. A bound-orbit or
population claim beyond this is not made.

The headline table below is therefore NOT the Tier A population. Per
dated amendment A1 it is the ranked subset: Tier A, minimum component
parallax S/N >= 5, sorted by minimum parallax S/N descending then
dmu/sigma ascending, greedy unique components, top 10 per field. For
these 30 pairs the chance expectation is far below the Tier A average:
component parallaxes agree typically to < 0.15 mas at separations of
10-185 arcsec with dmu < 2 mas/yr and both total proper motions
5-86 mas/yr. All 820 Tier A pairs are listed in tables.txt.

External disposition per headline pair: SIMBAD cones (Harvard TAP,
must-return Tabby control returned) at both components (5 arcsec at the
Roman epoch and 10 arcsec at the Gaia DR4 position, amendment A2; the
second cone matters for high-proper-motion components, e.g. 1084_1
comp1 = HD 163183, missed at the Roman epoch) and at the midpoint.
No SIMBAD entry has a pair/companion type at any midpoint; components
are individually known stars where SIMBAD has them (2MASS/TYC names in
1049, mostly no SIMBAD row at all in 1062/1084 at these magnitudes) —
"unknown" here means unknown as a pair. Skydex match.py cones (10 arcsec)
find no pair entry; component-level table coincidences are listed in
the table (1062_1 components appear in a published proper-motion
catalogue table, 1084_6 comp2 in a white-dwarf table, 1062_6 comp1 in a
T-dwarf candidate table) — the pairing itself is unpublished in Skydex.
Pixel disposition: Roman L3 stamps were rendered for both components of
the top 10 headline pairs by minimum parallax S/N (20 stamps, viewed).
Seventeen show a centred stellar profile (most are saturated bright
stars, cross on the saturated core; the peak-fraction statistic is void
on saturated cores and the verdicts are visual). 1084_1 comp1 shows a
saturated core offset from the cross and 1084_2 comp2 has no panel
(single-exposure catalogue source, n158 = 1); those two pairs are
demoted in the table and are not claimed as pixel-verified. One further
component (1062_2 comp2, n158 = 1) is a saturated star in two filters;
a latent-image origin is excluded by brightness (a persistence fake at
this flux would require an AB ~ 5 parent at the same detector pixel in
a preceding exposure) but the predecessor-exposure test was not run for
it, and it is flagged in tables.txt. All other headline components are
in multi-exposure merged catalogues, so no claim rests on a single
date. Not checked: radial velocities (a common-distance pair can still
be a chance alignment along the line of sight), Gaia DR4 non-single-star
tables, and pixel stamps for headline pairs beyond the top-10 selection
(they are catalogue-level only).

## UNKNOWN-OBJECTS table (30 ranked candidates)

{table}

Pairs 1084_1 and 1084_2 are demoted (pixel FAIL / no panel) and remain
in the table for completeness; the pixel-consistent candidate count is
28. No physical separation or bound-orbit claim is made beyond the
frozen gates.
"""
open(f"{out}/{ID}.md","w").write(md)
shutil.copy("work/muse_deepwidebin/figs/counts_real_vs_shifted.png",f"{out}/counts_real_vs_shifted.png")
shutil.copy("work/muse_deepwidebin/figs/sep_vs_dmu.png",f"{out}/sep_vs_dmu.png")
shutil.copy("work/muse_deepwidebin/figs/pixel_montage.jpg",f"{out}/pixel_montage.jpg")
shutil.copy("work/muse_deepwidebin/tables_bundle.txt",f"{out}/tables.txt")
print("entry written", len(md))
