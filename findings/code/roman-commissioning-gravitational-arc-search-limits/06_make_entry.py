import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import pandas as pd

# Bundles the small result tables into one text file for the draft entry.
parts = []
def add(name, path):
    parts.append("### " + name + "\n")
    try:
        parts.append(open(path).read())
    except Exception as e:
        parts.append(f"(missing: {e})\n")
    parts.append("\n")

add("clusters_frozen.csv (19 clusters, centres)", "work/muse_jellyfish/results/clusters_frozen.csv")
add("simbad_clusters_180.csv (cluster rvz/nearest ClG)", "work/muse_arcs/results/simbad_clusters_180.csv")
add("annulus_medians.csv (per-cluster C1 medians)", "work/muse_arcs/results/annulus_medians.csv")
add("features.csv (all flagged features, classes, tau)", "work/muse_arcs/results/features.csv")
add("simbad_features.csv", "work/muse_arcs/results/simbad_features.csv")
add("orientation_summary.txt", "work/muse_arcs/results/orientation_summary.txt")
add("zoom_log.csv", "work/muse_arcs/results/zoom_log.csv")
# coverage per target (Stage A)
rows = []
for p, suf in [("1061", ""), ("1049", ""), ("1049", "_fix2"), ("1062", ""), ("1084", "")]:
    try:
        d = pd.read_csv(f"work/muse_arcs/results/rendered_{p}{suf}.csv")
    except Exception:
        continue
    d = d[(d.stage == "A")]
    if suf: d = d[d.kind == "control"]
    rows.append(d[["tid", "kind", "prog", "cov"]])
cov = pd.concat(rows).drop_duplicates("tid", keep="last")
parts.append("### coverage_stageA.csv (finite fraction of inspection disc, chosen-visit F158)\n")
parts.append(cov.to_csv(index=False))
parts.append("\n### controls_final.csv (8 control discs used; 1049 fix2 replacements per amendment A3)\n")
for p in ["1061", "1062", "1084"]:
    parts.append(open(f"work/muse_arcs/results/controls_{p}.csv").read())
parts.append(open("work/muse_arcs/results/controls_1049_fix2.csv").read())
parts.append("\n### failed_controls.txt\n")
parts.append("Original CTRL1049_1 (150.544255,1.926715): StageA cov 0.161, StageB 0.021 - FAILED (footprint gap), NE sliver inspected, nothing seen.\n")
parts.append("Original CTRL1049_2 (149.921187,2.651887): StageA cov 0.0005, StageB 0.0 - FAILED (no coverage).\n")
parts.append("Amendment A2 replacements (exact cell centres 150.533003,1.912149 / 149.947178,2.645716): cov 0.135/0.006 and 0.037/0.0 - also FAILED (hint cells' chosen visits cover 8% and 2% of cell).\n")
parts.append("Final replacements per A3 (controls_1049_fix2.csv): CTRL1049_1 covA 0.97 covB 1.0; CTRL1049_2 covA 0.722 covB 0.886 - inspected, no feature.\n")
parts.append("CTRL1061_1 retained partial: covA 0.493 covB 0.481 (north half missing).\n")

out = "skydex/muse_arcs/roman-commissioning-gravitational-arc-search-limits/tables.txt"
open(out, "w").write("".join(parts))
print("wrote", out, os.path.getsize(out))
