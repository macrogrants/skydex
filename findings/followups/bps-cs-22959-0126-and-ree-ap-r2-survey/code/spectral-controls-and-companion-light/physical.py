from audit import *


def control():
    d = fits.getdata(out / "korg_secondary_catalogue.fits")
    p = d[np.isin(d["sobject_id"], np.loadtxt("controls.txt", dtype=np.int64))]
    a = []
    for row in p:
        k = str(row["sobject_id"])
        if k in [r["sobject_id"] for r in B]:
            continue
        a.append(
            dict(
                id=k,
                Teff=row["teff"],
                fe_h=row["fe_h"],
                logg=row["logg"],
                EuFe=row["eu_h_korg"] - row["fe_h"],
                **eu(k),
            )
        )
    df = pd.DataFrame(a)
    df.to_csv("korgcontrol.csv", index=False, float_format="%.5f")
    print(df[["fit", "fixedZ", "dropZ", "EuFe"]].describe())
    print(df.sort_values("fit").tail()[["id", "fit", "fixedZ", "dropZ", "EuFe"]])
    print(
        len(df.query("dropZ>5")),
        len(df.query("fit>=20.5")),
        len(df.query("dropZ>5 and fit>=20.5")),
    )


def comp():
    for m, M in [(0.73, 6.53), (0.82, 5.83), (0.78, 6.2), (0.651, 90)]:
        a = ((1.41 + m) * (85.11286 / 365.25) ** 2) ** (1 / 3)
        b = m / (1.41 + m)
        f = 10 ** (-0.4 * (M - 2.62))
        print(m, M, f, 0.7414 * a * (b - f), 499 * a * b * np.sin(np.radians(135.6)))


if __name__ == "__main__":
    control()
    comp()
