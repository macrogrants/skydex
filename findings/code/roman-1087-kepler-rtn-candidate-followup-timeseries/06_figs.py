import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[v] = '1'
import glob
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image

ID = "roman-1087-kepler-rtn-candidate-followup-timeseries"
OUT = f"skydex/muse_rtnkep/{ID}"
os.makedirs(OUT, exist_ok=True)
df = pd.read_csv("work/muse_rtnkep/per_pixel.csv")

def save(fig, name):
    path = f"work/muse_rtnkep/{name}.png"
    fig.savefig(path, dpi=170, bbox_inches='tight')
    plt.close(fig)
    im = Image.open(path).convert("RGB")
    if im.width > 1100:
        im = im.resize((1100, int(im.height * 1100 / im.width)))
    webp = f"{OUT}/{name}.webp"
    im.save(webp, "WEBP", quality=82)
    print(webp, os.path.getsize(webp), "bytes")

GROUPS = ["rtn_candidate", "static_control", "quiet_control", "inverted_control"]
GLAB = {"rtn_candidate": "RTN candidates (kephotpix list, subsample)",
        "static_control": "static controls", "quiet_control": "quiet controls",
        "inverted_control": "inverted-static controls"}

# Fig1: seed-fraction distributions by group
bins = [-0.001, 0.0, 0.15, 0.35, 0.65, 0.85, 0.999, 1.001]
labels = ["0", "(0,.15]", "real-free?", "x", "y", "z", "1"]
fig, ax = plt.subplots(figsize=(9.2, 4.2))
for g in GROUPS:
    sub = df[df.group == g]
    h, _ = np.histogram(sub.frac_seed.dropna(), bins=[-0.001, 0.001, 0.15, 0.35, 0.65, 0.85, 0.999, 1.001])
    centers = [0, 0.075, 0.25, 0.5, 0.75, 0.925, 1.0]
    ax.plot(centers, h, marker="o", label=f"{GLAB[g]} (n={len(sub)})")
ax.set_xlabel("frac_seed over frozen exposure subsample (sig>=10 and local max)")
ax.set_ylabel("pixels")
ax.set_title("Follow-up seed fractions: candidates vs controls (1087 F146 stamp series)")
ax.legend(fontsize=8); ax.grid(alpha=0.3)
save(fig, "seedfrac_by_group")

# Fig2: classification counts by group (stacked)
CLASSES = ["persistent-high", "two-state-flip", "never-seed", "rare-seed", "near-threshold", "other-intermediate"]
fig, ax = plt.subplots(figsize=(9.2, 4.2))
x = np.arange(len(GROUPS))
bottom = np.zeros(len(GROUPS))
for c in CLASSES:
    vals = [int(((df.group == g) & (df.cls == c)).sum()) for g in GROUPS]
    ax.bar(x, vals, bottom=bottom, label=c)
    bottom += np.array(vals)
ax.set_xticks(x); ax.set_xticklabels([GLAB[g] for g in GROUPS], rotation=18, ha="right", fontsize=8)
ax.set_ylabel("pixels")
ax.set_title("Frozen state classes per group (candidates remain candidates)")
ax.legend(fontsize=8, ncol=2); ax.grid(axis="y", alpha=0.3)
save(fig, "classes_by_group")

# Fig3: candidate median_sig vs frac_seed, coloured by pattern; plus example series
cand = df[df.group == "rtn_candidate"]
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.4), gridspec_kw=dict(width_ratios=[1.25, 1.6]))
for pat, mk in [("A2B0", "o"), ("A0B2", "s")]:
    s = cand[cand.pattern == pat]
    ax1.scatter(s.median_sig.clip(-20, 80), s.frac_seed, s=14, marker=mk, alpha=0.7, label=f"pattern {pat}")
ax1.axhline(0.75, color="k", lw=0.8, ls="--"); ax1.axvline(10, color="k", lw=0.8, ls=":")
ax1.set_xlabel("median sig over subsample stamps"); ax1.set_ylabel("frac_seed")
ax1.set_title("Candidate amplitude/state summaries"); ax1.legend(fontsize=8); ax1.grid(alpha=0.3)
# example series: first 6 two-state-flip candidates by pixel_id, else first candidates
ex = cand[cand.cls == "two-state-flip"].sort_values("pixel_id").head(6)
if len(ex) < 6:
    extra = cand[~cand.pixel_id.isin(ex.pixel_id)].sort_values("pixel_id").head(6 - len(ex))
    ex = pd.concat([ex, extra])
wanted = {int(p): None for p in ex.pixel_id}
for f in sorted(glob.glob("work/muse_rtnkep/chunks/*.npz")):
    z = np.load(f)
    for pid, s in zip(z["pixel_id"].tolist(), z["sig"].tolist()):
        if int(pid) in wanted:
            if wanted[int(pid)] is None: wanted[int(pid)] = []
            wanted[int(pid)].append(float(s))
for i, r in enumerate(ex.itertuples()):
    ax2.plot(wanted[int(r.pixel_id)], marker="o", ms=3, lw=1,
             label=f"pix {int(r.pixel_id)} det{int(r.det)} {r.cls}")
ax2.axhline(10, color="k", lw=0.8, ls=":")
ax2.set_xlabel("subsample exposure index (chronological)")
ax2.set_ylabel("stamp sig")
ax2.set_title("Example candidate series (first by pixel_id in class)")
ax2.legend(fontsize=7, ncol=2); ax2.grid(alpha=0.3)
save(fig, "candidate_states")
print("FIGS DONE")
