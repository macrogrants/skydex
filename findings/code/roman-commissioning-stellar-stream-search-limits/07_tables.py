"""Aggregate search summaries + peaks + injections into tables and a maxima figure.
usage: 07_tables.py  (run after searches/injections; tolerant of missing files)"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
os.makedirs("work/muse_streams/results", exist_ok=True)
rows = []
for f in sorted(glob.glob("work/muse_streams/search/*_summary.csv")):
    d = pd.read_csv(f); rows.append(d)
if rows:
    A = pd.concat(rows, ignore_index=True)
    A.to_csv("work/muse_streams/results/all_search_summary.csv", index=False)
    print(A.to_string())
    # figure: maxima by group
    fig, ax = plt.subplots(figsize=(10, 4.5))
    x = 0
    for (prog, sample), g in A.groupby(["prog", "sample"]):
        for tagpref, color in [("real", "k"), ("blockrot", "tab:red"), ("localshuffle", "tab:blue"), ("colourshuffle", "tab:green")]:
            sub = g[g.tag.str.startswith(tagpref)]
            if len(sub):
                ax.scatter(np.full(len(sub), x) + np.random.default_rng(0).normal(0, 0.06, len(sub)),
                           sub.maxS, c=color, s=18, label=tagpref if x == 0 else None)
        ax.axhline(6.5, color="gray", ls="--", lw=0.8)
        x += 1
    ax.set_xticks(range(x)); ax.set_xticklabels(["%s %s" % k for k in A.groupby(["prog", "sample"]).groups.keys()], rotation=30, ha="right")
    ax.set_ylabel("maximum S per realisation"); ax.set_title("muse_streams: real vs control maxima (dashed = frozen S=6.5)")
    ax.legend(fontsize=8); fig.tight_layout()
    fig.savefig("work/muse_streams/results/maxima.png", dpi=110); plt.close(fig)
    print("wrote results/all_search_summary.csv and results/maxima.png")
for f in sorted(glob.glob("work/muse_streams/inject/*.csv")):
    d = pd.read_csv(f)
    print("\n", f)
    print(d.groupby(["Ninj", "sigma"]).recovered.agg(["mean", "count"]).to_string())
