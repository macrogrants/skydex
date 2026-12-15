"""Run from any directory. The output directory must be new or empty.
Use Python 3.12, numpy 2.3.5 and scipy 1.17.0. See the follow-up for additional packages.
"""

import csv
import os
import sys
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np

here = Path(__file__).resolve().parent
work = (
    Path(sys.argv[1]).resolve()
    if len(sys.argv) > 1
    else Path.cwd() / (here.name + "-results")
)
work.mkdir(exist_ok=True)
if any(work.iterdir()):
    raise SystemExit("Please use a new output directory")
os.chdir(work)


def fetch(name, url):
    with urlopen(url, timeout=120) as stream:
        data = stream.read()
    Path(name).write_bytes(data)


def horizons(n, t1, t2, center="500@3", step="6h"):
    p = dict(
        COMMAND="DES=" + n + ";",
        EPHEM_TYPE="VECTORS",
        CENTER=center,
        START_TIME=t1,
        STOP_TIME=t2,
        STEP_SIZE=step,
        VEC_TABLE=2,
        CSV_FORMAT="YES",
        OUT_UNITS="KM-S",
        OBJ_DATA="YES",
    )
    return "https://ssd.jpl.nasa.gov/api/horizons.api?format=text&" + urlencode(
        {k: "'" + str(v) + "'" for k, v in p.items()}
    )


extra = {
    n.replace(" ", "_") + ".txt": horizons(n, t1, t2)
    for n, t1, t2 in [
        ("2006 RH120", "2028-07-01", "2028-11-01"),
        ("2020 CD3", "2044-02-01", "2044-06-01"),
        ("2024 PT5", "2024-08-01", "2024-12-31"),
    ]
}

for name, url in extra.items():
    fetch(name, url)
    fetch(name.replace(".txt", "_geo.txt"), url.replace("%403%27", "%40399%27"))


def horizon(n):
    txt = Path(n + ".txt").read_text()
    return list(
        csv.reader(txt.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines())
    )


def energies():
    table = []
    traces = []
    for n in ("2006_RH120", "2020_CD3", "2024_PT5"):
        for suffix, mu in [("", 403503.2356254802), ("_geo", 398600.43550702266)]:
            rows = horizon(n + suffix)
            v = np.array([r[2:8] for r in rows], float)
            d = np.linalg.norm(v[:, :3], axis=1)
            e = (v[:, 3:] ** 2).sum(1) * 0.5 - mu / d
            t = [r[1].strip()[5:22] for r in rows]
            ix = np.flatnonzero((e < 0) & (d / 149597870.7 < 0.03))
            assert np.all(np.diff(ix) == 1)
            jx = np.flatnonzero((e < 0) & (d / 149597870.7 < 0.01))
            table.append(
                [
                    n,
                    "Earth" if suffix else "EMB",
                    len(t),
                    len(ix),
                    t[ix[0]],
                    t[ix[-1]],
                    round(min(d[ix]) / 149597870.7, 7),
                    round(min(e[ix]), 6),
                    len(jx),
                ]
            )
            if not suffix:
                traces += [
                    [n, (j - ix[0]) / 4, round(d[j] / 149597870.7, 8), round(e[j], 7)]
                    for j in range(len(t))
                    if -10 <= (j - ix[0]) / 4 <= 65
                ]
    with open("windows.csv", "w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "target",
                "frame",
                "samples",
                "pass",
                "first_TDB",
                "last_TDB",
                "min_r_during_au",
                "min_E_km2_s2",
                "pass_1Hill",
            ]
        )
        w.writerows(table)
    with open("traces.csv", "w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["target", "days_from_first_pass", "r_au", "E_km2_s2"])
        w.writerows(traces)
    print(Path("windows.csv").read_text())


energies()
