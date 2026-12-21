from register import *
from scipy.signal import fftconvolve
from scipy.optimize import minimize_scalar
from ks import img


def match(z, templates, scale, rmax, cutoff, low=0.10):
    g = grid(len(z) // 2, scale)
    r = radius(g)

    def high(v):
        return v - gf(v, cutoff / scale)

    z = high(np.nan_to_num(z))
    temps = [high(np.nan_to_num(t)) for t in templates]
    take = (r > 1.6) & (r < rmax) & (np.indices(r.shape) % 3 == 0).all(axis=0)

    def model(s, ret=False):
        mats = []
        for t in temps:
            u = gf(t, s / scale)
            mats.extend([u, *np.gradient(u)])
        X = np.array([*mats, np.ones_like(z)])
        m = X[:, take].T
        y = z[take]
        b = np.linalg.lstsq(m, y, rcond=None)[0]
        for _ in range(4):
            err = m @ b - y
            wt = 1 / np.sqrt(1 + (err / (2.5 * mad(err))) ** 2)
            b = np.linalg.lstsq(m * wt[:, None], y * wt, rcond=None)[0]
        if ret:
            return np.einsum("ijk,i->jk", X, b), b
        return mad(y - m @ b)

    s = minimize_scalar(
        model, bounds=(low, 0.60), method="bounded", options={"xatol": 0.003}
    ).x
    pred, b = model(s, True)
    return s, z, pred, b


def smooth(d, s, pix):
    g = grid(round(1.3 / pix), pix)
    p = np.exp(-0.5 * (radius(g) / s) ** 2)
    p -= p.mean()
    return fftconvolve(d, p[::-1, ::-1], mode="same") / (p * p).sum()


def ks():
    arr = np.load("sofi_Ks.npz")["data"]
    g = grid(199, 0.1)
    t = [
        np.nan_to_num(sample(np.nan_to_num(img(folder(ff)[0])), g / 0.12 + 165))
        for ff in ["stack_2004*.npz", "stack_2013-01-02*10.0.npz", "stack_2000*.npz"]
    ]
    scores = []
    for label, stack in [
        ("full", arr),
        ("A", arr[:9]),
        ("B", arr[9:]),
        ("odd", arr[::2]),
        ("even", arr[1::2]),
    ]:
        z = np.nanmedian(stack, axis=0)
        for cut in [0.7, 1.1, 1.6]:
            out = [match(z, [x], 0.1, 9, cut, low=0.05) for x in t]
            width = np.hypot(out[0][0], 0.16)
            val = [smooth(q, width, 0.1) for q in [out[0][1], *[k[2] for k in out]]]
            v0, u4, u13, u0 = val
            ref = (u4 - u13)[199, 199]
            scale = 1 / ref
            ratios = (np.array([v0, u4, u0]) - u13) * scale
            sel = (radius(g) > 1.6) & (radius(g) < 8.5)
            scat = mad(ratios[0][sel])
            j = np.unravel_index(
                np.argmax(np.where(radius(g) < 0.6, ratios[0], -np.inf)), g.shape[:2]
            )
            scores.append([label, cut, width, *ratios[:, 199, 199], scat, *g[j]])
            if cut == 1.1:
                print(
                    "Ks",
                    label,
                    "width, ratios 2002,04,00, local scatter, peak",
                    np.round(scores[-1][2:], 3),
                )
                if label == "full":
                    np.savez(
                        "ks02.npz",
                        z=out[0][1],
                        pred04=out[0][2],
                        pred13=out[1][2],
                        pred00=out[2][2],
                        ratios=ratios,
                    )
    pd.DataFrame(
        scores,
        columns="subset cutoff sigma ratio02 ratio04 ratio00 scatter east north".split(),
    ).to_csv("ks02.csv", index=False)


def wfi():
    # Fit a linear color transform to the later HST scene and subtract it.
    clips = lambda name: np.load("deep_" + name + ".npy")[100:-100:2, 100:-100:2]
    v23 = clips("V23")
    i23 = clips("I23")
    i03 = clips("I03")
    v03 = clips("V03")
    g = grid(190, 0.08)
    ref = pd.read_csv("local_field.csv")
    red = ref[
        (ref.vi > 0)
        & (ref.vi < 0.13)
        & (ref.rel > 0.4)
        & (ref.rel < 2.5)
        & (ref["ratio_2.1"] > 0.7)
        & (np.hypot(ref.x, ref.y) < 11.5)
    ]
    coords = red[["x", "y"]].values
    rows = []
    for f in folder("WFI.2008*.npy"):
        z = np.load(f)[::2, ::2]
        for cutoff in [0.7, 1.1]:
            for temp in [[v23, i23], [v23]]:
                s, y, p, b = match(z, temp, 0.08, 11.6, cutoff)
                m = smooth(y - p, s, 0.08)
                pts = coords / 0.08 + 190
                # Compare target excess to what stable red stars produce in the same image per unit Hubble I flux
                scale = sample(smooth(y, s, 0.08), pts) / sample(
                    smooth(gf(i03, s / 0.08), s, 0.08), pts
                )
                val = smooth(gf((i03 - i23) * (radius(g) < 0.2), s / 0.08), s, 0.08)[
                    190, 190
                ]
                pred = val * np.median(scale)
                noise = mad(m[(radius(g) > 1.8) & (radius(g) < 11)])
                rr = sample(m, pts)
                rows.append(
                    [
                        f,
                        cutoff,
                        len(temp),
                        s,
                        *[
                            m[190, 190],
                            pred,
                            noise,
                            len(red),
                            mad(rr),
                            np.median(rr),
                            np.median(scale),
                            mad(scale),
                        ],
                    ]
                )
                if cutoff == 1.1:
                    print(
                        f,
                        len(temp),
                        "width, observed residual, expected if bright, scatter, n, red MAD and median, color scale+MAD",
                        np.round(rows[-1][3:], 3),
                    )
                    if len(temp) == 2:
                        np.savez("fit_" + f + ".npz", raw=y, pred=p, delta=y - p)
    pd.DataFrame(
        rows,
        columns="frame cutoff ntemp sigma residual expected scatter nred red_mad red_median color color_mad".split(),
    ).to_csv("rc08.csv", index=False)


if __name__ == "__main__":
    ks()
    wfi()
