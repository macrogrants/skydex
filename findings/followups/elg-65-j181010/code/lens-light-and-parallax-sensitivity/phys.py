from paper import *

out = []
for mode in ["parent", "pysis", "diapl"]:
    D = original() if mode == "parent" else prep(mode)
    for kind, masses in [
        ("dark", [0, 0.75, 1, 1.25, 1.5, 2, 2.5, 3, 5, 10, 50]),
        ("ms1", [0.9, 1, 1.05, 1.15, 1.25, 1.4]),
        ("ms2", [1.8, 2, 2.2, 2.5, 3]),
        ("moving", [0, 1, 1.5, 3, 5]),
    ]:
        for mass in masses:
            z = fit(D, kind, mass)
            out.append(dict(mode=mode, kind=kind, mass=mass, **z))
        pd.DataFrame(out).to_csv("physical.csv", index=False)
