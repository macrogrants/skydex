"""Check the Webb cross-match and every same-filter ratio with the Python standard library."""

import csv
from collections import Counter, defaultdict
from datetime import date, timedelta
from math import isclose
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def check():
    census = {row["site"]: row for row in read("recovery-census.csv")}
    forecasts = {row["site"]: row for row in read("forecasts.csv")}
    assert len(census) == 219 and census.keys() == forecasts.keys()
    visits = read("webb-visits.csv")
    assert len(visits) == len({(r["site"], r["jwst_image"]) for r in visits}) == 378
    assert len({r["jwst_image"] for r in visits}) == 97
    assert len({r["site"] for r in visits}) == 44
    groups = defaultdict(list)
    for r in visits:
        source = census[r["site"]]
        assert source["HSC"] == r["HSC"] and float(r["correlation"]) > 0.4
        assert r["alignment"] == "local"
        t = float(r["start_mjd"])
        assert (date(1858, 11, 17) + timedelta(days=int(t))).isoformat() == r["date"]
        if r["date"] > source["selected_faint"]:
            groups[r["site"], r["filter"]].append((t, r))
    assert len({site for site, _ in groups}) == 36
    ratios = read("webb-ratios.csv")
    expected = {(r["site"], r["filter"]): r for r in ratios}
    assert len(expected) == len(ratios) == 46
    n = Counter()
    for key, series in groups.items():
        series.sort(key=lambda pair: pair[0])
        if series[-1][0] - series[0][0] < 150:
            continue
        left, right = series[0][1], series[-1][1]
        entry = expected.pop(key)
        n[key[0]] += 1
        assert (left["date"], right["date"]) == (entry["first"], entry["last"])
        assert (census[key[0]]["field"], left["HSC"]) == (entry["field"], entry["HSC"])
        for method in ("profile", "aperture"):
            a, b = (float(r[method + "_uJy"]) for r in (left, right))
            assert min(a, b) > 0 and entry["valid"] == "True"
            assert isclose(b / a, float(entry[method]), rel_tol=0.0000051), key
    assert not expected and len(n) == 23
    assert all(int(r["webb_repeats"]) == n[site] for site, r in forecasts.items())
    print("378 Webb measurements across 97 products. All 46 ratios at 23 positions reproduced.")
    print(Counter(census[s]["outcome"] for s in n))
    for r in ratios:
        a, b = float(r["profile"]), float(r["aperture"])
        if min(a, b) > 2 or max(a, b) < 0.5:
            print(r["field"], r["HSC"], r["filter"], a, b)


if __name__ == "__main__":
    check()
