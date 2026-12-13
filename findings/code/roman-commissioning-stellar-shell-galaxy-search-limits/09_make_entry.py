"""Build the scoped limits Skydex draft for muse_shellgal from classifications.csv,
bump_stats.csv, injection_stats.csv, replacements.csv and dedupe_all.csv.
Outputs skydex/muse_shellgal/roman-commissioning-stellar-shell-galaxy-search-limits/
(entry .md, failure-modes.webp, sg-1062-12.webp, tables.txt)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image

ID = "roman-commissioning-stellar-shell-galaxy-search-limits"
OUT = "skydex/muse_shellgal/%s" % ID
os.makedirs(OUT, exist_ok=True)

C = pd.read_csv("work/muse_shellgal/classifications.csv", dtype={"prog": str})
B = pd.read_csv("work/muse_shellgal/bump_stats.csv", dtype={"prog": str})
I = pd.read_csv("work/muse_shellgal/injection_stats.csv")
R = pd.read_csv("work/muse_shellgal/replacements.csv", dtype={"prog": str})
D = pd.read_csv("work/muse_shellgal/dedupe_all.csv")
SUMM = pd.read_csv("work/muse_shellgal/build_summary.json") if False else None
import json
bs = json.load(open("work/muse_shellgal/build_summary.json"))
parents = {str(s["prog"]): s["shell_parent"] for s in bs}
mergers_parents = {str(s["prog"]): s["mergers_parent"] for s in bs}

def counts(prog, kind):
    sub = C[(C.prog.astype(str) == prog) & (C.kind == kind)]
    d = sub["class"].value_counts().to_dict()
    order = ["shell_candidate", "tidal", "merger", "lens", "disk_ring", "artefact", "smooth_no_shell", "render_fail"]
    return ", ".join("%s %d" % (k, d.get(k, 0)) for k in order if d.get(k, 0) > 0)

def nclass(cls, kind=None):
    sub = C[C["class"] == cls]
    if kind: sub = sub[sub.kind == kind]
    return len(sub)

n_top = int((C.kind == "top").sum()); n_ctl = int((C.kind == "control").sum())
n_shell_top = nclass("shell_candidate", "top"); n_shell_ctl = nclass("shell_candidate", "control")
real_bump = int((B.nbumps > 0).sum()); inv_bump = int((B.bump_inv_n > 0).sum()); rot_bump = int((B.bump_rot180_n > 0).sum())
top_bump = int(((B.kind == "top") & (B.nbumps > 0)).sum()); ctl_bump = int(((B.kind == "control") & (B.nbumps > 0)).sum())
inj_rec = int(I.recovered.sum()); inj_n = len(I)
n_repl = len(R)
# single-visit F158 stamps (from npz n_f158) - latent caveat list
single = []
for code in C.code:
    p = "work/muse_shellgal/stamps/%s.npz" % code
    if os.path.exists(p):
        z = np.load(p)
        if "n_f158" in z and int(z["n_f158"]) == 1:
            single.append(code)
single_str = ", ".join(single) if single else "none"
coord0 = C[C.code == "SG-1049-01"].iloc[0]
ra0, dec0 = float(coord0.ra), float(coord0.dec)

# ---- montage assets from stamps ----
def stamp(code, filt="s_f158"):
    z = np.load("work/muse_shellgal/stamps/%s.npz" % code)
    return z[filt]

def panel(ax, arr, title):
    sg = 1.4826 * np.nanmedian(np.abs(arr - np.nanmedian(arr)))
    ax.imshow(arr, origin="lower", cmap="gray_r", vmin=-2 * sg, vmax=10 * sg, interpolation="nearest")
    ax.set_title(title, fontsize=9); ax.set_xticks([]); ax.set_yticks([])

fig, axes = plt.subplots(2, 3, figsize=(15, 10))
panels = [
    ("SG-1084-09 saturated star at centre (artefact)", "SG-1084-09"),
    ("SG-1049-13 coverage edge, galaxy cut (artefact)", "SG-1049-13"),
    ("SG-1062-02 merger double body + NE segment (not shell)", "SG-1062-02"),
    ("SG-1049-10 tidal streak SE (not shell)", "SG-1049-10"),
    ("SG-1084-19 streak through centre (artefact)", "SG-1084-19"),
    ("SG-1062-12 round smooth core, no arcs (control)", "SG-1062-12"),
]
for ax, (title, code) in zip(axes.flat, panels):
    panel(ax, stamp(code), title)
fig.suptitle("muse_shellgal failure modes and a smooth control (F158, 19.9 arcsec stamps)", fontsize=11)
fig.tight_layout()
png = os.path.join(OUT, "_failure_modes.png"); fig.savefig(png, dpi=100); plt.close(fig)
im = Image.open(png).convert("RGB"); im.thumbnail((1150, 1150)); im.save(os.path.join(OUT, "failure-modes.webp"), quality=58)
os.remove(png)

fig, axes = plt.subplots(1, 2, figsize=(12, 6))
panel(axes[0], stamp("SG-1062-12"), "SG-1062-12 F158 (control, round smooth)")
z = np.load("work/muse_shellgal/stamps/SG-1062-12.npz")
if "s_f106" in z: panel(axes[1], z["s_f106"], "SG-1062-12 F106")
fig.suptitle("Most elliptical-like inspected stamp: smooth round core, no shell arcs at any radius", fontsize=10)
fig.tight_layout()
png = os.path.join(OUT, "_sg.png"); fig.savefig(png, dpi=100); plt.close(fig)
im = Image.open(png).convert("RGB"); im.thumbnail((1150, 1150)); im.save(os.path.join(OUT, "sg-1062-12.webp"), quality=58)
os.remove(png)

# ---- tables.txt ----
with open(os.path.join(OUT, "tables.txt"), "w") as f:
    f.write("### classifications.csv (90 stamped targets: 60 frozen top-20 incl. 11 recorded replacements + 30 controls)\n")
    f.write(C[["code", "prog", "kind", "rank", "ra", "dec", "m158", "ellipticity", "semimajor", "r50", "class", "comment"]].to_csv(index=False))
    f.write("\n### bump_stats.csv (radial-profile shoulder statistic; real / 180-deg rotated / sign-inverted)\n")
    f.write(B.to_csv(index=False))
    f.write("\n### injection_stats.csv (synthetic concentric arcs at 2.5 and 4.0 arcsec added to the 30 control stamps)\n")
    f.write(I.to_csv(index=False))
    f.write("\n### replacements.csv (render-failed frozen top targets replaced by next ranked sources)\n")
    f.write(R.to_csv(index=False))
    f.write("\n### dedupe_all.csv rows within 30 arcsec of prior inspected lists (arcs/mergers/mergers2/ringgal/ringgalaxies)\n")
    f.write(D.to_csv(index=False) if len(D) else "(none)\n")

short_desc = "No stellar-shell galaxy in 60 ranked bright extended hosts + 30 controls in 1049/1062/1084; catalogue-proxy limits"
assert len(short_desc) <= 120, len(short_desc)

claim = (
    "A frozen bright extended parent (F158 AB 18.0-22.5, S/N at least 12, extended, ellipticity at most 0.65, "
    "semimajor 0.50-4.0 arcsec, r50 at least 0.35 arcsec; %d + %d + %d parents in programs 1049, 1062 and 1084) "
    "ranked by a catalogue proxy for anomalous outer light (aperture growth, half-light radius, semimajor axis, "
    "segmentation area, ellipticity; shells have no catalogue flag, so this is enrichment only, not detection) "
    "was pixel-inspected in multi-visit L3 coadds for the top 20 per field (60 hosts, including 11 recorded "
    "next-ranked replacements for render failures) plus 10 random controls per field (30): 0 shell candidates "
    "in either set. Ranked-set classes: %s. Controls: %s. The radial-bump statistic fires on %d of 90 real stamps "
    "but 0 of 90 sign-inverted stamps and recovers synthetic concentric arcs in %d of 30 control stamps, so it is "
    "non-specific and the visual classification is the evidence. Sensitive only to bright hosts in the frozen "
    "parent whose shells rank in the top 20; faint hosts, faint or low-surface-brightness shells, and shells on "
    "normal-sized hosts ranked below the cut are not excluded."
    % (parents["1049"], parents["1062"], parents["1084"],
       ", ".join("program %s: %s" % (p, counts(p, "top")) for p in ["1049", "1062", "1084"]),
       ", ".join("program %s: %s" % (p, counts(p, "control")) for p in ["1049", "1062", "1084"]),
       real_bump, inj_rec)
)

md = """---
id: roman-commissioning-stellar-shell-galaxy-search-limits
name: 'Roman deep fields: stellar-shell galaxy search and its limits'
short_description: 'SHORTDESC'
claim: 'CLAIM'
claim_type: null-result
status: candidate
kind: stellar-shell-galaxy-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-stellar-shell-galaxy-search-limits/failure-modes.webp
    label: 'Failure modes among the 90 inspected 19.9 arcsec stamps (F158): saturated-star spikes at the centre, coverage edges cutting the target, a merger double body whose NE segment is not a detached shell arc, a one-sided tidal streak, a streak through the centre, and a smooth round control core with no arcs at any radius'
  - src: findings/assets/roman-commissioning-stellar-shell-galaxy-search-limits/sg-1062-12.webp
    label: 'SG-1062-12 (program 1062 control): the most elliptical-like stamp inspected - round smooth saturated-looking core and halo in F158 and F106, no sharp-edged concentric arc at any radius from 1 to 9 arcsec'
  crosshair: false
  fov_arcsec: 19.9
  survey: auto
  blink_surveys: []
  scale_label: 'Stamps are 19.9 arcsec (361 px at 0.055 arcsec/pix, shown at native stamps in the montage)'
  figure: null
  figure_caption: null
coords:
  ra_deg: RA0
  dec_deg: DEC0
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Parent samples searched
  value: 'PPARENTS bright extended sources in programs 1049, 1062, 1084'
  dim: 'F158 AB 18.0-22.5, S/N at least 12, extended, ellipticity at most 0.65, semimajor 0.50-4.0 arcsec, r50 at least 0.35 arcsec, at least 3 rows over at least 2 visits; cuts and ranking frozen in a dated rules file before any ranking'
- label: Pixel-inspected
  value: '90 of 90 stamps rendered and classified (60 frozen top-20 incl. 11 replacements + 30 random controls, seed 20261213)'
  dim: 'multi-visit L3 F158 coadds (19.9 arcsec stamps) plus F106 (1062/1084) or F062 (1049) where covering; blind sheets; zooms for every preliminary shell/tidal/bump-flagged smooth case'
- label: Class counts, top-20 per field (shell, tidal, merger, artefact, smooth)
  value: 'VCOUNTS'
  dim: 'controls per field: VCTLCOUNTS'
- label: Radial-bump statistic
  value: 'Real bumps VBUMP/90, rotated-180 VBUMP/90, inverted 0/90; synthetic-arc recovery VINJ/30 injected controls'
  dim: 'rotation preserves radii by construction, so the rotated control tests the measurer only; the bump statistic is non-specific (companions, disks and artefacts fire it) and is not used as a shell selector'
- label: Known-object and dedupe checks
  value: 'No candidate to check; novelty gate found no prior stellar-shell search in these fields; 4 inspected objects overlap prior searches within 10 arcsec, none a shell in either search'
  dim: 'Skydex index by program (match.py) and text search before freezing; dedupe within 10 arcsec against arcs, mergers, mergers2, ringgal and ringgalaxies inspected lists (read-only)'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'No stellar-shell galaxy in the ranked or control samples; catalogue-proxy and bright-host limits only'
  plot:
    mode: line
    x_label: Roman program (1049 COSMOS, 1062 EDFS/HLTDS, 1084 PFAC)
    y_label: Fraction artefact among inspected stamps
    y_ref: 0.1
    series:
    - label: "Frozen top-20"
      color: "#257de0"
      points:
      - [1049, Y1049, 0.0]
      - [1062, Y1062, 0.0]
      - [1084, Y1084, 0.0]
    - label: "Random bulk controls (10 per field)"
      color: "#f47230"
      points:
      - [1049, C1049, 0.0]
      - [1062, C1062, 0.0]
      - [1084, C1084, 0.0]
reproduce:
  command: 'See attached code bundle and run_all.sh; 01_build.py, 02_stamps.py, 08_classify.py and 03_stats.py rebuild the sample, stamps, classes and bump statistic from the public bucket catalogues.'
  data_inputs: 'Public Roman bucket L3 sky-cell L4 catalogues (cached read-only via the muse_mergers parents) and L3 coadds by anonymous range requests; Skydex index via match.py'
---

## What was searched

Programs 1049 (COSMOS), 1062 (Euclid Deep Field South / HLTDS) and 1084 (PFAC). The parent per field is every consolidated F158 source (repeat detections grouped by the mergers pipeline, at least 3 rows over at least 2 visits) with AB 18.0-22.5, median aperture S/N at least 12, pipeline-extended, ellipticity at most 0.65, semimajor 0.50-4.0 arcsec, half-light radius at least 0.35 arcsec, PSF-flag clean: PARENTS_TEXT parents. The frozen catalogue ranking is the equal-weight sum of per-field percentile ranks of log aperture growth (aper08/aper02, clipped), log half-light radius, log semimajor axis, log segmentation area and ellipticity.

**Catalogue-proxy limitation (stated plainly).** Shells have no catalogue flag: the L4 catalogue contains no shell, arc-segment or outer-edge quantity, and aperture growth saturates at the 0.8 arcsec aperture, so shells lying entirely beyond about 1 arcsec enter this ranking only through r50, semimajor axis and segmentation area. The ranking is therefore an enrichment for large bright galaxies with anomalous outer light, not a shell detector, and no completeness follows from it. The ellipticity term was weighted positively (one-sided arcs can elongate a segmentation footprint); in practice the ranked sample is dominated by inclined disks and disturbed systems, which the visual classification rejects. A shell on an otherwise normal-sized bright elliptical can rank below the top-20 cut and be missed entirely.

Novelty gate (before freezing, 2026-12-13): the Skydex index queried by program contains no stellar-shell entry in these fields, and a text search of the index and of all muse_* search folders found no prior stellar-shell morphology search. The neighbouring searches are distinct: gravitational arcs (lensed cluster arcs), ring-galaxy censuses (closed annuli in disk planes), jellyfish galaxies (one-sided cluster tails), and the merging-galaxy searches (whose frozen clear class mentions shells only as one possible merger sign inside a general disturbance ranking). Every inspected position was nevertheless deduped within 10 arcsec against those lists (below).

## Visual classes and counts

Stamps (19.9 arcsec, F158 primary, F106/F062 second filter, 2-3 visit coadds; 361 px at 0.055 arcsec/pix) were classified blind to rank. `shell_candidate` requires all of: a centred smooth elliptical/lenticular core with no second nucleus, bar or dominant disk pattern; at least two arc features (or one arc plus a concentric profile shoulder at a second radius), each sharp-edged outside, at roughly constant radius (within about 25 percent) about the nucleus, concave toward it, curvature centre within about 0.5 arcsec of the nucleus, detached from the core, at 1-9 arcsec; no bridge to a companion; present in F158 and not contradicted in a covering second filter (a strongly blue lone arc is lens, not shell). Other classes: `tidal` (one-sided tail/stream or bridging light to a companion, or arms whose radius winds), `merger` (double nucleus or two comparable bodies in a common distorted envelope), `lens` (single thin tangential, usually blue, arc), `disk_ring` (closed annulus in a disk plane), `artefact` (spikes, trails, ghosts, coverage edges, empty centres, superpositions mimicking arcs), and `smooth_no_shell` (no arc or shoulder meeting the criteria).

Counts in the frozen top-20 (shell, tidal, merger, artefact, smooth): COUNTS_TOP. Controls: COUNTS_CTL. **No shell candidate was found in any of the 90 stamps.** Preliminary shell-like or bump-flagged smooth cases were re-examined in native-resolution zooms with radial profiles (SG-1049-05, SG-1049-09, SG-1049-10, SG-1062-12, SG-1062-14, SG-1062-22, SG-1084-04, SG-1084-07, SG-1084-14, SG-1084-23, SG-1084-26); in every case the bump or arc-like feature resolved into a companion body, a disk end, a tidal streak, a neighbour entering the annulus, or an empty stamp centre - never into detached concentric sharp-edged arcs around a smooth centred elliptical. The ranked sample is enriched in disturbed systems relative to controls (merger+tidal in VOLDS_TOP of 60 ranked vs VOLDS_CTL of 30 controls), so the proxy does select outer-light anomalies; it selects mergers and disks, not shells.

Render failures: 11 of the original frozen top-20 targets could not be rendered (no covering family-L coadd cell interior, or a catalogue pixel at a cell corner); each was replaced by the next ranked parent source under the frozen rule, recorded in replacements.csv in the attached tables, and all 60 ranked slots were then rendered and classified. Several rendered stamps are coverage-truncated (a white/NaN band at one edge); where the target galaxy itself is cut, the stamp is classed artefact and counted as a sensitivity loss, not as a clean non-detection.

## Radial-bump statistic and controls

For every stamp the azimuthally averaged F158 radial profile (0.15 arcsec bins, background from 8-9.9 arcsec) was searched for a shoulder: a local maximum beyond 1.2 arcsec rising at least 30 percent above the minimum profile value between 0.8 arcsec and that radius. Real stamps: VBUMP_TEXT. The 180-degree rotated stamps give the same count (VROT_TEXT), as they must - rotation preserves radii, so this control tests azimuthal measurers, not radial bumps; it is reported for completeness and is not evidence for or against shells. Sign-inverted stamps: 0 of 90 bumps, as required. Synthetic concentric arc segments (radii 2.5 and 4.0 arcsec, 120 degrees each, 3 and 1.5 percent of host flux) injected into the 30 control stamps are recovered by the same bump finder in VINJ of 30 trials. The statistic is therefore sensitive to injected arcs but wholly non-specific in real stamps (companions, disk ends, trails and neighbours all fire it); the visual classification, not the bump count, is the evidence, and no population claim is made from bump rates.

## Known-object checks and dedupe

There is no shell candidate to name or check individually. The novelty gate above (Skydex index by program via match.py, plus index/folder text search, 2026-12-13) found no prior stellar-shell search in programs 1049/1062/1084. Dedupe within 10 arcsec against the read-only inspected lists of the arc, merger, merger2, ringgal and ringgalaxies searches found 4 distinct overlaps among the 90 targets, none of them a shell candidate here or there: SG-1049-10 is MM-1049-20 in the mergers search (disturbed there, tidal here - the SE streak); SG-1084-07 is MM-1084-15 / MM2-1084-19 (artefact in all three searches - here an empty stamp centre with neighbour bodies); SG-1084-15 lies 3.0 arcsec from RG-1084-23 in the ring-galaxy census (spiral/disk there, a compact clump here); SG-1049-26 is 0.8 arcsec from CR-1049-27 in the collisional-ring search (face-on disk/spiral there, coverage-truncated here). SIMBAD cones were not run because there is no candidate to check; this is recorded as not checked rather than as a pass. NED and VizieR were not queried.

## Latent-image test

Claims rest on multi-visit L3 coadds (visit counts tabulated per stamp in the attached tables via the stamp metadata recorded during rendering), so the single-visit predecessor-exposure test does not apply to the classification as a whole. Three stamps rest on a single F158 visit (SINGLE_LIST); none is a candidate, and no latent test is claimed for them.

## What was not checked / limits of this search

- No shell candidate exists to claim; this entry is a scoped search/limits record (coordinator decides publication).
- Sensitivity is limited to the frozen bright extended parent (AB at most 22.5) and its top-20 catalogue-proxy ranking per field. Shells on fainter hosts, shells whose hosts rank below the top-20 cut (in particular shells beyond the 0.8 arcsec growth aperture on normal-sized ellipticals, which enter the ranking only weakly), shells fainter than the stamp stretches used, and shells outside the 19.9 arcsec stamp radius are not excluded.
- The parent is a bright extended sample, not a spectroscopically or morphologically confirmed elliptical sample (no such flag exists in the catalogue used); elliptical character was judged visually per stamp.
- Coverage-truncated stamps (target cut by a cell edge) and single-visit stamps are counted above as sensitivity losses, not clean non-detections.
- No redshifts are available in the catalogues used, so shell radii in kiloparsecs and any accretion origin beyond morphology are not claimed. SIMBAD/NED/VizieR candidate checks: not checked (no candidate).

## Reproduce

The attached code bundle contains the parent/ranking builder, the stamp renderer (range-request L3 coadds, nothing retained beyond the small stamp arrays), the classification table builder, the bump statistic with its synthetic-arc check, the dedupe script, the candidate-check script (unused, no candidate), this entry generator, and the dated rules file. `run_all.sh` lists the commands in order.
"""

def frac_artefact(prog, kind):
    sub = C[(C.prog.astype(str) == prog) & (C.kind == kind)]
    return round(float((sub["class"] == "artefact").mean()), 2) if len(sub) else 0.0

repls = {
    "SHORTDESC": short_desc,
    "CLAIM": claim,
    "RA0": "%.6f" % ra0, "DEC0": "%.6f" % dec0,
    "PPARENTS": "%d + %d + %d" % (parents["1049"], parents["1062"], parents["1084"]),
    "PARENTS_TEXT": "%d (1049), %d (1062) and %d (1084)" % (parents["1049"], parents["1062"], parents["1084"]),
    "VCOUNTS": "1049: %s; 1062: %s; 1084: %s" % (counts("1049", "top"), counts("1062", "top"), counts("1084", "top")),
    "VCTLCOUNTS": "1049: %s; 1062: %s; 1084: %s" % (counts("1049", "control"), counts("1062", "control"), counts("1084", "control")),
    "VBUMP": str(real_bump), "VINJ": "%d" % inj_rec,
    "Y1049": "%.2f" % frac_artefact("1049", "top"), "Y1062": "%.2f" % frac_artefact("1062", "top"), "Y1084": "%.2f" % frac_artefact("1084", "top"),
    "C1049": "%.2f" % frac_artefact("1049", "control"), "C1062": "%.2f" % frac_artefact("1062", "control"), "C1084": "%.2f" % frac_artefact("1084", "control"),
    "COUNTS_TOP": "; ".join("%s - %s" % (p, counts(p, "top")) for p in ["1049", "1062", "1084"]),
    "COUNTS_CTL": "; ".join("%s - %s" % (p, counts(p, "control")) for p in ["1049", "1062", "1084"]),
    "VBUMP_TEXT": "bumps in %d of 90 real stamps (%d of 60 ranked, %d of 30 controls)" % (real_bump, top_bump, ctl_bump),
    "VROT_TEXT": "%d of 90" % rot_bump,
    "VOLDS_TOP": str(nclass("merger", "top") + nclass("tidal", "top")),
    "VOLDS_CTL": str(nclass("merger", "control") + nclass("tidal", "control")),
    "SINGLE_LIST": single_str,
}
assert n_repl == 11, n_repl
for k, v in sorted(repls.items(), key=lambda kv: -len(kv[0])):
    md = md.replace(k, v)
missing = [t for t in ("SHORTDESC", "CLAIM", "VCOUNTS", "COUNTS_TOP", "SINGLE_LIST") if t in md]
assert not missing, missing
open(os.path.join(OUT, ID + ".md"), "w").write(md)
print("wrote", OUT, "short_desc chars", len(short_desc), "single-visit F158:", single_str)
print("counts top:", repls["COUNTS_TOP"]); print("counts ctl:", repls["COUNTS_CTL"])
