"""Vary the amount of detected I-band flux attributed to direct light from the star."""

from equilibrium import *

cols = pd.read_csv("equilibrium.csv", nrows=1).columns
out = []
for frac in [0.01, 0.02, 0.0312, 0.05]:
    for temp, lum in [
        (2450, 39000),
        (2450, 45000),
        (2450, 50000),
        (3000, 60000),
        (3500, 80000),
    ]:
        for p in [1.0, 1.5, 2.0]:
            for start in [0, 2004.6, 2006, 2008, 2010, 2011, 2012, 2012.75]:
                r = (2023.99 - start) / (now - start) if start else 1.0
                av = brentq(
                    lambda a: (
                        spec(2, temp, lum, a / 1.086 / r**2, p)
                        / spec(2, temp, lum, 0, p)
                        - frac
                    ),
                    1,
                    50,
                )
                for f in [[8.18, 23.75], [8.60, 30.98]]:
                    out.extend(eqmodel(temp, lum, av, p, f, [start]))
df = pd.DataFrame(out, columns=cols)
df["regime"] = np.where(df.event > 0, "expanding", "fixed")
df["direct_I"] = df.I23.round(4)
df["energy_erg"] = 0.5 * df.mass_Msun * 1.98847e33 * (df.km_s * 1e5) ** 2
subset = df[(df.K13 < 0.30) & (df.T13 < 1500) & (df.covering < 1)]
summary = subset.groupby(["direct_I", "regime"])[
    ["now200", "now444", "N200", "N444", "tail36", "tail45"]
].agg(["min", "max"])
summary.columns = ["_".join(p) for p in summary.columns]
summary["N"] = subset.groupby(["direct_I", "regime"]).size()
summary.to_csv("sensitivity.csv")
print(summary.round(3).to_string())
