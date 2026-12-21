import numpy as np
from scipy.stats import chi2


def grid():
    m, g, k, c = np.loadtxt("sequence.csv", delimiter=",").T
    print("empirical", m)
    obsG = 17.01105 - 5 * np.log10(716.33 / 10) - 0.04
    obsK = 14.297 - 5 * np.log10(716.33 / 10) - 0.006
    print(
        "abs G,K",
        obsG,
        obsK,
        "inverse sequence",
        np.interp(obsG, g[::-1], m[::-1]),
        np.interp(obsK, k[::-1], m[::-1]),
    )
    for m2 in [1.454, 1.246]:
        print(
            "pair alone",
            m2,
            np.interp(m2 / 2, m, g) - 0.752575,
            np.interp(m2 / 2, m, k) - 0.752575,
        )
    print("p H0 8 dof", chi2.sf(37.3, 8))
    # isolated dwarf vs one or two ordinary components across wide mass and magnitude ranges
    a, b, d = np.ogrid[0.1:0.851:0.01, 0.1:0.851:0.01, 0.09:0.851:0.01]
    d = np.where(d < 0.095, 0, d)

    def flux(z, L):
        return np.where(z == 0, 0, 10 ** (-0.4 * np.interp(z, m, L)))

    A, B = flux(a, g), flux(b, g) + flux(d, g)
    Mg = -2.5 * np.log10(A + B)
    Mk = -2.5 * np.log10(flux(a, k) + flux(b, k) + flux(d, k))
    f = (
        (a + b + d)
        * ((b + d) / (a + b + d) - B / (A + B)) ** 2.0
        * abs((b + d) / (a + b + d) - B / (A + B))
    )
    mask = (abs(Mg - obsG) < 0.5) & (abs(Mk - obsK) < 0.5)
    for typ in [(d == 0), (d > 0)]:
        v = np.where(mask & typ, f, -1)
        ij = np.unravel_index(v.argmax(), v.shape)
        print(
            "max f",
            v[ij],
            a[ij[0], 0, 0],
            b[0, ij[1], 0],
            d[0, 0, ij[2]],
            Mg[ij],
            Mk[ij],
        )
    np.savez("grid.npz", mg=Mg[mask], mk=Mk[mask], f=f[mask], obs=[obsG, obsK])


if __name__ == "__main__":
    grid()
    q = np.genfromtxt(
        "phot.csv", delimiter=",", names=True, dtype=None, encoding="utf-8"
    )
    j = np.argmax(q["d"] / q["magerr"])
    print("ZTF sample, largest dimming by S/N", len(q), q[j])
