"""Default offline replay or full reduction with --full."""

from pathlib import Path
import sys, subprocess, os

root = Path(__file__).resolve().parent
os.environ["PYTHONUTF8"] = "1"


def run(k, *args):
    subprocess.run([sys.executable, k + ".py", *args], cwd=root, check=True)


if "--full" in sys.argv:
    for k in ("download", "spectra", "audit", "test", "physical"):
        run(k)
    run("plot", "--export")
else:
    run("summary")
    run("plot")
