"""Run the audit from a scratch directory containing the FITS data or use --fetch."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse, csv, hashlib, os, subprocess, sys, time
import requests

code = Path(__file__).resolve().parent


def ensure(row):
    name = Path(row["filename"])
    if name.name != row["filename"] or name.suffix != ".fits":
        raise ValueError("Expected an unqualified FITS filename")
    url = row["url"]
    if not name.exists():
        if not args.fetch:
            raise FileNotFoundError(f"{name} is missing. Use --fetch to download data.")
        for attempt in range(3):
            try:
                with requests.get(url, stream=True, timeout=140) as r:
                    r.raise_for_status()
                    tmp = Path(name.name + ".part")
                    with tmp.open("wb") as fp:
                        for chunk in r.iter_content(2**20):
                            fp.write(chunk)
                with tmp.open("rb") as fp:
                    compressed = fp.read(2) == b"\x1f\x9d"
                if compressed:
                    detmp = Path(name.name + ".out")
                    with tmp.open("rb") as raw, detmp.open("wb") as out:
                        subprocess.run(
                            ["gzip", "-dc"], stdin=raw, stdout=out, check=True
                        )
                    tmp.unlink()
                    tmp = detmp
                with tmp.open("rb") as fp:
                    if fp.read(6) != b"SIMPLE":
                        raise ValueError("Unexpected response from " + url)
                tmp.rename(name)
                break
            except Exception:
                if attempt == 2:
                    raise
                time.sleep(3)
    with name.open("rb") as fp:
        sha = hashlib.file_digest(fp, "sha256").hexdigest()
    if sha != row["sha256_uncompressed"]:
        print("Archive version differs from manifest", name, flush=True)
        if not args.allow_changed:
            raise ValueError("Check the changed input before using --allow-changed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--allow-changed", action="store_true")
    parser.add_argument(
        "--work-dir",
        type=Path,
        default=Path("ngc3621-work"),
        help="Dedicated directory for FITS inputs, scratch files and results",
    )
    args = parser.parse_args()
    dest = args.work_dir.resolve()
    if dest == code:
        parser.error("Select a work directory separate from the reference data")
    dest.mkdir(parents=True, exist_ok=True)
    os.chdir(dest)
    print("Rebuilding photometry in", dest, flush=True)
    with open(code / "inputs.csv") as infile, ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(ensure, csv.DictReader(infile)))
    for k in ["VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"]:
        os.environ[k] = "1"
    for module in [
        "register",
        "hst",
        "isaac",
        "ks",
        "poscheck",
        "irac",
        "aperture",
        "miri",
        "optical",
        "opticalfit",
        "controls",
        "sed",
        "plots",
    ]:
        print("Running", module, flush=True)
        with open(module + ".log", "w") as logfile:
            subprocess.run(
                [sys.executable, str(code / (module + ".py"))],
                check=True,
                stdout=logfile,
            )
