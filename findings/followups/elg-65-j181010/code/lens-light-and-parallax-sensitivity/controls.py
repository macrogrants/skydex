from astro import *

D = raw("paper")
D = D[abs(D[:, 0] - 2669.521) > 0.02]
records = rows("reference")
refs = []
for i in sorted(set(r["source_id"] for r in records)):
    d = reference(records, i)
    t, ang, pf, y, e = d[:, :5].T
    X = base(t, np.radians(ang), pf, "35")
    r = y - X @ np.linalg.lstsq(X / e[:, None], y / e, rcond=None)[0]
    dist = np.abs(D[:, 0, None] - t)
    refs.append(np.where(dist.min(1) < 0.005, r[dist.argmin(1)], np.nan))
print("reference count", np.percentile(np.isfinite(refs).sum(0), [0, 50, 100]))
for choice in ["mean", "median"]:
    shift = (
        np.nanmedian(refs, axis=0) if choice == "median" else np.nanmean(refs, axis=0)
    )
    z = D.copy()
    z[:, 3] -= np.nan_to_num(shift)
    print(choice, "RMS", np.nanstd(shift), "gain theta", test(z)[[1, 7]])
# Formal chi-square null for two orientations, multiple testing and binomial limit
for k in [38.81, 34.66, 13.38]:
    print(k, chi2.sf(k, 2), min(1, 2 * 37 * chi2.sf(k, 2)))
print(1 - 0.05 ** (1 / 20000), 37 * (1 - 0.05 ** (1 / 20000)))
# same-day vs independent group influence
g = group(D[:, 0])
out = []
for i in np.unique(g):
    k = D[g != i]
    out.append([i, np.mean(D[g == i, 0]), *test(k)[[1, 7]]])
print("omit", len(out), np.min(out, 0), np.max(out, 0))
# statistical chance for unrelated source at the same brightness
s = pd.read_csv("source.csv")
for G in [18, 18.5, 19]:
    n = ((s.phot_g_mean_mag < G) & (s.source_id != 4064569754002986240)).sum()
    print(G, n, "within 10 mas (Poisson)", n * (0.010 / 21.6) ** 2)
