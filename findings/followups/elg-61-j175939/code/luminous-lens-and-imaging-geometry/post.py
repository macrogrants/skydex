from data61 import *


def quant(a, w):
    j = a.argsort()
    return np.interp([0.16, 0.5, 0.84], w[j].cumsum() / w.sum(), a[j])


def predict(dt, te, u, phi, th, pe, year=2027.0):
    t = Time(year, format="jyear").jd - 2455197.5
    sn, se = sun(np.array([t]))[:, 0]
    q, h = np.sin(phi), np.cos(phi)
    tau = (t - t0 - dt) / te + pe * (sn * h + se * q)
    beta = u + pe * (sn * q - se * h)
    E, N = th * (tau * q - beta * h), th * (tau * h + beta * q)
    return np.hypot(E, N), np.degrees(np.arctan2(E, N)) % 360


def posterior(mode):
    a = [np.load(root / f"{mode}{s}.npz") for s in (-1, 1)]
    dt, te, u, phi, th, pe = np.vstack([z["x"] for z in a]).T
    lw = np.concatenate([z["lw"] for z in a])
    w = np.exp(lw - lw.max())
    w /= w.sum()
    M = th / (8.144 * pe)
    D = 1 / (1 / 8.9518 + th * pe)
    sep, pa = predict(dt, te, u, phi, th, pe)
    print(mode, "ESS", 1 / (w @ w), "positive", w @ (u > 0))
    for label, prior in [
        ("log", np.ones_like(pe)),
        ("linear piE", pe),
        ("log M 0.1-30", (M >= 0.1) & (M <= 30)),
        ("log M 0.1-15", (M >= 0.1) & (M <= 15)),
    ]:
        wt = w * prior
        wt /= wt.sum()
        print(
            label,
            "M",
            quant(M, wt),
            "above3",
            wt @ (M >= 3),
            "theta",
            quant(th, wt),
            "piE",
            quant(pe, wt),
            "dl",
            quant(D, wt),
            "sep",
            quant(sep, wt),
            "PA",
            quant(pa, wt),
        )
    return M, pe, w, sep, pa


if __name__ == "__main__":
    for mode in ["parent", "fresh"]:
        posterior(mode)
    for r in csv.DictReader(open(root / "profiles.csv")):
        if r["mode"] == "parent" and (
            (r["kind"] == "free" and r["mass"] in ("1.4", "5", "15"))
            or r["kind"] == "MS"
            and r["mass"] in ("0.6", "0.8", "1.0")
        ):
            dt, te, u, phi, th, pe = [float(r[k]) for k in "dt te u phi th pe".split()]
            print(
                r["kind"],
                r["mass"],
                predict(dt, te, u, np.deg2rad(phi), th, pe),
                13.634 - 2.5 * np.log10(max(1.0e-12, float(r["lk"]))),
            )
