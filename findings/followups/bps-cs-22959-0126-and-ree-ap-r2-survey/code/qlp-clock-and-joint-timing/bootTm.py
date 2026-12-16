from fit import *

rng = np.random.default_rng(4571)


def boot(d, season, n=600):
    v = fit(d, season=season)[0]
    pred = fit(d, season=season, ret=True, start=v[5:])
    res = d[:, 2] + 1j * d[:, 3] - pred
    b = []
    for i in range(n):
        ix = np.unique(
            np.floor((d[:, 0] + rng.uniform(0, 3)) / 3), return_inverse=True
        )[1]
        z = pred + res * rng.choice([-1, 1], ix.max() + 1)[ix]
        h = d.copy()
        h[:, 2] = z.real
        h[:, 3] = z.imag
        b.append(fit(h, season=season, start=v[5:])[0])
    return np.array(b)


for name, src, k, se in [
    ("new", "correct", 1, True),
    ("pixel", "phot", 0, True),
    ("orig", "correct", 0, False),
    ("fixed", "correct", 1, False),
]:
    d = make(src=src, clock=k)
    b = boot(d, se)
    np.save(name, b)
    print(
        name,
        np.percentile(b[:, [1, 3]], [2.5, 16, 50, 84, 97.5], axis=0).round(2),
        flush=True,
    )
