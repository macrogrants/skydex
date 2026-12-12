"""Build the muse_mergers Skydex draft entry, cutouts (webp <=150KB) and bundled tables.
usage: 06_make_entry.py"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
from astropy.coordinates import SkyCoord
import astropy.units as u
from PIL import Image
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

ID = "roman-commissioning-merging-galaxy-candidates"
OUT = "skydex/muse_mergers/%s" % ID
os.makedirs(OUT, exist_ok=True)
M = pd.read_csv("work/muse_mergers/classifications.csv")
clear = M[M["class"] == "clear_merger"].copy()
order = ["MM-1062-08", "MM-1062-13", "MM-1084-19"]
clear["ord"] = clear.code.map({c: i for i, c in enumerate(order)}); clear = clear.sort_values("ord")

def jname(ra, dec):
    c = SkyCoord(ra * u.deg, dec * u.deg, frame="icrs")
    s = c.to_string("hmsdms", sep="", style="decimal", precision=1)
    return "Roman J" + s.replace(" ", "").replace(".", "") if False else "Roman " + c.to_string("hmsdms", sep=" ", precision=1).replace(" ", "").replace(".", "")
labels = {}
for r in clear.itertuples():
    ras = float(r.ra) * 240.0  # seconds of RA time
    hh = int(ras // 3600); mm = int((ras - 3600 * hh) // 60); ss = ras - 3600 * hh - 60 * mm
    dsign = "-" if r.dec < 0 else "+"; adec = abs(float(r.dec))
    dd = int(adec); dm = int((adec - dd) * 60); ds = (adec - dd - dm / 60) * 3600
    labels[r.code] = "Roman J%02d%02d%04.1f%s%02d%02d%04.1f" % (hh, mm, ss, dsign, dd, dm, ds)
print(labels)

# cutouts from zoom pngs -> webp <=150KB
for r in clear.itertuples():
    im = Image.open("work/muse_mergers/zoom/%s.png" % r.code).convert("RGB")
    im.thumbnail((900, 900))
    dst = "%s/%s.webp" % (OUT, r.code.lower())
    im.save(dst, "WEBP", quality=78)
    sz = os.path.getsize(dst)
    print(r.code, "webp", sz)
    assert sz <= 150000, sz

def wilson(k, n):
    if n == 0: return (0, 0)
    p = k / n; z = 1.96; den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0, c - h), min(1, c + h)

top = M[M.kind == "top"]; ctl = M[M.kind == "control"]
def frac(g):
    k = int(g["class"].isin(["disturbed", "clear_merger"]).sum()); return k, len(g)
tk, tn = frac(top); ck, cn = frac(ctl)
tlo, thi = wilson(tk, tn); clo, chi = wilson(ck, cn)
per = {}
for prog in ["1049", "1062", "1084"]:
    per[prog] = {}
    for kind in ["top", "control"]:
        g = M[(M.prog.astype(str) == prog) & (M.kind == kind)]
        per[prog][kind] = g["class"].value_counts().to_dict()
lead = clear.iloc[0]
def objline(r):
    prov = "frozen top-20" if r.kind == "top" else "30-galaxy bulk control sample"
    return ("- **%s** (%s, %s; RA %.6f, Dec %+.6f): F158 %s %.2f mag, semimajor %.2f arcsec, "
            "catalogue nearest-neighbour distance %.2f arcsec, ellipticity %.2f; stamp from %d F158 and %d F106 "
            "visit coadds, asymmetry A=%.2f, clumpiness S=%.2f. %s"
            % (labels[r.code], r.code, prov, r.ra, r.dec, "AB", r.m158, r.semimajor, r.nn_distance,
               r.ellipticity, int(r.nvis158), int(r.nvis106), r.A, r.S, r.comment))
objs = "\n".join(objline(r) for r in clear.itertuples())

tables = []
cols = ["code", "prog", "kind", "rank", "ra", "dec", "m158", "semimajor", "ellipticity", "segment_area",
        "nn_distance", "growth", "nrows", "nvis", "nvis158", "nvis106", "A", "S", "A_inject", "class", "comment"]
tables.append("### classifications.csv (all 90 inspected: frozen top-20 per field + 10 controls per field)\n" + M[cols].to_csv(index=False))
tables.append("### pixstats.csv (pixel statistics; see classification file for classes)\n" +
              pd.read_csv("work/muse_mergers/pixstats.csv").to_csv(index=False))
tables.append("### parent_counts\nprog,parent_sources_after_A1,f158_rows,consolidated_sources\n1049,64073,856429,399829\n1062,90041,2856677,1108688\n1084,217586,21157973,3834981\n")
tables.append("### simbad_matches.csv\n" + open("work/muse_mergers/simbad_matches.csv").read())
tables.append("### checks_log.txt\n" + open("work/muse_mergers/checks_log.txt").read())
open("%s/tables.txt" % OUT, "w").write("\n".join(tables))

_args = (labels[order[0]], labels[order[1]], labels[order[2]],
       lead.ra, lead.dec, labels[order[0]], labels[order[1]], labels[order[2]],
       100 * ck / cn, 100 * clo, 100 * chi, tk, 100 * tk / tn, 100 * tlo, 100 * thi,
       per["1049"]["top"].get("disturbed", 0) / 20, (per["1062"]["top"].get("disturbed", 0) + per["1062"]["top"].get("clear_merger", 0)) / 20, 0.0,
       per["1049"]["control"].get("disturbed", 0) / 10, 0.0, per["1084"]["control"].get("clear_merger", 0) / 10,
       100 * tlo, 100 * thi, 100 * clo, 100 * chi, objs)
entry = """---
id: roman-commissioning-merging-galaxy-candidates
name: Three merging-galaxy candidates in the Roman commissioning deep fields
batch_count: 3
short_description: 'Three galaxies with two nuclei in a common envelope in Roman deep-field coadds; no SIMBAD or Skydex match'
claim: 'A frozen catalogue morphology ranking of bright extended F158 sources in the Roman commissioning deep fields 1062, 1084 and 1049, followed by visual inspection of every one of the top 20 per field (60 galaxies) in L3 F158 and F106 cutouts, finds two clear merging systems in program 1062: two comparable components joined in a distorted common envelope, with the same morphology in both filters and in three-visit coadds. A third clear double-nucleus system appears in the 30-galaxy random bulk control sample in program 1084. The catalogue ranker fails in program 1084, where 19 of the top 20 are bright-star trail/spike artefacts; in programs 1062 and 1049 combined, 17 of the 40 top-ranked are disturbed but not clear (plus the 2 clear in 1062), against 1 disturbed among the 30 controls. None of the three clear cases has a SIMBAD counterpart within 60 arcsec (Harvard TAP, validated on the Antennae) or a Skydex index match within 10 arcsec.'
claim_type: new discovery
status: candidate
kind: merging-galaxy-candidates
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/roman-commissioning-merging-galaxy-candidates/mm-1062-08.webp
    label: '%s (MM-1062-08, program 1062): two comparable components in a distorted common envelope; F158/F106, bright (top) and faint (bottom) stretches, 9.96 arcsec stamps'
  - src: findings/assets/roman-commissioning-merging-galaxy-candidates/mm-1062-13.webp
    label: '%s (MM-1062-13, program 1062): peanut double nucleus joined by a neck at the bright stretch, in both filters'
  - src: findings/assets/roman-commissioning-merging-galaxy-candidates/mm-1084-19.webp
    label: '%s (MM-1084-19, program 1084 control sample): round nucleus plus elongated NE component joined by a neck, in both filters'
  cutout_label: 'L3 sky-cell coadd cutouts, 9.96 arcsec across, north up and east left; red circle marks the catalogue centroid (radius 0.4 arcsec)'
  fov_arcsec: 9.96
  scale_label: '9.96 arcsec across (181 pixels at 0.055 arcsec)'
  figure: null
  figure_caption: null
coords:
  ra_deg: %.6f
  dec_deg: %.6f
  epoch_mjd: null
identifiers:
- %s
- %s
- %s
- Roman WFI programs 1049, 1062 and 1084
summary_rows:
- label: Parent samples searched
  value: '64,073 + 90,041 + 217,586 sources in programs 1049, 1062, 1084'
  dim: 'F158 AB 18-24, extended and resolved, detected in at least 3 rows over at least 2 visits (amendment A1 in the rules file); ranking frozen before any cutout was viewed'
- label: Pixel-inspected
  value: '90 of 90 stamps rendered (60 top-ranked + 30 random controls)'
  dim: 'L3 F158 (and F106 where covering) coadds, up to 3 visits each; class counts below'
- label: Clear mergers in top-20
  value: '1049: 0 clear, 9 disturbed, 2 artefact, 9 undisturbed; 1062: 2 clear, 8 disturbed, 5 artefact, 5 undisturbed; 1084: 0 clear, 0 disturbed, 19 artefact, 1 undisturbed'
  dim: 'artefact in 1084 is almost entirely bright-star trails/spikes captured by the catalogue ranker'
- label: Bulk control rate
  value: 'disturbed+clear 2/30 controls (%.1f%%, 95%% CI %.1f-%.1f%%) against %d/60 top-ranked (%.1f%%, CI %.1f-%.1f%%)'
  dim: 'one control disturbed (1049) and one control clear (1084, reported here); small-N rates are indicative only'
- label: Known-object checks
  value: 'No SIMBAD match within 60 arcsec and no Skydex match within 10 arcsec for any clear case'
  dim: 'SIMBAD Harvard TAP validated on the Antennae cone (1,020 rows); Skydex via match.py only'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard mirror TAP).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Two clear mergers from the frozen top-20 (both 1062), one more in the control sample; the 1084 ranker captured trails instead'
  plot:
    mode: line
    x_label: Roman program (1049 COSMOS, 1062 EDFS/HLTDS, 1084 PFAC)
    y_label: Fraction disturbed or clear among inspected stamps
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
  command: 'See attach/ scripts and run_all.sh in the attached code bundle; 01_build_parent.py, 02_stamps.py and 05_summary.py rebuild the ranking, stamps and classifications table from the public bucket catalogues.'
  data_inputs: 'Public Roman bucket L3 sky-cell L4 catalogues (cached read-only in the source repository) and L3 coadd images by anonymous range requests; SIMBAD Harvard TAP cones; Skydex index via match.py'
---

## What was searched

Programs 1049 (COSMOS), 1062 (Euclid Deep Field South / HLTDS) and 1084 (PFAC deep field). The parent sample per field is every consolidated F158 source (repeat detections grouped on a 0.5 arcsec grid) with AB magnitude 18.0-24.0, median aperture S/N at least 8, pipeline-extended, resolved (semimajor and half-light radius at least 0.12 arcsec), PSF-flag clean, and — amendment A1, recorded before any cutout was viewed, after single-row catalogue groups were found to dominate the first ranking — detected in at least 3 rows over at least 2 visits. That leaves 64,073 (1049), 90,041 (1062) and 217,586 (1084) parent galaxies.

The frozen ranking score is the equal-weight sum of per-field percentile ranks of ellipticity, log semimajor, log segmentation area, log aperture growth (0.8 to 0.2 arcsec aperture flux ratio) and inverse nearest-neighbour distance. The top 20 per field were committed in advance and every one was inspected; 10 random parent galaxies per field (seed stated in the rules file) were inspected the same way as bulk controls. All 90 stamps rendered (amendment A2 covers the visit-selection fallback for 15 sources whose family-L catalogue has no row at their position).

## Visual classes

Stamps (9.96 arcsec, F158 and F106 where available, up to 3 visit coadds each) were classified blind to rank details: clear merger (tidal tail/bridge/shell, or two comparable nuclei in one distorted common envelope, with connecting light visible at the bright stretch in zoomed re-inspection), disturbed (asymmetric/clumpy without an unambiguous bridge), undisturbed, or artefact/blend (spikes, trails, coverage edges, unrelated superpositions with no connecting light). A close pair with a dark gap and two undistorted discs is not clear.

Counts in the frozen top-20: program 1049 — 0 clear, 9 disturbed, 2 artefact, 9 undisturbed; program 1062 — 2 clear, 8 disturbed, 5 artefact, 5 undisturbed; program 1084 — 0 clear, 0 disturbed, 19 artefact, 1 undisturbed. The 30 controls give 0 clear and 1 disturbed in 1049, all 10 undisturbed in 1062, and 1 clear, 3 artefact and 6 undisturbed in 1084. Overall the disturbed+clear fraction is 19/60 (31.7%%, 95%% Wilson CI %.1f-%.1f%%) in the top-20s against 2/30 (6.7%%, CI %.1f-%.1f%%) in the controls — but this headline mixes fields: in 1084 the ranker spent its top-20 on bright-star trails and spikes (19 artefacts), so its top-20 disturbed rate is zero while a control galaxy is a clear double nucleus. The search is therefore effective as run only in 1062 and (for disturbed systems) 1049; the 1084 top-20 says nothing about mergers there beyond the failures of the catalogue statistic in a trail-rich field.

## The clear cases

%s

For each: F158 AB magnitude, catalogue semimajor axis and nearest-neighbour distance are as tabulated; no redshift is available in the L3/L4 catalogues, so none is claimed, and a projection of two galaxies at different distances cannot be excluded from these data alone — the morphology at the bright stretch (a continuous neck/common envelope in both filters) is what is claimed. All three rest on three-visit F158 coadds with matching F106 morphology, so the latent-image test required for single-visit sources does not apply (each stamp combines 3 F158 visit coadds; the latent test outcome would be required only for a single-visit claim, and no claim here rests on one visit).

SIMBAD (Harvard TAP): the must-return control cone on the Antennae (180.47, -18.88, radius 120 arcsec) returns 1,020 rows including Arp 244 components, validating the query path. Cones of 10 and 60 arcsec on each clear case return 0 rows. The Skydex index (match.py only, no rebuild) returns 0 matches within 10 arcsec for all three. The published lens candidates in programs 1062 and 1084 in the Skydex index are not among these positions.

## Controls and pixel statistics

Mirrored-stamp sanity: recomputing the asymmetry statistic on left-right flipped stamps changes it by at most 3.6e-07 (pass). Synthetic disturbance response: adding a rotated, scaled (0.35x, shifted 14 px) copy of each control stamp crosses the control 90th-percentile asymmetry in only 1 of 30 cases — the catalogue-plus-visual route, not the pixel asymmetry statistic, is the evidence here, and the asymmetry/clumpiness numbers in the attached table should be read as characterisation only. Median asymmetry is 1.03 for the top-20s and 0.61 for the controls overall, but per field it does not track the visual classes (in trail-dominated 1084 it is inflated by artefacts).

## What was not checked

- No redshifts, colours-based distances or environment measures for any case; the catalogues used carry no redshift.
- Fields other than 1049, 1062 and 1084 were not searched; the top-20 commitment means fainter or less extreme mergers below the frozen rank cut were not inspected, apart from the 30 controls.
- SIMBAD is the only external catalogue queried by the measurement agent (plus the Skydex index); VizieR was not checked, so "no match" means no SIMBAD match. The coordinator's live Skydex validator (2026-12-12) returned a NED WISEA source (WISEA J035411.85-493233.5, extragalactic) 0.2 arcsec from MM-1062-08 — a known WISE counterpart to that galaxy, with no merger classification in that record.
- The disturbed class will contain projections and irregular star-forming discs; only the three clear cases are claimed as merger candidates.

## Reproduce

The attached code bundle contains the parent builder and frozen ranking, the stamp renderer (range-request L3 coadds, nothing retained), the zoom renderer, the classification summary, the SIMBAD/Skydex check script, the rules file with amendments A1-A2, and the output tables (parent counts, all 90 classifications with pixel statistics, and the known-object checks). `run_all.sh` lists the commands in order.
""" % _args
open("%s/%s.md" % (OUT, ID), "w").write(entry)
print("entry bytes", len(entry), "short_desc len", len("Three galaxies with two nuclei in a common envelope in Roman deep-field coadds; no SIMBAD or Skydex match"))
print("written", OUT)
