from model import *

# Keep the controls at transit resolution and the ground series at daily resolution.
records = rows("controls")
with open("reference.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["source_id", "t", "psi", "pf", "y", "e"])
    for i in sorted(set(r["source_id"] for r in records)):
        for r in raw("all", [r for r in records if r["source_id"] == i]):
            w.writerow([i, *r[:5]])
with open("daily.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["pipeline", "site", "t", "flux", "error"])
    for mode in ["pysis", "diapl"]:
        for k in "CSA":
            for row in np.array(ground(k, mode)).T:
                w.writerow([mode, k, *row])
