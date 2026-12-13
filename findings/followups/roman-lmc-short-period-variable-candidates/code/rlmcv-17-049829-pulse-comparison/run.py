#!/usr/bin/env python3
"""From the repository root, run this script with Python 3.10+ and NumPy.

Fetch the original public OGLE-IV archives, verify all six inputs, and
recompute the Roman comparison. No unpacking to disk. Results go to a new
directory. To work offline, pass --archives with LMC.dat, SMC.dat,
LMC.tar.gz and SMC.tar.gz as named below.
"""
import argparse
import hashlib
from pathlib import Path
import tempfile
from urllib.request import urlopen

import controls
from verify import run

HERE = Path(__file__).resolve().parent
ROMAN = HERE.parent / "rlmcv-17-049829-pulse-strength"
OGLE = "https://ogle.astrouw.edu.pl/ogle/ogle4/OCVS/"
HASH = {
    "train.csv": "847423d30837211d006f6acc513babae78284ed21783bc9362fe46c38e5afd4e",
    "frozen.csv": "caca340b1c04855e98bd9e6cfb22fe4b0433551bae37c50eb4642f336b99123d",
    "LMC.dat": "a1f9637ffef1efede4e8aec62299a78391400e0a3c5cfa7708c351f5af9ebcdb",
    "SMC.dat": "a43f21bcce43c32d4305d9cd65a552593c90e3fc16cc30dba1a9faf14360f72a",
    "LMC.tar.gz": "b438d1fb2d410afaffa51e46893afc27f1a0e739f3e6161cd8a676f818187001",
    "SMC.tar.gz": "4ef48c624b95955ea055f608f3e71be093de6dfd859f8f6f3dccfaeec54fdb96",
}


def source(name, archives):
    if name.endswith(".csv"):
        return (ROMAN / name).open("rb")
    if archives:
        return (archives / name).open("rb")
    filename = "dsct.dat" if name.endswith(".dat") else "phot.tar.gz"
    return urlopen(OGLE + name[:3].lower() + "/dsct/" + filename, timeout=100)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archives", type=Path)
    parser.add_argument("--out-dir", type=Path, default=Path("roman-comparison"))
    args = parser.parse_args()
    if args.out_dir.exists():
        parser.error("Choose a new --out-dir")
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for name, digest in HASH.items():
            h = hashlib.sha256()
            with source(name, args.archives) as stream, (folder / name).open("xb") as out:
                while block := stream.read(1024 * 1024):
                    if out.tell() + len(block) > 120_000_000:
                        raise ValueError(f"{name} exceeds size limit")
                    h.update(block)
                    out.write(block)
            if h.hexdigest() != digest:
                raise ValueError(f"{name} changed. Check the source release.")
            print("Verified", name, flush=True)
        args.out_dir.mkdir(parents=True, exist_ok=False)
        summary = run(folder, args.out_dir)
        controls.run(folder, args.out_dir, summary)
    print("Roman peak phase", summary["roman_reference"]["mean_AB"]["peak_phase"])
    for field, info in summary["fields"].items():
        full = info["full"]
        print(field, "stars", full["n"], "positive", full["d_pos_count"],
              "preceding quarter", full["peak_ge_075_count"],
              "fixed improvement both ways", info["half_pair"]["both_rss_gain_pos_count"])
    print("Results in", args.out_dir)


if __name__ == "__main__":
    main()
