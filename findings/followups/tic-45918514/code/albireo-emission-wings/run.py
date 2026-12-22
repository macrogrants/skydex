"""Run offline with the public Albireo revision specified in the follow-up."""

import os, sys, subprocess, shutil, tempfile
from pathlib import Path
from PIL import Image


def main():
    src = Path(__file__).resolve().parent
    out = Path.cwd() / "tic45918514-disentangling"
    out.mkdir(exist_ok=True)
    for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[key] = "1"
    os.environ["MPLBACKEND"] = "Agg"
    os.environ["PYTHONUTF8"] = "1"
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for item in src.iterdir():
            if item.suffix == ".py" or (
                item.suffix == ".csv" and (item.stem.isnumeric() or item.stem == "rvs")
            ):
                shutil.copyfile(item, work / item.name)
        for name in (
            "corr",
            "solver",
            "direct",
            "diff",
            "wings",
            "width",
            "plot",
            "phase",
        ):
            print(name, flush=True)
            with (out / (name + ".log")).open("w", encoding="utf8") as log:
                subprocess.run(
                    [sys.executable, name + ".py"], cwd=work, stdout=log, check=True
                )
        for item in work.glob("*.csv"):
            if not item.stem.isnumeric() and item.stem != "rvs":
                shutil.copyfile(item, out / item.name)
        for name in ("scan", "tests", "phase"):
            with Image.open(work / (name + ".png")) as im:
                for q in (88, 84, 80, 76, 70):
                    dest = out / (name + ".webp")
                    im.convert("RGB").save(dest, quality=q, method=6)
                    if dest.stat().st_size < 150000:
                        break
    print("Results in", out)


if __name__ == "__main__":
    main()
