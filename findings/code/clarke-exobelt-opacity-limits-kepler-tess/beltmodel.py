"""Planet and Clarke-exobelt transit models.

Belt model: Socas-Navarro (2018, ApJ 855, 110), Section 2.
  A thin cylindrical surface of radius r_C around the planet, of height 2 w = 2 r_C sin(gamma)
  (satellite orbital inclinations up to gamma; the height 2 r sin(gamma) is the convention his figures
  reproduce and the one Sallmen, Korpela & Crawford-Taylor 2019 state explicitly), with face-on
  opacity chi0.  A surface element at azimuth phi seen with the belt plane inclined by i to the sky
  has line-of-sight opacity  chi = chi0 sec(phi) csc(i)   (his eq. 1)  and the effective area is
  d(alpha) = y(x) chi(x) dx  (his eq. 2).  Because the projected area of an element is
  dA |cos(phi) sin(i)|, every surface element removes chi0 dA of starlight whatever the orientation
  (optically thin regime, chi0 << 1; the paper's results "scale with chi0").  The belt is therefore
  represented here by a cloud of surface points carrying weight chi0 dA, projected on the sky;
  points that fall on the planet's disc are dropped (hidden behind it, or in front of light the
  planet already blocks).  Unlike the paper this includes limb darkening and impact parameter.
  Not included: saturation chi -> 1 within |cos(phi) sin(i)| < chi0 of the edge (negligible for
  chi0 < 1e-2), and any thickness or eccentricity of the belt.
"""
import numpy as np
import batman


def aR_from_T14(T14, P, k, b):
    s = np.sin(np.pi * T14 / P)
    return np.sqrt(max((1 + k) ** 2 - b ** 2, 1e-8) / s ** 2 + b ** 2)


def q_to_u(q1, q2):
    s = np.sqrt(q1)
    return 2 * s * q2, s * (1 - 2 * q2)


def u_to_q(u1, u2):
    q1 = (u1 + u2) ** 2
    return q1, (u1 / (2 * (u1 + u2)) if (u1 + u2) > 0 else 0.5)


def planet_depth(tau, P, k, aR, b, u1, u2):
    """1 - flux of an opaque planet, circular orbit, quadratic limb darkening. tau in days from mid-transit."""
    p = batman.TransitParams()
    p.t0 = 0.0; p.per = P; p.rp = k; p.a = aR
    p.inc = np.degrees(np.arccos(min(b / aR, 1.0))); p.ecc = 0.0; p.w = 90.0
    p.u = [u1, u2]; p.limb_dark = "quadratic"
    m = batman.TransitModel(p, np.ascontiguousarray(tau, dtype=float))
    return 1.0 - m.light_curve(p)


def belt_cloud(r, k, gamma_deg=15.0, inc_deg=80.0, tilt_deg=0.0, nphi=360, nz=5):
    """Sky positions (stellar radii, relative to planet centre) and weights of belt surface points.
    r, k in stellar radii.  Weight = dA / pi  (so a uniform star gives blocked fraction chi0 * sum(w))."""
    h = 2 * r * np.sin(np.radians(gamma_deg))
    phi = (np.arange(nphi) + 0.5) * 2 * np.pi / nphi
    zz = (np.arange(nz) + 0.5) / nz * h - h / 2
    PH, ZZ = np.meshgrid(phi, zz)
    i = np.radians(inc_deg)
    x0 = r * np.cos(PH)
    y0 = r * np.sin(PH) * np.cos(i) + ZZ * np.sin(i)
    t = np.radians(tilt_deg)
    x = x0 * np.cos(t) - y0 * np.sin(t)
    y = x0 * np.sin(t) + y0 * np.cos(t)
    w = np.full(x.shape, r * (2 * np.pi / nphi) * (h / nz) / np.pi)
    keep = (x ** 2 + y ** 2) > k ** 2
    return x[keep], y[keep], w[keep]


def belt_absorption(tau, P, k, aR, b, u1, u2, r, gamma_deg=15.0, inc_deg=80.0, tilt_deg=0.0, nphi=360, nz=5):
    """Fraction of stellar flux removed per unit chi0, B(tau).  r in stellar radii."""
    x, y, w = belt_cloud(r, k, gamma_deg, inc_deg, tilt_deg, nphi, nz)
    tau = np.asarray(tau, float)
    ph = 2 * np.pi * tau / P
    X = aR * np.sin(ph); Y = b * np.cos(ph)
    front = np.cos(ph) > 0
    out = np.zeros(tau.size)
    near = np.where(front & (np.abs(X) < 1 + r + 1e-6))[0]
    norm = 1 - u1 / 3 - u2 / 6
    for c in np.array_split(near, max(1, near.size * x.size // 4_000_000 + 1)):
        if c.size == 0: continue
        rho2 = (X[c, None] + x[None, :]) ** 2 + (Y[c, None] + y[None, :]) ** 2
        ins = rho2 < 1
        mu = np.sqrt(np.where(ins, 1 - rho2, 0.0))
        I = np.where(ins, (1 - u1 * (1 - mu) - u2 * (1 - mu) ** 2) / norm, 0.0)
        out[c] = I @ w
    return out


def boxcar(y, n):
    """Centred running mean over n (odd) samples; edges use the available samples."""
    if n <= 1: return y
    c = np.cumsum(np.concatenate([[0.0], y]))
    h = n // 2
    i0 = np.clip(np.arange(y.size) - h, 0, y.size); i1 = np.clip(np.arange(y.size) + h + 1, 0, y.size)
    return (c[i1] - c[i0]) / (i1 - i0)


class Templates:
    """Exposure-integrated model curves on a fine grid of tau, interpolated to data times."""

    def __init__(self, P, half_window, exp_days, nsub=5):
        self.P = P
        if nsub % 2 == 0: nsub += 1
        self.nsub = nsub
        self.dt = exp_days / nsub
        n = int(np.ceil((half_window + 2 * exp_days) / self.dt))
        self.grid = np.arange(-n, n + 1) * self.dt

    def planet(self, k, T14, b, u1, u2):
        aR = aR_from_T14(T14, self.P, k, b)
        if getattr(self, "_m", None) is None:
            p = batman.TransitParams()
            p.t0 = 0.0; p.per = self.P; p.rp = k; p.a = aR; p.inc = 90.0; p.ecc = 0.0; p.w = 90.0
            p.u = [u1, u2]; p.limb_dark = "quadratic"
            self._p = p; self._m = batman.TransitModel(p, np.ascontiguousarray(self.grid), fac=1e-3)
        p = self._p
        p.rp = k; p.a = aR; p.inc = float(np.degrees(np.arccos(min(b / aR, 1.0)))); p.u = [u1, u2]
        return boxcar(1.0 - self._m.light_curve(p), self.nsub)

    def belt(self, k, T14, b, u1, u2, r, **kw):
        aR = aR_from_T14(T14, self.P, k, b)
        return boxcar(belt_absorption(self.grid, self.P, k, aR, b, u1, u2, r, **kw), self.nsub)

    def at(self, curve, tau):
        return np.interp(tau, self.grid, curve, left=0.0, right=0.0)


if __name__ == "__main__":
    # Check against Socas-Navarro (2018) Fig. 4: Earth-Sun, chi0 = 1e-3, gamma = 20 deg, i = 70 deg, no limb
    # darkening, b = 0.  His figure shows the planet-only depth 0.83e-4 and a mid-transit depth 0.875e-4,
    # i.e. the belt adds about 4.5 ppm, starting about 0.4 h before planet ingress.
    P = 365.25; k = 6378.1 / 695700.0; aR = 215.0; r = 6.61 * k
    tau = np.linspace(-0.35, 0.35, 4001)
    B = belt_absorption(tau, P, k, aR, 0.0, 0.0, 0.0, r, gamma_deg=20, inc_deg=70)
    D = planet_depth(tau, P, k, aR, 0.0, 0.0, 0.0)
    print("planet depth ppm", D.max() * 1e6, " belt mid-transit ppm for chi0=1e-3:", 1e-3 * B[2000] * 1e6)
    on = tau[B > 0]; pl = tau[D > 0]
    print("belt leads planet first contact by (h):", (pl.min() - on.min()) * 24)
    print("analytic full-belt area/pi R*^2 x chi0 (ppm):", 1e-3 * 4 * np.sin(np.radians(20)) * r ** 2 * 1e6)
    for inc in (90, 80, 60):
        B2 = belt_absorption(tau, P, k, aR, 0.0, 0.0, 0.0, r, gamma_deg=20, inc_deg=inc)
        print("inc", inc, "mid ppm", 1e-3 * B2[2000] * 1e6, "max |B-B70|/max", np.abs(B2 - B).max() / B.max())
