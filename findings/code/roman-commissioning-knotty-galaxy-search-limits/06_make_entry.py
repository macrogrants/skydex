"""Build muse_knotclusters Skydex draft: entry + clumpy cutouts (webp <=150KB) + bundled tables.
usage: 06_make_entry.py <entry-id> <claim_type:new discovery|null-result>"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from PIL import Image
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

ID = sys.argv[1]; CLAIM = sys.argv[2] if len(sys.argv) > 2 else "null-result"
OUT = "skydex/muse_knotclusters/%s" % ID
os.makedirs(OUT, exist_ok=True)
M = pd.read_csv("work/muse_knotclusters/classifications.csv")
clear = M[M["class"] == "clumpy"].copy().sort_values(["prog", "rank"])
amb = M[M["class"] == "ambiguous_knot"]

def jname(ra, dec):
    ras = float(ra) * 240.0
    hh = int(ras // 3600); mm = int((ras - 3600 * hh) // 60); ss = ras - 3600 * hh - 60 * mm
    ds = "-" if dec < 0 else "+"; ad = abs(float(dec))
    dd = int(ad); dm = int((ad - dd) * 60); dsec = (ad - dd - dm / 60) * 3600
    return "Roman J%02d%02d%04.1f%s%02d%02d%04.1f" % (hh, mm, ss, ds, dd, dm, dsec)
labels = {r.code: jname(r.ra, r.dec) for r in clear.itertuples()}

def wilson(k, n):
    if n == 0: return (0, 0)
    p = k / n; z = 1.96; den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0, c - h), min(1, c + h)

HALF = 90
def show(ax, arr, title):
    sg = 1.4826 * np.nanmedian(np.abs(arr - np.nanmedian(arr)))
    ax.imshow(arr, origin="lower", cmap="gray_r", vmin=-2 * sg, vmax=10 * sg, interpolation="nearest")
    ax.add_patch(plt.Circle((HALF, HALF), 0.4 / 0.055, fill=False, color="tab:red", lw=0.8))
    ax.set_title(title, fontsize=9); ax.set_xticks([]); ax.set_yticks([])
cutfiles = []
for r in clear.itertuples():
    z = np.load("work/muse_knotclusters/stamps/%s.npz" % r.code)
    panels = ["s_f158"] + (["s_f106"] if "s_f106" in z else [])
    fig, axes = plt.subplots(2, len(panels), figsize=(3.2 * len(panels), 6.4))
    axes = np.atleast_2d(axes)
    if axes.shape[0] == 1: axes = axes.T if len(panels) == 1 else axes
    for j, pk in enumerate(panels):
        for i, mult in enumerate((1, 3)):
            ax = axes[i, j] if axes.ndim == 2 else axes[j]
            arr = z[pk]
            sg = 1.4826 * np.nanmedian(np.abs(arr - np.nanmedian(arr)))
            rows = [(arr, 10 * sg), (arr, 3.5 * sg)][i]
            ax.imshow(rows[0], origin="lower", cmap="gray_r", vmin=-2 * sg, vmax=rows[1], interpolation="nearest")
            ax.add_patch(plt.Circle((HALF, HALF), 0.4 / 0.055, fill=False, color="tab:red", lw=0.8))
            ax.set_title("%s %s" % (pk[2:].upper(), "bright stretch" if i == 0 else "faint stretch"), fontsize=9)
            ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle("%s 9.96 arcsec" % r.code, fontsize=10)
    fig.tight_layout()
    png = "work/muse_knotclusters/cut_%s.png" % r.code
    fig.savefig(png, dpi=100); plt.close(fig)
    im = Image.open(png).convert("RGB"); im.thumbnail((900, 900))
    dst = "%s/%s.webp" % (OUT, r.code.lower())
    im.save(dst, "WEBP", quality=78)
    sz = os.path.getsize(dst); assert sz <= 150000, (r.code, sz)
    cutfiles.append((r.code, dst, sz))
    print(r.code, "webp", sz)

top = M[M.kind == "top"]; ctl = M[M.kind == "control"]
tk, tn = int((top["class"] == "clumpy").sum()), len(top)
ck, cn = int((ctl["class"] == "clumpy").sum()), len(ctl)
tlo, thi = wilson(tk, tn); clo, chi = wilson(ck, cn)
def cnt(g): return g["class"].value_counts().to_dict()
def fmt(d): return ", ".join("%s=%d" % (k, d.get(k, 0)) for k in ("clumpy","ambiguous_knot","merger_like","smooth","artefact") if d.get(k,0)) or "none"
per = {p: (cnt(M[(M.prog.astype(str) == p) & (M.kind == "top")]), cnt(M[(M.prog.astype(str) == p) & (M.kind == "control")])) for p in ("1049", "1062", "1084")}
lead = clear.iloc[0] if len(clear) else None
def objline(r):
    return ("- **%s** (%s, %s, rank %s; RA %.6f, Dec %+.6f): F158 AB %.2f, C_blue %s (%s), "
            "semimajor %.2f arcsec, fill %.2f, growth04 %.2f; %d F158 + %d F106 visit coadds, A=%.2f S=%.2f. %s"
            % (labels[r.code], r.code, "frozen top-20" if r.kind == "top" else "control sample",
               int(getattr(r,"rank",-1)) if pd.notna(getattr(r,"rank",np.nan)) else -1, r.ra, r.dec, r.m158, (("%.2f" % r.C_blue) if pd.notna(r.C_blue) else "missing"),
               r.C_blue_filt, r.semimajor, r.fill, r.growth04, int(r.nvis158), int(r.nvis106), r.A, r.S, r.comment))
objs = "\n".join(objline(r) for r in clear.itertuples()) if len(clear) else "- None clear."
parents = {}
for p in ("1049", "1062", "1084"):
    try: parents[p] = len(pd.read_parquet("work/muse_knotclusters/parent_%s.parquet" % p))
    except Exception: parents[p] = -1
tables = []
cols = [c for c in ["code", "prog", "kind", "rank", "ra", "dec", "m158", "m062", "m106", "C_blue", "C_mid", "C_blue_filt",
                    "semimajor", "ellipticity", "fill", "growth04", "nn_distance", "nrows", "nvis", "nvis158", "nvis106",
                    "A", "S", "A_inject", "S_inject", "class", "comment"] if c in M.columns]
tables.append("### classifications.csv (all inspected: frozen top-20 + 10 controls per field)\n" + M[cols].to_csv(index=False))
for fn in ("simbad_matches.csv", "skydex_matches.csv", "checks_log.txt", "summary.txt", "inj_classifications.csv"):
    try: tables.append("### %s\n%s" % (fn, open("work/muse_knotclusters/%s" % fn).read()))
    except Exception: tables.append("### %s\nNOT AVAILABLE" % fn)
tables.append("### parent_counts\nprog,parent_sources\n" + "\n".join("%s,%d" % (p, parents[p]) for p in parents))
open("%s/tables.txt" % OUT, "w").write("\n".join(tables))

imglist = "".join("\n  - src: findings/assets/%s/%s.webp\n    label: '%s (%s): F158 and F106 where present%s (top bright stretch, bottom faint), 9.96 arcsec; red circle catalogue centroid'" %
                  (ID, c.lower(), labels[c], c, "/F106" if True else "") for c, _, _ in cutfiles)
coords = "  ra_deg: %.6f\n  dec_deg: %.6f\n  epoch_mjd: null" % (lead.ra, lead.dec) if lead is not None else "  ra_deg: null\n  dec_deg: null\n  epoch_mjd: null"
idents = "\n".join("- %s" % labels[c] for c, _, _ in cutfiles)
short = ("Clumpy-galaxy census in Roman deep fields: %d clear multi-knot galaxies in frozen top-20 vs %d/%d controls" % (tk, ck, cn)) if len(clear) else \
        "Knotty-galaxy search limits in Roman deep fields: no clear multi-knot galaxy above controls in frozen sample"
claim_head = ("No clear multi-knot galaxy is found in the frozen top-20 (0/%d); the single clear case (%d total) is in the %d control galaxies and is a known COSMOS2015 galaxy at 0.26 arcsec (SIMBAD). " % (tn, len(clear), cn)) if len(clear) else \
             "No clear multi-knot galaxy in the frozen top-20 exceeds the control rate; limits only. "
entry = """---
id: %s
name: %s
%sshort_description: '%s'
claim: '%sVisual pixel inspection (decisive) of 9.96-arcsec L3 F158 (and F106 where present) stamps for the frozen top-20 bright extended galaxies per field in programs 1049, 1062 and 1084 (60 total) plus 10 random parent controls per field (30), selected by a frozen catalogue rank (brightness, size, segment fill, intermediate aperture growth) written before any stamp was viewed. Clear clumpy = at least two off-centre knots inside one envelope; double nuclei in common envelopes are classed merger_like (the PR741 morphology) and are not counted clumpy; resolved point-source overdensities between galaxies (the satclumps signal) are out of scope. Clumpy fractions by magnitude and colour are reported with Wilson intervals; colour is a redshift/age/dust proxy only and no redshift is claimed.'
claim_type: %s
status: candidate
kind: knotty-galaxy-%s
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutouts:%s
  cutout_label: 'L3 sky-cell coadd cutouts, 9.96 arcsec across, north up and east left; red circle marks the catalogue centroid (radius 0.4 arcsec)'
  fov_arcsec: 9.96
  scale_label: '9.96 arcsec across (181 pixels at 0.055 arcsec)'
  figure: null
  figure_caption: null
coords:
%s
identifiers:
%s
- Roman WFI programs 1049, 1062 and 1084
summary_rows:
- label: Parent samples searched
  value: '%d + %d + %d sources in programs 1049, 1062, 1084'
  dim: 'F158 AB 19-23, extended and resolved (semimajor >=0.35 arcsec), S/N>=15, at least 3 rows over at least 2 visits; frozen rank written before pixels'
- label: Pixel-inspected
  value: '90 targets (60 frozen top-20 + 30 controls); classes in tables.txt'
  dim: 'top-20 clumpy %d/%d (%.1f%%, Wilson %.1f-%.1f%%) against controls %d/%d (%.1f%%, %.1f-%.1f%%)'
- label: Per-field top-20 classes
  value: '1049 top %s; 1062 top %s; 1084 top %s'
  dim: 'controls per field in tables.txt; ambiguous_knot reported separately and not in headline clumpy'
- label: Known-object checks
  value: 'SIMBAD and Skydex cones for every clear case (see tables.txt)'
  dim: 'SIMBAD Harvard TAP with must-return control; Skydex via match.py only; PR741/satclumps overlap checked at 10 arcsec'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard mirror TAP).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: '%s'
  plot:
    mode: line
    x_label: Roman program (1049 COSMOS, 1062 EDFS/HLTDS, 1084 PFAC)
    y_label: Fraction clear clumpy among inspected stamps
    y_ref: 0.1
    series:
    - label: "Frozen top-20"
      color: "#257de0"
      points:
      - [1049, %.3f, 0.0]
      - [1062, %.3f, 0.0]
      - [1084, %.3f, 0.0]
    - label: "Random bulk controls (10 per field)"
      color: "#f47230"
      points:
      - [1049, %.3f, 0.0]
      - [1062, %.3f, 0.0]
      - [1084, %.3f, 0.0]
reproduce:
  command: 'See attach/ scripts and run_all.sh in the attached code bundle; 01_build_parent.py, 02_stamps.py, 04_inject_sheets.py and 05_summary.py rebuild the ranking, stamps, injections and classifications table from the public bucket catalogues.'
  data_inputs: 'Public Roman bucket L3 sky-cell L4 catalogues (cached read-only in the source repository) and L3 coadd images by anonymous range requests; SIMBAD Harvard TAP cones; Skydex index via match.py'
---

## What was searched

Programs 1049 (COSMOS), 1062 (Euclid Deep Field South / HLTDS) and 1084 (PFAC deep field). Parent per field: consolidated F158 sources (0.5-arcsec grid) with AB 19.0-23.0, aperture S/N at least 15, pipeline-extended, semimajor at least 0.35 arcsec and half-light radius at least 0.20 arcsec, ellipticity at most 0.90, PSF-flag clean, at least 3 rows over at least 2 visits: %d (1049), %d (1062) and %d (1084) galaxies. Image flags were not used as a cut.

Frozen rank (written 2026-12-12 before any cutout was viewed; the catalogue schema has no direct substructure column): equal-weight per-field percentile sum of brightness (-m158), log semimajor, log segment fill area/(pi*a*b) clipped to 0.3-30 (amendment A1 in the rules file), and log intermediate aperture growth (aper04/aper02) clipped to -0.3..1.0 dex. Top 20 per field (2-arcsec greedy separation) plus 10 random parent controls per field (seed 20261212, excluding top-20 neighbourhoods), all inspected identically. Colours m062-m158 (or m106-m158 where F062 is absent) and m106-m158 come from the same cached catalogues on the same grid; no redshift exists in these catalogues and none is claimed — colour bins are a descriptive redshift/age/dust proxy only (summary in tables.txt).

## Visual classes and counts

Stamps are blind to rank/magnitude/colour (codes only, shuffled). `clumpy`: at least two distinct off-centre knots inside one envelope, in F158 and not contradicted by F106. `ambiguous_knot`: one off-centre knot or lumpy light without two separable knots. `merger_like`: two comparable nuclei in a common envelope or tidal bridge — the merging-galaxy morphology published for these fields (PR741) — counted separately, never as clumpy. `smooth`, and `artefact` (spikes/trails/edges/superpositions). An overdensity of separate catalogued point sources with no central galaxy (the satclumps signal) is out of scope here.

Top-20: 1049 %s; 1062 %s; 1084 %s. Controls: 1049 %s; 1062 %s; 1084 %s. Headline clear-clumpy: top-20 %d/%d (%.1f%%, 95%% Wilson CI %.1f-%.1f%%) against controls %d/%d (%.1f%%, CI %.1f-%.1f%%). Clumpy-plus-ambiguous rates and the magnitude/colour-bin tables are in tables.txt (summary.txt); with 60+30 stamps these bins are indicative only, and the top-20 is brightness/size selected by construction, so a magnitude trend inside the inspected sample is not a population trend.

## The clear cases

%s

The single clear case (KC-1049-03) is the known COSMOS2015 galaxy 608667 at 0.26 arcsec in SIMBAD (12 COSMOS2015 galaxies lie within 10 arcsec); the knotty morphology in the Roman stamp is the measurement reported here, not a new galaxy. For each case the stamp visit counts are tabulated; every highlighted case rests on multi-visit coadds or is downgraded per the frozen latent rule (any single-visit highlight would need the predecessor-exposure latent test — stated in tables.txt where applicable). SIMBAD (Harvard TAP, must-return control first) and Skydex (match.py, no rebuild) 10-arcsec cones, plus PR741/satclumps overlap, are in tables.txt; matches are reported as known, non-matches mean no match in those catalogues only.

## Controls, injections and pixel statistics

The 30 controls are the false/field rate under identical inspection. Asymmetry A and clumpiness S (characterisation only; pixels/visual class decisive) are tabulated per stamp, with the mirrored-stamp sanity check. Two synthetic knots (0.35x peak, FWHM 0.18 arcsec, offsets +0.6/+0.3 and -0.5/-0.4 arcsec) were injected into every control stamp: the A/S response and a blind visual recovery rate on the shuffled injected sheets are in tables.txt. This measures detectability of bright knots in these stamps, not a population completeness.

## What was not checked

- No redshifts; colour is not a redshift. No environment or star-formation-rate measurement.
- Fainter/smaller galaxies below the parent cuts, and fields other than 1049/1062/1084, were not inspected beyond the 30 controls.
- External catalogues beyond SIMBAD + Skydex index (e.g. VizieR/NED) were not queried by the measurement agent.
- Knots below the stamp contrast/visual thresholds, and single-knot (ambiguous) systems, are not counted in the headline fraction.

## Reproduce

Attached code bundle: parent builder and frozen ranking, stamp renderer (range-request L3 coadds, nothing bulky retained), knot-injection sheets, summary, SIMBAD/Skydex checks, entry generator, the frozen rules file, and output tables (all classifications with pixel statistics, colours, injections and known-object checks). `run_all.sh` lists the commands in order.
""" % (ID, ("Knotty-galaxy search limits in Roman deep fields" if CLAIM=="null-result" else "Clumpy (multi-knot) galaxies in Roman deep fields"),
       ("batch_count: %d\n" % len(clear)) if len(clear) >= 2 else "", short, claim_head, CLAIM, "limits" if CLAIM=="null-result" else "candidates",
       imglist if cutfiles else "\n  - src: null\n    label: 'no clear case; see tables'", coords,
       idents if idents else "- none", parents["1049"], parents["1062"], parents["1084"],
       tk, tn, 100 * tk / tn if tn else 0, 100 * tlo, 100 * thi, ck, cn, 100 * ck / cn if cn else 0, 100 * clo, 100 * chi,
       fmt(per["1049"][0]), fmt(per["1062"][0]), fmt(per["1084"][0]),
       short, *( ((per[p][0].get("clumpy", 0) / 20) if p else 0) for p in ("1049", "1062", "1084")),
       *( ((per[p][1].get("clumpy", 0) / 10)) for p in ("1049", "1062", "1084")),
       parents["1049"], parents["1062"], parents["1084"],
       fmt(per["1049"][0]), fmt(per["1062"][0]), fmt(per["1084"][0]),
       fmt(per["1049"][1]), fmt(per["1062"][1]), fmt(per["1084"][1]),
       tk, tn, 100 * tk / tn if tn else 0, 100 * tlo, 100 * thi, ck, cn, 100 * ck / cn if cn else 0, 100 * clo, 100 * chi, objs)
open("%s/%s.md" % (OUT, ID), "w").write(entry)
print("entry bytes", len(entry), "short len", len(short), "written", OUT)
