---
parent: roman-1020-kbo-candidates
id: 057-059-distance-column
title: "SH-R1020-057/059 distance scan: the last column tracks fit quality"
kind: correction
author: "AJ (@ajghergich)"
date: 2026-12-13
summary: "The column labeled geocentric_distance_au is zero at 72 and 73 au from the Sun. All 41 values match a rescaled change in chi-squared to two decimal places. Avoid using this column as a distance."
evidence:
  - label: Smallest distance discrepancy
    value: "25.18 au across 41 rows. The Sun and Earth are only about 1 au apart."
  - label: Numerical check
    value: "Every last-column value agrees with 26 × (chi2 / 24.56 − 1) within 0.005."
---

## Findings

In Aleks Keda’s [published distance scan](https://github.com/macrogrants/skydex/blob/89559c7bcc371c20fc334f39ca76d9a69dabb8fd/findings/code/roman-1020-kbo-candidates/sh-r1020-057-059_distance_scan.csv), the rows at 72 and 73 au from the Sun both give an Earth distance of zero. For the same object at the same epoch, the two distances can differ by at most the [Earth–Sun separation](https://science.nasa.gov/earth/facts/), about 1 au. Even the smallest difference in the table is 25.18 au.

The [parent analysis](https://github.com/macrogrants/skydex/blob/89559c7bcc371c20fc334f39ca76d9a69dabb8fd/findings/roman-1020-kbo-candidates.md#L122) gives 26 degrees of freedom. The minimum printed chi-squared is 24.56. Rescale chi-squared so that its minimum is 26, then subtract 26. This reproduces every value in the last column after rounding. The numerical match suggests a dimensionless fit statistic. Could the author confirm the definition and update the header or regenerate the distances?

This check concerns the column label only. It does not test the two-visit association, orbit fit or separate ephemeris.

## Reproduce

Run this Python check from the repository root at the linked revision.

```python
import csv
from decimal import Decimal as D
from pathlib import Path

folder = Path("findings/code/roman-1020-kbo-candidates")
with (folder / "sh-r1020-057-059_distance_scan.csv").open(newline="") as f:
    rows = list(csv.DictReader(f))
minimum = min(D(row["chi2"]) for row in rows)
last = [D(row["geocentric_distance_au"]) for row in rows]
gap = [abs(D(row["r_au"]) - x) for row, x in zip(rows, last)]
expected = [26 * (D(row["chi2"]) / minimum - 1) for row in rows]
assert len(rows) == 41 and minimum == D("24.56")
assert min(gap) == D("25.18")
assert all(abs(x - y) < D("0.005") for x, y in zip(last, expected))
```
