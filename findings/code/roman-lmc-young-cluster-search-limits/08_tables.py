import os
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"; os.environ["NUMEXPR_NUM_THREADS"] = "1"
import pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "work/muse_lmcclusters")
ID = "roman-lmc-young-cluster-search-limits"
dest = os.path.join(ROOT, "skydex/muse_lmcclusters", ID, "tables.txt")
parts = []
for name, cols in [
    ("control_counts.csv", None),
    ("injections.csv", None),
    ("candidates_known.csv", ["ra","dec","channel","R_arcsec","S","excess","SIMBAD_nearest","SIMBAD_sep","SIMBAD_known120"]),
    ("confirm_d1.csv", ["idx","channel","R_arcsec","S_frozen","d1_A_S","d1_B_S","known120"]),
    ("classification.csv", None),
    ("pixel_profiles.csv", ["idx","known120","simbad","channel","R_arcsec","margin_arcsec","mean_0_2","mean_2_7.5","mean_7.5_15","mean_15_30","mean_30_60","mean_60_90","mean_90_180","cov_0_2","cov_2_7.5","cov_7.5_15","cov_90_180","mean90_180_over_mean0_15"]),
    ("candidates_cells.csv", ["ra","dec","channel","R_arcsec","S","SIMBAD_nearest","SIMBAD_sep","SIMBAD_known120","cell","margin_arcsec"]),
]:
    p = os.path.join(OUT, name)
    if not os.path.exists(p):
        parts.append(f"### {name}\n(missing)\n"); continue
    df = pd.read_csv(p)
    if cols: df = df[[c for c in cols if c in df.columns]]
    parts.append(f"### {name}\n" + df.round(4).to_string(index=False) + "\n")
open(dest, "w").write("\n".join(parts))
print("wrote", dest, os.path.getsize(dest))
