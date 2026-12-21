"""Rebuild the new observations after running the multiband reduction."""

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import csv, subprocess, hashlib, argparse, os, sys, requests

code = Path(__file__).resolve().parent
baseline = code.parent / "multiband-fade-and-dust-models"
model = code.parent / "dust-survival-predictions"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--prior", type=Path, default=Path("ngc3621-work"))
parser.add_argument("--work-dir", type=Path, default=Path("counterpart-work"))
parser.add_argument("--fetch", action="store_true")
args = parser.parse_args()
prior = args.prior.resolve()
work = args.work_dir.resolve()
if not (prior / "ref.npz").is_file():
    parser.error("Run the multiband reduction first, or point --prior at its output")
if work in (prior, code, baseline, model):
    parser.error("Select a separate work directory")
work.mkdir(parents=True, exist_ok=True)
os.chdir(work)


def link(path):
    if not Path(path.name).exists():
        Path(path.name).symlink_to(path)


def verify(row):
    name = Path(row["filename"])
    if name.name != row["filename"] or name.suffix != ".fits":
        raise ValueError(name)
    if (prior / name).exists():
        link(prior / name)
    if not name.exists() and args.fetch:
        res = requests.get(row["url"], timeout=180)
        res.raise_for_status()
        data = res.content
        if data.startswith(b"\x1f"):
            data = subprocess.run(
                ["gzip", "-dc"], input=data, stdout=subprocess.PIPE, check=True
            ).stdout
        if hashlib.sha256(data).hexdigest() != row["sha256_uncompressed"]:
            raise ValueError("Archive product changed: " + str(name))
        name.write_bytes(data)
    with name.open("rb") as fin:
        if hashlib.file_digest(fin, "sha256").hexdigest() != row["sha256_uncompressed"]:
            raise ValueError(str(name))


for pattern in ["ref.npz", "opt_controls.csv", "ks.csv", "stack_*.npz", "irac?.npz"]:
    for path in prior.glob(pattern):
        link(path)
link(code / "twomass.csv")
with ThreadPoolExecutor(3) as pool:
    for path in [baseline / "inputs.csv", code / "extra.csv"]:
        with path.open() as inp:
            list(pool.map(verify, csv.DictReader(inp)))
env = dict(
    os.environ,
    PYTHONPATH=str(baseline),
    PYTHONDONTWRITEBYTECODE="1",
    VECLIB_MAXIMUM_THREADS="1",
    OPENBLAS_NUM_THREADS="1",
)
for module in [
    "field_check",
    "search",
    "compare",
    "webb",
    "inject",
    "nearprep",
    "nearflux",
    "optical_deep",
    "remnant",
    "residual",
    "wfiprep",
    "timing",
    "irac_test",
    "tailcheck",
    "counterpart",
]:
    print("Running", module, flush=True)
    with open(module + ".log", "w") as out:
        subprocess.run(
            [sys.executable, str(code / (module + ".py"))],
            env=env,
            stdout=out,
            check=True,
        )
