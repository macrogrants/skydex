"""Offline checks of saved measurements. No pixel reduction or network access.

Optional: pass graded_1084.csv and roman_lens_candidates.csv to repeat the
complete catalogue match. The default checks the six supplied pairs only.
"""
import csv
import json
from math import asin, cos, degrees, exp, radians, sin, sqrt
from pathlib import Path
from statistics import mean
import sys

ROOT = Path(__file__).resolve().parent


def rows(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def distance(a, b):
    x, y, u, v = [radians(float(obj[k])) for obj in (a, b) for k in ("ra", "dec")]
    h = sin((y-v)/2)**2 + cos(y)*cos(v)*sin((x-u)/2)**2
    return degrees(2 * asin(sqrt(min(h, 1.0)))) * 3600


def match(cao, lines, radius=1.0):
    for item in cao:
        if item["kind"] != "real":
            continue
        for obj in lines:
            d = distance(item, obj)
            if d <= radius:
                yield dict(vid=item["vid"], cao_ra=item["ra"], cao_dec=item["dec"],
                           machine=item["mgrade"], final=item["final"],
                           name=obj["name"], ra=obj["ra"], dec=obj["dec"],
                           lines_grade=obj["grade"], n_probable=obj["n_probable"],
                           n_possible=obj["n_possible"], n_no=obj["n_no"],
                           separation_arcsec=f"{d:.4f}")


def check():
    data = json.loads((ROOT / "tests.json").read_text())
    observations = rows(ROOT / "exposures.csv")
    assert len({x["fileSetName"] for x in observations}) == 52
    grism = [r for r in observations if r["optical_element"] == "GRISM"]
    assert len(grism) == 34 and sum(int(r["used_repeat"]) for r in grism) == 24
    assert sum(r["optical_element"] == "PRISM" for r in observations) == 18
    print("Grism: 34 exposures, 24 retained in repeat. Prism: 18 exposures.")
    samples = rows(ROOT / "rolls.csv")
    peak = next(s for s in samples if float(s["um"]) == 1.603)
    assert [round(float(peak[v]), 1) for v in ("sn176", "sn150")] == [39.8, 9.1]
    print("1.603 µm bin S/N at 176 and 150 degrees:", peak["sn176"], peak["sn150"])
    assert len(grism) - sum(int(r["used_repeat"]) for r in grism) == 10
    frame_ids = {r["fileSetName"] for r in grism if r["used_repeat"]=="1"}
    assert frame_ids == {r["fileSetName"] for r in rows(ROOT/"pixel-check.csv")}
    # Apply the narrow repeat kernel to unfiltered 1-D traces, normalizing
    # by the archived dispersion of the same estimator on off-target spectra.
    for roll, expected in [(1,26.0),(2,9.8)]:
        points = rows(ROOT/f"repeat{roll}.csv")
        u = data["repeat_main_bins"]["lam" if roll==1 else "lam2"]
        k = next(i for i,r in enumerate(points) if float(r["um"]) == u)
        kernel = [exp(-0.5*(j/1.5)**2) for j in range(-6,7)]
        samples = [float(r["extracted_dn_per_s"]) for r in points[k-6:k+7]]
        signal = sum(w*x for w,x in zip(kernel,samples))*sum(kernel)/sum(w*w for w in kernel)
        noise = float(points[k]["matched_noise_dn_per_s"])
        assert round(signal/noise,1) == expected
        print(f"Repeat roll {roll}, {u:.3f} µm bin: S/N = {signal/noise:.3f}")
    n = data["repeat_nulls"]
    assert n["fpr_joint"] == 0 and n["n_null"] == 200
    print(f"Repeat: 0/{n['n_null']} calibration positions, deep threshold {n['T1']:.2f}")
    assert not any(data["control"]["line_flags"])
    print("First reduction: no line passed both rolls for the comparison galaxy.")
    x, err, pred = data["cross_trace_px_observed_err_predicted"]["2"]
    print(f"Roll 2 offset {x:.2f} +/- {err:.2f} px, northern aperture prediction {pred:.2f} px")
    print("N and S offsets from imaging points (arcsec):")
    for key,item in data["point_test"].items():
        print(f"{key}: {item['sep_arcsec']:.3f} arcsec ({item['nsigma']:.2f} sigma)")
        assert item["nsigma"]>data["tolerance"]["sigma"] and item["sep_arcsec"]>data["tolerance"]["arcsec"]
    fit = data["offset_south_from_north_arcsec"]
    print(f"South of northern emitter: {-fit['sol'][1]:.2f} +/- {fit['err'][1]:.2f} arcsec")
    ds = [b-a for a,b in data["prism_south_positions"].values()]
    print(f"Prism: {len(ds)} angles, fitted minus predicted southern position {min(ds):.1f}–{max(ds):.1f} px")
    lines = rows(ROOT / "lines.csv")
    good = [r for r in lines if int(r["passes_first"])]
    assert len(good) == 1 and float(good[0]["first_um"]) == 1.6031
    assert sum(int(r["source_check"]) for r in lines) == 1
    print("First extraction: one of the four proposed lines passed all tests.")
    d = mean((float(r["first_um"]) - float(r["repeat_um"]))*10000 for r in lines)
    print(f"Mean offset between reductions of those four features: {d:.1f} Å")
    oxygen, weak = good[0], next(r for r in lines if r["hypothesis"] == "[O II] blend")
    for col in ("first_um", "repeat_um"):
        z = (float(oxygen[col])-float(weak[col]))*10000/(5008.24-3728.48)-1
        print(f"If [O III] and [O II], line separation implies z = {z:.4f} ({col})")
        assert 2.19 < z < 2.20
    for lab in (5008.24, 6564.61):
        print(f"If the primary is {lab} Å, z = {16031/lab-1:.4f} on first scale")
    pairs = rows(ROOT / "pairs.csv")
    assert len(pairs) == 6 and sum(r["final"] == "N" for r in pairs) == 4
    for r in pairs:
        sep = distance({"ra":r["cao_ra"], "dec":r["cao_dec"]}, r)
        assert abs(sep-float(r["separation_arcsec"])) < 0.000051 and sep <= 1
    print("Verified six listed separations. Four Cao grades are N.")
    target = next(r for r in pairs if r["vid"]=="v0139")
    print("v0139",target)
    if len(sys.argv) == 3:
        cao, cat = map(rows, sys.argv[1:])
        assert sum(x["kind"] == "real" for x in cao) == 300 and len(cat) == 579
        for radius in (0.3, 1, 2):
            assert list(match(cao, cat, radius)) == pairs
        print("Reproduced full match at 0.3, 1 and 2 arcsec.")
    elif len(sys.argv) != 1:
        raise SystemExit("Pass both catalogues in order, or no arguments.")
    print("Summary checks only. These do not establish a redshift or a lens.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so the checks remain enabled.")
    check()
