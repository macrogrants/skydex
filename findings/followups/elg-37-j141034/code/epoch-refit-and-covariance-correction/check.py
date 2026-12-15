from audit import *
from nssvet.dr4 import DR4Orbit

r = dict(o)
r["correlations"] = np.fromstring(r["correlations"].strip("()"), sep=",")
h = DR4Orbit.from_row(r, parallax_bias=float(a["tentative_parallax_bias"]))
print(h.covariance_check())
u = h.sample(200000, rng=37, mode="covariance")
print("correlation", np.corrcoef(u.a0, u.period)[0, 1])
x = mass(
    (u.a0 / u.parallax) ** 3 / (u.period / 365.25) ** 2,
    np.random.default_rng(37).normal(m1, 0.04, len(u.a0)),
)
print("NSS", np.percentile(x, [2.275, 16, 50, 84]), np.mean(x > 1.38))
