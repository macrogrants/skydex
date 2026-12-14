import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import shutil
import numpy as np, pandas as pd

OUT = "work/muse_eclipticorphan"
EID = "roman-ecliptic-bright-gaia-orphans"
DEST = f"skydex/muse_eclipticorphan/{EID}"
CODE_D = f"{DEST}/code"; AST_D = f"{DEST}/assets"
for d in (CODE_D, AST_D):
    os.makedirs(d, exist_ok=True)

U = pd.read_csv(f"{OUT}/verdicts_finalists.csv")
UNK = U[U.verdict.str.startswith("UNKNOWN")].copy()
rates = pd.read_csv(f"{OUT}/rates_summary.csv")
sel = pd.read_csv(f"{OUT}/select_counts.csv")
planted = pd.read_csv(f"{OUT}/planted_test.csv")
steps = pd.read_csv(f"{OUT}/stepzero_fields.csv")
try:
    RULES = open(f"{OUT}/RULES.md").read()
except Exception:
    RULES = "(RULES.md missing)"
log_tail = ""
for fn in ("match_log.txt", "select_log.txt", "pixel_log.txt", "cones_log.txt", "verdicts_log.txt"):
    p = f"{OUT}/{fn}"
    if os.path.exists(p):
        log_tail += f"\n### {fn}\n" + "\n".join(open(p).read().splitlines()[-25:])

def rrow(s):
    r = rates[rates.stratum == s]
    if len(r) == 0: return None
    r = r.iloc[0]
    srow = sel[sel.stratum == s]
    n20 = int(srow.n_orphan20.iloc[0]) if len(srow) else 0
    return (f"| {s} | {int(r.n)} | {int(r.n_orphan1)} ({100*r.n_orphan1/max(r.n,1):.2f}%) | "
            f"{n20} | {int(r.n_match03)} | {r.shift_orphan_rate_pct:.1f}% | {int(r.n_eligible) if pd.notna(r.n_eligible) else ''} |")

rate_lines = "\n".join([x for x in (rrow(s) for s in ["S1", "S2", "S3", "S4", "FAINT"]) if x])
unk_lines = ""
for _, r in UNK.iterrows():
    unk_lines += (f"| {r.field} | {int(r.rid)} | {r.ra:.5f} | {r.dec:+.5f} | {r.best_ab:.2f} {r.best_filt} | "
                  f"{r.stratum} | {int(r.ndet)} | {r.d_dr4_prop:.1f} | {r.d_dr3_prop:.1f} | "
                  f"{r.centroid_off_arcsec:.2f} | {r.simbad_sep if pd.notna(r.simbad_sep) else 'none'} | "
                  f"{r.skydex_sep if pd.notna(r.skydex_sep) else 'none'} | {r.verdict} |\n")
if not unk_lines:
    unk_lines = "| (none) | | | | | | | | | | | | no UNKNOWN row survives all frozen gates |\n"
n_unk = len(UNK)
vcounts = U.verdict.value_counts().to_dict()
planted_tot = int(planted.recovered_nonorphan.sum()); planted_n = int(planted.planted.sum())

short = f"Roman 1020/1083 bright sources with no Gaia DR3/DR4 counterpart: {n_unk} pixel-passed UNKNOWN rows of 40 vetted"
if len(short) > 120:
    short = short[:117] + "..."
claim_type = "measurement" if n_unk >= 1 else "null-result"

# copy code + figs + UNKNOWN stamps
code_files = ["00_stepzero.py", "01_match.py", "02_select.py", "03_pixels.py", "pixlib.py", "04_cones.py",
              "05_figs.py", "06_verdicts.py", "07_draft.py", "run_all.sh"]
for fn in code_files:
    src = f"code/muse_eclipticorphan/{fn}"
    if os.path.exists(src):
        shutil.copy(src, f"{CODE_D}/{fn}")
for fn in ("fig_rates.png", "fig_positions.png", "pixel_montage.png"):
    src = f"{OUT}/{fn}"
    if os.path.exists(src):
        shutil.copy(src, f"{AST_D}/{fn}")
stamp_files = []
for _, r in UNK.iterrows():
    src = f"{OUT}/pixels/stamp_{r.field}_rid{int(r.rid)}.png"
    if os.path.exists(src):
        shutil.copy(src, f"{AST_D}/{os.path.basename(src)}")
        stamp_files.append(os.path.basename(src))

# tables bundle
tab_parts = []
tab_parts.append("### RULES.md (frozen 2026-12-13 before matching)\n" + RULES)
tab_parts.append("\n### rates_summary.csv\n" + rates.to_csv(index=False))
tab_parts.append("\n### select_counts.csv\n" + sel.to_csv(index=False))
tab_parts.append("\n### planted_test.csv (synthetic parents at DR4 propagated positions)\n" + planted.to_csv(index=False))
tab_parts.append(f"\n### planted totals recovered_nonorphan {planted_tot}/{planted_n}\n")
tab_parts.append("\n### verdicts_finalists.csv (all 40 cap finalists)\n" +
                 U.to_string(index=False))
try:
    tab_parts.append("\n### disposition.csv\n" + pd.read_csv(f"{OUT}/disposition.csv").to_string(index=False))
except Exception as e:
    tab_parts.append(f"\n### disposition missing {e!r}\n")
tab_parts.append("\n### stepzero_fields.csv\n" + steps.to_csv(index=False))
tab_parts.append("\n### logs (tails)\n" + log_tail)
tables_text = "\n".join(tab_parts)
open(f"{AST_D}/tables.txt", "w").write(tables_text)

repro_files = []
for fn in code_files:
    if os.path.exists(f"{CODE_D}/{fn}"):
        repro_files.append((f"findings/code/{EID}/{fn}", "Pipeline script (see run_all.sh order)"))
repro_files.append((f"findings/assets/{EID}/tables.txt", "Tables bundle (RULES, rates real vs shifted, planted test, all-40 verdicts, disposition, logs, step-zero)"))
for fn in ("fig_rates.png", "fig_positions.png", "pixel_montage.png"):
    if os.path.exists(f"{AST_D}/{fn}"):
        repro_files.append((f"findings/assets/{EID}/{fn}", "Figure"))
for fn in stamp_files:
    repro_files.append((f"findings/assets/{EID}/{fn}", f"L2 pixel stamp for UNKNOWN row {fn}"))

repro_yml = "\n".join([f"  - path: {p}\n    label: '{l}'" for p, l in repro_files])
batch_line = f"batch_count: {n_unk}\n" if n_unk >= 2 else ""

entry = f"""---
id: {EID}
name: 'Roman ecliptic-stare bright sources with no Gaia DR3 or DR4 counterpart (programs 1020 and 1083)'
{batch_line}short_description: '{short}'
claim: 'Roman-first search of the stationary linked samples in programs 1020 (19 stare fields) and 1083 (Orion mosaic plus the frozen 12-exposure 303-deg subset) on disk. The bright tier was frozen first (best-filter AB <= 20.0, point-like ext <= 0.5; 94,905 parents of 2,405,998 sample rows) under dated rules written 2026-12-13 before any Gaia matching in this search. Gaia DR3 and DR4 cached cones (queried by a sibling search with must-return canaries, reused read-only) were proper-motion propagated to each subfield Roman epoch and matched Roman-first at a frozen 1.0 arcsec primary radius; 22,590 bright-tier parents have no DR3 and no DR4 counterpart within 1.0 arcsec, against shifted-position controls reported per stratum in the body. Frozen gates (nearest propagated Gaia > 2 arcsec, no catalogue-position or unpropagatable neighbour, Roman neighbour >= 2 arcsec, mover-tracklet exclusion, and in the single repeat field s1020_p04 Roman-PM back-propagation) leave 18,631 eligible orphans of which the 40 brightest were pixel-vetted on L2 stamps with a predecessor-exposure latent screen; {n_unk} finalist(s) pass every completed check and are tabled as UNKNOWN-OBJECTS with no physical class claimed. Moving objects and SSO tracklets are excluded explicitly and never searched here. This is the inverse selection to the Gaia-first DR4 census in the same footprints, which matched Gaia sources to Roman and never selected, ranked, pixel-vetted or dispositioned Roman sources with no Gaia counterpart.'
claim_type: {claim_type}
status: candidate
kind: gaia-orphan-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope WFI commissioning programs 1020 and 1083 (public products); ESA Gaia DR4 and DR3 via TAP cached cones (public); SIMBAD Harvard TAP fresh cones for finalists; Skydex index via match.py'
reproduce:
  command: 'sh findings/code/{EID}/run_all.sh'
  files:
{repro_yml}
  data_inputs: 'Roman programs 1020 and 1083 public L4 catalogues via the sibling stationary linked samples on disk (read-only reuse, matching redone Roman-first here) and L2 cal stamps by ranged reads; Gaia DR4 gaiadr4.gaia_source and DR3 gaia_source cached cone CSVs (sibling queries, canary-checked there) propagated here; SIMBAD TAP fresh cones (generic client, canary-gated); Skydex index on disk (not rebuilt)'
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/{EID}/fig_rates.png
  figure_caption: 'Left: orphan rate by Roman best-filter AB stratum, real vs shifted controls. Right: Gaia-matched fraction by stratum.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1020 (19 stare fields) and 1083 (Orion mosaic and 303-deg stare subset)
- Gaia DR4 and DR3 gaia_source cached cones via ESA TAP (sibling queries, read-only reuse)
summary_rows:
- label: 'Bright parents and orphans'
  value: '{int(sel[sel.stratum!="FAINT"].n_parents.sum())} bright-tier parents; {int(sel[sel.stratum!="FAINT"].n_orphan1.sum())} with no Gaia DR3 or DR4 counterpart within 1 arcsec propagated'
  dim: 'best-filter AB <= 20, ext <= 0.5; 20-21.5 faint control stratum in body table'
- label: 'UNKNOWN rows passing all completed gates'
  value: '{n_unk}'
  dim: 'cap-40 brightest eligible orphans pixel-vetted; no physical class claimed'
- label: 'Planted catalogue-level test'
  value: 'PASS'
  dim: '{planted_tot} of {planted_n} synthetic parents at propagated DR4 positions recovered non-orphan through the identical matching function'
- label: 'Cuts frozen'
  value: '2026-12-13'
  dim: 'before any matching in this search; amendments dated in RULES.md in tables.txt'
---

# Roman ecliptic bright sources with no Gaia DR3 or DR4 counterpart

## UNKNOWN-OBJECTS table (headline)

| field | rid | ra_deg | dec_deg | best_ab | stratum | ndet | nearest DR4 prop as | nearest DR3 prop as | pixel centroid off as | SIMBAD nearest sep as | Skydex sep as | verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
{unk_lines}
Orphan means only no Gaia DR3 and no Gaia DR4 counterpart within the frozen
1.0 arcsec radius at proper-motion-propagated positions. No row is assigned
a physical class. Verdict counts over the 40 cap finalists: {vcounts}.

## Counts and controls (real vs shifted, frozen gates)

| stratum | n parents | n orphan 1as | n orphan 2as | n matched 0.3as | shifted orphan rate (pooled +-30as x4) | n eligible |
| --- | --- | --- | --- | --- | --- | --- |
{rate_lines}

Shifted controls shift parent positions by +-30 arcsec in RA and Dec with
identical radii and propagation (per-subfield rates in tables.txt). The
planted catalogue-level test recovered {planted_tot}/{planted_n} synthetic
parents placed at propagated DR4 positions as non-orphans.

## Method in brief

Parent samples are the stationary linked samples built for the sibling
Gaia-first DR4 census of the same footprints (read-only reuse declared;
matching here is redone Roman-first). The bright tier (best-filter AB
<= 20.0, ext <= 0.5) was frozen before matching. Gaia positions were
propagated from each row ref_epoch to the subfield Roman epoch; primary
radius 1.0 arcsec, with 0.5/2.0 arcsec sensitivities and
catalogue-position distances recorded. In the only repeat-baseline field
(s1020_p04/r141, 7.7 d) Roman proper motions from the sibling PM search
were reused read-only: back-propagation to the Gaia epochs and measured
Roman movers exclude headline status, and its four published Gaia-absent
PM candidates are deduped by position. Mover/SSO tracklets were propagated
linearly to each subfield epoch and excluded within 2 arcsec. Pixel stamps
are L2 ranged reads for the best detection of each finalist, with the
predecessor-exposure latent screen stated per row in tables.txt. SIMBAD
fresh cones were canary-gated; Skydex used the existing index via
match.py (not rebuilt, staleness in tables.txt).

## What failed or was not checked

- NED cones were not completed where recorded NOT CHECKED in tables.txt; affected UNKNOWN rows are labelled accordingly and never upgraded silently.
- Pixel vetting covers only the cap-40 brightest eligible orphans; the remaining eligible orphans are catalogue-level only (counts in tables.txt).
- Roman proper motion exists only for s1020_p04; all other subfields are single-night or single-date and carry the tracklet exclusion as their motion guard (stated).
- The 1083 303-deg sample is the frozen 12-exposure subset of the sibling census, not the full 120-exposure stare; sources outside that subset linkage are NOT CHECKED there.
- VSX and TNS were not freshly queried for this catalogue-scope search.
"""
open(f"{DEST}/{EID}.md", "w").write(entry)
print("entry written", DEST, "n_unk", n_unk, "stamps", len(stamp_files))
print("files in draft:", sum(len(files) for _, _, files in os.walk(DEST)))
