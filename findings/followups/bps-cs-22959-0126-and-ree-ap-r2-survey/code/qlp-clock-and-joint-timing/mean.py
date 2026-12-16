from fit import *

for src, clock in [("mean", 0), ("correct", 1)]:
    for k in range(4):
        d = make(k, clock, src=src)
        print(src, k, fit(d, season=True)[0][:5], fit(d)[0][:5])

d = make(src="correct", clock=1)
v = fit(d, season=True)[0]
print(
    "preferred, gain, nearby free period",
    v,
    fit(d, null=True, season=True)[0][0] - v[0],
    fit(d, season=True, free=True)[0],
)
print(
    "omit one sector",
    [fit(d[d[:, 1] != k], season=True, start=v[5:])[0][1] for k in range(7)],
)
