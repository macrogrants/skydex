"""Offline checks on the released measurements. Uses only Python 3's standard library."""
import csv
from pathlib import Path

def rows(name, **filters):
    with Path(__file__).resolve().with_name(name + ".csv").open(newline="") as f:
        return [r for r in csv.DictReader(f) if all(r[k] == v for k, v in filters.items())]

def one(name, **filters):
    r, = rows(name, **filters)
    return r

def check(condition, message):
    if not condition:
        raise ValueError(message)

print("NGC 253   T versus NW")
a = rows("weighting", fac="1", model="base")
best = min(a, key=lambda r: float(r["C_mad"]))
check(best["cap"] == "8", "unexpected cap")
v = [r for r in rows("weighting") if int(r["cap"]) >= 4]
check(len(v) == 54 and all(float(r["C"]) < 0 and 21 < float(r["S"]) < 24 for r in v), "VISTA sensitivity")
print("K short sum, contrast, scatter", best["S"], best["C"], best["C_mad"])
c = {r["method"]: float(r["C"]) for r in rows("smoothing")}
check(c["detector"] < 0 and c["K0.0"] < 0 < c["K0.4"] and c["Kmatch"] > 0, "smoothing reversal")
for site, count in [("T", 77), ("NW", 1)]:
    r = one("plants", cap="8", owner=site)
    check(r["obs"] == best["C"] and int(r["le"]) == count and int(r["le"]) + int(r["ge"]) == int(r["n"]) == 160, "injections")
    print(site, count, "of 160 as negative as measured")
for r in rows("epochs"):
    w = float(r["wV"])
    check(abs(w * float(r["V"]) + (1-w) * float(r["NF"]) - float(r["C"])) < 0.00001, "weighted contrast")
    if r["method"] == "cov":
        check(float(r["C"]) < 0, "covariance fit")
e = one("epochs", label="shared", method="equal")
check(float(e["V"]) < 0 < float(e["C"]) < float(e["NF"]), "NEWFIRM tension")
print("Shared reference VISTA, NEWFIRM and equal mean", e["V"], e["NF"], e["C"])
for case in ("1_all", "2_all"):
    scores = {}
    for scheme in ("parity", "time", "x", "y"):
        parts = rows("predictions", case=case, scheme=scheme)
        t, = [float(r["rss"]) for r in parts if r["model"] == "T"]
        for r in parts:
            value = 100 * (float(r["rss"]) / t - 1)
            check(abs(value - float(r["excess"])) < 0.00001, "prediction score")
            scores.setdefault(r["model"], []).append(value)
    check(min(scores["NW"]) > 42 and max(map(abs, scores["both"])) < 0.8, "Spitzer comparison")
    print("IRAC", case[0], "NW excess range (%)", round(min(scores["NW"]), 2), round(max(scores["NW"]), 2))
for band, bound in [("Ks", 0.10), ("3.6", 0.10), ("4.5", 0.07)]:
    cross = min(float(r["arcsec"]) for r in rows("registration", band=band) if float(r["preference"]) < 0)
    check(cross == bound, "registration reversal")
    print(band, "first reversal (arcsec)", cross)
check(round(float(one("resolved", image="F814W_2006")["T"]), 2) == 1.64, "optical flux")
check(round(float(one("resolved", image="F770W")["T"]), 2) == 31.79, "Webb flux")
