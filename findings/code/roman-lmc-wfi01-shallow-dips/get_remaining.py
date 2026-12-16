"""Extract fixed detector-coordinate cutouts of the review targets from Roman images."""

import os
from pathlib import Path

import asdf
import numpy as np

ids = [81304, 32136]
cat = dict(np.load("revised.npz"))
rows = [np.flatnonzero(cat["label"] == n)[0] for n in ids]
xy = np.rint(np.array([cat["x"][rows], cat["y"][rows]]).T + 2).astype(int)
dy, dx = np.mgrid[-8:9, -8:9]
xx = xy[:, 0, None, None] + dx
yy = xy[:, 1, None, None] + dy
names = np.load("ref.npz")["names"]
task = int(os.environ["SLURM_ARRAY_TASK_ID"])
stride = int(os.environ["SLURM_ARRAY_TASK_COUNT"])
ii = np.arange(task, len(names), stride)
out = Path(f"remaining/b{task:03}.npz")
data = {k: [] for k in ["data", "dumo", "dq", "err"]}
for idx in ii:
    with asdf.open(
        Path("../roman_lmc_car1661_wfi01_l2") / str(names[idx]),
        ignore_unrecognized_tag=True,
    ) as a:
        r = a["roman"]
        assert r["meta"]["filename"] == names[idx]
        for k in data:
            data[k].append(np.asarray(r[k])[yy, xx])
    print(idx)
tmp = out.with_suffix(".tmp.npz")
np.savez_compressed(tmp, ids=ids, xy=xy, indices=ii, names=names[ii], **data)
tmp.replace(out)
