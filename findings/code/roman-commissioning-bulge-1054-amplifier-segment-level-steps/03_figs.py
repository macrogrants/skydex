"""muse_bulgegain 03_figs: figures for the segment-step census (frozen outputs).

NOT VIEWED by the agent (text-only): file sizes checked (<=150 KB) and the
numeric values that the figures encode are printed to figs_numbers.txt for
verification. The coordinator views the PNGs via scp.

fig_gates.png    (A) A_seg vs rotated control A_rowseg with the frozen 2x gate;
                 (B) A_seg vs block-shuffle floor with the frozen 2x gate;
                 (C) visit-split r_split vs shuffle p95 with the frozen 0.5 gate.
fig_profiles.png (A) census step profiles (per-filter median-A_seg groups +
                 planted group); (B) pixel-level real vs shifted-boundary step
                 profiles (subset groups); (C) planted recovery (census
                 differential + pixel differential vs planted steps);
                 (D) per-filter amplitude summary (real, rotated, shuffle floor).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(ROOT)
W = "work/muse_bulgegain"
FILTS = ["F062", "F087", "F106", "F129", "F146", "F158", "F184", "F213"]
FWL = {"F062": 0.62, "F087": 0.87, "F106": 1.06, "F129": 1.29,
       "F146": 1.46, "F158": 1.58, "F184": 1.84, "F213": 2.13}
SUBSET = [("F062", "wfi02"), ("F087", "wfi12"), ("F106", "wfi13"), ("F129", "wfi02"),
          ("F146", "wfi01"), ("F158", "wfi03"), ("F184", "wfi08"), ("F213", "wfi03"),
          ("F062", "wfi01")]
PLANT_GROUP = ("F062", "wfi01")

g = pd.read_csv(f"{W}/census_groups.csv")
st = pd.read_csv(f"{W}/census_steps.csv")
store = np.load(f"{W}/census_store.npz")
numbers = []


def num(line):
    numbers.append(line)
    print(line, flush=True)


def mad143(x):
    x = np.asarray(x, float)
    return 1.4826 * float(np.nanmedian(np.abs(x - np.nanmedian(x))))


def main():
    # ---------------- fig_gates ----------------
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.6))
    sub_keys = set(SUBSET)
    issub = (g.filt + " " + g.det).isin([f + " " + d for f, d in SUBSET]).values
    ax = axes[0]
    ax.loglog(g.A_rowseg * 1e3, g.A_seg * 1e3, ".", ms=3, color="#888", label="144 groups")
    ax.loglog(g.A_rowseg[issub] * 1e3, g.A_seg[issub] * 1e3, "*", ms=7, color="#d62728", label="pixel subset")
    lim = [3e-3, 60e-3 * 2]
    ax.plot(lim, lim, "k--", lw=0.8)
    ax.plot(lim, np.array(lim) / 2, "r--", lw=0.8, label="frozen gate A_seg > 2 A_row")
    ax.set_xlabel("rotated control A_rowseg (x1e-3)")
    ax.set_ylabel("A_seg (x1e-3)")
    ax.set_title("(A) real vs rotated fake boundaries")
    ax.legend(fontsize=6)
    ax = axes[1]
    ax.loglog(g.A_sh_med * 1e3, g.A_seg * 1e3, ".", ms=3, color="#888")
    ax.loglog(g.A_sh_med[issub] * 1e3, g.A_seg[issub] * 1e3, "*", ms=7, color="#d62728")
    ax.plot(lim, lim, "k--", lw=0.8)
    ax.plot(lim, np.array(lim) * 2, "r--", lw=0.8, label="frozen gate A_seg > 2 floor")
    ax.set_xlabel("block-shuffle floor (x1e-3)")
    ax.set_ylabel("A_seg (x1e-3)")
    ax.set_title("(B) real vs shuffle floor")
    ax.legend(fontsize=6)
    ax = axes[2]
    ax.plot(g.r_sh_p95, g.r_split, ".", ms=3, color="#888")
    ax.plot(g.r_sh_p95[issub], g.r_split[issub], "*", ms=7, color="#d62728")
    ax.axhline(0.5, color="r", ls="--", lw=0.8, label="frozen r_split >= 0.5")
    lim2 = [-1.05, 1.05]
    ax.plot(lim2, lim2, "k--", lw=0.8)
    ax.set_xlabel("shuffle r p95")
    ax.set_ylabel("visit-split r_split")
    ax.set_title("(C) reproducibility vs null")
    ax.legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(f"{W}/fig_gates.png", dpi=110)
    plt.close(fig)
    num("fig_gates: groups above 2x rotated gate: %d; above 2x shuffle gate: %d; r_split>=0.5: %d" %
        (int((g.A_seg > 2 * g.A_rowseg).sum()), int((g.A_seg > 2 * g.A_sh_med).sum()),
         int((g.r_split >= 0.5).sum())))

    # ---------------- fig_profiles ----------------
    fig, axes = plt.subplots(2, 2, figsize=(9.0, 5.6))
    ax = axes[0][0]
    for (f, d) in SUBSET[:-1]:
        s = store[f"st__{f}__{d}"] * 1e3
        ax.plot(np.arange(31), s, "-", lw=0.8, alpha=0.8, label=f"{f} {d}")
    s = store[f"st__{PLANT_GROUP[0]}__{PLANT_GROUP[1]}"] * 1e3
    ax.plot(np.arange(31), s, "k-", lw=1.6, label="F062 wfi01 (planted grp)")
    ax.axhline(0, color="k", lw=0.5)
    ax.set_xlabel("boundary index c (cal x = 128(c+1)-4)")
    ax.set_ylabel("step (fractional x1e-3)")
    ax.set_title("(A) census step profiles (per-filter median groups)")
    ax.legend(fontsize=5, ncol=2)
    ax = axes[0][1]
    ps = np.load(f"{W}/pixel_store.npz")
    for (f, d) in SUBSET:
        ax.plot(np.arange(31), ps[f"st__{f}__{d}"] * 1e3, "-", lw=0.6, alpha=0.5)
        ax.plot(np.arange(31), ps[f"stsh__{f}__{d}"] * 1e3, ":", lw=0.6, alpha=0.5)
    ax.axhline(0, color="k", lw=0.5)
    ax.set_xlabel("boundary index c")
    ax.set_ylabel("step (fractional x1e-3)")
    ax.set_title("(B) pixel-level: real (solid) vs shifted fake boundaries (dotted)")
    ax = axes[1][0]
    diff = store["planted_diff"] * 1e3
    pst = store["plant_steps"] * 1e3
    ax.step(np.arange(31), pst, where="mid", color="k", lw=1.2, label="planted steps")
    ax.plot(np.arange(31), diff, "o-", ms=2.5, lw=0.8, color="#2471a3", label="census differential")
    if "plant_diff" in ps:
        ax.plot(np.arange(31), ps["plant_diff"] * 1e3, "s--", ms=2.5, lw=0.8, color="#d62728",
                label="pixel differential")
    ax.axhline(0, color="k", lw=0.5)
    ax.set_xlabel("boundary index c")
    ax.set_ylabel("step (fractional x1e-3)")
    ax.set_title("(C) planted recovery (alternating 1e-3 per channel)")
    ax.legend(fontsize=6)
    ax = axes[1][1]
    xs = []
    for f in FILTS:
        xs.append(FWL[f])
    med_real = [g[g.filt == f].A_seg.median() * 1e3 for f in FILTS]
    med_row = [g[g.filt == f].A_rowseg.median() * 1e3 for f in FILTS]
    med_sh = [g[g.filt == f].A_sh_med.median() * 1e3 for f in FILTS]
    mad_real = [mad143(g[g.filt == f].A_seg * 1e3) for f in FILTS]
    ax.errorbar(np.array(xs) - 0.015, med_real, yerr=mad_real, fmt="o-", ms=4, lw=1, color="#2471a3",
                label="A_seg (real boundaries)")
    ax.plot(xs, med_row, "s--", ms=4, lw=1, color="#2ca02c", label="A_rowseg (rotated control)")
    ax.plot(xs, med_sh, "^:", ms=4, lw=1, color="#d62728", label="shuffle floor")
    ax.set_xlabel("filter wavelength (micron)")
    ax.set_ylabel("amplitude (fractional x1e-3)")
    ax.set_title("(D) per-filter medians over 18 detectors")
    ax.legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(f"{W}/fig_profiles.png", dpi=58)
    plt.close(fig)
    num("fig_profiles (D) per-filter medians (x1e-3): real %s" %
        " ".join("%.2f" % v for v in med_real))
    num("fig_profiles (D) rotated %s" % " ".join("%.2f" % v for v in med_row))
    num("fig_profiles (D) shuffle %s" % " ".join("%.2f" % v for v in med_sh))

    for nm in ("fig_gates.png", "fig_profiles.png"):
        sz = os.stat(f"{W}/{nm}").st_size
        num("%s size %d bytes (limit 150000: %s)" % (nm, sz, "OK" if sz <= 150000 else "OVER"))
    with open(f"{W}/figs_numbers.txt", "w") as f:
        f.write("\n".join(numbers) + "\n")
    print("FIGS_DONE", flush=True)


if __name__ == "__main__":
    main()
