import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
import glob, json
import pandas as pd
import pyarrow.parquet as pq

OUT = "work/muse_tdenuc"
os.makedirs(OUT, exist_ok=True)
lines = ["# muse_tdenuc step-zero inventory (2026-12-13) — product existence/schema only, no source or candidate counts screened"]
report = {}
for prog in ("1049", "1062", "1084"):
    lines.append(f"\n## Program {prog}")
    metas = sorted(glob.glob(f"work/highz/cat/{prog}/meta_*.csv"))
    cells = sorted(glob.glob(f"work/highz/cat/{prog}/*.parquet"))
    lines.append(f"- highz L4 visit-coadd cell parquets (work/highz/cat/{prog}/): {len(cells)} files; meta files: {[os.path.basename(m) for m in metas]}")
    M = pd.concat([pd.read_csv(m, dtype={"visit": str}) for m in metas], ignore_index=True)
    M = M.drop_duplicates(["cell", "visit", "filt"])
    M["date"] = pd.to_datetime(M["t_mean"]).dt.date.astype(str)
    vf = M.groupby(["filt", "date", "visit"]).size().rename("ncells").reset_index()
    lines.append("-(filter,date,visit) combos present in cached meta (ncells = sky cells with that visit-coadd):")
    lines.append(vf.to_string(index=False))
    # distinct dates per filter
    lines.append("- distinct YYYY-MM-DD dates per filter: " + json.dumps(M.groupby("filt")["date"].nunique().to_dict()))
    lines.append("- distinct visit codes per filter: " + json.dumps(M.groupby("filt")["visit"].nunique().to_dict()))
    # schema of first parquet
    sch = pq.ParquetFile(cells[0]).schema_arrow
    lines.append(f"- sample cell {os.path.basename(cells[0])} columns: {[f.name for f in sch]}")
    # exposure index
    ei = f"data/index/exposures_{prog}.csv"
    if os.path.exists(ei):
        E = pd.read_csv(ei)
        lines.append(f"- exposure index {ei}: columns {list(E.columns)}; rows {len(E)}")
        for c in E.columns:
            if E[c].dtype == object and E[c].nunique() < 40:
                lines.append(f"  {c}: {E[c].value_counts(dropna=False).to_dict()}")
    # highz master chunks schema (first chunk only, no rows counted beyond file list)
    mfiles = sorted(glob.glob(f"work/highz/master/{prog}_*.parquet"))
    lines.append(f"- highz master chunks: {[os.path.basename(x) for x in mfiles]}")
    if mfiles:
        msch = pq.ParquetFile(mfiles[0]).schema_arrow
        lines.append(f"- master sample columns: {[f.name for f in msch]}")
    report[prog] = {"ncell_files": len(cells), "meta_files": [os.path.basename(m) for m in metas]}
    vf.to_csv(f"{OUT}/inventory_visits_{prog}.csv", index=False)

# tde products (dedupe sources, read-only; schema only here)
lines.append("\n## work/tde per-field products (schema only)")
for field in ("cosmos1049", "hltds1062", "pfac1084"):
    for fn in ("phot.parquet", "pairs.parquet", "sample.parquet", "rows.parquet"):
        p = f"work/tde/{field}/{fn}"
        if os.path.exists(p):
            sch = pq.ParquetFile(p).schema_arrow
            lines.append(f"- {p}: {[f.name for f in sch]}")
        else:
            lines.append(f"- {p}: ABSENT")

# ucd p1084 cache
lines.append("\n## work/ucd/p1084_p00 (1084 per-exposure L4 cache)")
for fn in ("det.parquet", "master.parquet", "exposures.csv"):
    p = f"work/ucd/p1084_p00/{fn}"
    if os.path.exists(p):
        if p.endswith(".parquet"):
            sch = pq.ParquetFile(p).schema_arrow
            lines.append(f"- {p}: {[f.name for f in sch]}")
        else:
            lines.append(f"- {p}: columns {list(pd.read_csv(p, nrows=2).columns)}")
    else:
        lines.append(f"- {p}: ABSENT")

open(f"{OUT}/inventory.txt", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
