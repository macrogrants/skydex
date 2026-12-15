import csv, numpy as np


def report():
    a = list(csv.DictReader(open("profiles.csv")))
    for key in dict.fromkeys((r["mode"], r["kind"]) for r in a):
        rows = [r for r in a if (r["mode"], r["kind"]) == key]
        base = min(
            float(r["chi"]) for r in a if r["mode"] == key[0] and r["kind"] == "free"
        )
        print(key, [(r["mass"], round(float(r["chi"]) - base, 2)) for r in rows])
        best = min(rows, key=lambda r: float(r["chi"]))
        print(
            "best",
            *[
                round(float(best[k]), 3)
                for k in "mass chi dt te u phi th pe dl fi fg mu lg li lk".split()
            ],
        )


if __name__ == "__main__":
    report()
