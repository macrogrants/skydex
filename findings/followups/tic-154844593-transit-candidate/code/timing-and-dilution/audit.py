"""Run from SkyDex root with Python 3 and NumPy. Times are minutes."""
import hashlib
import json
from pathlib import Path
import numpy as np

TIC = "154844593"
path = Path(f"findings/code/tic-{TIC}-transit-candidate/archival/fit_{TIC}.json")
data = path.read_bytes()
print(path, hashlib.sha256(data).hexdigest())
table = json.loads(data)
rows = [r for r in table["epochs"] if not r["at_edge"] and r["dchi2_vs_flat"] > 9]
assert len(rows) == table["timing"]["n_epochs"]
n, sector, y, err = (np.array([r[k] for r in rows]) for k in
                     ("cycle", "sector", "o_minus_c_min", "err_min"))
err = np.maximum(err, 0.5)
X = np.column_stack([np.ones(len(n)), n, n % 2])
all_rows = np.ones(len(n), dtype=bool)


def fit(mask, p, times=y):
    a = X[mask, :p] / err[mask, None]
    b = times[mask] / err[mask]
    coef, _, rank, _ = np.linalg.lstsq(a, b, rcond=None)
    assert rank == p
    cov = np.linalg.inv(a.T @ a)
    chi2 = np.sum((b - a @ coef)**2)
    return coef, cov, chi2


# Linear and alternating synthetic controls on the observed sampling.
for offset in (0, 5):
    beta, _, _ = fit(all_rows, 3, X @ [2, 0.01, offset])
    np.testing.assert_allclose(beta, [2, 0.01, offset], atol=1e-8)


def report(label, mask):
    linear, _, chi = fit(mask, 2)
    beta, cov, alt = fit(mask, 3)
    scale = max(1, np.sqrt(chi / (mask.sum() - 2)))
    uncertainty = scale * np.sqrt(cov[2, 2])
    print(f"{label:14} {mask.sum():2} {chi:6.2f} {alt:6.2f} {beta[2]:+6.2f} {uncertainty:5.2f}")
    return linear, chi


print("omitted         N   chiL   chiA    odd-even  scaled_err")
line, chi = report("none", all_rows)
assert round(float(chi), 1) == table["timing"]["chi2_linear"]
resid = y - X[:, :2] @ line
means = [np.average(resid[n % 2 == j], weights=err[n % 2 == j]**-2) for j in (1, 0)]
assert round(float(means[0] - means[1]), 1) == table["timing"]["odd_minus_even_min"][0]
for cycle in n:
    report(f"cycle {cycle}", n != cycle)
for s in np.unique(sector):
    report(f"sector {s}", sector != s)

# Predict each sector mean from all other sectors, with common fit uncertainty.
print("sector  observed-minus-linear(min)  formal_err  RMS_linear  RMS_alternating")
for s in np.unique(sector):
    test = sector == s
    weights = err[test]**-2
    rms = []
    for p in (2, 3):
        coef, cov, _ = fit(~test, p)
        design = X[test, :p]
        delta = y[test] - design @ coef
        rms.append(np.sqrt(np.mean(delta**2)))
        if p == 2:
            xbar = np.average(design, axis=0, weights=weights)
            mean = np.average(delta, weights=weights)
            sigma = np.sqrt(1 / weights.sum() + xbar @ cov @ xbar)
    print(f"{s:4} {mean:+8.2f} {sigma:8.2f} {rms[0]:8.2f} {rms[1]:8.2f}")
