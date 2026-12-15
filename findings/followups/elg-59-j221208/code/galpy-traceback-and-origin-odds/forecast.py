from stats import analyze, root
import numpy as np, csv

rows = []
for case in ["590"]:
    rec, f, w = analyze(case, False)
    z = dict(np.load(root / "000.npz"))
    C = (z["launch300"] * z["vol"][:, None]).mean(0)
    for size in ["broadg", "ordinary"]:
        ev = {r["model"]: r["evidence"] for r in rec if r["size"] == size}
        for m in ["halo", "SN300", "dyn300", "fast300"]:
            wt = w[size + "_" + m]
            if size == "broadg":
                print(
                    case,
                    m,
                    "drift > 0.001",
                    wt @ (f["drift"] > 0.001),
                    "annulus",
                    ev["SNannulus"] / ev["SN300"],
                )
        for rv in range(-600, 801, 25):
            pdf = np.exp(-0.5 * ((rv - f["rv"]) / 30) ** 2)
            y = {
                m: ev[m] * (w[size + "_" + m] @ pdf)
                for m in ["halo", "SN300", "dyn300", "fast300"]
            }
            ess = lambda m: (
                (w[size + "_" + m] @ pdf) ** 2 / np.sum((w[size + "_" + m] * pdf) ** 2)
            )
            row = dict(
                target=case[:2],
                size=size,
                rv=rv,
                halo_ess=ess("halo"),
                SN_ess=ess("SN300"),
                moderate_SN_vs_halo=y["SN300"] / C[0] / y["halo"]
                if min(ess("halo"), ess("SN300")) > 20
                else np.nan,
            )
            rows.append(row)
            if rv in (
                [-300, -200, -100, 0, 100]
                if case == "590"
                else [200, 300, 350, 400, 450, 500]
            ):
                print(size, rv, round(row["moderate_SN_vs_halo"], 3))
with open(root / "forecast.csv", "w", newline="") as h:
    wr = csv.DictWriter(h, fieldnames=list(rows[0]))
    wr.writeheader()
    wr.writerows(rows)
