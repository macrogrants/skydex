from paper import *
from scipy.special import logsumexp


def posterior(mode):
    a, b = [np.load(f"{mode}{sg}.npz") for sg in [-1, 1]]
    x = np.vstack([a["x"], b["x"]])
    lw = np.r_[a["lw"], b["lw"]]
    w = np.exp(lw - logsumexp(lw))
    dt, te, u, phi, th, pe, f = x.T
    r = th / pe / 8.144
    v = np.array([np.cos(phi), np.sin(phi)])
    mu = v * th / te * 365.25 + pos(t0)[1][:, None] * 365.25 * th * pe
    T = Time("2027-07-01", scale="tdb").jd - 2455197.5
    n, e = sun(np.array([T]))[:, 0]
    tau = (T - t0 - dt) / te + pe * (n * v[0] + e * v[1])
    beta = u + pe * (n * v[1] - e * v[0])
    off = th * (tau * v + beta * np.array([v[1], -v[0]]))
    return dict(
        w=w,
        pe=pe,
        M=r,
        theta=th,
        te=te,
        fs=f,
        u=u,
        dl=1 / (0.125 + th * pe),
        mu=np.linalg.norm(mu, axis=0),
        sep=np.linalg.norm(off, axis=0),
        pa=(np.degrees(np.arctan2(*off[::-1])) + 90) % 360 - 90,
    )


def quant(a, w, p=(0.16, 0.5, 0.84)):
    i = np.argsort(a)
    return np.interp(p, np.cumsum(w[i]) / sum(w), a[i])
