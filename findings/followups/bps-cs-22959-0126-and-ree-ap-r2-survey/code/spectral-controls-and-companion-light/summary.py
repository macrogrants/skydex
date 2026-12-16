from physical import comp, pd, np

comp()
a = pd.read_csv("eu.csv")
g = pd.read_csv("korgcontrol.csv")
t = pd.read_csv("eu_allstar.csv")
print(
    "Track B rows, single and allstar deletion tests above 5",
    len(a),
    sum(a.dropZ > 5),
    sum(t.dropZ > 5),
)
print(
    "Controls, above 5, also area >=20.5",
    len(g),
    sum(g.dropZ > 5),
    sum((g.dropZ > 5) & (g.fit >= 20.5)),
)
print(
    "DR4 Eu within one error above +0.7",
    sum((a.DR4 > 0.7) & (a.DR4 - 0.7 < a.err)),
    a.DR4.count(),
)
print(a.loc[a.Korg.notna(), ["id", "DR4", "Korg"]])
print(
    pd.read_csv("ratio.csv").query("p==85 and not visit")[
        ["star", "depthRatio", "ewRatio"]
    ]
)
print(pd.read_csv("uv_checks.csv"))
print(
    pd.read_csv("optical.csv").iloc[:11][
        ["id", "coredata", "blueresid", "blueresidNum"]
    ]
)
