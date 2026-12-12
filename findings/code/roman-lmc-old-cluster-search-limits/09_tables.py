import os
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"; os.environ["NUMEXPR_NUM_THREADS"] = "1"
import pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "work/muse_oldclusters")
ID = "roman-lmc-old-cluster-search-limits"
dest = os.path.join(ROOT, "skydex/muse_oldclusters", ID, "tables.txt")
os.makedirs(os.path.dirname(dest), exist_ok=True)
parts = []
for name, cols in [
    ("control_counts.csv", None), ("injections.csv", None),
    ("candidates_known.csv", ["ra","dec","channel","R_arcsec","S","excess","SIMBAD_nearest","SIMBAD_sep","SIMBAD_known120"]),
    ("confirm_d1.csv", ["idx","channel","R_arcsec","S_frozen","d1_F_S","d1_M_S","d1_confirm_pass","known120"]),
    ("positive_control.csv", ["name","ra","dec","R_arcsec","named_old","above_frozen_any","F_S","F_excess","M_S","M_excess"]),
    ("classification.csv", None),
]:
    p = os.path.join(OUT, name)
    if not os.path.exists(p): parts.append(f"### {name}\n(missing)\n"); continue
    df = pd.read_csv(p)
    if cols: df = df[[c for c in cols if c in df.columns]]
    parts.append(f"### {name}\n" + df.round(4).to_string(index=False) + "\n")
open(dest, "w").write("\n".join(parts)); print("wrote", dest, os.path.getsize(dest))
