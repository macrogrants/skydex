from spectra import *
from scipy.optimize import least_squares


def clean(k):
    x, y, e, f, m = gal(k)
    return x, np.where((e > 0) & np.isfinite(y + e + f), y, 1), e, f


def optical():
    z = []
    for k in (
        [a["sobject_id"] for a in A]
        + [
            x["label"][-15:]
            for x in D["track_a1_positive_controls_and_blind_recoveries"]
        ]
        + open("controls.txt").read().split()
    ):
        x, y, e, f = clean(k)
        if not x[0] < 4758:
            continue
        row = dict(id=k)
        for name, lines in [
            ("core", core),
            ("extra", nd[:4] + [6550.23]),
            ("blue", nd[:4]),
        ]:
            for a, b in [("data", y), ("resid", y - f + 1)]:
                (depth, num), med, pos, n = score(x, b, lines)
                row.update(
                    {name + a: depth, name + a + "Num": num, name + a + "Npos": pos}
                )
        for l in core + [6645.094] + nd[:4]:
            row[str(l)] = round(window(x, y, e, l, 0.29, 3, 80)[0], 2)
        z.append(row)
    t = pd.DataFrame(z)
    t.to_csv("optical.csv", index=False)
    print(
        t.iloc[:11][
            [
                "id",
                "coredata",
                "coredataNum",
                "blueresid",
                "blueresidNum",
                "blueresidNpos",
            ]
        ].to_string(index=False)
    )
    c = t.iloc[16:]
    print("controls", len(c), c[["coredata", "blueresid"]].describe())


def eu(k):
    x, y, e, f, m = gal(k)
    l = 6645.094
    a = (abs(x - l) < 2.6) & (e > 0) & np.isfinite(y + e)
    x = x[a] - l
    y = y[a]
    e = e[a]
    f = f[a]
    m = m[a]

    # constrained gaussian absorption, fitted background
    def calc(y, r):
        g = abs(x) < r

        def model(p):
            a, b, d, mu, s = p
            return a + b * x - d * np.exp(-0.5 * ((x - mu) / s) ** 2)

        j = least_squares(
            lambda p: ((y - model(p)) / e)[g],
            [1, 0, 0.1, 0.01, 0.14],
            bounds=([0.5, -0.4, -0.5, -0.16, 0.092], [1.5, 0.4, 0.8, 0.16, 0.215]),
            loss="soft_l1",
        )
        a, b, d, mu, s = j.x
        return d * s * 2506.63 / a, mu, s, d

    ew, mu, s, d = calc(y, 1.2)

    # fixed-filter formal amplitude using local slope, suppress single-pixel effects
    def stat(v, drop=-1):
        t = x - v
        g = abs(t) < 0.88
        if drop >= 0:
            g[drop] = False
        J = np.c_[np.ones(len(t)), t, -np.exp(-0.5 * (t / 0.136) ** 2)][g] / e[g, None]
        h = np.linalg.pinv(J)
        c = h @ (y[g] / e[g])
        return c[2] / np.linalg.norm(h[2])

    cent = stat(0)
    worst = min(stat(0, j) for j in np.where(abs(x) < 0.27)[0])
    return dict(
        fit=ew,
        mu=mu,
        width=s,
        depth=d,
        fitShort=calc(y, 0.7)[0],
        fitLong=calc(y, 2)[0],
        model=calc(f, 1.2)[0],
        fixedZ=cent,
        dropZ=worst,
        used=np.mean(m[abs(x) < 0.2]),
        **{"ew" + str(p): window(x, y, e, 0, 0.29, 2, p)[0] for p in [50, 75, 90]},
    )


def blue():
    t = pd.read_csv("stars.csv", dtype={"sobject_id": str}).set_index("sobject_id")
    h = fits.getdata(out / "korg_secondary_catalogue.fits")
    z = []
    for a in B:
        k = a["sobject_id"]
        v = t.loc[k]
        row = dict(
            id=k,
            star=a["simbad_id"],
            origin=a["source_catalog"],
            parent=a["eu_fe_catalog"],
            parentEW=a["raw_eu6645_ew_mA"],
            DR4=v.eu_fe,
            err=v.e_eu_fe,
            BaEu=v.ba_fe - v.eu_fe,
            CFe=v.c_fe,
            flag=v.flag_sp,
        )
        e = h[h["sobject_id"] == int(k)]
        if len(e):
            row["Korg"] = e["eu_h_korg"][0] - e["fe_h"][0]
        z.append(dict(**row, **eu(k)))
    q = pd.DataFrame(z)
    q.to_csv("eu.csv", index=False, float_format="%.4f")
    print(
        q[
            [
                "id",
                "parentEW",
                "fit",
                "model",
                "fixedZ",
                "dropZ",
                "mu",
                "used",
                "ew50",
                "ew90",
            ]
        ]
        .round(2)
        .to_string(index=False)
    )


def irspec(j, visit=False):
    k = str(H[j]["sdss_id"])
    x = 10 ** (4.179 + np.arange(8575) * 6e-6)
    if j == 3:
        h = fits.open(out / "missing.fits")
        yield 59360, x, h[1].data[0], h[2].data[0], h[3].data[0]
    else:
        h = fits.open(k + ".vis" if visit else out / (k + "0.6.0.fits"))
        for ext in h[3:]:
            for d in ext.data:
                iv = d["ivar"]
                e = 1 / np.sqrt(np.where(iv > 0, iv, np.nan))
                yield d["mjd"] if visit else 0, x, d["flux"], e, d["pixel_flags"]


def ir():
    z = []
    for j, r in enumerate(H):
        print(r["simbad_id"], end=" ")
        for vis in [False, True] if j != 3 else [False]:
            for mjd, x, y, e, flags in irspec(j, vis):
                row = dict(
                    star=r["simbad_id"],
                    sdss_id=r["sdss_id"],
                    visit=vis,
                    mjd=mjd,
                    reported=r["ce3_sum_mA"],
                )
                for l in [15851.88, 15961.157, 16133.17, 16292.5]:
                    g = (flags == 0) & (y > 0) & (e > 0) & np.isfinite(y + e)
                    m = abs(x - l) < 1.0
                    pref = str(int(l))
                    row[pref + "bad"] = sum(m & ~g)
                    if sum(m & ~g) == 0 and sum(g & (abs(x - l) < 4)) > 18:
                        a, b, c, n, d = window(x[g], y[g], e[g], l, 1.0, 4, 70)
                        row[pref] = a
                        row[pref + "err"] = b
                        row[pref + "min"] = c
                z.append(row)
        t = pd.DataFrame(z)
        t = t[t.sdss_id == r["sdss_id"]]
        for l in ["15961", "16133"]:
            print(
                l,
                round(t[l].iloc[0]),
                round(t[l + "min"].iloc[0], 2),
                sum(t.visit & (t[l] > 5 * t[l + "err"])),
                sum(t.visit & t[l].notna()),
                end="; ",
            )
        print()
    pd.DataFrame(z).to_csv("infrared.csv", index=False, float_format="%.3f")


if __name__ == "__main__":
    blue()
    ir()
    optical()
