"""Download Gaia DR4 epoch astrometry (one row per focal-plane transit, ten CCD measurements each) from the ESA
archive's DataLink service. Anonymous, read-only; the service allows 50 sources per anonymous request.

Each source lands in <out_dir>/EPOCH_ASTROMETRY_Gaia_DR4_<source_id>.csv. Already-present files are skipped, so the
script can be rerun after a time-out. A source that still fails is listed in <out_dir>/_failed.txt and is treated
downstream as "not fetched", never as "no data".

Usage: python gaia_epoch_fetch.py <out_dir> <csv with a source_id column> [<max sources>] [<batch size>]
       python gaia_epoch_fetch.py <out_dir> --ids <id> [<id> ...]
"""
import csv, io, os, sys, time, urllib.request, zipfile

URL = ("https://gea.esac.esa.int/data-server/data?ID={ids}&RETRIEVAL_TYPE=EPOCH_ASTROMETRY"
       "&DATA_STRUCTURE=DATAMODEL_STANDARD&RELEASE=Gaia+DR4&FORMAT=csv")


def name(sid):
    return f"EPOCH_ASTROMETRY_Gaia_DR4_{sid}.csv"


def fetch(ids, out_dir):
    url = URL.format(ids=",".join(f"Gaia+DR4+{i}" for i in ids))
    req = urllib.request.Request(url, headers={"User-Agent": "python-research-check/1.0"})
    body = urllib.request.urlopen(req, timeout=1500).read()
    if body[:2] == b"PK":  # several sources come back as a zip of per-source CSV files
        z = zipfile.ZipFile(io.BytesIO(body))
        for n in z.namelist():
            open(os.path.join(out_dir, os.path.basename(n)), "wb").write(z.read(n))
    elif body.lstrip()[:11] == b"solution_id" and len(ids) == 1:
        open(os.path.join(out_dir, name(ids[0])), "wb").write(body)
    else:
        raise RuntimeError("unexpected answer: " + repr(body[:200]))


def main():
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    if sys.argv[2] == "--ids":
        ids, batch = sys.argv[3:], 10
    else:
        ids = [r["source_id"] for r in csv.DictReader(open(sys.argv[2]))]
        ids = ids[:int(sys.argv[3])] if len(sys.argv) > 3 else ids
        batch = int(sys.argv[4]) if len(sys.argv) > 4 else 10
    todo = [i for i in ids if not os.path.exists(os.path.join(out_dir, name(i)))]
    print(len(ids), "wanted,", len(todo), "to fetch", flush=True)
    failed = []
    for k in range(0, len(todo), batch):
        chunk, t0 = todo[k:k + batch], time.time()
        for attempt in range(3):
            try:
                fetch(chunk, out_dir)
                break
            except Exception as e:
                print("  retry", attempt + 1, repr(e)[:100], flush=True)
                time.sleep(30)
        missing = [i for i in chunk if not os.path.exists(os.path.join(out_dir, name(i)))]
        failed += missing
        print(f"  {k + len(chunk)}/{len(todo)} in {time.time() - t0:.0f}s, missing {len(missing)}", flush=True)
    open(os.path.join(out_dir, "_failed.txt"), "a").write("".join(i + "\n" for i in failed))
    print("failed:", len(failed))


if __name__ == "__main__":
    main()
