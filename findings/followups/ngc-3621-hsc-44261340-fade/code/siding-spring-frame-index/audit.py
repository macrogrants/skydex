"""Compare Siding Spring frame metadata, Photcat timestamps and MPC E12 pointings."""
import argparse
import csv
import io
import re
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
MPC = ROOT.parent / "catalina-crts-2007-2016" / "skycov_hits.csv"
COVERAGE = ("http://nunuku.caltech.edu/cgi-bin/getcsssiap.cgi"
            "?RA=169.553735&Dec=-32.828286&Rad=0.1&.submit=Submit")
MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
PILOT = {"2008-02-09", "2008-02-16", "2008-03-01", "2008-03-09",
         "2009-04-17", "2009-04-28"}
FIELDS = "MasterFRAMEID FRAMEID MJD Airmass Exposure FWHM RAcent Deccent Framename Framepath".split()


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def check_table(filename, rows, write):
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    path = ROOT / filename
    if write:
        path.write_text(output.getvalue())
    elif path.read_text() != output.getvalue():
        raise ValueError(f"Different rows in {filename}")


def field_sample(path):
    """Keep only time and multiplicity from the truncated six-column HTML table."""
    body = path.read_text(encoding="latin-1")
    if "Data limits exceeded" not in body or "Photometry of Objs" not in body:
        raise ValueError("Expected the partial Photcat web table")
    counts = Counter()
    for row in re.findall(r"<tr><td>([^\n]+?)</tr>", body.split("Photometry of Objs")[1]):
        obj, mag, error, ra, dec, mjd = row.split("<td>")
        if not obj.startswith("3033072"):
            raise ValueError(f"Unexpected field for {obj}")
        counts[mjd] += 1
    return [dict(photcat_mjd=t, rows=counts[t]) for t in sorted(counts)]


def frame_index(source):
    if source == "live":
        with urlopen(COVERAGE, timeout=45) as response:
            body = response.read().decode("latin-1")
        table = body.split("Frames covering location:")[1].split("</table>")[0]
        cells = re.findall(r"<tr><td>(.*?)</tr>", table, re.S)
        if not cells or any(len(r.split("<td>")) != len(FIELDS) for r in cells):
            raise ValueError("Unexpected coverage table format")
        rows = [dict(zip(FIELDS, r.split("<td>"))) for r in cells]
    else:
        rows = read(Path(source))
    result = []
    for row in rows:
        if row["MasterFRAMEID"] != "3033072" or "_S33072_" not in row["Framename"]:
            raise ValueError(f"Unexpected frame {row['FRAMEID']}")
        result.append({k: row[k] for k in FIELDS if k != "Framepath"})
    return sorted(result, key=lambda r: (Decimal(r["MJD"]), r["FRAMEID"]))


def in_window(day):
    return "2004-06-10" <= day <= "2009-04-25"


def summarize(frames, field):
    times = Counter(Decimal(f["MJD"]) for f in frames)
    if any(len({f[k] for f in frames}) != len(frames) for k in ("FRAMEID", "Framename")):
        raise ValueError("Non-unique frame identifier or filename")
    nearby = Counter()
    for row in field:
        matches = [t for t in times if abs(t - Decimal(row["photcat_mjd"])) <= Decimal("0.00001")]
        if len(matches) != 1:
            raise ValueError(f"Ambiguous or unmatched time {row}")
        nearby[matches[0]] += int(row["rows"])

    by_day = defaultdict(list)
    for f in frames:
        t = Decimal(f["MJD"])
        day = date(1858, 11, 17) + timedelta(days=int(t))
        tag = f"{day.year % 100:02d}{MONTHS[day.month - 1]}{day.day:02d}"
        if f["Framename"][3:10] != tag:
            raise ValueError(f"Date mismatch for {f['Framename']}")
        d = day.isoformat()
        by_day[d].append(dict(date_utc=d, **f, in_window=int(in_window(d)),
                              pilot=int(d in PILOT), repeated_mjd=int(times[t] > 1),
                              field_rows_at_mjd=nearby[t]))

    mpc = Counter(r["date"] for r in read(MPC) if r["observer"] == "E12")
    days = []
    for d in sorted(set(by_day) | set(mpc)):
        rows = by_day.get(d, [])
        stamps = {Decimal(r["MJD"]) for r in rows}
        days.append(dict(date_utc=d, in_window=int(in_window(d)), mpc_entries=mpc[d],
                         caltech_ids=len(rows), unique_times=len(stamps),
                         times_with_field_rows=sum(t in nearby for t in stamps)))
    indexed = [row for d in sorted(by_day) for row in by_day[d]]
    return indexed, days


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frames", help="Check a Caltech CSV or use 'live' to check the HTML service")
    parser.add_argument("--photcat-html", type=Path, help="Check the saved partial Photcat response")
    parser.add_argument("--write", action="store_true", help="Regenerate derived tables from supplied inputs")
    args = parser.parse_args()
    if args.write and (not args.frames or not args.photcat_html):
        parser.error("--write requires both input sources")
    field = field_sample(args.photcat_html) if args.photcat_html else read(ROOT / "field_times.csv")
    frames = (frame_index(args.frames) if args.frames else
              [{k: r[k] for k in FIELDS[:-1]} for r in read(ROOT / "frames.csv")])
    indexed, days = summarize(frames, field)
    check_table("field_times.csv", field, args.write)
    check_table("frames.csv", indexed, args.write)
    check_table("dates.csv", days, args.write)
    print("Photcat rows:", sum(int(r["rows"]) for r in field))
    for label, subset, expected in [
        ("Full", days, (94, 83, 79, 326, 323, 271)),
        ("Window", [d for d in days if d["in_window"]], (53, 53, 49, 205, 202, 160)),
    ]:
        counts = (sum(d["mpc_entries"] > 0 for d in subset),
                  sum(d["caltech_ids"] > 0 for d in subset),
                  sum(bool(d["mpc_entries"] and d["caltech_ids"]) for d in subset),
                  *(sum(d[k] for d in subset) for k in ("caltech_ids", "unique_times", "times_with_field_rows")))
        print(label, "MPC dates, Caltech dates, shared dates, IDs, times, matched times:", *counts)
        if counts != expected:
            raise ValueError(f"Review changed counts in {label}")
    pilot = [r for r in indexed if r["pilot"]]
    if len(pilot) != 23 or not all(r["field_rows_at_mjd"] for r in pilot):
        raise ValueError("Review the six pilot dates")
    print("Caltech-only UTC dates:", *(d["date_utc"] for d in days if not d["mpc_entries"]))


if __name__ == "__main__":
    main()
