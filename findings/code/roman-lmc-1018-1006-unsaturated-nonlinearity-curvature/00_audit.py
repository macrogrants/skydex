import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
"""Counts-only audit for muse_lmcnonlin. No residual/curvature statistic.
Exposure selection rule identical to RULES.md (frozen). Run from project root on kurn."""
import glob, json, re
from collections import Counter, defaultdict

W = "work/muse_lmcnonlin"
os.makedirs(W, exist_ok=True)
IMAGING1006 = {"f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"}

def even_indices(n, k):
    if n <= 0: return []
    if k == 1 or n == 1: return [0]
    idx = []
    for i in range(k):
        j = int(round(i * (n - 1) / (k - 1)))
        if j not in idx: idx.append(j)
    return idx

keys_by_prog = {"1018": [], "1006": []}
pat = re.compile(r"^roman/public/(\d+)/L4/(r\d+_\d+)_wfi(\d+)_([a-z0-9]+)_cat\.parquet$")
with open("data/index/keys.tsv") as fh:
    for line in fh:
        if not (line.startswith("roman/public/1018/L4/") or line.startswith("roman/public/1006/L4/")):
            continue
        p = line.rstrip("\n").split("\t")
        if len(p) < 3: continue
        m = pat.match(p[0])
        if not m: continue
        keys_by_prog[m.group(1)].append(dict(key=p[0], exp=m.group(2), det=int(m.group(3)),
                                             filt=m.group(4).lower(), size=int(p[2])))
out = {"sources": {}}
for prog in ("1018", "1006"):
    rows = keys_by_prog[prog]
    exps = sorted({r["exp"] for r in rows})
    out["sources"][prog] = {"n_direct_cat_keys": len(rows),
                            "total_GB": round(sum(r["size"] for r in rows) / 1e9, 2),
                            "n_exposures": len(exps),
                            "keys_per_filt": dict(sorted(Counter(r["filt"] for r in rows).items()))}
    print(prog, out["sources"][prog], flush=True)

selected = {}; lines = []
exps1018 = sorted({r["exp"] for r in keys_by_prog["1018"]})
for seg_name, prefix, grp in (("E1", "r0101801003", "F146E1"), ("E2", "r0101802001", "F146E2")):
    exps = sorted(e for e in exps1018 if e.startswith(prefix))
    idx = even_indices(len(exps), 4)
    sel = [exps[j] for j in idx]
    lines.append(f"1018 {grp}: N={len(exps)} indices={idx} selected={sel}")
    for e in sel: selected[e] = ("1018", "F146", seg_name, "f146")
other = [e for e in exps1018 if not (e.startswith("r0101801003") or e.startswith("r0101802001"))]
lines.append(f"1018 other-segment exposures excluded: {len(other)} {other[:5]}")
exps1006 = sorted({r["exp"] for r in keys_by_prog["1006"]})
filt_of = {}
for r in keys_by_prog["1006"]: filt_of.setdefault(r["exp"], r["filt"])
groups = defaultdict(list)
for e in exps1006:
    f = filt_of[e]
    if f not in IMAGING1006: continue
    groups[(f, e[10] if len(e) > 10 else "?")].append(e)
for (f, seg), exps in sorted(groups.items()):
    exps.sort(); idx = sorted({0, len(exps) - 1}) if exps else []
    sel = [exps[j] for j in idx]
    lines.append(f"1006 {f.upper()} seg{seg}: N={len(exps)} indices={idx} selected={sel}")
    for e in sel: selected[e] = ("1006", f.upper(), "seg" + seg, f)
sel_rows = [r for prog in ("1018", "1006") for r in keys_by_prog[prog] if r["exp"] in selected]
lines.append(f"TOTAL selected: {len(selected)} exposures, {len(sel_rows)} cat files, "
             f"{sum(r['size'] for r in sel_rows)/1e9:.2f} GB full-file (range reads fetch part)")
out["selection"] = {"n_exposures": len(selected), "lines": lines,
                    "selected": {e: list(v) for e, v in sorted(selected.items())}}
with open(f"{W}/cat_keys.json", "w") as fh: json.dump(sel_rows, fh)

# novelty greps (counts/text only)
nov = {}
idx = "work/skydex_index/findings.csv"
hits = []
if os.path.exists(idx):
    for ln in open(idx, errors="ignore"):
        low = ln.lower()
        if "nonlinear" in low and ("1018" in low or "1006" in low or "lmc" in low):
            hits.append(ln.strip()[:300])
nov["skydex_index_nonlinear_lmc_hits"] = hits
nov["sibling_nonlin_folders"] = sorted([d for d in glob.glob("code/muse_*nonlin*") + glob.glob("code/muse_nonlindeep")])
out["novelty"] = nov
print(nov, flush=True)
with open(f"{W}/audit.json", "w") as fh: json.dump(out, fh, indent=1)
with open(f"{W}/audit.txt", "w") as fh: fh.write("\n".join(lines) + "\n")
print("DONE 00_audit selected_exposures=", len(selected), "files=", len(sel_rows))
