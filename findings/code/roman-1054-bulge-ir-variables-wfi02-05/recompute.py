"""Recompute every candidate's statistics from lightcurves.csv and candidates.csv (numpy + pandas only).
Run from the repository root:  python3 findings/code/roman-1054-bulge-ir-variables-wfi02-05/recompute.py

Per star: 5-95% amplitude, von Neumann eta, whether eta is below its detector's group-shuffle cut, and the fraction of
1,000 visit-group shuffles (10 groups of 5,5,5,5,5,2,2,2,2,2 exposures permuted as blocks) with eta at least as low.
Detector cuts were each set to give <= 1.0 false positive per permutation over that detector's field (20 permutations);
100 fresh permutations give 1.61 / 0.94 / 1.35 / 1.54 (about 5.4 in total, false_positives_fresh_permutations.txt).
Field-wide controls need every star on each detector, which is too large to attach (see the entry's Reproduce section)."""
import pathlib
import numpy as np
import pandas as pd

here = pathlib.Path(__file__).parent
CUT = {"02": 0.390, "03": 0.330, "04": 0.310, "05": 0.395}
lc = pd.read_csv(here / "lightcurves.csv", dtype={"det": str}).sort_values(["det", "star", "mjd_mid"])
cand = pd.read_csv(here / "candidates.csv", dtype={"det": str}).set_index(["det", "star"])
rng = np.random.default_rng(42)


def eta(m):
    return np.mean(np.diff(m) ** 2) / np.var(m)


rows = []
for det, d in lc.groupby("det"):
    t = np.sort(d.mjd_mid.unique()); grp = np.r_[0, np.cumsum(np.diff(t) * 24 > 10 / 60)]
    gmap = dict(zip(t, grp))
    for star, s in d.groupby("star"):
        m = s.mag_cal.to_numpy(); g = s.mjd_mid.map(gmap).to_numpy()
        blocks = [np.where(g == k)[0] for k in np.unique(g)]
        e = eta(m)
        sh = [eta(m[np.concatenate([blocks[i] for i in rng.permutation(len(blocks))])]) for _ in range(1000)]
        rows.append(dict(det=det, star=star, n=len(m), amp_5_95=np.subtract(*np.percentile(m, [95, 5])), eta=e,
                         below_cut=e < CUT[det], frac_group_shuffles_as_low=np.mean(np.array(sh) <= e),
                         tier=cand.loc[(det, star), "tier"]))
R = pd.DataFrame(rows)
print(R.round(4).to_string(index=False))
c = cand.reset_index()
print("\nmax |eta - candidates.csv|:", float(np.max(np.abs(R.set_index(["det", "star"]).eta - cand.eta_vonneumann))))
print("tiers:", R.tier.value_counts().to_dict(), "| claimed (strong only; lower-confidence passes are listed but not claimed):", int((R.tier == "strong").sum()))
print("largest per-star group-shuffle fraction among claimed:", R[R.tier == "strong"].frac_group_shuffles_as_low.max())
