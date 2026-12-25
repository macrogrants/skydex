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

print("NGC 4395   March source checks")
for label, expected in [("zero", 0.62), ("external3", 1.43), ("external5", 2.05)]:
    edge = one("edge", label=label)
    after = float(edge["sum"])
    before = after - float(edge["delta"])
    check(round(after, 2) == expected, "two-band contrast")
    check(abs(float(edge["base"]) + float(edge["delta"]) - float(edge["with_edge"])) < 1e-8, "edge increment")
    gain = 1 - (float(edge["new_error"]) / float(edge["error"]))**2
    check(abs(gain - float(edge["variance_gain"])) < 1e-8, "nominal variance")
    tests = rows("omissions", label=label)
    check(len(tests) == 24 + 4 + 13, "omission count")
    check(all(abs(float(r["total"]) - float(r["change"]) - after) < 1e-8 for r in tests), "inconsistent omission")
    frames = {(r["test"], r["index"]): float(r["total"]) for r in tests if r["test"].startswith("frame")}
    check(len(frames) == 13 and abs(frames["frame4.5", "edge"] - before) < 1e-5, "recovered original sample")
    if label == "external5":
        check([i for i, x in frames.items() if x < 0] == [("frame3.6", "8")], "reversal")
    print(label, "before, after and omission range (uJy)", *(round(x, 2) for x in [before, after, min(frames.values()), max(frames.values())]))

for k, wins, share in [("2", [16, 30, 50], 0.45), ("-2", [15, 35, 38], 0.425)]:
    a = one("cropped", k=k, group="external", free="True", crop="True")
    check(int(a["trials"]) == 2 * int(a["unique_stars"]) == 24, "crop trials")
    counts = [int(a["signed_win"])]
    for pos in ("T", "N"):
        f = one("flashes", k=k, shape="opposite", label="external5", src=pos)
        check(int(f["n"]) == 70, "flash count")
        counts.append(int(f["win"]))
    check(counts == wins, "correct signs")
    print("Camera", k, "correct signs, cropped /24, T /70, N /70", *counts)
    location = one("locations", k=k)
    scores = {}
    for model in ("static", "commonW", "commonWU", "freeWU"):
        v = rows("heldout", k=k, model=model)
        check(len({r["frame"] for r in v}) == len(v) == 13 and sum(r["frame"] == "244" for r in v) == 1, "withheld frames")
        t, n = [sum(float(r[key]) for r in v) for key in ("T", "N")]
        check(abs(n - t - sum(float(r["TN"]) for r in v)) < 1e-5, "prediction total")
        scores[model] = round(n - t, 2)
        if model == "commonWU":
            check(abs(float(location["T"]) - t) < 1e-5 and abs(float(location["N"]) - n) < 1e-5, "endpoints")
    check(scores["static"] < 0 < scores["freeWU"], "neighbor dependence")
    diff = float(location["one_loss"]) - float(location["split_loss"])
    check(abs(diff) < 0.5 and abs(float(location["one_share"]) - share) < 1e-8, "point versus split")
    print("N minus T scores", scores, "point minus split", round(diff, 2))
    for key, size, large in [("rel", 25, 1), ("absolute", 11, 3)]:
        col = "rel" if key == "rel" else "abs"
        v = [r for r in rows("anchors", k=k) if r[key]]
        check(all(abs((float(r[col+"1"]) + float(r[col+"2"])) / 2 - float(r[key])) < 1e-6 for r in v), "reference averages")
        check(len(v) == size and sum(abs(float(r[key])) >= 77.1 for r in v) == large, "reference offsets")
        print(key, "offsets of at least 77.1 mas", large, "of", size)
