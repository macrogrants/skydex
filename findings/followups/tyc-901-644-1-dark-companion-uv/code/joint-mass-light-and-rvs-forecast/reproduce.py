"""Offline replay in a new directory. Optional --fetch replaces the Gaia epochs."""

import sys, os, shutil, tempfile, subprocess
from pathlib import Path
import csv

base = Path(__file__).resolve().parent
parent = base.parents[4] / "findings" / "code" / base.parents[1].name
work = Path(tempfile.mkdtemp(dir=Path.cwd(), prefix="tyc901-"))
print("Results:", work, flush=True)
for p in base.iterdir():
    if p.suffix in (".csv", ".py") and p.name != "forecast.csv":
        shutil.copy(p, work)
for k in (
    "star.csv",
    "orbit_dr4.csv",
    "rv_epochs.csv",
    "montreal_da.csv",
    "results.json",
):
    shutil.copy(parent / k, work)
os.chdir(work)
os.environ.update(
    MKL_NUM_THREADS="1",
    OPENBLAS_NUM_THREADS="1",
    OMP_NUM_THREADS="1",
    MPLBACKEND="Agg",
    PYTHONUTF8="1",
)


def run(name):
    print(name, flush=True)
    with open(name + ".log", "w", encoding="utf8") as f:
        subprocess.run([sys.executable, "-u", name + ".py"], stdout=f, check=True)


if "--fetch" in sys.argv:
    run("fetch")
else:
    a, b = [Path("spectra%d.csv" % j).read_text() for j in [1, 2]]
    Path("SPECTRUM_RVS.csv").write_text(a + b.split("\n", 1)[1])


def data(k):
    with open(k + ".csv", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


catalog = {
    r["transit_id"]: float(r["radial_velocity"])
    for r in data("PARAMETERS_RVS_SINGLE")
    if r["rv_validity_flag"] == "true"
}
for r in data("rv_epochs"):
    assert abs(catalog[r["transit_id"]] - float(r["radial_velocity"])) < 0.001
assert len(data("SPECTRUM_RVS")) == 31
if "--template" in sys.argv:
    run("make_template")
for k in "extract dynamics forecast joint constraints plot".split():
    run(k)
for k in ["forecast", "constraints"]:
    print(Path(k + ".log").read_text(encoding="utf8"))
