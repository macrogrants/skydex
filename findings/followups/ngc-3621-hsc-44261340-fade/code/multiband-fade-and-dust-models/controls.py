from optical import *
from photutils.aperture import CircularAperture, CircularAnnulus

loc = ref[radius(ref) < 21.0]
pos = loc / s + 325


def col(f):
    d = np.load(f + ".npy")
    a = CircularAperture(pos, 0.16 / s)
    b = CircularAnnulus(pos, 0.24 / s, 0.4 / s)
    return (
        a.do_photometry(d)[0]
        - np.array([np.median(m.get_values(d)) for m in b.to_mask(method="center")])
        * a.area
    )


i = col("i03")
v = col("v03")
i2 = col("i23")
m = np.argmin(radius(loc))
df = pd.DataFrame(
    dict(x=loc[:, 0], y=loc[:, 1], ie=i, v=v, il=i2, vi=v / i, j=i2 / i, rel=i / i[m])
)
for id in [0, 1, 3]:
    d = np.load("map" + str(id) + ".npy")
    df["obs" + str(id)] = 1 + sample(d, pos, order=1) / df.rel
df["avg"] = (df.obs1 + df.obs3) / 2
df.to_csv("opt_controls.csv", index=False)
for limit in [0.08, 0.1, 0.13]:
    p = df[
        (df.vi < limit)
        & (df.vi > 0)
        & (df.rel > 0.4)
        & (df.rel < 2.5)
        & (df.index != m)
    ]
    print(
        "control cuts",
        limit,
        "n",
        len(p),
        "medians",
        p[["obs0", "obs1", "obs3", "avg"]].median().round(3).values,
        "MAD",
        mad(p.avg),
        "below",
        sum(p.avg <= df.avg[m]),
    )
    if limit == 0.08:
        print(p.round(2).to_string())
print(df.loc[m])
