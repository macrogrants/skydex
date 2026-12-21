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
    "modes.py",
    "timing.py",
    "pulses.py",
    "components.py",
    "secular.py",
    "baseline.py",
    "early.py",
    "ca.py",
    "blind.py",
    "extended.py",
    "secondary.py",
    "influence.py",
    "mass.py",
]:
    subprocess.run([sys.executable, "-B", str(src / script)], check=True, cwd=work)
