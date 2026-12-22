"""Gaia epoch audit. Python 3.10+, no dependencies. Run without -O.

Default reads the bundled derived evidence. --download reconstructs it from
ESA and checks for changes. --raw DIR uses a directory of the same downloads.
--write with either option writes a new table to stdout for comparison.
"""
import argparse
import csv
import datetime as dt
import io
import json
import math
from pathlib import Path
from statistics import median
from time import sleep
from urllib.error import HTTPError
from urllib.request import urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
EPOCH = dt.datetime(2010, 1, 1)  # BJD(TCB) 2455197.5
def stamp(x):
    return (EPOCH + dt.timedelta(days=x)).isoformat(timespec="seconds")

def get(key, folder):
    if folder:
        data = (folder / key).read_bytes()
    else:
        for attempt in range(3):
            try:
                with urlopen(URLS[key], timeout=120) as response:
                    data = response.read()
                break
            except HTTPError as exc:
                if attempt == 2 or exc.code not in (502, 503, 504):
                    raise
                sleep(5 * (attempt + 1))
    files = [data]
    if key.endswith(".zip"):
        with ZipFile(io.BytesIO(data)) as z:
            files = [z.read(n) for n in z.namelist() if n.endswith(".csv")]
    rows = [r for f in files for r in csv.DictReader(io.StringIO(f.decode("utf-8-sig")))]
    assert rows and all(r["source_id"] == SOURCE for r in rows)
    return rows

def byid(rows):
    table = {r["transit_id"]: r for r in rows}
    assert len(table) == len(rows)
    return table

def load():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--raw", type=Path)
    group.add_argument("--download", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.raw or args.download:
        data = reduce_archive(args.raw)
        if args.write:
            print(json.dumps(data, indent=1, sort_keys=True, allow_nan=False))
            raise SystemExit()
        assert data == json.loads((ROOT / "epochs.json").read_text()), "Archive differs, inspect --write"
        print("ESA reconstruction matches epochs.json")
    elif args.write:
        parser.error("--write requires --raw or --download")
    return json.loads((ROOT / "epochs.json").read_text())

SOURCE = "4660280176112064512"
URLS = {
    "DR3.zip": "https://gea.esac.esa.int/data-server/data?VALID_DATA=false&ID=4660280176112064512&RELEASE=Gaia+DR3&DATA_STRUCTURE=DATAMODEL_STANDARD&FORMAT=csv&RETRIEVAL_TYPE=EPOCH_PHOTOMETRY&USE_ZIP_ALWAYS=true",
    "DR4.zip": "https://gea.esac.esa.int/data-server/data?VALID_DATA=false&ID=4660280176112064512&RELEASE=Gaia+DR4&DATA_STRUCTURE=DATAMODEL_STANDARD&FORMAT=csv&RETRIEVAL_TYPE=EPOCH_PHOTOMETRY&USE_ZIP_ALWAYS=true",
    "dr4ccd.zip": "https://gea.esac.esa.int/data-server/data?VALID_DATA=false&ID=4660280176112064512&RELEASE=Gaia+DR4&DATA_STRUCTURE=DATAMODEL_STANDARD&FORMAT=csv&RETRIEVAL_TYPE=EPOCH_PHOTOMETRY_CCD&USE_ZIP_ALWAYS=true"
}


# The stated DR3 limit, 2017-05-28 08:44 UTC. Its nominal day number is
# sufficient here. Exclude any ambiguity over UTC/TCB and light travel by
# checking that no sampled date lies within even one day of the boundary.
END3 = (dt.datetime(2017, 5, 28, 8, 44) - EPOCH).total_seconds() / 86400


def af_sample(row):
    """Extract individual AF measurements for a sensitivity check."""
    def values(key, kind):
        return [kind(v) for v in row[key].strip("()").split(",")]

    ipd = values("ccd_proc_flags", int)
    phot = values("phot_ccd_proc_flags", int)
    mags = values("af_mag", float)
    assert (len(ipd), len(phot), len(mags)) == (20, 12, 9)
    # SM is index zero. Each AF CCD has two sets of processing flags.
    # Retain PhotPipe bits 6 and 7, which concern source mean processing.
    selected = {}
    for j, mag in enumerate(mags, 1):
        if ipd[j] or ipd[10 + j] or phot[j] & 0x013F or not math.isfinite(mag):
            continue
        selected[str(j)] = mag
    return selected, sum(bool(flag & 128) for flag in phot[1:10])


def reduce_archive(folder):
    third = byid(get("DR3.zip", folder))
    fourth = byid(get("DR4.zip", folder))
    ccd = byid(get("dr4ccd.zip", folder))
    assert fourth.keys() == ccd.keys()

    # Rebuild the parent's deepest group. The G-RP glitch filter changes
    # no point for this source. Only the derived event subset is saved.
    g3, colors = [], []
    for key, r in third.items():
        if not r["g_transit_mag"] or not r["g_transit_time"]:
            continue
        g, t = float(r["g_transit_mag"]), float(r["g_transit_time"])
        if math.isfinite(g) and math.isfinite(t):
            g3.append(dict(day=t, g=g, id=key))
            if r["rp_mag"] and math.isfinite(float(r["rp_mag"])):
                colors.append(g - float(r["rp_mag"]))
    center = median(colors)
    assert all(abs(x - center) <= 1.5 for x in colors)
    base = median(r["g"] for r in g3)
    groups = []
    for row in sorted(g3, key=lambda r: r["day"]):
        if row["g"] >= base + 0.35:
            if not groups or row["day"] - groups[-1][-1]["day"] > 100:
                groups.append([])
            groups[-1].append(row)
    peak = max(g3, key=lambda r: r["g"])
    event, = [group for group in groups if peak in group]
    ids = {r["id"] for r in event}
    early, late = [], []
    for key, r in fourth.items():
        day, g = float(r["g_obs_time"]), float(r["g_mag"])
        assert math.isfinite(day) and math.isfinite(g) and abs(day - END3) > 1
        if day > END3:
            assert key not in third
            subset = late
        elif key in ids:
            assert abs(day - float(third[key]["g_transit_time"])) < 0.001
            subset = early
        else:
            continue
        af, rejected = af_sample(ccd[key])
        subset.append(dict(day=day, g=g, id=key, af=af, n_af_bit7=rejected,
                           high_sample=bool(int(r["transit_proc_flags"]) & 8192)))
    for subset in (early, late):
        subset.sort(key=lambda r: r["day"])
    return dict(source=SOURCE, dr3=event, dr4_event=early, later=late,
                dr3_median=base, dr3_n=len(g3), dr4_n=len(fourth))


def coverage(days):
    """Minimum coverage over all phases, independent of a fitted period."""
    visits = []
    for day in days:
        if not visits or day - visits[-1] >= 1:
            visits.append(day)
    gap = max(b - a for a, b in zip(days, days[1:]))
    # An interval containing at most two visit starts fits between the
    # surrounding visit starts three indices apart, or meets a boundary.
    bound = max(visits[2] - days[0], days[-1] - visits[-3],
                max(b - a for a, b in zip(visits, visits[3:])))
    # Exhibit a window attaining three. This is a cadence witness only.
    start = 2992.17
    assert days[0] < start < start + 157 < days[-1]
    assert sum(start <= t <= start + 157 for t in visits) == 3
    assert len(visits) == 29 and bound < 157
    print(f"  {len(visits)} visits, maximum inter-transit gap {gap:.6f} d")
    print(f"  Upper bound for intervals with <=2 visit starts {bound:.6f} d")
    print("  Minimum visit starts in any 157 d interval inside the sampled span: 3")
    return gap


def compare(early, late, minimum):
    def sample(rows):
        if not minimum:
            return [(r["day"], r["g"]) for r in rows]
        return [(r["day"], median(r["af"].values())) for r in rows
                if len(r["af"]) >= minimum]

    previous, subsequent = sample(early), sample(late)
    old = [g for _, g in previous]
    new = [g for _, g in subsequent]
    margin = min(old) - max(new)
    label = "DR4 G" if not minimum else f"DR4 median of >={minimum} selected AF CCDs"
    print(label)
    print(f"  Event {len(old)} transits, range {min(old):.6f} to {max(old):.6f} mag")
    print(f"  Later {len(new)} transits, range {min(new):.6f} to {max(new):.6f} mag")
    print(f"  Minimum separation {margin:.6f} mag")
    gap = coverage([t for t, _ in subsequent])
    assert len(old) == 6 and len(new) == (40 if minimum else 42)
    assert round(margin, 6) == (0.325220 if minimum else 0.325324)
    assert round(gap, 6) == (65.466342 if minimum else 65.392325)


def check(data):
    start, event, late = data["dr3"], data["dr4_event"], data["later"]
    assert data["source"] == SOURCE and data["dr3_n"] == 165 and data["dr4_n"] == 219
    assert (len(start), len(event), len(late)) == (7, 6, 42)
    for sample in (start, event, late):
        assert len({r["id"] for r in sample}) == len(sample)
        assert all(a["day"] < b["day"] for a, b in zip(sample, sample[1:]))
    assert [r["id"] for r in start[:-1]] == [r["id"] for r in event]
    assert all(r["day"] > END3 + 1 for r in late)
    assert all(r["g"] >= data["dr3_median"] + 0.35 for r in start)
    peak = max(start, key=lambda r: r["g"])
    width = start[-1]["day"] - start[0]["day"]
    print("Gaia", SOURCE, "times in BJD(TCB) minus 2455197.5 and calendar TCB")
    for r in start:
        print(f"  DR3 {r['id']} {r['day']:.6f} {stamp(r['day'])} G={r['g']:.6f}")
    print(f"DR3 sample span {width:.6f} d, faintest at {stamp(peak['day'])}")
    assert round(width, 3) == 157.248
    assert [stamp(r["day"])[:10] for r in (start[0], peak, start[-1])] == [
        "2016-03-21", "2016-06-21", "2016-08-26"]
    flags = sum(r["high_sample"] for r in late)
    rejected = sum(r["n_af_bit7"] > 0 for r in event)
    print("DR4 later interval", stamp(late[0]["day"]), "to", stamp(late[-1]["day"]))
    print(f"DR4 high-sample flag on {flags}/{len(late)} later transits")
    print(f"At least one AF bit 7 on {rejected}/{len(event)} DR4 event transits")
    assert flags == 42 and rejected == 6
    compare(event, late, 0)
    compare(event, late, 4)


if __name__ == "__main__":
    check(load())
