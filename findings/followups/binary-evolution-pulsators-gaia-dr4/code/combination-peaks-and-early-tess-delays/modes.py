import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

from qlp import combos, load

stars = json.loads(Path(__file__).with_name("stars.json").read_text())


# Cache the 77 public files once, then reuse them for the timing fits.
def warm(pair):
    load(*pair)


with ThreadPoolExecutor(max_workers=4) as executor:
    list(
        executor.map(
            warm,
            [(int(i), sec) for i, (_, _, sectors) in stars.items() for sec in sectors],
        )
    )
all_results = []
for dt in [5, 9]:
    print("days per segment", dt)
    for tic, (gaia, pulse, sectors) in stars.items():
        result = combos(int(tic), pulse, sectors, dt)

        for sec, row in zip(sectors, result, strict=True):
            all_results.append([tic, gaia, dt, sec, *row])
df = pd.DataFrame(
    all_results,
    columns=[
        "tic",
        "gaia_dr4_id",
        "segment_d",
        "sector",
        "extra_over_main",
        "upper_over_main",
        "mismatch_cpd",
        "ratio",
        "closure_cycles",
        "other_contrast",
        "main_ppt",
        "extra_ppt",
        "normalized_ratio",
        "a68_a59_mag",
    ],
)
df.to_csv("modes.csv", index=False, float_format="%.10g")
print(
    df[df.segment_d == 5]
    .groupby("tic")[["main_ppt", "extra_ppt", "ratio", "normalized_ratio"]]
    .median()
    .round(4)
)
