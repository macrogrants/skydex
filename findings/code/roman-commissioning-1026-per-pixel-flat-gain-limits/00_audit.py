"""muse_1026flatpix 00_audit: program-1026 exposure inventory (RULES.md
step 00, audit-first). Metadata ONLY: data/index/keys.tsv key
names/sizes for roman/public/1026/, the release visit-index row, one
_wcs.asdf header (wfi01), the muse_1026skyflat frames_new.csv reuse
summary, and a read-only parse of the existing Skydex index
(work/skydex_index/findings.csv, NOT rebuilt). No pixel value of any
_cal.asdf is read here. Branch taken mechanically from printed counts
(RULES Branch A/B)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import csv, re, sys
sys.path.insert(0, "code/muse_1026flatpix")
import numpy as np, pandas as pd
import l3io

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_1026flatpix"
os.makedirs(W, exist_ok=True)
PROG = "1026"
PREFIX = f"roman/public/{PROG}/"

keys = []
with open("data/index/keys.tsv") as fh:
    for line in fh:
        if not line.startswith(PREFIX):
            continue
        parts = line.rstrip("\n").split("\t")
        key = parts[0]
        size = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else np.nan
        rest = key[len(PREFIX):]
        level = rest.split("/")[0] if "/" in rest else ""
        fname = rest.rsplit("/", 1)[-1]
        m_exp = re.search(r"(r01026\d+_\d{4})", fname)
        m_det = re.search(r"_(wfi\d{2})_", fname)
        m_filt = re.search(r"_(f\d{3})_", fname)
        suffix = fname
        for suf in ("_cal.asdf", "_wcs.asdf", "_preview.png", "_thumb.png",
                    "_cat.parquet", "_asn.json"):
            if fname.endswith(suf):
                suffix = suf
                break
        keys.append(dict(key=key, level=level, fname=fname,
                         exp_stem=m_exp.group(1) if m_exp else "",
                         det=m_det.group(1) if m_det else "",
                         filt=m_filt.group(1) if m_filt else "",
                         suffix=suffix, size_bytes=size))
K = pd.DataFrame(keys)
K.to_csv(f"{W}/audit.csv", index=False)

lines = [f"audit built {pd.Timestamp.utcnow().isoformat()} from data/index/keys.tsv",
         f"total keys under {PREFIX}: {len(K)}"]
summ = []
for (level, suffix), g in K.groupby(["level", "suffix"]):
    summ.append(dict(level=level, suffix=suffix, n_keys=int(len(g)),
                     total_bytes=int(np.nansum(g.size_bytes))))
    lines.append(f"{level} {suffix}: {len(g)} keys, {int(np.nansum(g.size_bytes))/1e6:.1f} MB")
S = pd.DataFrame(summ).sort_values(["level", "suffix"])
S.to_csv(f"{W}/audit_summary.csv", index=False)

l2 = K[K.level == "L2"]
cal = l2[l2.suffix == "_cal.asdf"]
stems = sorted(cal.exp_stem.unique())
lines.append(f"L2 cal.asdf keys: {len(cal)}")
lines.append(f"distinct L2 exposure stems (cal): {len(stems)} {stems}")
lines.append(f"distinct filters (cal): {sorted(cal.filt.unique())}")
for st in stems:
    g = cal[cal.exp_stem == st]
    lines.append(f"  {st}: {len(g)} cal keys, detectors {sorted(g.det.unique())}, filters {sorted(g.filt.unique())}")
for lev in ("L2", "L4"):
    gg = K[K.level == lev]
    sts = sorted([s for s in gg.exp_stem.unique() if s])
    lines.append(f"{lev} distinct exp stems (all products): {len(sts)} {sts[:10]}")
vip = "work/transients/followup/CT1_third_roman_visits.csv"
vi = pd.read_csv(vip, dtype=str) if os.path.exists(vip) else pd.DataFrame()
if len(vi):
    col0 = vi.columns[0]
    v1026 = vi[vi[col0].astype(str) == PROG]
    lines.append(f"visit-index rows for program {PROG}: {len(v1026)}")
    for r in v1026.itertuples(index=False):
        lines.append("  visit row: " + ",".join(str(x) for x in r))
    v1026.to_csv(f"{W}/visit_index_1026.csv", index=False)
else:
    lines.append("visit index not found")
if stems:
    wk = f"{PREFIX}L2/{stems[0]}_wfi01_{sorted(cal.filt.unique())[0]}_wcs.asdf"
    try:
        ytxt, offs, fb, size = l3io.header(wk)
        wcs_meta = l3io.meta_bits(ytxt)
        for name in ("start_time", "end_time", "exposure_time", "mjd_mid",
                     "target_name", "program", "visit_id", "optical_element"):
            m = re.search(r"\b%s: (.+)" % name, ytxt)
            if m:
                wcs_meta[name] = m.group(1).strip()
        lines.append(f"wcs header {wk}: size {size} meta {wcs_meta}")
    except Exception as e:
        lines.append(f"wcs header read FAILED for {wk}: {type(e).__name__}: {e}")
# frames_new reuse summary (metadata only)
frp = "work/muse_1026skyflat/frames_new.csv"
if os.path.exists(frp):
    fr = pd.read_csv(frp, dtype=str)
    lines.append(f"frames_new reuse ({frp}): {len(fr)} rows, "
                 f"status counts {fr.status.value_counts().to_dict()}, "
                 f"badq non-empty {(fr.badq.fillna('').str.strip() != '').sum()}, "
                 f"exps {sorted(fr.exp.unique())}, dets {sorted(fr.det.unique())}")
else:
    lines.append(f"frames_new NOT FOUND at {frp}")
# Skydex index read-only parse (index NOT rebuilt)
idxp = "work/skydex_index/findings.csv"
idx_lines = []
if os.path.exists(idxp):
    with open(idxp, newline="") as fh:
        rd = list(csv.DictReader(fh))
    idx_lines.append(f"skydex index rows: {len(rd)} (read-only parse, index not rebuilt)")
    def has1026(r):
        return PROG in str(r.get("roman_programs", "")).split(";") or \
            PROG in str(r.get("identifiers", ""))
    r1026 = [r for r in rd if has1026(r)]
    idx_lines.append(f"index rows mentioning program 1026: {len(r1026)}")
    flat_hits = [r for r in rd if "flat" in str(r.get("id", "")).lower()
                 or "flat" in str(r.get("name", "")).lower()
                 or "gain" in str(r.get("id", "")).lower()]
    idx_lines.append(f"index rows with flat/gain in id or name: {len(flat_hits)}")
    for r in flat_hits[:40]:
        idx_lines.append(f"  flat/gain hit: {r.get('id')} | {r.get('name')}")
    pflat = [r for r in r1026 if "flat" in str(r.get("id", "")).lower()
             or "flat" in str(r.get("name", "")).lower()]
    idx_lines.append(f"index rows both program-1026 and flat/gain: {len(pflat)}")
    for r in pflat:
        idx_lines.append(f"  1026 flat hit: {r.get('id')} | {r.get('name')}")
    fp_hits = [r for r in rd if "flatpix" in str(r.get("id", "")).lower()
               or "per-pixel" in str(r.get("name", "")).lower()
               or "per pixel" in str(r.get("name", "")).lower()]
    idx_lines.append(f"index rows with flatpix/per-pixel in id or name: {len(fp_hits)}")
    for r in fp_hits[:40]:
        idx_lines.append(f"  flatpix hit: {r.get('id')} | {r.get('name')}")
else:
    idx_lines.append("skydex index findings.csv NOT FOUND")
lines += idx_lines
open(f"{W}/skydex_index_check.txt", "w").write("\n".join(idx_lines) + "\n")
branch = "B" if len(stems) <= 1 else "A"
lines.append(f"BRANCH = {branch} (distinct cal exposure stems = {len(stems)}; Branch B iff <=1 stem in the only filter)")
txt = "\n".join(lines)
open(f"{W}/audit_report.txt", "w").write(txt + "\n")
print(txt)
