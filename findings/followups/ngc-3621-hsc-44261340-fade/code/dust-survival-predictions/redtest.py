from equilibrium import *


def test():
    cols = pd.read_csv("equilibrium.csv", nrows=1).columns
    rows = []
    for ts, ls in [
        (2450, 45000),
        (2450, 39000),
        (2450, 50000),
        (3000, 60000),
        (3500, 80000),
    ]:
        for p in [1.0, 1.5, 2.0]:
            for event in [0, 2004.6, 2006, 2008, 2010, 2011, 2012, 2012.75]:
                dt = (2023.99 - event) / (now - event) if event else 1.0
                av = brentq(
                    lambda av: (
                        spec(2, ts, ls, av / 1.086 / dt**2, p) / spec(2, ts, ls, 0, p)
                        - 0.0312
                    ),
                    1,
                    30,
                )
                for d in [[8.18, 23.75], [8.60, 30.98]]:
                    rows.extend(eqmodel(ts, ls, av, p, d, [event]))
    df = pd.DataFrame(rows, columns=cols)
    df.to_csv("residual_models.csv", index=False)
    print(
        df[(df.Lstar == 45000) & (df.p == 1.0) & (df.F77 == 8.18)][
            "event Av Tdust covering R_AU km_s mass_Msun I23 K13 T13 tail36 tail45 drop36 drop45 now200 now444 N200 N444".split()
        ]
        .round(3)
        .to_string(index=False)
    )
    print(
        df[(df.K13 < 0.3) & (df.T13 < 1500)]
        .groupby("event")[["now200", "now444", "tail36", "tail45"]]
        .agg(["min", "max"])
        .round(2)
    )


if __name__ == "__main__":
    test()
