"""Offline audit of the BEACON primary catalogue. Python 3.10+, standard library only."""
import csv
import hashlib
import json
import math
from collections import Counter
from pathlib import Path
import sys


def read(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def flag(row, col):
    return {"True": True, "False": False}[row[col]]


def number(row, col):
    return float(row[col] or "nan")


def colour(row, a, b, reflected=False):
    """Return a measured colour, a 2 sigma bound, or no constraint."""
    fa, ea, fb, eb = [number(row, f"{k}_f{band}w") for band in (a, b) for k in ("flux", "err")]
    if not all(map(math.isfinite, (fa, ea, fb, eb))) or min(ea, eb) <= 0:
        return None, "missing"
    if reflected:
        fa = -fa
    da, db = fa > 3 * ea, fb > 3 * eb
    if not (da or db):
        return None, "missing"
    return (-2.5 * math.log10((fa if da else 2 * ea) / (fb if db else 2 * eb)),
            "measured" if da and db else "lower" if db else "upper")


def objective(r, reflected=False):
    """Rerun both parent red cuts and all v5 objective cuts before visual review."""
    f = number(r, "flux_f444w")
    if f <= 0:
        return False
    m = 23.9 - 2.5 * math.log10(f)
    ratio = number(r, "native_f444w_d040") / number(r, "native_f444w_d020")
    if not (21 <= m < 27.7 and number(r, "snr444_native") > 14 and 0 < ratio < 1.7
            and number(r, "r50_444_arcsec") >= 0.045 and not r["duplicate_of"]):
        return False
    if (-1 if reflected else 1) * number(r, "flux_f277w") <= 3 * number(r, "err_f277w"):
        return False
    for band, limit in [(356, .6), (444, .7)]:
        value, kind = colour(r, 277, band, reflected)
        if kind not in ("measured", "lower") or value <= limit:
            return False
    uv, kind = colour(r, 150, 200)
    if kind in ("measured", "lower") and uv >= .8:
        return False
    bd, kind = colour(r, 115, 200)
    return not (kind in ("measured", "upper") and bd <= -.5)


def exact(k, n):
    """Two-sided Clopper-Pearson interval by binomial tail inversion."""
    def root(j):
        lo, hi = 0., 1.
        for _ in range(60):
            p = (lo+hi)/2
            prob = sum(math.comb(n, i) * p**i * (1-p)**(n-i) for i in range(j, n+1))
            if prob < .025:
                lo = p
            else:
                hi = p
        return (lo+hi)/2
    return {"numerator": k, "denominator": n,
            "interval95": [round(root(k), 5) if k else 0, round(1-root(n-k), 5) if k<n else 1]}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def offset_counts(cat, nearby, name, radius):
    """Independent great-circle calculation using separation and local position angle."""
    circles = [set() for _ in range(9)]
    six = math.radians(6/3600)
    by_id = {r["id"]:r for r in cat}
    for row in nearby:
        if row["survey"] != name:
            continue
        r = by_id[row["id"]]
        a,b,c,d = (math.radians(float(x)) for x in (r["ra"],r["dec"],row["ra"],row["dec"]))
        sep = 2*math.asin(math.sqrt(math.sin((d-b)/2)**2 + math.cos(b)*math.cos(d)*math.sin((c-a)/2)**2))
        pa = math.atan2(math.sin(c-a)*math.cos(d), math.cos(b)*math.sin(d)-math.sin(b)*math.cos(d)*math.cos(c-a))
        if math.degrees(sep)*3600 <= radius:
            circles[0].add(r["id"])
        for i in range(8):
            h = math.sin((sep-six)/2)**2 + math.sin(sep)*math.sin(six)*math.sin((pa-i*math.pi/4)/2)**2
            if 7200*math.degrees(math.asin(math.sqrt(h))) <= radius:
                circles[i+1].add(r["id"])
    return [len(s) for s in circles]


def audit(folder):
    cat = read(folder / "catalog.csv")
    parent = read(folder / "primary_parent.csv")
    val = read(folder / "validation.csv")
    benchmark = read(folder / "benchmark.csv")
    ids = {r["id"] for r in cat}
    require(len(ids) == len(cat) == 126, "primary IDs")
    require(len(parent) == len({r["id"] for r in parent}) == 391, "parent IDs")
    require(len(val) == len({r["id"] for r in val}) == 89, "validation IDs")
    require(len(benchmark) == len({r["known_id"] for r in benchmark}) == 29, "benchmark IDs")
    require(all(r["sample"] == "primary" and not flag(r,"excluded_visual") for r in cat), "mixed samples")
    positive = {r["id"] for r in parent if objective(r)}
    negative = [r["id"] for r in parent if objective(r, True)]
    excluded = {r["id"] for r in parent if flag(r,"excluded_visual")}
    require(positive == ids | excluded and not ids & excluded, "objective selection changed")
    matches = read(folder/"matches.csv")
    nearby = read(folder/"nearby.csv")
    offset = json.loads((folder/"offsets.json").read_text())
    require(all(r["id"] in ids for r in matches), "match outside primary catalogue")
    require(set(m["survey"] for m in matches) <= set(offset), "missing match statistics")
    require({(m["id"],m["source"]) for m in matches if m["survey"]=="Zhang26"} ==
            {(r["id"],r["zhang26_id"]) for r in cat if r["zhang26_id"]}, "Zhang identifiers")
    for name, row in offset.items():
        rows = [m for m in matches if m["survey"]==name]
        require(row["true_positions"]==len({m["id"] for m in rows}), name+" count")
        for m in rows:
            item = next(r for r in cat if r["id"]==m["id"])
            a,b,c,d = (math.radians(float(x)) for x in (item["ra"],item["dec"],m["ra"],m["dec"]))
            h = math.sin((b-d)/2)**2 + math.cos(b)*math.cos(d)*math.sin((a-c)/2)**2
            sep = 7200 * math.degrees(math.asin(math.sqrt(h)))
            require(abs(sep-float(m["sep_arcsec"]))<.00001 and sep<=row["radius_arcsec"],"position mismatch")
        counts = row["offset_positions"]
        if counts:
            require(len(counts)==8 and row["mean_offset"]==sum(counts)/8,name+" offsets")
            require(offset_counts(cat,nearby,name,row["radius_arcsec"])==[len({r["id"] for r in rows})]+counts,
                    name+" offset counts differ")
    by_id = {r["id"]: r for r in parent}
    for r in cat:
        p = by_id[r["id"]]
        require(p["source_id"] == r["beacon_source_id"], "BEACON source ID mismatch")
        require(r["literature_status"] == ("published_LRD_candidate" if r["zhang26_id"]
                                          else "no_prior_LRD_match_in_lists"), "literature status")
        require(all(abs(number(p,k)-number(r,k)) < 1e-9 for k in ("ra","dec")), "position mismatch")
        require(abs(number(r,"mag_f444w")-(23.9-2.5*math.log10(number(p,"flux_f444w")))) < .00001, "magnitude")
        require(abs(number(r,"color_f277w_f444w")-colour(p,277,444)[0]) < .00001,"colour")
        require(flag(r,"catalogue_neighbor")==any(m["id"]==r["id"] and m["survey"]!="Zhang26" for m in matches),
                "catalogue neighbour mismatch")
        tested = r["bd_fit_status"] == "fitted"
        require(tested == math.isfinite(number(r, "chi2_bd")), r["id"])
        conservative = not tested or number(r,"chi2_bd") >= 20.
        inclusive = conservative or number(r,"dchi2_bd_minus_gal_samebands") >= 0.
        high = conservative and number(r,"p_z_gt_3_unrestricted") > .5
        require([flag(r,k) for k in ("in_conservative","in_inclusive","high_confidence")] ==
                [conservative, inclusive, high], "tier mismatch " + r["id"])
    def tiers(rows):
        return {k: sum(flag(r,k) for r in rows) for k in ("in_conservative","in_inclusive","high_confidence")}
    def keeps(r):
        return flag(r,"passes_v5") and not flag(r,"bd_like")
    spec = {r["known_id"] for r in benchmark if flag(r,"spectroscopic_selection")}
    stars = [r for r in val if r["truth"] == "spec star (z<1)"]
    known = [r for r in val if r["known_id"]]
    out = {
        "primary": len(cat), "area_arcmin2": round(sum(number(f,"area_arcmin2") for f in read(folder/"fields.csv")), 1), "searched_pointings": len(read(folder/"fields.csv")),
        "pointings_with_primary": len({r["field"] for r in cat}),
        "tiers": tiers(cat), "tiers_requiring_dwarf_fit": tiers([r for r in cat if r["bd_fit_status"]=="fitted"]),
        "tiers_excluding_M51": tiers([r for r in cat if r["field"] not in {"beacon-1329+4707","beacon-1329+4709"}]),
        "spectrum_targets": sum(flag(r,"priority_spectrum") for r in cat),
        "high_with_fit_and_visual_real": sum(flag(r,"high_confidence") and r["bd_fit_status"]=="fitted"
                                               and r["visual_inspection"]=="real" for r in cat),
        "dwarf_tested_before_conservative": sum(flag(r,"passes_v5") for r in stars),
        "retained_validation_with_spectra": sum(keeps(r) and r["truth"].startswith("spec") for r in val),
        "Zhang_conservative": sum(bool(r["zhang26_id"]) and flag(r,"in_conservative") for r in cat),
        "no_match_in_any_checked_list": sum(not flag(r,"catalogue_neighbor") and not r["zhang26_id"] for r in cat),
        "partial_original_vizier": sum(r["vizier_original_scope"]=="partial" for r in cat),
        "regions": len({r["region"] for r in read(folder/"fields.csv")}),
        "prior_classification": dict(Counter(r["literature_status"] for r in cat)),
        "within_1arcsec_counterpart": sum(flag(r,"catalogue_neighbor") for r in cat),
        "primary_parent": len(parent), "unique_parent": sum(not r["duplicate_of"] for r in parent),
        "negative_fluxes": sum(number(r,"flux_f277w")<0 for r in parent),
        "negative_more_than_3sigma": sum(number(r,"flux_f277w") < -3*number(r,"err_f277w") for r in parent),
        "before_visual": len(positive), "reflected_before_visual": len(negative), "reflected_ids": negative,
        "excluded_visual": len(excluded), "known_in_parent": len(known),
        "known_after_conservative": sum(keeps(r) for r in known), "known_coverage": len(benchmark),
        "spectroscopic_LRD_retention": exact(sum(keeps(r) and r["known_id"] in spec for r in known), len(spec)),
        "dwarf_leakage": exact(sum(keeps(r) for r in stars), len(stars)),
        "Zhang_matches": sum(bool(r["zhang26_id"]) for r in cat)}
    return out


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
    manifest = path / "checksums.txt"
    if manifest.exists():
        for record in manifest.read_text().splitlines():
            digest, name = record.split("  ")
            require(Path(name).name == name, "invalid file")
            require(hashlib.sha256((path/name).read_bytes()).hexdigest()==digest, "checksum " + name)
    actual = audit(path)
    require(actual == json.loads((path/"summary.json").read_text()), "summary mismatch")
    print(json.dumps(actual, indent=2, sort_keys=True))
