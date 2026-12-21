from sky_utils import *
from scipy.constants import h, c, k, sigma, astronomical_unit, parsec
from scipy.optimize import brentq

D = 6.64e6 * parsec
L = 3.828e26


def bb(lam, T, lum=1):
    nu = c / (np.array(lam) * 1e-6)
    return (
        lum
        * L
        / (4 * np.pi * D**2)
        * np.pi
        * 2
        * h
        * nu**3
        / c**2
        / np.expm1(h * nu / (k * T))
        / (sigma * T**4)
        * 1e32
    )


def R(T, lum):
    return (lum * L / (4 * np.pi * sigma * T**4)) ** 0.5 / astronomical_unit


def solve(f1, f2):
    T = brentq(lambda t: bb(7.7, t) / bb(21.0, t) - f1 / f2, 50, 2000)
    lum = f2 / bb(21, T)
    return T, lum, R(T, lum)


lam = [0.54, 0.81, 2.15, 3.55, 4.49, 7.7, 21.0, 35.0, 70.0, 100.0]
if __name__ == "__main__":
    print(solve(8.2, 24.2), bb(lam, *solve(8.2, 24.2)[:2]))
    print(bb(lam, 2446, 39000))
    for T in (
        40,
        50,
        55,
        60,
        65,
        70,
        80,
        100,
        120,
        140,
        200,
        250,
        300,
        400,
        500,
        700,
        800,
        1000,
        1500,
        2000,
        2500,
        3000,
    ):
        print(
            T,
            np.round(bb([2.15, 3.55, 4.49, 7.7, 21.0, 70.0], T, 39000), 2),
            round(R(T, 39000), 1),
        )
    for T in (45, 50, 60, 65, 70):

        def rest(l):
            return solve(*(np.array([8.2, 24.2]) - bb([7.7, 21.0], T, l)))

        l = brentq(lambda l: l + rest(l)[1] - 39000, 0, min(39000, 24.1 / bb(21, T)))
        print("test", T, l, rest(l), R(T, l), bb([7.7, 21, 70], T, l))

if __name__ == "__main__":
    from scipy.special import gamma, zeta

    print("Modified blackbody: beta, T (K), integrated luminosity (solar units)")
    for beta in [0, 1, 1.5]:
        temp = brentq(
            lambda T: bb(7.7, T) / bb(21, T) * (21 / 7.7) ** beta - 8.2 / 24.2,
            100,
            1200,
        )
        factor = (
            (k * temp / (h * c / 21e-6)) ** beta
            * gamma(4 + beta)
            * zeta(4 + beta)
            / (gamma(4) * zeta(4))
        )
        print(beta, temp, 24.2 / bb(21, temp) * factor)
    print("Single BB with STScI aperture measurements", solve(8.179, 23.751))
    F = np.array([0.20, 2.22, 9.22, 9.56, 7.89])
    nu = c / (1e-6 * np.array(lam[:5]))
    area = 4 * np.pi * D**2 * 1e-32 / L
    print(
        "Trapezoids in frequency, then log frequency",
        -np.trapezoid(F, nu) * area,
        -np.trapezoid(F * nu, np.log(nu)) * area,
    )
    print(
        "70 micron fluxes of plotted models in microJy",
        bb(70, *solve(8.2, 24.2)[:2]),
        bb(70, 313.60859, 8748.95) + bb(70, 60, 30251.05),
    )
