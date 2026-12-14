import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
"""01 inventory/selection of exposures: enumerate on-disk L4 exposures of programs
1020/1083, fetch wfi01 schema metadata, apply the frozen exposure-selection rule
(RULES.md): per stratum x filter {f062,f106,f158}, earliest exposure in a segment
of at most 4 exposures. No victim flux is measured here."""
import sys, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from catread import read_remote_parquet_columns
from loadgate import load1, gate
from s3util import ls

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
W = os.path.join(ROOT, "work", "muse_eclipticcrosstalk") + "/"
os.makedirs(W, exist_ok=True)

STRATA = [("S120", "1020", 120.17387), ("S307", "1020", 306.75962), ("S294", "1083", 294.10974)]
FILTERS = ("f062", "f106", "f158")

rows = []
for prog in ("1020", "1083"):
    _, keys = ls(f"roman/public/{prog}/L4/")
    exps = {}
    for k, m, s in keys:
        if k.endswith("_cat.parquet") and "_p_" not in k:
            base = os.path.basename(k)[:-len("_cat.parquet")]
            exp, det, filt = base.rsplit("_", 2)
            e = exps.setdefault(exp, dict(prog=prog, exp=exp, filt=filt.lower(), ndet=0))
            e["ndet"] += 1
            if det == "wfi01":
                e["size_wfi01"] = s; e["key_wfi01"] = k
    print(prog, "on-disk L4 exposures", len(exps), flush=True)
    for exp in sorted(exps):
        e = exps[exp]
        if "key_wfi01" not in e: continue
        gate()
        out, meta, nb = read_remote_parquet_columns(e["key_wfi01"], e["size_wfi01"], ["x_psf"])
        rows.append(dict(prog=prog, exp=exp, filt=e["filt"], ndet=e["ndet"],
                         start=meta.get("roman.meta.exposure.start_time", ""),
                         exptime=float(meta.get("roman.meta.exposure.exposure_time", "nan")),
                         ra_ref=float(meta.get("roman.meta.wcsinfo.ra_ref", "nan")),
                         dec_ref=float(meta.get("roman.meta.wcsinfo.dec_ref", "nan"))))
    print(prog, "meta fetched", sum(1 for r in rows if r["prog"] == prog), "load", load1(), flush=True)

E = pd.DataFrame(rows).sort_values(["prog", "start"]).reset_index(drop=True)
E["segment"] = E.exp.str.rsplit("_", n=1).str[0]
E["suffix"] = E.exp.str.rsplit("_", n=1).str[1]
seg_n = E.groupby(["prog", "segment"]).size().rename("seg_n")
E = E.join(seg_n, on=["prog", "segment"])
E.to_csv(W + "exposures_full.csv", index=False)

sel = []
for sname, prog, et in STRATA:
    g = E[(E.prog == prog) & (np.abs(E.exptime - et) < 1.0) & (E.seg_n <= 4)].sort_values("start")
    for f in FILTERS:
        gf = g[g.filt == f]
        if len(gf) == 0:
            print("MISSING cell", sname, f, flush=True); continue
        r = gf.iloc[0]
        sel.append(dict(stratum=sname, prog=prog, exp=str(r.exp), filt=f, exptime=float(r.exptime),
                        start=str(r.start), seg_n=int(r.seg_n), segment=str(r.segment)))
S = pd.DataFrame(sel)
S.to_csv(W + "selected_exposures.csv", index=False)
print(S.to_string(index=False), flush=True)
lines = [f"# crosstalk inventory: {len(E)} on-disk L4 exposures (1020: {(E.prog=='1020').sum()}, 1083: {(E.prog=='1083').sum()})",
         f"selected {len(S)} exposures (frozen rule):"]
for r in S.itertuples():
    lines.append(f"{r.stratum} prog{r.prog} {r.exp} {r.filt} exptime={r.exptime:.3f} start={r.start} seg_n={r.seg_n}")
for sname, prog, et in STRATA:
    for f in FILTERS:
        if not ((S.stratum == sname) & (S.filt == f)).any():
            lines.append(f"MISSING {sname} {f}")
open(W + "inventory_summary.txt", "w").write("\n".join(lines) + "\n")
print("DONE inventory", flush=True)
