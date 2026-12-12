"""Six public Roman programs are in the bucket but not in MAST's observation index (roman_coverage.json lists them
as "not checked"). This script checks them directly from the bucket:

  - programs with L3 mosaics: every mosaic file name carries its sky cell (e.g. 270p65 = RA 270 deg, Dec +65 deg);
    the nearest sky cell to the star is reported. The star's own L3 cell is 296p46 (positive control: program 1087
    must show a cell at 0 distance in that naming).
  - a program with only L2 frames: the first 400 kB of one calibrated frame per visit is read and the pointing
    (ra_ref, dec_ref in the frame header) taken from it.

Usage: python roman_unindexed_programs.py <out.json> <program> [<program> ...]
"""
import json, math, re, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

BUCKET = "https://stpubdata.s3.amazonaws.com/"
NS = "{http://s3.amazonaws.com/doc/2006-03-01/}"
RA, DEC = 295.60232, 46.33658


def keys(prefix, limit=400000):
    out, token = [], None
    while len(out) < limit:
        q = {"list-type": "2", "prefix": prefix, "max-keys": "1000"}
        if token:
            q["continuation-token"] = token
        root = ET.fromstring(urllib.request.urlopen(BUCKET + "?" + urllib.parse.urlencode(q), timeout=120).read())
        out += [c.find(NS + "Key").text for c in root.iter(NS + "Contents")]
        if root.find(NS + "IsTruncated").text != "true":
            break
        token = root.find(NS + "NextContinuationToken").text
    return out


def sep(ra, dec):
    a1, d1, a2, d2 = map(math.radians, (ra, dec, RA, DEC))
    return math.degrees(math.acos(min(1.0, math.sin(d1) * math.sin(d2) + math.cos(d1) * math.cos(d2) * math.cos(a1 - a2))))


def cells(ks):
    found = {}
    for k in ks:
        m = re.search(r"_(\d{3})([pm])(\d{2})x\d+y\d+_", k)
        if m:
            found[m.group(1) + m.group(2) + m.group(3)] = (float(m.group(1)), (1 if m.group(2) == "p" else -1) * float(m.group(3)))
    return found


def header_pointing(key):
    req = urllib.request.Request(BUCKET + key, headers={"Range": "bytes=0-400000"})
    txt = urllib.request.urlopen(req, timeout=120).read().decode("latin-1")
    ra = re.search(r"\bra_ref: ([-+0-9.eE]+)", txt); dec = re.search(r"\bdec_ref: ([-+0-9.eE]+)", txt)
    return (float(ra.group(1)), float(dec.group(1))) if ra and dec else None


def main():
    out = {"star": [RA, DEC]}
    ctrl = cells(keys("roman/public/1087/L3/r01087_p_v01016001001006"))
    out["control_1087"] = {"cells": sorted(ctrl), "nearest_deg": min(sep(*v) for v in ctrl.values()) if ctrl else None}
    for p in sys.argv[2:]:
        l3 = keys(f"roman/public/{p}/L3/")
        if l3:
            c = cells(l3)
            near = min(c, key=lambda k: sep(*c[k]))
            out[p] = {"method": "L3 sky cells", "n_l3_files": len(l3), "n_cells": len(c), "nearest_cell": near, "nearest_cell_distance_deg": sep(*c[near])}
        else:
            l2 = [k for k in keys(f"roman/public/{p}/L2/") if k.endswith("_cal.asdf")]
            visits = {}
            for k in l2:
                visits.setdefault(k.split("/")[-1][:19], k)
            pts = {v: header_pointing(k) for v, k in visits.items()}
            ok = {v: q for v, q in pts.items() if q}
            out[p] = {"method": "L2 frame headers, one per visit", "n_l2_frames": len(l2), "n_visits": len(visits), "n_headers_read": len(ok),
                      "nearest_pointing_deg": min(sep(*q) for q in ok.values()) if ok else None,
                      "status": "checked" if ok and len(ok) == len(visits) else "not checked (header not readable for every visit)"}
        print(p, out[p], flush=True)
    json.dump(out, open(sys.argv[1], "w"), indent=1)
    print(out["control_1087"])


if __name__ == "__main__":
    main()
