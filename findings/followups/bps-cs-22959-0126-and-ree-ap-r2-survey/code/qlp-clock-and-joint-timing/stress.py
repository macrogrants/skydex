from fit import *

np.set_printoptions(suppress=True, linewidth=160, precision=3)
for i in (0, 1):
    d = make(src="correct", clock=i)
    for mode in (3, 7):
        v = fit(d, mode=mode)[0]
        t, j, x, y, w = d.T
        q = tw * (t - ref) / P
        z = (x + 1j * y) * np.exp(
            -1j
            * tw
            * (
                f0 * (v[6] * np.sin(q) + v[7] * np.cos(q)) / 86400
                - v[5] * 0.001 * (t - ref)
            )
        )
        print(
            i,
            mode,
            "phase",
            np.degrees(np.angle([np.sum((z * w * w)[j == k]) for k in range(7)])),
        )
    for g in [j < 4, j < 2, (j >= 2) & (j < 4), j >= 4]:
        print(i, fit(d[g])[0])
    if i:
        for j0 in range(7):
            print("omit", j0, fit(d[j != j0], drift=True)[0])
        for mode in (1, 3):
            for dr in [True, False]:
                vs = [
                    fit(d, mode=mode, start=[k, 14, -65, 0, -4 if dr else 0], drift=dr)[
                        0
                    ]
                    for k in np.arange(-5, 3, 0.2)
                ]
                print(mode, dr, min(vs, key=lambda x: x[0]))
