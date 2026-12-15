from stats import analyze, root
import numpy as np, csv
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter1d

fig, axes = plt.subplots(3, 1, figsize=(7, 10), layout="constrained")
colors = ["#234b82", "#c44824", "#008277", "#83549a"]
names = ["Halo", "Moderate SN", "Cluster", "Fast SN"]
out = []
for case in ['590', '591', '590x']:
    rows, f, w = analyze(case, False)
    z = dict(np.load(root / ("00" + case[2] + ".npz")))
    ev = {(r["size"], r["model"]): r["evidence"] for r in rows}
    for size in ["broadg", "ordinary", "lowg", "fid"]:
        for key in ["launch300", "launch100", "launch10", "extended", "annulus"]:
            C = (z[key] * z["vol"][:, None]).mean(0)
            tags = (
                [m + key[6:] for m in ["SN", "dyn", "fast"]]
                if key.startswith("launch")
                else ["SN" + key]
            )
            ratios = np.array(
                [ev[size, m] / C[i] / ev[size, "halo"] for i, m in enumerate(tags)]
            )
            row = dict(
                run=case,
                size=size,
                source=key,
                hot_factor=ev[size, "hotHalo"] / ev[size, "halo"],
                **dict(zip(names[1:], ratios)),
            )
            if key == "launch300":
                for a in [0.001, 0.01, 0.1]:
                    scores = np.r_[1, ratios * [a, a, a / 10]]
                    row.update(
                        {
                            name + str(a): p
                            for name, p in zip(names, scores / scores.sum())
                        }
                    )
            out.append(row)
            if size == "broadg" or (key == "launch300" and case in ["590", "600"]):
                print(case, size, key, ratios.round(3), round(row["hot_factor"], 2))
    if case not in ["590", "600"]:
        continue
    j = 0
    for r in rows:
        if r["size"] == "broadg" and r["model"] in [
            "RV250",
            "RV100",
            "RV500",
            "halo",
            "SN300",
            "fast300",
            "dyn300",
        ]:
            print(
                r["model"],
                *[
                    round(r[a], 3)
                    for a in "ess d16 d50 d84 rv16 rv50 rv84 speed50 prograde unbound disk10 disk100 disk300 time50 kick50 drift".split()
                ],
            )
    ax, bx, cx = axes
    ax.set_title("ELG–" + case[:2], size=16, weight="bold", loc="left")
    bins = np.arange(-3000, 3010, 10)
    times = np.geomspace(0.1, 300, 400)
    t = f["firstdisk"][:, 0]
    order = np.argsort(t)
    for i, m in enumerate(["halo", "SN300", "dyn300", "fast300"]):
        weight = w["broadg_" + m]
        hist = np.histogram(f["rv"], bins=bins, weights=weight)[0]
        ax.plot(
            bins[:-1] + 5,
            gaussian_filter1d(hist, 2.5) * 10,
            label=names[i],
            color=colors[i],
            lw=2,
            ls="--" if i == 2 else "-",
        )
    for i, m in enumerate(["halo", "SN300", "RV250"]):
        y = np.r_[0, w["broadg_" + m][order].cumsum()][
            np.searchsorted(t[order], times, side="right")
        ]
        bx.semilogx(
            times,
            y * 100,
            label=["Halo", "Moderate SN", "RV σ = 250"][i],
            color=(colors + ["#555555"])[i if i < 2 else 4],
            lw=2,
            ls="--" if i == 2 else "-",
        )
    a = np.geomspace(0.0001, 1, 200)
    L = next(r for r in out if r["run"] == case)
    scores = np.array(
        [a * 0 + 1, a * L[names[1]], a * L[names[2]], a * L[names[3]] / 10]
    )
    for i, y in enumerate(scores / scores.sum(0)):
        cx.semilogx(a, y * 100, color=colors[i], lw=2, label=names[i])
    ax.set(xlim=(-1100, 2000), xlabel="Systemic radial velocity (km/s)")
    bx.set(xlim=(0.1, 300), ylim=(-2, 103), xlabel="Lookback time (Myr)")
    cx.set(
        xlim=(0.0001, 1),
        ylim=(-2, 103),
        xlabel="Assumed local moderate SN / halo abundance",
    )
    for axis, label in zip(
        [ax, bx, cx],
        ["Density per 100 km/s", "Disk crossing by time (%)", "Model share (%)"],
    ):
        axis.grid(alpha=0.18)
        axis.spines[["right", "top"]].set_visible(False)
        if j == 0:
            axis.set_ylabel(label)
        if j == 0 and axis != cx:
            axis.legend(frameon=False, fontsize=9)
fig.supxlabel("Disk crossings at 3–15 kpc  •  Cluster abundance = moderate SN, fast SN = one tenth",fontsize=10)
from io import BytesIO
from PIL import Image
buf = BytesIO()
fig.savefig(buf,format="png",dpi=160)
Image.open(buf).convert("RGB").save(root / "traceback.webp",quality=89)
with open(root / "comparison.csv", "w", newline="") as h:
    wr = csv.DictWriter(h, fieldnames=list(out[0]))
    wr.writeheader()
    wr.writerows(out)
