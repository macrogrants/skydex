"""Count selected sites and recheck released classifications using Python 3.

These are classifications from Hubble images of a preselected set of infrared
candidates. The aggregated table supports counting and consistency checks.
Reapplying the exposure cuts would require the original image measurements.
"""
from csv import DictReader
from datetime import date
from math import isfinite
from pathlib import Path

with Path(__file__).with_name('survey-sites.csv').open(newline='', encoding='utf8') as f:
    sites = list(DictReader(f))

if len(set(r['site'] for r in sites)) != len(sites):
    raise ValueError('Duplicate site')

for row in sites:
    earliest, latest = [date.fromisoformat(row[k + '_reference_UTC']) for k in ('bright', 'faint')]
    ra, dec = float(row['RA_deg']), float(row['Dec_deg'])
    high, low, deep, usable = (int(row[k + '_visits']) for k in ('high', 'low', 'deep_low', 'usable'))
    flags = row['repeat_faint_screen'], row['strict_timing']
    valid = (earliest < latest and 0 <= ra < 360 and -90 <= dec <= 90
             and 0 <= deep <= low <= usable and 0 <= high <= usable
             and all(f in ('0', '1') for f in flags)
             and all(isfinite(float(row[k + '_reference_uJy'])) for k in ('bright', 'faint'))
             and (flags[1] == '0' or (min(high, deep) >= 2 and flags[0] == '1')))
    if not valid:
        raise ValueError('Inconsistent measurements at site ' + row['site'])

strict = [r for r in sites if r['strict_timing'] == '1']
n_faint = sum(int(r['repeat_faint_screen']) for r in sites)
print('Selected positions', len(sites))
print('Repeat faint-image passes', n_faint)
print('Strict timing passes', len(strict))
print('HSC identifiers passing strict timing', ', '.join(r['HSC'] for r in strict))
if (len(sites), n_faint, len(strict)) != (219, 215, 8):
    raise ValueError('Counts differ from the published selection')

# Independent 10–60 day comparison. Retain field/dates with both states.
from collections import defaultdict
from statistics import mean
with Path(__file__).with_name('infrared-ranks.csv').open(newline='', encoding='utf8') as f:
    cohort = list(DictReader(f))
blocks = defaultdict(lambda: ([], []))
for r in cohort:
    if r['high'] not in ('True', 'False') or not (10 < abs(float(r['gap'])) <= 60):
        raise ValueError(r)
    blocks[r['field'], r['mjd']][int(r['high']=='True')].append(float(r['meanR']))
gaps = []
for low, high in blocks.values():
    if high and low:
        n = len(low) + len(high)
        weight = len(low) * len(high) / n
        gaps.append((n, weight, mean(high)-mean(low)))
count = sum(n for n, w, g in gaps)
delta = sum(w*g for n, w, g in gaps) / sum(w for n, w, g in gaps)
npositive = sum(g>0 for n, w, g in gaps)
print('Infrared rank comparison', count, 'sites,', npositive, 'of', len(gaps),
      'field-days positive, weighted gap', round(delta, 4))
if (len(cohort), count, npositive, len(gaps), round(delta,3)) != (1344,1297,21,28,0.133):
    raise ValueError('Unexpected rank comparison')
