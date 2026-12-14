"""muse_1061flatpix 07_make_entry: draft Skydex entry + tables.txt
from groups_final/headline/planted/pixelcheck (RULES.md deliverables).
Entry claims only what the frozen gates + tables support; single-night
limit (no epoch test exists for 1061) stated verbatim."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, "code/muse_1061flatpix")
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np, pandas as pd

OUT = "work/muse_1061flatpix"
SLUG = "roman-commissioning-1061-per-pixel-flat-gain-measurement"
g = pd.read_csv(f"{OUT}/groups_final.csv")
g["measurable"] = g["measurable"].astype(str).isin(["True", "true", "1"])
for _gc in ["gate1", "gate2", "gate3", "gate4"]:
    g[_gc] = g[_gc].astype(str).isin(["True", "true", "1"])
meas = g[g.measurable == True]  # noqa: E712
passers = g[g.verdict == "REPRODUCIBLE-PERPIXEL-FLAT"].sort_values(["filt", "det"])
planted = pd.read_csv(f"{OUT}/planted.csv")
pl = planted.iloc[0]
pc = pd.read_csv(f"{OUT}/pixelcheck.csv") if os.path.getsize(f"{OUT}/pixelcheck.csv") > 0 else pd.DataFrame()
if len(pc) and "passed" in pc:
    pc["passed"] = pc["passed"].astype(str).isin(["True", "true", "1"])
pc_pass = int((pc.passed == True).sum()) if len(pc) and "passed" in pc else 0  # noqa: E712

def med(col):
    return float(meas[col].median())

gate_counts = {k: int((meas[k] == True).sum()) for k in ["gate1", "gate2", "gate3", "gate4"]}
n_meas, n_pass = len(meas), len(passers)
pass_names = ", ".join(f"{r.filt} {r.det}" for r in passers.itertuples()) if n_pass else "none"
verified_names = ", ".join(f"{r.filt} {r.det}" for r in pc[pc.passed == True].itertuples()) if len(pc) and pc_pass else "none"
planted_verdict = "PASS" if str(pl.passed) in ("True", "true", "1") else "FAIL"

claim = (
    f"Per-pixel flat-field gain residuals are MEASURED for Roman commissioning program 1061 "
    f"(first public release, single imaging night 2026-10-26/27 UTC, filters F062/F106/F146/F158/F213, "
    f"9 pointing steps of 205 arcsec per filter, roll span 0.182 deg), under rules frozen 2026-12-14T16:17Z "
    f"before any per-pixel gain statistic. The frozen sample reuses the complete muse_1061skyflat set read-only "
    f"(45 exposures, second exposure per pointing group, 810 detector-exposures, all 18 detectors); each "
    f"detector-exposure is source-masked (catalogue bboxes +2 px, bright variant mag<19 bboxes +8 px), "
    f"twice 5-sigma clipped, and normalised by its stored block plane (pilot: refit identical, mask "
    f"difference-array identical to stamping). Per (filter,detector) group the 9 pointings are stacked in the "
    f"detector frame at native 4088x4088 (early P01-P05 vs late P06-P09); the gated observable is the 8-px "
    f"high-pass pixel-to-pixel component (muse_lmcflatpix H8 form), so the 128-px arcminute-scale term already "
    f"measured by muse_1061skyflat (0 of 56 reproducible, quoted not re-measured) and the per-amplifier steps of "
    f"muse_1061gain (0 of 82, quoted) are removed by construction. SINGLE-NIGHT LIMIT, stated plainly: program "
    f"1061 imaging exists on one night only, so epoch-split reproducibility is impossible for this program in "
    f"this release; reproducibility here means across-pointing within one night at fixed roll (pointing-split "
    f"P01-P05 vs P06-P09), and a night-long detector-frame drift cannot be separated from a static flat residual. "
    f"RESULT: {n_pass} of {n_meas} measurable groups pass all four frozen gates "
    f"(covariance >10x shift/sigma floor AND A_repro >=2x max shift amplitude AND >=1e-3; >=12 of 16 tiles "
    f"cov>0; r_split > 5/sqrt(N); bright-variant consistency): {pass_names}. Gate singles among measurable: "
    f"gate1 {gate_counts['gate1']}, gate2 {gate_counts['gate2']}, gate3 {gate_counts['gate3']}, "
    f"gate4 {gate_counts['gate4']}. Median reproducible amplitude A_repro {med('A_repro'):.3e} fractional "
    f"against median floor {med('floor_amp'):.3e} and median shift amplitude {med('max_A_sh'):.3e}; median "
    f"A_pix {med('A_pix'):.3e}; median pointing-split r {med('r_split'):.4f} vs permutation p95 "
    f"{med('r_perm_p95'):.4f}. Median r_xdet {med('r_xdet'):.3f}, r_xfilt {med('r_xfilt'):.3f}, r_rot "
    f"{med('r_rot'):.3f} (descriptive). These per-group floors are the stated sensitivity: the smallest "
    f"reproducible per-pixel RMS this sample can pass is max(1e-3, 2x per-group shift amplitude). "
    f"Planted recovery (0.01 RMS white per-pixel pattern into {pl.filt} {pl.det}, identical path): "
    f"{planted_verdict}, corr {pl.corr_raw:.3f}, ratio {pl.ratio:.3f} (H8 corr {pl.corr_H8:.3f}, ratio "
    f"{pl.ratio_H8:.3f}); the null plant is identically zero by construction and the operative nulls are the "
    f"3 circular shifts and 20 pixel permutations per group. Median-stack pixel verification of passers: "
    f"{pc_pass} of {len(pc)} pass the frozen corr>=0.5 rule ({verified_names}). The estimator measures sky x "
    f"pixel sensitivity plus additive dark/defect terms with the plane removed; multiplicative gain and "
    f"additive structure are not separated. No astrophysical source or object is claimed (UNKNOWN table "
    f"empty) and no cause is attributed beyond the named controls."
)

identifiers = [f"Roman WFI 1061 {r.filt} {r.det} per-pixel flat gain" for r in passers.itertuples()]
identifiers.append("Roman WFI 1061 five-filter per-pixel flat-gain census (90 groups, single night)")

points = [[int(i + 1), round(float(v) * 1e3, 4)] for i, v in enumerate(meas.A_repro)]
pts_txt = "\n        ".join(f"- [{a}, {b}]" for a, b in points)

def fm(x, fmt="{:.3e}"):
    return fmt.format(float(x))

rows = [
    ("Sample measured", f"90 (filter,detector) groups; {n_meas} measurable, {90-n_meas} unmeasurable",
     "810 detector-exposures reused read-only from muse_1061skyflat (45 exposures = 5 filters x 9 pointings, second exposure per pointing group, single night 2026-10-26/27 UTC, all 18 detectors, all OK); planes from frames_new.csv (pilot refit identical)"),
    ("Groups passing ALL frozen gates", f"{n_pass} of {n_meas} measurable",
     f"frozen gates: covariance >10x shift/sigma floor AND A_repro >=2x max shift amplitude AND >=1e-3; >=12/16 tiles cov>0; r>5/sqrt(N); bright consistency. Gate singles {gate_counts['gate1']}/{gate_counts['gate2']}/{gate_counts['gate3']}/{gate_counts['gate4']}. Passers: {pass_names}"),
    ("Single-night limit (epoch test impossible)", "pointing-split only (P01-P05 vs P06-P09)",
     "program 1061 imaging is one night (roll span 0.182 deg); no cross-epoch or cross-night reproducibility test exists for this program in this release; a night-long detector-frame drift is inseparable from a static flat here"),
    ("Median reproducible amplitude", fm(med("A_repro")),
     f"fractional, 8-px high-pass split-half covariance amplitude; median floor {fm(med('floor_amp'))}, median max shift amplitude {fm(med('max_A_sh'))}; median A_pix {fm(med('A_pix'))} (full-map H8 RMS)"),
    ("Median pointing-split correlation", f"{med('r_split'):.4f}",
     f"vs 20-permutation p95 median {med('r_perm_p95'):.4f}; descriptive r_xdet {med('r_xdet'):.3f}, r_xfilt {med('r_xfilt'):.3f}, r_rot {med('r_rot'):.3f}"),
    ("Planted recovery", planted_verdict,
     f"0.01 RMS white per-pixel pattern into {pl.filt} {pl.det} through the identical path: corr {pl.corr_raw:.3f}, ratio {pl.ratio:.3f} (H8 corr {pl.corr_H8:.3f}, ratio {pl.ratio_H8:.3f}); null plant identically zero by construction"),
    ("Median-stack verification", f"{pc_pass} of {len(pc)} passers verified",
     f"frozen corr>=0.5 (median map vs frozen mean map); verified: {verified_names}; groups failing are excluded from the verified count"),
    ("Observable definition", "8-px high-pass per-pixel residual (<128-px by construction)",
     "the 128-px arcminute term (muse_1061skyflat, 0/56, quoted) and per-amplifier steps (muse_1061gain, 0/82, quoted) are removed/not the observable; estimator mixes multiplicative sensitivity with additive dark/defect terms (plane removed), stated"),
]

summary_txt = "\n".join(
    f'  - label: "{a}"\n    value: "{b}"\n    dim: "{c}"' for a, b, c in rows)

code_files = [
    ("RULES.md", "Frozen rules (dated 2026-12-14T16:17Z, before any per-pixel gain statistic; mechanics pilot only before freeze); wave-39 sibling estimators adopted at freeze; single-night pointing-split stated, epoch test impossible stated"),
    ("run_all.sh", "Commands in order (gated)"),
    ("run_gated.sh", "Load-gated single-worker launcher (start only below load 40, never at 48 or above, nice 19 ionice 3, thread vars =1)"),
    ("flatlib.py", "Frozen per-frame library (planes from muse_1061skyflat frames_new read-only, bbox masks, clip, H8 high-pass, covariance statistics)"),
    ("l3io.py", "HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_kepflatpix)"),
    ("00_pilot.py", "Mechanics pilot before freeze (mask equivalence, plane refit identity, timing/levels; no gain statistic)"),
    ("01_manifest.py", "Frozen-sample manifest from muse_1061skyflat tables (asserts 45 exposures / 810 detector-exposures / 90 groups, halves)"),
    ("02_measure.py", "Per-group detector-frame stacks, H8 statistics, 3 shift nulls, 20-permutation null, bands, bright variant, frozen gates"),
    ("03_analyze.py", "Cross-detector/cross-filter correlations, shift false-positive calibration, headline summary"),
    ("04_planted.py", "Planted 0.01-RMS per-pixel gain recovery through the identical path"),
    ("05_pixelcheck.py", "Median-stack verification of passers (frozen corr>=0.5)"),
    ("06_figs.py", "Figures (census, amplitude, exemplar maps; viewed by the agent via copies)"),
    ("07_make_entry.py", "This entry generator"),
]
fig_files = [
    ("fig_census.png", "A: A_repro vs per-group noise floor (log-log, frozen gate components); B: pointing-split r vs 5/sqrt(N)"),
    ("fig_amp.png", "A_pix (full-map H8 RMS) vs A_repro (split-half covariance amplitude) per measurable group"),
    ("fig_maps.png", "Exemplar centre 1024-px H8 crops (early/late/full) for the planted target group F146 wfi07"),
]
files_txt = ""
for fn, lab in code_files:
    files_txt += (f'    - path: findings/code/{SLUG}/{fn}\n      label: "{lab}"\n')
files_txt += (f'    - path: findings/code/{SLUG}/tables.txt\n'
              f'      label: "Concatenated tables (headline, per-group gates/sensitivities for all 90 groups, planted, pixelcheck, manifest)"\n')
for fn, lab in fig_files:
    files_txt += (f'    - path: findings/assets/{SLUG}/{fn}\n      label: "{lab}"\n')

md = f"""---
id: {SLUG}
name: "Roman commissioning: per-pixel flat-field gain residuals in program 1061 - measurement and limits"
short_description: "Per-pixel flat-gain residuals in program 1061 masked-sky stacks: pointing-split measurement and limits"
claim: "{claim}"
claim_type: measurement
status: candidate
kind: per-pixel-flat-gain-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{SLUG}/fig_census.png
    label: "A: reproducible per-pixel amplitude A_repro vs per-group noise floor by filter; B: pointing-split r vs independence scale"
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{SLUG}/fig_census.png
  figure_caption: "(A) H8 per-pixel reproducible amplitude A_repro (sqrt of pointing-split covariance) against the per-group shift/sigma floor, coloured by filter, log-log; dashed lines are the frozen gate components. (B) Pointing-split correlation r_split (P01-P05 vs P06-P09, single night; no epoch test exists for 1061) against the 5/sqrt(N) independence scale (x). Per-group values in tables.txt."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
""" + "".join(f'- "{i}"\n' for i in identifiers) + f"""summary_rows:
{summary_txt}
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1061; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1061 (five filters, single night)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "A_repro per measurable group (fractional x1e-3), 8-px high-pass pointing-split covariance amplitude in program 1061"
  plot:
    mode: points
    x_label: "measurable group index (sorted by filter then detector)"
    y_label: "A_repro (fractional x1e-3)"
    series:
    - label: "A_repro (x1e-3)"
      color: "#2471a3"
      points:
        {pts_txt}
reproduce:
  command: "sh code/muse_1061flatpix/run_all.sh"
  files:
{files_txt}  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 _cal.asdf range reads and L4 _cat.parquet per detector-exposure (810, in memory only); muse_1061skyflat sample/frames tables and 128-px grids reused read-only as the frozen sample and plane source (pilot refit identical); those tables are rebuilt by the muse_1061skyflat staged scripts from the same public L2 frames"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument-product measurement, no objects or positions claimed); novelty checked against the wave-39 flatpix siblings (LMC/Kepler/bulge, disjoint fields), muse_1061skyflat and muse_1061gain in this field, and the project tree 2026-12-14"
reported_to: "not yet"
---

## Evidence

The observable frozen in RULES.md (2026-12-14T16:17Z, before any
per-pixel gain statistic; mechanics pilot only) is the native-resolution
per-pixel flat residual in the detector frame for program 1061: each of
the 810 detector-exposures in the frozen muse_1061skyflat sample (45
exposures, 5 filters, 9 pointings, single night 2026-10-26/27 UTC) is
source-masked (catalogue bboxes +2 px; bright variant mag<19 bboxes
+8 px, same plane), twice 5-sigma clipped, and normalised by its stored
block plane. Per (filter,detector) the 9 pointings are stacked at
4088x4088; early (P01-P05) and late (P06-P09) half-means are compared on
their 8-px high-pass (H8) maps, which removes every scale at or above
8 px by construction — in particular the 128-px arcminute-scale pattern
of muse_1061skyflat (0 of 56 reproducible; quoted, not re-measured) and
any segment-scale structure (muse_1061gain, 0 of 82; quoted). The
gated amplitude is the split-half covariance A_repro; operative floors
are 3 circular shifts of the late half and the independence sigma, plus
20 pixel permutations of the correlation null. A bright-mask variant
(same plane, stricter mask, same per-half count rules — deliberately
not the all-9-pointings intersection that collapsed the skyflat/gain
dilation gates) must retain at least half the amplitude with
full-map correlation at least 0.5.

SINGLE-NIGHT LIMIT (stated plainly, repeated in the claim): 1061 imaging
exists on one night only (roll span 0.182 deg). Epoch-split
reproducibility is impossible for this program in this release.
Reproducibility here is across-pointing within the night at fixed roll,
separated by 205-arcsec steps (~1878 px); a night-long detector-frame
drift common to all pointings cannot be separated from a static flat
residual in this sample.

Result at the frozen gates: {n_pass} of {n_meas} measurable groups pass
({pass_names}). Gate singles among measurable groups: covariance/
amplitude gate {gate_counts['gate1']}, band-breadth gate
{gate_counts['gate2']}, correlation gate {gate_counts['gate3']},
bright-variant gate {gate_counts['gate4']}. Median A_repro
{fm(med('A_repro'))} fractional against median floor {fm(med('floor_amp'))}
and median maximum shift amplitude {fm(med('max_A_sh'))}; median full-map
H8 RMS A_pix {fm(med('A_pix'))}; median pointing-split r
{med('r_split'):.4f} against median permutation p95 {med('r_perm_p95'):.4f}.
Per-group amplitudes, floors, correlations (r_xdet median
{med('r_xdet'):.3f}, r_xfilt median {med('r_xfilt'):.3f}, r_rot median
{med('r_rot'):.3f}) and gate outcomes for all 90 groups are in
tables.txt. The per-group floor (sqrt of max(shift-median covariance,
sigma_cov)) is the sensitivity statement: no reproducible per-pixel
pattern above max(1e-3, twice the per-group shift amplitude) passes in
groups failing gate 1, and smaller shared variance is reported as a
limit at that floor, not as a pattern.

Planted recovery (frozen, identical path): a white per-pixel pattern of
RMS exactly 0.01 multiplied into every frame of {pl.filt} {pl.det}
before masking/clipping/normalisation is recovered in the differential
full-mean map at corr {pl.corr_raw:.3f} with RMS ratio {pl.ratio:.3f}
(H8: corr {pl.corr_H8:.3f}, ratio {pl.ratio_H8:.3f}) — {planted_verdict}
against the frozen corr>=0.9, ratio in [0.5,2] rule; the P=0 null plant
is identically zero by construction, so the operative nulls are the
shift and permutation controls above. Median-stack verification (frozen
corr>=0.5 against the mean full map, same path, per-pixel median over
usable frames) passes for {pc_pass} of {len(pc)} gate passers
({verified_names}); any failing passer is excluded from the verified
count in the tables.

The estimator measures masked-sky pixel values x pixel sensitivity plus
additive dark/defect terms with each frame plane removed; it does not
separate multiplicative gain from additive structure, and extreme
defective pixels are clipped out of the RMS by the 5-sigma clip (the
static-defect census observable of muse_1061hotpixels, not this one).
No cause (reference flat error, amplifier, crosstalk, drift) is
attributed beyond the named controls, and no astrophysical source is
claimed.

## UNKNOWN-OBJECTS verdicts

None. This is a non-positional instrument-product measurement; no
object, position or candidate source is claimed, and no cone search
applies.

## Not checked

- Cross-epoch / cross-night reproducibility: IMPOSSIBLE for program
  1061 in this release (single imaging night); pointing-split only.
- Direct preceding-exposure latent pairing: NOT RUN (multi-pointing
  aggregate; bounded by mask, clip, bright variant and the
  across-pointing split). Satellite trails not explicitly masked
  (stated limitation; single-frame pixels dilute rather than create
  split covariance).
- Absolute QE flat: NOT MEASURED (L2 _cal products are already
  pipeline flat-corrected; the separable reference flat is not in the
  public files used here). Multiplicative-vs-additive separation: NOT
  DONE (see above).
- NED/SIMBAD/Gaia/TNS/VSX/ALeRCE: NOT RUN — not applicable (no
  objects/positions claimed).
- Live (online) Skydex validator and any pull request: coordinator /
  gate agent only (this draft ran the offline validator in a scratch
  copy, exit 0; see HANDOFF).
"""

dest = os.path.join("skydex/muse_1061flatpix", SLUG)
os.makedirs(os.path.join(dest, "assets"), exist_ok=True)
with open(os.path.join(dest, SLUG + ".md"), "w") as fh:
    fh.write(md)
for fn in ["fig_census.png", "fig_amp.png", "fig_maps.png"]:
    import shutil
    shutil.copyfile(os.path.join(OUT, fn), os.path.join(dest, "assets", fn))

def dump(name, path, cols=None):
    df = pd.read_csv(path)
    if cols:
        df = df[[c for c in cols if c in df.columns]]
    return df.to_string(index=False)

tables = []
tables.append("### headline.txt\n" + open(f"{OUT}/headline.txt").read())
tables.append("### manifest_report.txt\n" + open(f"{OUT}/manifest_report.txt").read())
tables.append("### planted_report.txt\n" + open(f"{OUT}/planted_report.txt").read())
tables.append("### pixelcheck_report.txt\n" + open(f"{OUT}/pixelcheck_report.txt").read())
tables.append("### groups_final.csv (all 90 groups)\n" + dump("g", f"{OUT}/groups_final.csv"))
tables.append("### planted.csv\n" + dump("p", f"{OUT}/planted.csv"))
tables.append("### pixelcheck.csv\n" + (dump("pc", f"{OUT}/pixelcheck.csv") if len(pc) else "(no passers; empty)"))
with open(os.path.join(dest, "tables.txt"), "w") as fh:
    fh.write("\n".join(tables))
print(f"entry written: {SLUG}.md + tables.txt ({os.path.getsize(os.path.join(dest,'tables.txt'))} B)")
