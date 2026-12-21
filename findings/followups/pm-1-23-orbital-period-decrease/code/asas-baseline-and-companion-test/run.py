"""Run in a fresh temporary directory. The source tree and archived results stay unchanged."""

import subprocess
import sys
from pathlib import Path
from tempfile import mkdtemp

src = Path(__file__).resolve().parent
work = Path(mkdtemp(prefix="skydex-"))
print("Output directory", work, flush=True)
for script in [
    "gaia.py",
    "old.py",
    "ztf.py",
    "direct.py",
    "cutouts.py",
    "morphology.py",
    "baseline.py",
    "stress.py",
    "predict.py",
    "forecast.py",
    "joint.py",
    "moderate.py",
    "check_pm.py",
]:
    subprocess.run([sys.executable, "-B", str(src / script)], check=True, cwd=work)
