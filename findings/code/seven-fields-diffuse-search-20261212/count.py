import csv
from collections import Counter
from pathlib import Path
base = Path(__file__).parent
with (base / 'injection.csv').open() as f:
    trials = list(csv.DictReader(f))
for mu in sorted(set(r['mu'] for r in trials)):
    rows = [r for r in trials if r['mu'] == mu]
    print(mu, sum(r['found'] == 'True' for r in rows), len(rows))
with (base / 'reviewed.csv').open() as f:
    print(Counter(r['tier'] for r in csv.DictReader(f)))
