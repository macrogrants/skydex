"""muse_m13flatpix 07_make_entry: Skydex draft entry + tables.txt.

All numbers read from frozen outputs (verdicts.csv, analyze_report.txt,
planted_report.txt, pixelcheck_report.txt, pilot_report.txt,
manifest_report.txt). No threshold, sample or result values altered here."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_m13flatpix"
SLUG = "roman-commissioning-m13-1055-stare-per-pixel-flat-field-gain-measurement"
OUT = f"skydex/muse_m13flatpix/{SLUG}"
os.makedirs(f"{OUT}/assets", exist_ok=True)

V = pd.read_csv(f"{W}/verdicts.csv", dtype={"det": str})
meas = V[V["measurable"].astype(str).str.lower().isin(("true", "1"))]
pas = V[V["passed"].astype(str).str.lower().isin(("true", "1"))]
pixc = pd.read_csv(f"{W}/pixelcheck.csv", dtype={"det": str}) if os.path.exists(f"{W}/pixelcheck.csv") else pd.DataFrame()
n_pix_pass = int(pixc["passed"].astype(str).str.lower().isin(("true", "1")).sum()) if len(pixc) else 0
planted = open(f"{W}/planted_report.txt").read().strip()
pix = open(f"{W}/pixelcheck_report.txt").read().strip()
pilot = open(f"{W}/pilot_report.txt").read().strip()
manifest = open(f"{W}/manifest_report.txt").read().strip()
analyze = open(f"{W}/analyze_report.txt").read().strip()


def fmt(x, nd=3):
    try:
        x = float(x)
    except Exception:
        return "n/a"
    return f"{x:.{nd}f}" if np.isfinite(x) else "n/a"


def det_str(r):
    return (f"{r['det']} covRMS_hp {fmt(float(r['covRMS_hp_1e3']),2)}e-3 vs max-null floor "
            f"{fmt(float(r['shmaxRMS_1e3']),2)}e-3, r_epoch {fmt(r['r_epoch'],3)}, "
            f"r_xdet {fmt(r['r_xdet'],3)}, r_nov diagnostic {fmt(r['r_nov'],3)}")


pass_list = "; ".join(det_str(r) for _, r in pas.iterrows())
med_cov = meas["covRMS_hp_1e3"].median() if len(meas) else np.nan
med_sh = meas["shmaxRMS_1e3"].median() if len(meas) else np.nan
med_r = meas["r_epoch"].median() if len(meas) else np.nan
med_rnov = meas["r_nov"].median() if len(meas) else np.nan

if len(pas):
    result = (f"{len(pas)} of {len(meas)} measurable detectors pass all frozen gates ({pass_list}). "
              f"Median-stack verification passes {n_pix_pass} of {len(pas)} gate passers. "
              + ("At least 5 of 18 detectors pass, so the ensemble majority claim applies: a reproducible "
                 "per-pixel flat is measured in F146 for the M13 stare. " if len(pas) >= 5 else
                 "Fewer than 5 of 18 detectors pass, so no ensemble majority claim is made; per-detector "
                 "verdicts stand alone. "))
else:
    near = meas[(meas["gate1"].astype(str).str.lower().isin(("true", "1"))) & (meas["gate2"].astype(str).str.lower().isin(("true", "1")))]
    near_str = "; ".join(f"{r['det']} (gates 1-2 pass; gate3 bright={r['gate3']}, gate4 core={r['gate4']})" for _, r in near.iterrows()) or "none"
    result = (f"0 of {len(meas)} measurable detectors passes all frozen gates; every detector is reported as a "
              f"measured amplitude with its per-detector null floor (a quantified limit at the stated "
              f"sensitivity). Detectors passing gates 1+2 but failing a later gate: {near_str}. ")

claim = (
    "Per-pixel flat-field gain residuals are measured in the Roman commissioning M13 stare "
    "(program 1055), F146 only, in a sample frozen on 2026-12-14 before any per-pixel statistic: "
    "the 12-exposure NONE-dither stare sample built by the M13 sky-flat measurement (4 exposures per "
    "date on 2026-10-02, 2026-11-04 and 2026-11-05; roll_ref 239.00 deg in October vs 206.21 deg in "
    "November, a 32.8-degree roll change), all 18 detectors, 216 detector-exposures. Per "
    "detector-exposure the scalar level and plane are removed from catalogue-masked L2 sky pixels "
    "(crowded-core Amendment A1 mask adopted verbatim from the M13 sky-flat search: bbox+1 px for all "
    "sources plus 1.0-arcsec discs for AB<19; bright variant bbox+6 px for AB<19 plus 2.0-arcsec "
    "discs), planes refitted from the stored sky-flat block grids. The gated observable is the "
    "128-px-block-median HIGH-PASS (pixel-to-pixel, sub-128-px) component of the per-pixel mean maps "
    "(epoch A October vs epoch B November pooled), tested by split-half covariance against shift and "
    "shuffle nulls, an independence floor, a bright-dilation variant and a core-exclusion sensitivity "
    "(blocks within the stored Core grids, 1.5 arcmin of the M13 centre; the centre is on wfi02 in "
    "October and wfi14 in November). RESULT: " + result +
    f"Median covRMS_hp is {fmt(med_cov,2)}e-3 against a median max-null floor of {fmt(med_sh,2)}e-3; "
    f"median r_epoch is {fmt(med_r,3)}; median within-November same-roll diagnostic r_nov (not gated) is "
    f"{fmt(med_rnov,3)}. Planted white per-pixel pattern (RMS 0.01) recovery and median-stack "
    f"verification are reported in the summary rows and tables. A passing detector is a CANDIDATE "
    f"residual per-pixel flat systematic in the L2 cal products only; no astrophysical source is "
    f"claimed and the sky-pixel estimator does not separate multiplicative gain from additive "
    f"dark/defect terms, so no physical cause is attributed. Scoped by construction against the "
    f"M13 large-scale sky-flat measurement (128-px block patterns; scales at and above 128 px are "
    f"removed here) and against the M13 segment-step, hot-pixel, read-noise, persistence, cosmic-ray, "
    f"crosstalk and nonlinearity measurements (different observables), and against the wave-39 "
    f"per-pixel flat siblings in disjoint fields (Kepler tile 1087, bulge 1054, LMC 1018+1006)."
)
short = "M13 1055 F146 stare per-pixel flat-gain reproducibility per detector vs shift/shuffle nulls"
assert len(short) <= 120, len(short)

if len(pas):
    identifiers = [f"Roman WFI 1055 F146 {r['det']} per-pixel flat residual" for _, r in pas.iterrows()]
else:
    identifiers = ["Roman commissioning M13 1055 stare F146 per-pixel flat-field gain measurement (18 detectors)"]


def q(s):
    return '"' + str(s).replace('"', "'") + '"'


ids_yaml = "\n".join(f"- {q(x)}" for x in identifiers)
rows_yaml = []


def srow(label, value, dim):
    rows_yaml.append(f"- label: {q(label)}\n  value: {q(value)}\n  dim: {q(dim)}")


planted_line = next((ln for ln in planted.splitlines() if ln.startswith("corr(D")), planted)
pix_line = pix.splitlines()[-1] if pix else "see tables.txt"
srow("Sample measured", f"{len(meas)} of 18 detectors measurable (F146); 216 scheduled det-exposures",
     "12 frozen exposures (4 per date x 3 dates, NONE dither), epoch A Oct-02 vs epoch B Nov-04/05 pooled")
srow("Detectors passing ALL frozen gates", f"{len(pas)} of {len(meas)} measurable",
     "covariance vs max shift/shuffle floor and independence floor, bright dilation, core exclusion (RULES.md)")
srow("Median reproducible amplitude covRMS_hp", f"{fmt(med_cov,2)} x1e-3 fractional",
     f"median max-null amplitude {fmt(med_sh,2)} x1e-3; materiality floor 1e-3 frozen")
srow("Median split-half correlation r_epoch", fmt(med_r, 3),
     "H128 epoch-A vs epoch-B per-pixel maps; frozen gate at least 0.01 at the pixel scale")
srow("Within-November diagnostic r_nov median", fmt(med_rnov, 3),
     "Nov-04 vs Nov-05 same-roll split, descriptive sky-leakage scale, not gated")
srow("Core-exclusion sensitivity", "per-detector covRMS_core/covRMS and r_core in tables.txt; gate 4 ratio at least 0.5",
     "stored Core blocks (1.5 arcmin of M13 centre) excluded; bites only on wfi02 (Oct) and wfi14 (Nov)")
srow("Bright-dilation sensitivity", "per-detector covRMS_b/covRMS and r_brightcorr in tables.txt; gate 3 ratio at least 0.5 and corr at least 0.5",
     "A1 bright mask (AB<19 bbox+6 px, 2.0-arcsec discs) bounds crowded-core wing leakage")
srow("Planted recovery", planted_line,
     "white per-pixel N(0,0.01) pattern into every frame of the target detector; null plant reported in tables.txt")
srow("Pixel-level verification", pix_line,
     "per-pixel median stack (at least 8 of 12 frames), H128, corr at least 0.5 vs mean stack, for gate passers")
srow("Pilot (crowded-frame determinism)", "see tables.txt",
     "wfi02 Oct core frame twice identical, plane refit exact, bbox diff-array equals stamp union")

code = "findings/code/" + SLUG
assets = "findings/assets/" + SLUG


def frep(path, label):
    assert ": " not in label
    return f"    - path: {path}\n      label: {label}"


files_yaml = "\n".join([
    frep(f"{code}/RULES.md", "Frozen rules dated 2026-12-14 before any per-pixel statistic"),
    frep(f"{code}/run_all.sh", "Commands in order (load-gated, 1 worker)"),
    frep(f"{code}/run_gated.sh", "Load-gated launcher (waits while 1-min load at least 40, never starts at 48 or above, nice 19 ionice 3, thread vars 1)"),
    frep(f"{code}/l3io.py", "HTTP range-read helper for public-bucket ASDF arrays (copied from muse_m13skyflat)"),
    frep(f"{code}/flatpix_lib.py", "Per-frame fractional maps, Amendment A1 masks, sigma clipping and H128 operator"),
    frep(f"{code}/00_pilot.py", "Mechanics pilot on wfi02 and wfi18 (determinism, plane identity, bbox union equivalence)"),
    frep(f"{code}/01_manifest.py", "Frozen 12-exposure F146 sample verification against muse_m13skyflat products"),
    frep(f"{code}/02_measure.py", "Per-detector epoch stacks, H128 split-half covariance, shift/shuffle nulls, bright and core variants"),
    frep(f"{code}/03_analyze.py", "Frozen gate verdicts and cross-detector correlations"),
    frep(f"{code}/04_planted.py", "White per-pixel planted-pattern recovery on the target detector plus null plant"),
    frep(f"{code}/05_pixelcheck.py", "Median-stack pixel verification of gate passers on fresh L2 reads"),
    frep(f"{code}/06_figs.py", "Census, map and gate-sensitivity figures"),
    frep(f"{code}/07_make_entry.py", "This entry generator"),
    frep(f"{code}/tables.txt", "Concatenated tables (manifest, pilot, sample, analyze, planted, pixelcheck, verdicts, frame rows)"),
    frep(f"{assets}/fig_census.png", "Per-detector reproducible amplitude versus null floor and split-half correlation"),
    frep(f"{assets}/fig_maps.png", "Target-detector epoch-A, epoch-B and full high-pass map centre crops"),
    frep(f"{assets}/fig_gates.png", "Bright and core sensitivity ratios and within-November diagnostic"),
])

pts = []
for _, r in meas.iterrows():
    dnum = int(str(r["det"])[3:])
    yv = float(r["covRMS_hp_1e3"]) if np.isfinite(float(r["covRMS_hp_1e3"])) else 0.0
    ev = float(r["shmaxRMS_1e3"]) if np.isfinite(float(r["shmaxRMS_1e3"])) else 0.0
    pts.append(f"      - [{dnum}, {yv:.3f}, {ev:.3f}]")
points_block = "\n".join(pts) if pts else "      - [0, 0.0, 0.0]"

front = f"""---
id: {SLUG}
name: "Roman commissioning: M13 (1055) F146 stare per-pixel flat-field gain measurement"
short_description: {q(short)}
claim: {q(claim)}
claim_type: measurement
status: candidate
kind: per-pixel-flat-field-gain-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: {assets}/fig_census.png
    label: "A reproducible amplitude versus null floor. B split-half correlation per detector."
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: {assets}/fig_census.png
  figure_caption: "(A) Per-detector epoch split-half covariance amplitude covRMS_hp (H128 high-pass) against twice the largest shift/shuffle control amplitude; dashed line is the 1e-3 materiality floor; stars mark detectors passing all frozen gates. (B) Cross-epoch correlation r_epoch with the frozen 0.01 pixel-scale gate."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
{ids_yaml}
summary_rows:
{chr(10).join(rows_yaml)}
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055 (M13 stare); data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1055
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-detector reproducible per-pixel amplitude covRMS_hp (fractional x1e-3) with max shift/shuffle null floor as error"
  plot:
    mode: points
    x_label: "detector number"
    y_label: "covRMS_hp (fractional x1e-3)"
    series:
    - label: "1055 F146 epoch-A vs epoch-B covRMS_hp"
      color: "#2471a3"
      points:
{points_block}
reproduce:
  command: "sh code/muse_m13flatpix/run_all.sh"
  files:
{files_yaml}
  repo: "https://github.com/macrogrants/skydex"
  data_inputs: "Roman public bucket L2 cal ASDF range reads and L4 catalogues in memory; per-frame planes, Core grids and the frozen 12-exposure F146 sample reused read-only from work/muse_m13skyflat (rebuilt by code/muse_m13skyflat/run_all.sh)"
known_check:
  date: "2026-12-14"
  sources:
    - "Skydex index"
  result: "Not applicable (instrument measurement, no objects or positions claimed); novelty checked against the Skydex findings index (1009 findings, no per-pixel flat entry) and the M13 sky-flat, segment-step and hot-pixel entries on 2026-12-14"
reported_to: "not yet"
---
"""

verdict_lines = []
if len(pas):
    verdict_lines.append(f"REPRODUCIBLE-PER-PIXEL-FLAT detectors ({len(pas)} of {len(meas)} measurable):")
    for _, r in pas.iterrows():
        verdict_lines.append("- " + det_str(r) + f" (flags {r['flags'] if str(r['flags']) != 'nan' else 'none'})")
else:
    verdict_lines.append(f"No detector passes all frozen gates. Every measurable detector is tabulated in tables.txt "
                         f"with covRMS_hp, its shift/shuffle floor, sigma_cov, r_epoch, bright and core ratios, "
                         f"r_xdet, r_rot and the within-November diagnostic; non-passing detectors are measured "
                         f"amplitudes/limits at those stated floors.")

body = f"""
## Evidence
Rules were frozen on 2026-12-14 in RULES.md before any per-pixel statistic
for this search was computed. Method sources read first: the wave-39
per-pixel flat siblings (Kepler tile 1087, bulge 1054, LMC 1018+1006: the
128-px high-pass dedup boundary, the shift/shuffle null set, covariance
gates with an independence floor, bright dilation, planted white patterns
and median-stack verification) and the M13 large-scale sky-flat search
(same stare exposures, 128-px block medians: its Amendment A1 crowded-core
mask, sample, planes and Core grids are reused read-only here). Dedup:
the gated observable is the sub-128-px pixel-to-pixel component only;
the M13 segment-step entry measures 128-column amplifier steps, the
hot-pixel entry counts extreme defective pixels (clipped out here), and
the read-noise entry measures noise scatter -- none is a per-pixel gain
covariance. The pilot (crowded wfi02 October frame) requires identical
repeated frames, an exact plane refit against the sky-flat grids, and an
exact difference-array vs stamp bbox union; details in tables.txt.

## Measured
Sample: the frozen muse_m13skyflat F146 sample (12 exposures, 4 per date;
epoch A 2026-10-02 roll 239.00 deg, epoch B 2026-11-04/05 pooled roll
206.21 deg), 18 detectors. Estimator: Amendment A1 catalogue mask,
per-frame plane from the stored block grids, two 5-sigma clips on the
fractional residual, epoch half-means (valid at 3 of 4 and 6 of 8 frames),
128-px block-median high-pass, split-half covariance. Headline numbers
are in the summary rows; every detector is tabulated in tables.txt
(verdicts) with covRMS_hp, max-null floor, sigma_cov, r_epoch, bright and
core ratios, raw all-scale covariance (descriptive, connects to the
large-scale sky-flat result and gates nothing), r_xdet, r_rot, r_nov and
row/column profile RMS. UNKNOWN-OBJECTS: none -- no object is claimed;
this is an instrument measurement.

""" + "\n".join(verdict_lines) + f"""

## Controls
Shift (3 circular rolls) and permutation (2) nulls on the epoch-B
high-pass map set the operative amplitude floor per detector; the
independence floor sigma_cov = sqrt(var_A var_B / N) is gated separately.
The bright-dilation variant re-runs the estimator under the stricter A1
bright mask and bounds crowded-core wing leakage (gate 3). Core exclusion
(gate 4) drops every pixel in a stored Core block (within 1.5 arcmin of
the M13 centre in any of the detector's 12 frames). The within-November
split (same roll both dates, r_nov) is reported as a sky-fixed leakage
diagnostic and gates nothing: sky structure repeats there by construction,
so r_nov at or above r_epoch with no cross-epoch signal would indicate
sky leakage rather than a detector flat. Planted recovery (white
0.01-RMS per-pixel pattern in every frame of the target detector,
corr and RMS ratio in tables.txt) and median-stack verification of
passers complete the controls.

## Confidence
Measured quantities are the tabulated covariances, correlations and gate
outcomes. A pass means the same detector pixels sit high/low, fractionally,
in both roll epochs after high-pass filtering, above the shift/shuffle and
independence floors and under both crowded-field sensitivities. It does not
identify the physical cause: the sky-pixel estimator measures
(sky x pixel sensitivity + additive dark/defect terms, plane and block
medians removed), so multiplicative gain and additive structure are not
separated, and that limit accompanies every passing amplitude. Non-passing
detectors are quantified limits at their stated floors (per detector:
twice the max-null amplitude, ten sigma_cov in variance, 1e-3 RMS),
not evidence of a perfect flat.

## Left out
Not checked: a direct preceding-exposure latent (persistence) pixel pairing
(the claimed quantity is a 12-exposure cross-epoch aggregate bounded by
DQ masking, sigma clipping, the bright variant and the cross-roll split;
that observable is measured for F146 by the separate M13 persistence
entry); satellite-trail masking (none applied; single-frame trails dilute
rather than create cross-epoch covariance); filters other than F146 (scope
limit; their large-scale behaviour is the M13 sky-flat entry);
sky-frame rotated stacking (detector-frame repetition across the roll
change is the test); L3 coadds; known-object archive checks (no objects
or positions are claimed). Figures were viewed by the agent after
generation.
"""
open(f"{OUT}/{SLUG}.md", "w").write(front + body)

parts = []
for name, path in [
    ("manifest_report.txt", f"{W}/manifest_report.txt"),
    ("pilot_report.txt", f"{W}/pilot_report.txt"),
    ("sample12.csv", f"{W}/sample12.csv"),
    ("analyze_report.txt", f"{W}/analyze_report.txt"),
    ("planted_report.txt", f"{W}/planted_report.txt"),
    ("pixelcheck_report.txt", f"{W}/pixelcheck_report.txt"),
    ("verdicts.csv", f"{W}/verdicts.csv"),
    ("frame_rows.csv", f"{W}/frame_rows.csv"),
]:
    parts.append(f"### {name}\n" + open(path).read().rstrip() + "\n")
open(f"{OUT}/tables.txt", "w").write("\n".join(parts))
import shutil
for fn_ in ("fig_census.png", "fig_maps.png", "fig_gates.png"):
    src = f"{W}/{fn_}"; dst = f"{OUT}/assets/{fn_}"
    if os.path.exists(src):
        shutil.copy(src, dst)
print(f"entry written: {SLUG}; passers={len(pas)} measurable={len(meas)} pixverified={n_pix_pass}")
print("short_description chars:", len(short))
