"""Build the Skydex limits entry (or candidate entry if a group passes; see verdicts csv/manual).
Reads work/muse_streams/search summaries, pixel groups/checks, injections. Writes
skydex/muse_streams/roman-commissioning-stellar-stream-search-limits/ entry + tables.txt + webp figures.
Verdict classification of pixel groups is supplied in work/muse_streams/pixel/verdicts.csv
(columns prog,sample,group,verdict,note) written after manual inspection of panels.
usage: 08_make_entry.py"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, numpy as np, pandas as pd
ID = "roman-commissioning-stellar-stream-search-limits"
S = "skydex/muse_streams/%s" % ID
os.makedirs(S, exist_ok=True)
summ = pd.concat([pd.read_csv(f) for f in sorted(glob.glob("work/muse_streams/search/*_summary.csv"))], ignore_index=True)
def mx(prog, sample, pref):
    d = summ[(summ.prog.astype(str) == prog) & (summ["sample"] == sample) & (summ.tag.str.startswith(pref))]
    return d.maxS.max() if len(d) else np.nan
def cnt(prog, sample, pref):
    d = summ[(summ.prog == prog) & (summ["sample"] == sample) & (summ.tag.str.startswith(pref))]
    return len(d)
lines = []
lines.append("muse_streams search summary (all numbers from frozen RULES.md run, 2026-12-12)")
lines.append("")
for prog in ("1049", "1062", "1084"):
    for sample in ("all", "colour"):
        if not len(summ[(summ.prog.astype(str) == prog) & (summ["sample"] == sample)]): continue
        lines.append("### prog %s sample %s" % (prog, sample))
        sub = summ[(summ.prog.astype(str) == prog) & (summ["sample"] == sample)]
        for _, r in sub.iterrows():
            lines.append("%s maxS=%.2f N=%s mu=%.1f L=%s W=%s theta=%s" % (r.tag, r.maxS, r.N, r.mu, r.L, r.W, r.theta))
        lines.append("")
verd = None
vp = "work/muse_streams/pixel/verdicts.csv"
if os.path.exists(vp):
    verd = pd.read_csv(vp)
    lines.append("### pixel verdicts")
    lines.append(verd.to_string(index=False))
    lines.append("")
for f in sorted(glob.glob("work/muse_streams/inject/*.csv")):
    d = pd.read_csv(f)
    lines.append("### injections %s" % f)
    lines.append(d.groupby(["Ninj", "sigma"]).recovered.agg(["mean", "count"]).to_string())
    lines.append("")
open(S + "/tables.txt", "w").write("\n".join(lines))
print("wrote tables.txt; verdicts:", None if verd is None else verd.verdict.value_counts().to_dict())
print("maxima real/blockrot/jitter/colourshuf per field-sample:")
for prog in ("1049", "1062", "1084"):
    for sample in ("all", "colour"):
        print(prog, sample, [mx(prog, sample, p) for p in ("real", "blockrot", "localshuffle", "colourshuffle")])
