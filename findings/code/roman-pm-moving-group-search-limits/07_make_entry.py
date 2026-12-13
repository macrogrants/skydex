import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
import json, shutil
import pandas as pd
from PIL import Image

ROOT = "."
OUT = f"{ROOT}/work/muse_movinggroups"
EID = "roman-pm-moving-group-search-limits"
DEST = f"{ROOT}/skydex/muse_movinggroups/{EID}"
os.makedirs(f"{DEST}/code", exist_ok=True)

v = json.load(open(f"{OUT}/verdict.json"))
g = pd.read_csv(f"{OUT}/groups_all.csv")
s = pd.read_csv(f"{OUT}/run_summary.csv")
inj = pd.read_csv(f"{OUT}/injections.csv")
inj_d = pd.read_csv(f"{OUT}/injections_diag.csv")
inj_t = pd.read_csv(f"{OUT}/injections_tight_diag.csv")
mem = pd.read_csv(f"{OUT}/real_group_members.csv")
sky = open(f"{OUT}/skydex_matches.txt").read()
prov = json.load(open(f"{OUT}/provenance.json"))
rules = open(f"{OUT}/RULES.md").read()

real_groups = g[(g.kind == "real") & (~g.bulk_core)].copy()
bulk_row = g[(g.kind == "real") & (g.bulk_core)]

def fmt_groups(df):
    lines = []
    for r in df.itertuples():
        lines.append(
            f"- {r.field} cluster {int(r.cluster)}: N={int(r.N)} (core {int(r.N_core)}), "
            f"centre RA {r.ra_mean:.5f} Dec {r.dec_mean:+.5f} deg, mean PM "
            f"({r.pmra_mean:+.2f}, {r.pmdec_mean:+.2f}) mas/yr, PM MAD "
            f"({r.pmra_mad:.2f}, {r.pmdec_mad:.2f}) mas/yr, extent {r.extent_arcsec:.0f} arcsec, "
            f"RMS radius {r.rms_radius_arcsec:.0f} arcsec.")
    return "\n".join(lines) if lines else "- (none)"

bundle = []
bundle.append("# muse_movinggroups tables bundle\n")
bundle.append("## Provenance (script 01)\n```json\n" + json.dumps(prov, indent=1) + "\n```\n")
bundle.append("## Run summary: real vs controls (script 02)\n" + s.to_string(index=False) + "\n")
bundle.append("## Real groups >=6 (non-bulk-core)\n" + fmt_groups(real_groups) + "\n")
if len(bulk_row):
    r = bulk_row.iloc[0]
    bundle.append(f"## Real bulk core (excluded from claims by RULES s3)\n"
                  f"- {r.field} cluster {int(r.cluster)}: N={int(r.N)}, centre ({r.ra_mean:.5f},{r.dec_mean:+.5f}), "
                  f"mean PM ({r.pmra_mean:+.2f},{r.pmdec_mean:+.2f}), RMS radius {r.rms_radius_arcsec:.0f} arcsec.\n")
mg = mem.groupby(["field", "cluster"])[["in_cosmos_final", "in_kepler772", "in_widepairs"]].sum().reset_index()
bundle.append("## Dedupe flags per real group (members in published subsets)\n" + mg.to_string(index=False) + "\n")
bundle.append("## Frozen injections (script 02; recovery = >=60% of injected in one cluster with >=6 members)\n")
bundle.append(inj.groupby(["field", "N_inj"])["recovered"].agg(["sum", "count"]).to_string() + "\n")
bundle.append("## Frozen-injection host-cluster diagnostic (script 05, post-hoc A2)\n")
bundle.append(inj_d.groupby(["field", "N_inj"]).agg(
    recovered=("plurality_frac", lambda x: int((x >= 0.6).sum())),
    merged_into_bulk=("merged_bulk", "sum")).to_string() + "\n")
bundle.append("## Tight-injection diagnostic, sigma_pos=150 arcsec sigma_pm=1 mas/yr (script 06, post-hoc A2)\n")
bundle.append(inj_t.groupby(["field", "N_inj"]).agg(
    recovered=("plurality_frac", lambda x: int((x >= 0.6).sum())),
    merged_into_bulk=("merged_bulk", "sum")).to_string() + "\n")
bundle.append("In COSMOS the tight injections merge into the bulk core in 27/30 cases (host cluster ~3050 members); "
              "in Kepler all 30 recover as isolated clusters. The frozen-scale (sigma_pos=300 arcsec) injections "
              "recover 0-2/10 isolated in Kepler and 1/30 isolated in COSMOS (rest merge into the bulk core).\n")
bundle.append("## Verdict JSON (script 03)\n```json\n" + json.dumps(v, indent=1) + "\n```\n")
bundle.append("## Skydex index cones on real non-bulk group centres, 10 arcsec (script 04)\n" + sky + "\n")
bundle.append("## Member lists of real groups are rebuilt by scripts 01-02 (real_group_members.csv in the work folder; "
              "bulk rows are not bundled row-by-row).\n")
bundle.append("## RULES.md (frozen 2026-12-13, with Amendments A1-A2)\n" + rules + "\n")
_bundle = "\n".join(bundle).replace("./", "").replace(".", ".")
open(f"{DEST}/tables_bundle.txt", "w").write(_bundle)

# figure -> webp
im = Image.open(f"{OUT}/real_vs_controls.png").convert("RGB")
im.save(f"{DEST}/real_vs_controls.webp", quality=82)

# code copies (no local paths: project-root strings replaced with ".";
# here we also scrub so the draft itself is clean)
for fn in ["01_load.py", "02_cluster.py", "03_summary.py", "04_skydex.py",
           "05_injdiag.py", "06_inj_tight.py", "07_make_entry.py", "run_all.sh"]:
    src = f"{ROOT}/code/muse_movinggroups/{fn}"
    txt = open(src).read()
    txt = txt.replace(".", ".")  # project root; run from project root
    open(f"{DEST}/code/{fn}", "w").write(txt)

claim = ("No moving-group overdensity passes the frozen cuts in either bulk catalogue. "
         "Density clustering (DBSCAN, eps=1.0, min_samples=4) in scaled (x/300 arcsec, y/300 arcsec, "
         "mu_alpha/4, mu_delta/4 mas/yr) space on the COSMOS bulk catalogue (3,812 stars) finds one "
         "3,026-member bulk core plus four small groups of 6-8 members; 13 of 40 scrambled controls reach "
         "a largest group at least as big (control maximum 17), so no group differs from chance pairing. "
         "In the Kepler-tile second-pass confirmed catalogue (8,342 stars) the real data contain no group "
         "of 6 or more at all (controls: one group of 6 in 40 realisations). No group is claimed; the "
         "result is scoped by the measured injection sensitivity and by the Kepler hot-white-dwarf blindness.")
entry = f"""---
id: {EID}
name: 'Moving-group overdensities in Roman proper-motion bulk catalogues: search and limits'
short_description: '0 groups pass frozen cuts in COSMOS (3,812) + Kepler (8,342) bulk PM catalogues vs 40 scrambled controls per field'
claim: '{claim}'
claim_type: null-result
status: candidate
kind: moving-group-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1049 (COSMOS) and 1087 (Kepler tile), public products via STScI MAST; proper motions from the pm search bulk products (COSMOS pmstars catalogue; Kepler-tile second-pass confirmed list)'
reproduce:
  command: "sh findings/code/{EID}/run_all.sh (then 04_skydex.py, 05_injdiag.py, 06_inj_tight.py, 07_make_entry.py)"
  files:
    - path: findings/code/{EID}/run_all.sh
      label: "Gated pipeline: load+dedupe (01), DBSCAN real vs 40 controls per field + frozen injections (02), summary+figure (03), Skydex cones (04), injection diagnostics (05, 06), entry (07)"
    - path: findings/assets/{EID}/tables_bundle.txt
      label: "All result tables: provenance hashes, real-vs-control run summary, real groups, per-member dedupe flags, injection recoveries, verdict, Skydex matches, full frozen RULES with amendments"
  data_inputs: "pm-search bulk products read-only (COSMOS cosmos_pm_stars.csv 3,812 rows; Kepler-tile second-pass kepler_confirmed_all.csv 8,342 rows, 91.7% of tile area); frozen dated RULES (2026-12-13, Amendments A1-A2) bunded in tables_bundle.txt; Skydex index cones via match.py. No Gaia query was made: no group passed the frozen cuts, so there was no finalist to check."
discovered_date: '2026-12-13'
viewer: figure
images:
  cutouts: []
  figure: findings/assets/{EID}/real_vs_controls.webp
  figure_caption: 'Left: largest non-bulk group size in 40 scrambled controls per field vs the real value (red). Right: number of groups with >=6 members. COSMOS real (8; 4 groups) sits inside its control distribution (largest-group maximum 17); Kepler real has no group >=6 (controls have one group of 6 in 40 realisations).'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1049, 1087 (proper-motion inputs)
- Skydex PR 532/533 (COSMOS movers), PR 564 (EDFS movers; not an input here): individual movers already published and flagged per member, never re-claimed; this entry claims only the group-level analysis and claims no group
summary_rows:
- label: headline result
  value: '0 candidate groups pass frozen cuts in either field'
  dim: 'COSMOS largest real group 8 vs control maximum 17 (13/40 controls >= real); Kepler largest real group 0 (no group >=6).'
- label: samples
  value: 'COSMOS bulk 3,812 + Kepler second-pass confirmed 8,342'
  dim: 'Kepler sample covers 234/314 cones (91.7%); blind to white dwarfs hotter than about 10,000 K (pm magnitude window).'
- label: frozen metric
  value: 'DBSCAN eps=1.0 min_samples=4 in (x/300", y/300", mu/4 mas/yr)'
  dim: 'Group = cluster >=6 members, excluding >200-member bulk cores; candidate needs N>=8 and N above every control maximum. PM vectors + positions only; no photometric distances.'
---

# {claim}

## Evidence

The inputs are the pm search's bulk proper-motion catalogues, read
read-only: COSMOS `cosmos_pm_stars.csv` (3,812 rows, Roman program
1049) and the Kepler-tile second-pass `kepler_confirmed_all.csv`
(8,342 confirmed movers >=20 mas/yr, program 1087; 234 of 314 PS1
cones, 91.7% of the tile area — the full-tile final run is not used).
Individual movers in these catalogues belong to the pm search
(PR 532/533 published subsets are flagged per member in the tables and
are never re-claimed here). The claim space of this entry is only
group-level overdensities in position+proper-motion space. Grouping
uses PM vectors and sky positions only: no photometric distance, colour
or class enters membership, because wave-1 runaway/widepairs work showed
bulk-catalogue class distances are artefacts (e.g. Kepler WD/UCD rows
carry MS-locus distances derived from the MS-assumption velocity).

Cuts were frozen in a dated rules file before any clustering: scaled
coordinates (x/300 arcsec, y/300 arcsec, mu_alpha/4, mu_delta/4 mas/yr)
on a tangent plane about each field median; Euclidean DBSCAN with
eps=1.0 and min_samples=4; a group is a cluster of >=6 members;
clusters of >200 members are labelled bulk core and excluded from
claims. A candidate group additionally needs N>=8 and N strictly
greater than the largest non-bulk group in all 40 controls for its
field (20 PM-shuffled + 20 position-scrambled realisations, identical
code). Two dated amendments are recorded in the bundle: A1 corrected
the widepairs dedupe flag to primary published pairs only (before
clustering), and A2 adds post-hoc injection diagnostics that do not
change any verdict.

## Measured

- COSMOS (n=3,812): the real data form one bulk core of 3,026 members
  (mean PM (-3.41, -4.12) mas/yr), 716 noise points, and four small
  groups of 8, 6, 6 and 6 members (26 members total). Controls behave
  the same: bulk core 3,033.5 +/- 17.8 (range 2,988-3,062), groups per
  realisation 1.55 +/- 1.24 (range 0-4, real 4), largest group
  5.85 +/- 3.67 (range 0-17, real 8), members in groups 10.7 +/- 8.6
  (range 0-29, real 26). Thirteen of 40 controls reach a largest group
  at least as large as the real 8. No COSMOS group passes the frozen
  candidate rule.
- Kepler (n=8,342): the real data contain no cluster of 6 or more
  members at all (16 points fall in clusters of <6; 8,326 are noise;
  there is no bulk core at these scales in the sparse field). Controls:
  39 of 40 have zero groups; one PM-shuffled realisation has a single
  group of 6. No Kepler group exists to test, let alone pass.
- The four sub-threshold COSMOS groups (centres, mean PMs, spreads and
  extents in the bundle) have 0 members in the published COSMOS final
  list and 0 in the published widepairs primary pairs; the COSMOS bulk
  core contains 27 COSMOS-final members and 9 widepairs-primary members.
  Kepler sample-level dedupe: 772 of 8,342 rows are in the Kepler
  772-list and 4 in widepairs primary pairs (by <=2 arcsec position
  match). Skydex index cones (10 arcsec) on the four group centres
  return one incidental row (a galaxy control-sample entry 7.3 arcsec
  from one centre) and no moving-group finding.
- Injection sensitivity at the frozen scales (sigma_pos=300 arcsec,
  sigma_pm=2 mas/yr): recovery 6/10, 8/10, 9/10 for N=8/12/20 in
  COSMOS, but a host-cluster diagnostic shows almost all of those
  recoveries are mergers into the ~3,050-member bulk core (isolated
  recovery 1/30); in Kepler isolated recovery is 0/10, 1/10, 2/10.
  For tighter groups (sigma_pos=150 arcsec, sigma_pm=1 mas/yr, post-hoc
  diagnostic A2): Kepler recovers 30/30 as isolated clusters; COSMOS
  recovers 30/30 but 27 merge into the bulk core, because a group whose
  PM lies on the bulk locus is not separable from it at these scales.

## Inferred

There is no evidence for a localised co-moving overdensity, distinct
from chance pairing of the bulk field population, in either catalogue
at the frozen metric. In COSMOS the joint position+PM distribution is
fully consistent with its own shuffled marginals, bulk core included.
In Kepler the field is too sparse at 300 arcsec / 4 mas yr^-1 linking
for any six stars to link at all in the real data. Both statements are
scoped by the injection results: sensitivity is good to compact
(sigma_pos ~150 arcsec, sigma_pm ~1 mas/yr) groups of >=8 members in
Kepler, poor to loose (sigma_pos=300 arcsec) groups everywhere, and in
COSMOS a group sitting on the bulk PM locus merges into the bulk core
and cannot be isolated by this metric. No ages, distances or
memberships are claimed for any group; the four sub-threshold COSMOS
groups are listed as diagnostics, not candidates.

## Confidence

- High that no group passes the frozen rule: the comparison is against
  40 same-code controls per field, and the COSMOS bulk core (the main
  failure mode of density clustering in a dense field) is reproduced
  by the controls to within +/-18 members.
- Moderate on the sensitivity scope: injection recovery is measured at
  exactly two scales (300 and 150 arcsec), 10 realisations per size;
  intermediate scales are interpolated, not measured.
- The Kepler sample inherits the pm magnitude-window blindness to
  white dwarfs hotter than about 10,000 K, and covers 91.7% of the
  tile; the null does not cover the missing 8.3% or hot-WD groups.

## Left out

- Gaia DR3/DR4: not checked — no group passed the frozen cuts, so there
  was no finalist (per the frozen rules, Gaia is run only for finalists).
- Pixel cutouts and the latent-image test: not applicable / not done —
  no group claim arises; every input star is a multi-epoch pm mover, so
  no claim rests on a single date or visit.
- The Kepler full-tile final run (8,812 confirmed) is not used; the
  frozen sample is the published second-pass 8,342.
- SIMBAD object-type checks per group: not done (no candidate group);
  Skydex index cones were run on group centres instead.
- EDFS: not an input (brief froze the two bulk catalogues above).

## Open questions

- Would a PM-offset group search (excluding the bulk-core PM locus
  before clustering in COSMOS) or a finer position scale in Kepler
  reveal a group this metric cannot isolate? The present null is
  scoped to the frozen metric and the measured injection scales.
"""
open(f"{DEST}/{EID}.md", "w").write(entry)
print("entry written; short_description chars:", len("0 groups pass frozen cuts in COSMOS (3,812) + Kepler (8,342) bulk PM catalogues vs 40 scrambled controls per field"))
