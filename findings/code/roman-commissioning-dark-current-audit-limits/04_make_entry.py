import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[v]="1"
import json, csv, collections
import pandas as pd
PROGS=["1049","1062","1084","1087","1054","1055"]
W="work/muse_darkcensus"; SLUG="roman-commissioning-dark-current-audit-limits"
D=f"skydex/muse_darkcensus/{SLUG}"; os.makedirs(D,exist_ok=True)
counts={r["prog"]:r for r in csv.DictReader(open(W+"/audit2_counts.csv"))}
tokexp=collections.defaultdict(lambda: collections.Counter())
for r in csv.DictReader(open(W+"/audit_keys.csv")):
    if r["level"]!="L2": continue
    t=r["token"].lower(); cls="dark" if t=="dark" else ("prism" if t=="prism" else "filter")
    tokexp[r["prog"]][cls]+=int(r["nexposures"])
d=pd.read_csv("work/transients/followup/third/roman_visit_index.csv",dtype=str)
s=d[d.prog.isin(PROGS)]
vc={}
for p in PROGS:
    sub=s[s.prog==p]; vc[p]=(int((sub.exposure_type=="WFI_IMAGE").sum()),int((sub.exposure_type=="WFI_SPECTRAL").sum()))
heads={}
for r in csv.DictReader(open(W+"/audit_headers.csv")):
    h=json.loads(r["header"]); heads[r["prog"]]=h
planted=json.load(open(W+"/planted.json"))
tot_keys=sum(int(counts[p]["total_keys"]) for p in PROGS)
def hget(p,k):
    return heads.get(p,{}).get(k,"ABSENT")
rows_md=[]
for p in PROGS:
    rows_md.append(f"| {p} | {int(counts[p][chr(39)+chr(39)]) if False else int(counts[p]['total_keys']):,} | {int(counts[p]['dark_substring_keys'])} | {int(counts[p]['dark_distinct_exposures'])} | {tokexp[p]['filter']} | {tokexp[p]['prism']} | {tokexp[p]['dark']} | {vc[p][0]} | {vc[p][1]} |")
tab="\n".join(rows_md)
head_md=[]
for p in PROGS:
    head_md.append(f"| {p} | {hget(p,'/program/title')} | {hget(p,'/exposure/type')} | {hget(p,'/instrument/optical_element')} | {hget(p,'/exposure/effective_exposure_time')} | {hget(p,'/exposure/start_time')} |")
headtab="\n".join(head_md)
short="Zero dedicated darks in 1049/1062/1084/1087/1054/1055; dark-current measurement scoped-stop limits"
assert len(short)<=120, len(short)
claim=("The first public Roman commissioning release listing (data/index/keys.tsv, the archived full bucket listing) contains no dedicated dark exposure in any of programs 1049, 1062, 1084, 1087, 1054 or 1055. "
f"Across {tot_keys:,} keys under roman/public for the six programs (all levels), zero keys contain the substring dark, zero distinct exposures carry a dark filename token, and the header-derived release visit index (2215 rows for these programs) contains no dark filter and no dark exposure type (only WFI_IMAGE and, for program 1084 prism, WFI_SPECTRAL). "
"Fresh _wcs.asdf header controls (one imaging exposure per program, detector 1) all read exposure/type WFI_IMAGE with a filter optical element. "
"The same audit pipeline does find dedicated darks where they exist in this release: programs 1025, 1039 and 1051 carry 1320, 617 and 60 distinct dark exposures respectively (a 1025 dark header reads optical_element DARK with exposure/type WFI_FLAT, so the filename token and optical element, not the exposure type alone, are the decisive indicators), and a planted classifier test recovers 40 of 40 non-conflicting synthetic records and flags 10 of 10 conflicting records. "
"Because no dedicated dark exposure exists for these six programs in this listing, no per-detector dark level, dark dispersion versus exposure time, or hot-pixel dark scalar is measured here and none is fabricated: the smallest testable dark-current level for these programs from dedicated darks in this release is unbounded (no test exists until a dark exposure is released). "
"This is a scoped-stop limits draft whose evidence is the audit tables. No astrophysical source and no detector dark-current value is claimed. "
"Scope is the archived listing snapshot and the stage A metadata audit frozen in RULES.md on 2026-12-14 before any pixel statistic; darks released only at Level 1, in a later release, or outside the bucket listing were not checked.")
def q(x): return chr(34)+str(x).replace(chr(34),"") + chr(34)
lines=[]
lines.append("---")
lines.append(f"id: {SLUG}")
lines.append("name: "+q("Roman commissioning dark-current census audit for programs 1049, 1062, 1084, 1087, 1054 and 1055 (scoped-stop limits)"))
lines.append("short_description: "+q(short))
lines.append("claim: "+q(claim))
lines.append("claim_type: measurement")
lines.append("status: candidate")
lines.append("kind: dark-current-audit-limits")
lines.append("moving: false")
lines.append("discoverer: "+q("@pmcao, Anna Cao, Alex Cao"))
lines.append("discovered_date: "+q("2026-12-14"))
lines.append("viewer: figure")
lines.append("images:")
lines.append("  cutout: null")
lines.append("  cutout_label: null")
lines.append("  cutouts:")
lines.append(f"  - src: findings/assets/{SLUG}/fig_audit.png")
lines.append("    label: "+q("Audit: total keys per target program with zero dark-substring keys, and distinct dark exposures found in the dark programs 1025, 1039 and 1051 against zero in all six targets."))
lines.append(f"  - src: findings/assets/{SLUG}/fig_tokens.png")
lines.append("    label: "+q("L2 filename-token census and visit-index exposure_type census per target program; dark token and dark type are zero throughout."))
lines.append("  fov_arcsec: null")
lines.append("  survey: auto")
lines.append("  blink_surveys: []")
lines.append("  scale_label: null")
lines.append(f"  figure: findings/assets/{SLUG}/fig_audit.png")
lines.append("  figure_caption: "+q("(A) Total keys in the archived release listing per target program (log scale), each annotated dark 0. (B) Distinct dark exposures detected by the identical substring audit in the positive-control dark programs 1025, 1039 and 1051 (asterisk) against zero in every target program. No panel shows a dark-current level; no dedicated dark exists for the targets in this listing."))
lines.append("coords:")
lines.append("  ra_deg: null")
lines.append("  dec_deg: null")
lines.append("  epoch_mjd: null")
lines.append("identifiers:")
lines.append("- Roman WFI commissioning programs 1049 1062 1084 1087 1054 1055 dark-current audit limits")
lines.append("summary_rows:")
summ=[
 ("Dedicated dark exposures (listing audit)","0 in all six programs","0 dark-substring keys among "+f"{tot_keys:,}"+" keys; 0 dark filename-token exposures"),
 ("Positive-control dark programs found","1025: 1320, 1039: 617, 1051: 60 distinct dark exposures","identical substring audit on the same listing; pipeline sensitivity demonstrated"),
 ("Visit-index exposure types","WFI_IMAGE only, plus WFI_SPECTRAL prism in 1084","2215 header-index rows for the six programs; no dark filter, no dark type"),
 ("Dark level measured","none - NOT MEASURABLE","no dedicated dark exposure exists to measure; no value fabricated"),
 ("Dark dispersion vs exposure time","none - NOT MEASURABLE","requires dark exposures at multiple exposure times per detector"),
 ("Hot-pixel dark scalars","none - NOT MEASURABLE","requires dark pixels; imaging-frame hot pixels are not dark measurements and were not substituted"),
 ("Planted classifier test","PASS (40/40 non-conflicting, 10/10 conflicts flagged)","synthetic token/header records plus fake listing lines through the identical classifier (frozen in RULES.md)"),
 ("Smallest testable dark level","unbounded - no test","until a dedicated dark exposure for these programs is released"),
]
for lab,val,dim in summ:
    lines.append("- label: "+q(lab)); lines.append("  value: "+q(val)); lines.append("  dim: "+q(dim))
lines.append("credit:")
lines.append("  observed_by: "+q("Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062, 1084, 1087, 1054 and 1055; data processed and served by the Roman Science Operations Center at STScI (MAST)."))
lines.append("  found_by: "+q("@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"))
lines.append("  measured_by: "+q("@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"))
lines.append("data:")
lines.append("  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084, 1087, 1054 and 1055")
lines.append("  release: First public commissioning release (archived bucket listing data/index/keys.tsv)")
lines.append("viewer_data:")
lines.append("  export_pill: "+q("Distinct dedicated dark exposures per program in the release listing"))
lines.append("  plot:")
lines.append("    mode: points")
lines.append("    x_label: "+q("Roman program number"))
lines.append("    y_label: "+q("distinct dedicated dark exposures"))
lines.append("    series:")
lines.append("    - label: "+q("target programs (all zero)"))
lines.append("      color: "+q("#c0392b"))
lines.append("      points:")
for p in PROGS: lines.append(f"      - [{p}, 0.0, 1.0]")
lines.append("reproduce:")
lines.append("  command: "+q("sh code/muse_darkcensus/run_all.sh"))
lines.append("  files:")
codefiles=[("RULES.md","Frozen rules dated 2026-12-14 before any audit count for the target programs or any pixel statistic, with the audit-first decision branch and the planted classifier design"),
("run_all.sh","Commands in order (load gated, one worker)"),("run_gated.sh","Load-gated single-worker launcher (waits at load1 at least 40, never starts at 48 or above)"),
("00_audit.py","Stage A audit: listing token census per program and level, per-exposure index cross-check, and fresh _wcs header controls (headers only, no pixel data)"),
("01_audit2.py","Substring-dark census, unparsed sky-tile pattern summary, visit-index census and the 1025 dark-header positive control"),
("02_planted.py","Planted classifier test on synthetic token/header records and fake listing lines"),("03_figs.py","Figures (listing audit and token/type census)"),
("04_make_entry.py","This entry generator"),("tables.txt","Concatenated tables (audit counts, header controls, visit census, planted results)")]
for fn,lab in codefiles:
    lines.append(f"    - path: findings/code/{SLUG}/{fn}"); lines.append("      label: "+q(lab))
for fn,lab in [("fig_audit.png","Listing audit bars (total keys annotated dark 0; dark-programme positive controls against zero targets)")]:
    lines.append(f"    - path: findings/assets/{SLUG}/{fn}"); lines.append("      label: "+q(lab))
lines.append(f"    - path: findings/assets/{SLUG}/fig_tokens.png"); lines.append("      label: "+q("L2 token census and visit-index exposure_type census per target program (dark zero throughout)"))
lines.append("  repo: "+q("https://github.com/macrogrants/skydex"))
lines.append("  data_inputs: "+q("Archived bucket listing data/index/keys.tsv; release visit index work/transients/followup/third/roman_visit_index.csv; per-exposure indexes data/index/exposures_<prog>.csv where present (absent for 1087); six fresh L2 _wcs.asdf headers plus one 1025 dark _wcs.asdf header from the public bucket (headers only)"))
lines.append("known_check:")
lines.append("  date: "+q("2026-12-14")); lines.append("  sources:"); lines.append("    - "+q("Skydex index"))
lines.append("  result: "+q("Not applicable (instrument calibration audit, no objects or positions claimed); novelty checked against on-disk code, work and skydex folders for dark, dark-current and muse_darkcensus on 2026-12-14 (no prior dark-current census; hits were romancal library code, the program 1026 Dark Attenuation title, and movers code skipping dark tokens)"))
lines.append("reported_to: "+q("not yet"))
lines.append("---"); lines.append("")
body=f"""
## Evidence
RULES.md was frozen on kurn on 2026-12-14 before any audit count for the
target programs and before any pixel statistic. It defines a dedicated
dark exposure operationally by three independent indicators (filename
token dark, header optical element DARK, or a header exposure type
containing DARK), requires the indicators to be tabulated separately,
and fixes the decision branch: measure pixels only if a dark exposure
is confirmed at header level, otherwise publish a scoped-stop limits
draft with the audit as evidence and fabricate nothing. The audit then
ran in two metadata-only steps.

Step 00 parsed the archived bucket listing by program, level and
filename token, cross-checked the per-exposure indexes where present
(data/index/exposures_1049.csv, 1062, 1084, 1054 and 1055; no such
index exists for 1087), and fetched one _wcs.asdf header per program
as an imaging positive control. Step 01 added the exhaustive
substring census (any key in any naming scheme containing dark),
classified the filenames that the detector-token parser does not
parse (they are exclusively L3 sky-tile coadd/asn/preview/thumb and
L4 segm/cat names, which carry a filter token but no detector token),
tabulated the header-derived visit index, and fetched one known-dark
header (program 1025, detector 1) as a sensitivity control. No _cal
pixel data were downloaded at any stage, because the frozen branch
for zero confirmed darks forbids a pixel dark measurement.

## Measured
UNKNOWN-OBJECTS: none. No astrophysical source, detector dark level,
dispersion, or hot-pixel scalar is claimed. The measured quantities
are audit counts.

| program | total keys (all levels) | dark-substring keys | distinct dark exposures | L2 filter-token exp. | L2 prism exp. | L2 dark exp. | visit IMAGE rows | visit SPECTRAL rows |
|---|---|---|---|---|---|---|---|---|
{tab}

Fresh header controls (detector 1 _wcs.asdf, one per program):

| program | title | exposure/type | optical_element | eff. exp. time (s) | start (UTC) |
|---|---|---|---|---|---|
{headtab}

Positive controls: the identical substring audit finds dedicated
darks in programs 1025 (1320 distinct exposures, 95040 dark keys),
1039 (617 exposures) and 1051 (60 exposures) in the same listing,
using the same _wfiNN_dark_ naming. The sampled 1025 dark header
(r0102501001001003001_0004, wfi01) reads optical_element DARK,
exposure/type WFI_FLAT, effective exposure time 420.60855 s, title
CAR-173 Count-rate dependent nonlinearity (Direct). Two frozen
lessons follow: the exposure type of a real dark need not contain
the word DARK, so type alone is not a sufficient indicator; and
the filename token plus optical element are decisive, and both are
absent from every key and every sampled header of the six target
programs.

Sensitivity statement: a dark-current measurement needs at least
one dedicated dark exposure per (program, detector). The count
here is zero for all six programs and all 18 detectors, so the
smallest dark level testable from dedicated darks for these
programs in this release is unbounded (no test). The audit limit
on the number of dark exposures is the counting unit itself: fewer
than one exposure in the listing, i.e. 0 observed. Imaging-frame
pixel medians were deliberately not substituted as dark levels:
science frames contain sky, zodiacal light, flat-field and latent
terms that a dark measurement must separate with actual darks, and
the frozen rules forbid the substitution.

## Controls
Positive controls are the dark programs 1025, 1039 and 1051 above
(real darks recovered by the identical code path) and the six
imaging header controls (real imaging exposures classified
non-dark). The planted test (02_planted.py, frozen design) feeds
50 synthetic records through the identical classifier: 20 imaging
(token and optical element a filter, type WFI_IMAGE), 20 dark
(token dark, optical element DARK, type WFI_FLAT matching the real
1025 header), and 10 deliberately conflicting records (header-only
dark and token-only dark). Result PASS: 40 of 40 non-conflicting
records classified correctly, 10 of 10 conflicts flagged as
conflicts rather than silently classified, and a fake listing
block with 6 dark keys in 3 planted exposures is counted back as
6 keys and 3 exposures. The staging leftover-path test is reported
in HANDOFF.md. The predecessor-exposure (latent-image) test is not
applicable: no source is claimed from any single date or visit,
and no pixel was measured. Scramble and displacement controls are
not applicable to a listing census and are stated as such rather
than recorded as passes.

## Confidence
Statements are limited to the archived listing snapshot
data/index/keys.tsv and the header-derived indexes on disk. The
listing is exhaustive for the release as archived, and the
substring census does not depend on filename parsing assumptions,
but a dark exposure released only at Level 1, released after the
listing snapshot, or held outside the public bucket would not be
seen; those cases are NOT CHECKED and are the stated limit. The
visit index records the first and last exposure header of each
visit, so by itself it is not an exhaustive per-exposure census;
the exhaustive evidence is the listing substring and token census,
with the visit index and fresh headers as independent corroboration.
Program 1087 has no per-exposure index file on disk; its census
rests on the listing (988 F146 exposures, zero dark) and its visit
rows (988 WFI_IMAGE), which agree.

## Left out
Dedicated darks of programs 1025, 1039 and 1051 are used here only
as positive controls; their dark levels are a different scope
(their own programs) and are not measured or pooled into this
entry. CRDS reference dark arrays used by the pipeline are not
public-bucket exposures of these programs and are not audited
here. Live validator on the real corpus is the coordinator check.
No objects and no candidates are claimed outside the audit tables.
"""
lines.append(body.strip())
open(D+f"/{SLUG}.md","w").write("\n".join(lines)+"\n")
# tables bundle
tab_lines=[]
tab_lines.append("### audit2_counts.csv (substring census)")
tab_lines.append(open(W+"/audit2_counts.csv").read().strip())
tab_lines.append("\n### audit_keys.csv (token census)")
tab_lines.append(open(W+"/audit_keys.csv").read().strip())
tab_lines.append("\n### audit_headers_summary")
for p in PROGS:
    h=heads[p]
    tab_lines.append(f"prog {p}: title={h.get('/program/title')} type={h.get('/exposure/type')} optical={h.get('/instrument/optical_element')} exptime={h.get('/exposure/effective_exposure_time')} start={h.get('/exposure/start_time')} exp={h.get('/observation/visit_id')}")
tab_lines.append("poscontrol 1025 dark (from audit2.txt): optical_element DARK, exposure/type WFI_FLAT, effective_exposure_time 420.60855 s, title CAR-173: Count-rate dependent nonlinearity (Direct)")
tab_lines.append("\n### audit2.txt")
tab_lines.append(open(W+"/audit2.txt").read().strip())
tab_lines.append("\n### planted.json summary")
tab_lines.append(json.dumps({k:planted[k] for k in ("n_planted","correct_nonconflict","n_nonconflict","conflicts_flagged","n_conflict","fake_keys_dark","fake_keys_distinct_exposures","fake_keys_ok","PASS")},indent=1))
open(D+"/tables.txt","w").write("\n".join(tab_lines)+"\n")
print("ENTRY DONE tot_keys",tot_keys)
