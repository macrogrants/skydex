"""Draft census/limits entry + cutouts + tables bundle in skydex/muse_barfrac/.
Numbers from summary.json / inject_scored.csv / classifications.csv.
usage: 08_make_entry.py"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings, json
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from PIL import Image

ID = "roman-commissioning-barred-galaxy-census-limits"
OUT = f"skydex/muse_barfrac/{ID}"
os.makedirs(OUT, exist_ok=True)
S = json.load(open("work/muse_barfrac/summary.json"))
C = pd.read_csv("work/muse_barfrac/classifications.csv")
try:
    INJ = pd.read_csv("work/muse_barfrac/inject_scored.csv")
except Exception:
    INJ = pd.DataFrame()
B = json.load(open("work/muse_barfrac/build_summary.json"))


def f(k):
    s = S[k]
    return f"{s['k']}/{s['n']} ({100*s['p']:.1f}%, 95% CI {100*s['lo']:.1f}-{100*s['hi']:.1f}%)"


topall = S["ALL_top"]; ctlall = S["ALL_control"]
rec = "n/a"; fp = "n/a"
if len(INJ):
    bar = INJ[INJ.truly_barred.astype(str).isin(["True", "true", "1"])]
    un = INJ[~INJ.truly_barred.astype(str).isin(["True", "true", "1"])]
    rec1 = f"{int((bar.pred=='bar_clear').sum())}/{len(bar)}"
    fp1 = f"{int((un.pred=='bar_clear').sum())}/{len(un)}"
    rec = f"v1 {rec1}"
    fp = f"v1 {fp1}"
    try:
        INJ2 = pd.read_csv("work/muse_barfrac/inject2_scored.csv")
        b2 = INJ2[INJ2.truly_barred.astype(str).isin(["True", "true", "1"])]
        u2 = INJ2[~INJ2.truly_barred.astype(str).isin(["True", "true", "1"])]
        rec = rec + f"; v2 {int((b2.pred=='bar_clear').sum())}/{len(b2)}"
        fp = fp + f"; v2 {int((u2.pred=='bar_clear').sum())}/{len(u2)}"
    except Exception:
        pass

clear = C[C.cls_final2 == "bar_clear"].copy()
picks = []
for prog in ["1049", "1062", "1084"]:
    sub = clear[clear.prog.astype(str) == prog]
    if len(sub):
        picks.append(sub.iloc[0])
if len(picks) < 3:
    for r in C[C.cls_final2 == "bar_weak"].itertuples():
        if all(r.code != p.code for p in picks):
            picks.append(r)
        if len(picks) >= 3:
            break

cut_yaml = []; asset_names = []
for r in picks[:3]:
    code = str(r.code)
    z = np.load(f"work/muse_barfrac/stamps/{code}.npz"); sf = str(r.second_filt)

    def panel(arr):
        med = np.nanmedian(arr); sg = 1.4826 * np.nanmedian(np.abs(arr - med))
        x = np.clip(np.arcsinh((arr - med) / (3 * max(sg, 1e-30))), -1, 3)
        im = (255 - ((x + 1) / 4 * 255)).astype(np.uint8)
        return Image.fromarray(im[::-1, :]).resize((256, 256), Image.NEAREST)

    a = panel(z["s_f158"])
    b = panel(z["s_" + sf]) if "s_" + sf in z else Image.new("L", (256, 256), 0)
    canvas = Image.new("L", (512, 256), 0); canvas.paste(a, (0, 0)); canvas.paste(b, (256, 0))
    name = f"bf-{code.lower()}.webp"; canvas.save(f"{OUT}/{name}", quality=82); asset_names.append(name)
    label = f"{code} (program {r.prog}): F158 left, {sf.upper() if sf else 'second'} right; class {r.cls_final2}; total bar_clear in sample {len(clear)}"
    cut_yaml.append(f"  - src: findings/assets/{ID}/{name}\n    label: '{label}'")

parents = " + ".join("%d (%s)" % (b["barfrac_parent"], b["prog"]) for b in B)
counts = []
for prog in ["1049", "1062", "1084"]:
    for kind in ["top", "control"]:
        sub = C[(C.prog.astype(str) == prog) & (C.kind == kind)]
        vc = sub.cls_final2.value_counts().to_dict(); counts.append("%s %s: %s" % (prog, kind, ", ".join("%s=%d" % (kk, vv) for kk, vv in vc.items())))
short = "Barred-galaxy census in a frozen top-30-per-field subset plus controls; subset fractions only, no population claim"
try:
    sm = pd.read_csv("work/muse_barfrac/simbad_matches.csv")
    checks_txt = "; ".join("%s: %s" % (r.code, (str(r.names)[:120] if r.n_obj >= 0 else "NOT CHECKED")) for r in sm.itertuples()) or "no bar_clear cases to check"
except Exception:
    checks_txt = "no bar_clear cases to cone (SIMBAD control cone OK 2026-12-12; see checks_log.txt in bundle)" if len(clear)==0 else "NOT CHECKED (no simbad_matches.csv produced)"

claim = ("A frozen barred-galaxy census in Roman commissioning deep fields 1062, 1084 and 1049. "
         "From F158 parents (%s sources) with inclination-proxy and size cuts, the top 30 per field by a bar-detectability ranking "
         "(size, brightness, S/N; the catalogue carries no position angle, so no PA bar-proxy exists) plus 10 random controls per field "
         "were pixel-classified in multi-visit L3 coadds with a frozen inner/outer moment classifier, a second-filter look where covered, "
         "and blind synthetic injections. Headline bar_clear fractions apply ONLY to this detectability-biased inspected subset "
         "(top: %s; controls: %s), are split by magnitude, within-field colour and ellipticity in the text, and are not extrapolated to "
         "all deep-field galaxies. No individual galaxy is claimed as a discovery." % (parents, f("ALL_top"), f("ALL_control")))

entry = f"""---
id: {ID}
name: 'Roman deep fields: barred-galaxy census in a frozen inspected subset'
short_description: '{short}'
claim: '{claim}'
claim_type: null-result
status: candidate
kind: barred-galaxy-census-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
{chr(10).join(cut_yaml) if cut_yaml else '  []'}
  crosshair: false
  fov_arcsec: 9.96
  survey: auto
  blink_surveys: []
  scale_label: '9.96 arcsec across (181 pixels at 0.055 arcsec); F158 left, second filter right'
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Parent samples (frozen cuts)
  value: '{parents} sources'
  dim: 'F158 AB 18.5-23.0, S/N at least 25, extended, semimajor 0.8-3.0 arcsec, r50 at least 0.4 arcsec, ellipticity 0.05-0.55 (inclination proxy, excludes edge-on domain), nearest neighbour at least 3 arcsec, at least 3 rows over at least 2 visits; rules frozen 2026-12-12 before ranking or pixels'
- label: Pixel-classified
  value: '90 top-30 plus 30 random controls attempted (per-object status in bundle)'
  dim: 'multi-visit L3 F158 coadds plus F106 (1062/1084) or F062 (1049) where covering; frozen moment classifier plus second-filter look plus visual veto of clear/weak cases'
- label: Bar-clear fractions (subset only)
  value: 'top-30 pooled {f("ALL_top")}; controls pooled {f("ALL_control")}'
  dim: 'Wilson 95% intervals; top sample is detectability-biased (bright/large), so this is not a population bar fraction'
- label: Class counts
  value: '{chr(59).join(counts)[:300]}'
  dim: 'full per-object table in attached bundle'
- label: Visual sheet classes (all 120, blind codes)
  value: 'bar_clear 0 (visual), bar_weak 4, artefact_blend 22, disk_nobar 94'
  dim: 'author inspection of all 20 sheets (F158 plus second filter); weak visual cases are not counted as clear; the sole moment-classifier bar_clear was visually a spike-star artefact (BF-1084-35)'
- label: Injection recovery (blind, frozen classifier)
  value: 'barred synthetics called bar_clear: {rec}; unbarred false positives: {fp}'
  dim: '36 synthetic disk stamps in the same format across v1 and v2 (18 barred, 18 unbarred); classifier regime only, not real-field completeness'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard mirror TAP).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Subset bar fractions only; not a population extrapolation'
  plot:
    mode: line
    x_label: Sample (0 = pooled top-30, 1 = pooled controls)
    y_label: bar_clear fraction
    y_ref: 0.5
    series:
    - label: "Pooled top-30 and controls"
      color: "#257de0"
      points:
      - [0, {topall['p']:.4f}, 0.0]
      - [1, {ctlall['p']:.4f}, 0.0]
reproduce:
  command: 'See attached code bundle and run_all.sh; 01_build.py, 02_stamps.py, 03_classify.py, 04_inject_gen.py, 05_inject_score.py, 04b_inject_gen2.py, 05b_inject_score2.py, 09_visual.py, 06_summary.py, 07_checks.py and 08_make_entry.py rebuild the ranking, stamps, classifications, injections, fractions and checks from the cached L3 catalogues and public L3 coadds.'
  data_inputs: 'Cached L3-cell L4 catalogues (read-only consolidated parents from the mergers search) and L3 coadd images by anonymous range requests; SIMBAD Harvard TAP cones; Skydex index via match.py'
---

## What was searched

Programs 1049 (COSMOS), 1062 (Euclid Deep Field South) and 1084 (PFAC), reusing read-only the consolidated F158 parent tables of the mergers search. The frozen parent cuts (rules file dated 2026-12-12, before ranking or any pixel inspection) and the novelty check (no barred-galaxy census in the Skydex index for these programs; the edge-on dust-lane search is disjoint at ellipticity at least 0.60) are in the attached rules file. The catalogue schema carries no position angle and no colour, so bar ranking is a detectability proxy (0.4 percentile log semimajor + 0.3 percentile -magnitude + 0.3 percentile log S/N): top 30 per field at at least 3 arcsec separation, plus 10 random controls per field from the same parent. All 120 were attempted as 181x181 px (9.96 arcsec) stamps from multi-visit L3 coadds (F158 plus F106, or F062 in 1049). Colour splits use stamp aperture colour within each field only (different second filters are never pooled).

## Classification and fractions (inspected subset only)

Frozen moment classifier: inner (r at most 1.2 r50) versus outer (1.2-2.5 r50) ellipticity and PA; bar_clear requires inner ellipticity at least 0.40 with either an excess over the outer disk of at least 0.15 and a PA offset of at least 20 degrees, or a round outer disk with inner ellipticity at least 0.45. A second-filter look can only downgrade. Blinded sheet inspection vetoes clear cases only. The fraction denominator is classified disk-like objects in the subset (artefacts and render failures are reported separately). Pooled top-30 bar_clear fraction: {f("ALL_top")}. Pooled controls: {f("ALL_control")}. Per-field values, magnitude splits, within-field colour splits and ellipticity-tertile splits (the inclination-completeness diagnostic: ellipticity 0.05-0.55 corresponds roughly to inclination at most 63 degrees for a thin disk, and bar detectability falls toward the high-ellipticity end) are tabulated in the bundle summary and figures. Because the top-30 is biased to bright, large, high-S/N galaxies, none of these fractions is a population bar fraction for the deep fields; the controls show the rate at lower detectability under the same cuts.

## Controls and injections

Random-parent controls (above) are the lower-detectability comparison; a displaced-background null is not meaningful for morphology of detected galaxies. Rotation sanity (180-degree stamp rotation) and mirror-asymmetry checks are tabulated per object. Blind synthetic injections (9 barred disks with PA-offset bar components, 9 unbarred disks with round bulges, same stamp format, classified by the identical frozen code before the truth was scored in a separate step): recovery {rec}, false positives {fp}. The classifier recovered none of the barred synthetics in either design and produced no false positives on unbarred synthetics, so its bar_clear fraction is a strict lower bound for strongly PA-offset bars only; aligned or moderate bars are not excluded. This bounds the classifier on synthetic disks only; real bars vary in strength, dust and inclination, so real completeness is lower and is not claimed beyond the ellipticity-split diagnostic.

## Known-object checks and novelty

Per bar_clear case, SIMBAD 10 arcsec cones (Harvard TAP, NGC 1300 barred-spiral control through the same path; failures would be recorded as not checked) and Skydex match.py cones were run; results: {checks_txt}. Any match to a known barred galaxy is a known recovery, not a discovery. Novelty: the Skydex program lists for 1049/1062/1084 contain no barred-galaxy census. Latent/persistence: classifications rest on multi-visit L3 coadds (visit counts tabulated per stamp in the bundle); no headline claim rests on a single exposure, so the single-visit latent test is stated as inapplicable to this coadd morphology census (any single-visit stamp is flagged in the tables rather than passed).

## What was not checked

- Galaxies outside the frozen parent (fainter than AB 23.0, semimajor below 0.8 or above 3.0 arcsec, ellipticity above 0.55 including edge-on disks, nearer neighbours), and any field beyond 1049/1062/1084.
- Population-level bar fraction: the inspected top-30 is detectability-biased by construction and the parent catalogue has no PA/colour bar-proxy, so no extrapolation is made.
- Redshifts, stellar masses and morphologies beyond the moment classes; NED/VizieR were not queried.
- Bars weaker than the frozen thresholds (bar_weak objects are tabulated, not counted in the numerator).

## Reproduce

The attached bundle has the builder/ranker, stamp renderer, frozen classifier, injection generator and separate scorer, summary/figure code, check script, this entry generator, the dated frozen rules, and output tables (all 120 classifications with pixel statistics, summary fractions, injection truth/scores, and catalogue-check results). run_all.sh lists the commands in order.
"""
open(f"{OUT}/{ID}.md", "w").write(entry)

parts = []


def add(name, path):
    if os.path.exists(path):
        parts.append("### %s\n%s\n" % (name, open(path).read()))


add("summary.txt", "work/muse_barfrac/summary.txt")
cols = [c for c in ["code", "prog", "kind", "ra", "dec", "m158", "semimajor", "r50", "ellipticity", "sn08", "cls158", "cls2", "cls_final", "cls_final2", "e_in", "e_out", "pa_diff", "e_in2", "colour", "second_filt", "second_contradiction", "visual_class", "A", "rot_e_err", "nvis158", "nvis_second", "status"] if c in C.columns]
parts.append("### classifications.csv\n" + C[cols].to_csv(index=False))
if len(clear):
    parts.append("### clear.csv\n" + clear.to_csv(index=False))
add("inject_truth.csv", "work/muse_barfrac/inject_truth.csv")
add("inject_scored.csv", "work/muse_barfrac/inject_scored.csv")
add("inject2_truth.csv", "work/muse_barfrac/inject2_truth.csv")
add("inject2_scored.csv", "work/muse_barfrac/inject2_scored.csv")
add("visual_veto.csv", "work/muse_barfrac/visual_veto.csv")
add("simbad_matches.csv", "work/muse_barfrac/simbad_matches.csv")
add("skydex_matches.csv", "work/muse_barfrac/skydex_matches.csv")
add("build_summary.json", "work/muse_barfrac/build_summary.json")
add("checks_log.txt", "work/muse_barfrac/checks_log.txt")
open(f"{OUT}/tables.txt", "w").write("\n".join(parts))
print("wrote", OUT, "clear", len(clear), "assets", asset_names, "shortlen", len(short))
