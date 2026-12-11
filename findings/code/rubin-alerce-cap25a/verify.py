"""Standalone check of the attached ADES files: counts, nights, bands, and per-night sky motion. No dependencies."""
import os, math, datetime as dt
here = os.path.dirname(os.path.abspath(__file__))
for name in ("CAP25A",):
    rows = []
    hdr = None
    for line in open(os.path.join(here, f"{name}_X05_Rubin.ades.psv")):
        if line.startswith(("#", "!")) or "|" not in line:
            continue
        c = [x.strip() for x in line.split("|")]
        if "obsTime" in c:
            hdr = c
            continue
        d = dict(zip(hdr, c))
        t = dt.datetime.strptime(d["obsTime"], "%Y-%m-%dT%H:%M:%S.%fZ")
        rows.append((t, float(d["ra"]), float(d["dec"]), float(d["mag"]), d["band"]))
    rows.sort()
    night = lambda t: (t - dt.timedelta(hours=14)).date()
    nights = sorted({night(r[0]) for r in rows})
    arc = (rows[-1][0] - rows[0][0]).total_seconds() / 86400
    print(f"{name}: {len(rows)} detections, {len(nights)} nights, arc {arc:.2f} d, bands {sorted({r[4] for r in rows})}")
    first = {}
    for r in rows:
        first.setdefault(night(r[0]), r)
    ks = sorted(first)
    for a, b in zip(ks, ks[1:]):
        A, B = first[a], first[b]
        dra = (B[1] - A[1]) * math.cos(math.radians(A[2])) * 3600
        dde = (B[2] - A[2]) * 3600
        hrs = (B[0] - A[0]).total_seconds() / 3600
        print(f"  {a} -> {b}: {math.hypot(dra, dde) / hrs:.2f} arcsec/h (dRA {dra / hrs:+.2f}, dDec {dde / hrs:+.2f})")
