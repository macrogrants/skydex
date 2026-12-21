"""Sensitivity of the post-2014 color trend to aperture, epoch selection and control fields."""

from irac_test import *

tests = []
times = np.load("temporal1.npz")["year"][2:]
for method in ["ap", "psf", "core"]:
    for b in [1, 2]:
        arch = np.load(f"irac{b}.npz")
        stack = arch["diff"][2:]
        cor = 1.215 if b == 1 else 1.233

        def extract(d):
            if method == "ap":
                return apt(d, pts, 2.4, cor)
            if method == "psf":
                return psflux(d, pts, 1.8, 3.5) * 1.22
            return apt(d, pts, 1.5, 1.60)

        values = np.array([extract(im) for im in stack])
        values -= np.median(values[:, 1:], axis=1)[:, None]
        yy = []
        for i in range(-1, len(times)):
            keep = np.arange(len(times)) != i
            d = values[keep & (times < 2016)].mean(0) - values[
                keep & (times >= 2016)
            ].mean(0)
            yy.append(d - d[1:].mean())
        x = np.array(yy)
        if b == 1:
            v = x
        if b == 2:
            joint = (v + x) / 2.0
            for name, z in [("3.6", v), ("4.5", x), ("average", joint)]:
                a = z[0]
                aa = z[1:, 0]
                tests.append(
                    [
                        method,
                        name,
                        a[0],
                        np.min(aa),
                        np.max(aa),
                        np.std(a[1:]),
                        np.sum(a[1:] > a[0]),
                        len(a) - 1,
                        np.percentile(a[1:], 95),
                        np.corrcoef(v[0, 1:], x[0, 1:])[0, 1],
                    ]
                )
out = pd.DataFrame(
    tests, columns="method band tail lo_jack hi_jack std exceed n p95 corr".split()
)
print(out.round(3).to_string(index=False))
out.to_csv("tailcheck.csv", index=False)
