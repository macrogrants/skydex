from audit import *


def irtest():
    z = []
    for j, r in enumerate(H):
        for vis in [False, True] if j != 3 else [False]:
            for mjd, x, y, e, flags in irspec(j, vis):
                m = (
                    (abs(x - 15963) < 10)
                    & (flags == 0)
                    & (y > 0)
                    & np.isfinite(y + e)
                    & (e > 0)
                )
                if sum(m) < 15:
                    continue
                for p in (70, 85, 95):
                    a = abs(x - 15961.157) < 1.1
                    b = abs(x - 15964.65) < 1.1
                    if not np.all(m[a | b]):
                        continue
                    c = np.percentile(y[m & ~a & ~b], p)
                    w1 = np.sum(1 - y[a] / c)
                    w2 = np.sum(1 - y[b] / c)
                    z.append(
                        dict(
                            star=r["simbad_id"],
                            mjd=mjd,
                            visit=vis,
                            p=p,
                            d1=1 - y[a].min() / c,
                            d2=1 - y[b].min() / c,
                            depthRatio=(c - y[a].min()) / (c - y[b].min()),
                            ewRatio=w1 / w2 if w2 > 0 else np.nan,
                        )
                    )
    t = pd.DataFrame(z)
    t.to_csv("ratio.csv", index=False)
    print(t.query("not visit and p==85").round(3).to_string(index=False))
    print(
        t.query("visit and p==85")
        .groupby("star")
        .depthRatio.agg(["min", "median", "max", "count"])
    )


def alltest():
    y = []
    for a in B:
        k = a["sobject_id"]
        r = eu(k + "allstar_fit")
        y.append(dict(id=k, **r))
    t = pd.DataFrame(y)
    t.to_csv("eu_allstar.csv", index=False, float_format="%.4f")
    print(t[["id", "fit", "model", "dropZ", "used"]].round(1).to_string(index=False))


def bps():
    k = A[0]["sobject_id"]
    for i in ("R", "B"):
        for j in (0, 1):
            y, a = fits.getdata(out / f"bps{i}{j}.fits", header=True)
            w = a["CRVAL1"] + np.arange(len(y)) * a["PC1_1"]
            x, f, *_ = gal(k)
            g = (x > w.min() + 6) & (x < w.max() - 6)
            for l in core + nd + [6645.094, 6562.8, 4861.3]:
                g &= abs(x - l) > 3
            V = np.arange(-150, 20, 0.2)
            Y = norm(w, y)
            c = [
                np.corrcoef(f[g], np.interp(x[g] * (1 + v / C), w, Y))[0, 1] for v in V
            ]
            v = V[np.argmax(c)]
            w = w / (1 + v / C)
            print(
                i,
                j,
                round(v, 2),
                round(max(c), 3),
                [
                    round(window(w, y, np.ones(len(w)), l, 0.29, 3, 80)[0])
                    for l in core + [6645.094] + nd[:4]
                    if w.min() < l < w.max()
                ],
            )


if __name__ == "__main__":
    irtest()
    alltest()
    bps()
