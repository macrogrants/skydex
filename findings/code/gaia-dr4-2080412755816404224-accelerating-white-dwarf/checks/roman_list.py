"""List every public Roman file under one or more program prefixes (anonymous S3 listing over HTTPS).

Writes one JSON-lines file per program: key, size in bytes, last-modified time. Used to find which exposures
exist now and which were added after the original search (2026-12-10).

Usage: python roman_list.py <out_dir> <program> [<program> ...]      e.g. roman_list.py listing 1087
       python roman_list.py <out_dir> --programs                     (only writes the list of program folders)
"""
import json, os, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

BUCKET = "https://stpubdata.s3.amazonaws.com/"
NS = "{http://s3.amazonaws.com/doc/2006-03-01/}"


def page(prefix, token=None, delimiter=None):
    q = {"list-type": "2", "prefix": prefix, "max-keys": "1000"}
    if token:
        q["continuation-token"] = token
    if delimiter:
        q["delimiter"] = delimiter
    with urllib.request.urlopen(BUCKET + "?" + urllib.parse.urlencode(q), timeout=120) as r:
        return ET.fromstring(r.read())


def programs():
    root = page("roman/public/", delimiter="/")
    return sorted(p.find(NS + "Prefix").text.split("/")[2] for p in root.iter(NS + "CommonPrefixes"))


def list_program(pid):
    token, rows = None, []
    while True:
        root = page(f"roman/public/{pid}/", token)
        for c in root.iter(NS + "Contents"):
            rows.append({"key": c.find(NS + "Key").text, "size": int(c.find(NS + "Size").text),
                         "modified": c.find(NS + "LastModified").text})
        if root.find(NS + "IsTruncated").text != "true":
            return rows
        token = root.find(NS + "NextContinuationToken").text


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    if sys.argv[2] == "--programs":
        json.dump(programs(), open(os.path.join(out, "programs.json"), "w"))
        print(programs())
        return
    for pid in sys.argv[2:]:
        rows = list_program(pid)
        with open(os.path.join(out, f"{pid}.jsonl"), "w") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        print(pid, len(rows), "files", f"{sum(r['size'] for r in rows) / 1e9:.1f} GB", flush=True)


if __name__ == "__main__":
    main()
