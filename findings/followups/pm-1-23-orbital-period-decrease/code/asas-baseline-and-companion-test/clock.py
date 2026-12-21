"""Reference epoch and sampling for the direct fit. Run old.py first."""

from pathlib import Path

import numpy as np
import pandas as pd

base = Path(__file__).resolve().parents[4] / "code"

data = pd.read_csv(
    base
    / "pm-1-23-orbital-period-decrease"
    / "pm1-23_orbital_period_recheck_epochs.csv"
)
v = np.array(
    [
        [float(x) for x in r[:11]]
        for line in Path("pm.asas").read_text().splitlines()
        if line.strip()
        and not line.startswith("#")
        and (r := line.split())[11] in ("A", "B")
    ]
)
assert len(v) == 315
t = data.year.values - 2021.4
g = pd.get_dummies(data.survey).to_numpy(float)

y = data.oc_min.values
old = (v[:, 0] - 1544.5) / 365.25 - 21.4
p_ref = 0.5 / 0.7918853
