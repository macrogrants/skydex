"""Verify two dated linkage subsets. Python 3.10+, standard library only."""
import argparse
import collections
import hashlib
import json
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

API = "https://data.minorplanetcenter.net/api/get-obs"
EXPECTED = {"2017 TC54": ("K17T54C", 16), "2026 WD10": ("K26W10D", 13)}


def require(test, message):
    if not test:
        raise ValueError(message)


def obs_key(row):
    """One-based inclusive columns 16 through 56 and 78 through 80."""
    require(len(row) == 80 and row.isascii(), "Expected 80 ASCII columns")
    return hashlib.sha256((row[15:56] + row[77:80]).encode("ascii")).hexdigest()


def retrieve(name, packed):
    payload = json.dumps({"desigs": [name], "output_format": ["OBS80", "XML"]})
    req = urllib.request.Request(
        API, method="GET", data=payload.encode(),
        headers={"User-Agent": "Skydex-link-replay/1.0", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=45) as response:
        require(response.status == 200, "MPC retrieval failed")
        body = response.read(4194305)
        require(len(body) <= 4194304, "Response too large")
        record, = json.loads(body)
    positions = {}
    for line in record["OBS80"].splitlines():
        require(line[5:12] == packed, "Unexpected designation. Inspect any redesignation.")
        h = obs_key(line)
        require(h not in positions, "Duplicate epoch, position and station")
        positions[h] = (line[-3:], line[15:25].replace(" ", "-"))
    labels = collections.Counter()
    for obs in ET.fromstring(record["XML"]).iter("optical"):
        if obs.findtext("provID") == name:
            labels[obs.findtext("trkSub"), obs.findtext("stn"), obs.findtext("obsTime")[:10]] += 1
    require(positions and labels, "Empty observation response")
    return positions, labels


def main(live):
    doc = json.loads(Path(__file__).with_name("dossier.json").read_text(encoding="utf-8"))
    objects = doc["objects"]
    require(set(objects) == set(EXPECTED), "Unexpected object list")
    all_keys = set()
    all_labels = set()
    published = {}
    for name, (packed, count) in EXPECTED.items():
        item = objects[name]
        require(item["packed"] == packed, "Designation mismatch")
        snapshot = item["published_key_sha256"]
        require(len(set(snapshot)) == len(snapshot), "Duplicate in reference list")
        selected = set()
        if live:
            time.sleep(1.2)
            current, labels = retrieve(name, packed)
        for tr in item["tracklets"]:
            label, station, date = tr["id"], tr["station"], tr["utc_date"]
            hashes = tr["keys"]
            require(label not in all_labels, "Tracklet reused")
            all_labels.add(label)
            require(len(hashes) == tr["n"] > 0, "Wrong tracklet count")
            for h in hashes:
                require(len(bytes.fromhex(h)) == 32 and h not in all_keys, "Invalid or shared key")
                all_keys.add(h)
                selected.add(h)
                if live:
                    require(current.get(h) == (station, date), "MPC row missing or changed")
            if live:
                require(labels[label, station, date] == tr["n"], "ADES group changed")
        require(len(selected) == count and selected <= set(snapshot), "Match count changed")
        published[name] = set(snapshot) | (set(current) if live else set())
        print(name, len(item["tracklets"]), "tracklets,", count, "matched observations")
    one, two = published.values()
    require(not (one & two), "Cross-object collision")
    require(len(all_labels) == 9 and len(all_keys) == 29, "Unexpected totals")
    print("Verified against", "MPC OBS80 and ADES XML" if live else "the supplied hash lists")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Also query the two public MPC records")
    main(parser.parse_args().live)
