from fit import *

for src, k in [("correct", 1), ("phot", 0)]:
    for f in (129.1757, 302.8243):
        d = make(clock=k, src=src, f=f)
        for se in [True, False]:
            v = min(
                [
                    fit(d, season=se, f=f, start=[j, 0, 0, 0, 0, j, j])[0]
                    for j in range(-20, 21, 4)
                ],
                key=lambda x: x[0],
            )
            pred = fit(d, f=f, season=se, ret=True, start=v[5:])
            print(
                src,
                f,
                se,
                "power",
                round(np.sum(abs(pred * d[:, 4]) ** 2)),
                v.round(3),
                "phase",
                np.round(
                    [np.angle(np.mean(pred[d[:, 1] == j]), deg=True) for j in range(7)]
                ),
            )
