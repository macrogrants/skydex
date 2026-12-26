"""The rule that was fixed after the first 43 stars and before the other 88 were drawn. usage: python apply_rule.py (reads sample.csv)

"next_strength" in sample.csv is the next best period outside two zones: 0.0006 per day around the best frequency 1/P, and 0.0006 per day
around its two yearly aliases 1/P +- 1/365.25 per day. ZTF sees each star for part of the year only, so every real delay casts such aliases;
comparing with them would reject real orbits. The zones were left out in the rule from the start (TEST of 2026-12-23, before the 88 stars were drawn)."""
import csv, os
S = list(csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sample.csv')))); v = lambda r, k: float(r[k] or 0)
def passes(r): return v(r, 'strength') > 60 and v(r, 'strength') > 2.5*v(r, 'next_strength') and v(r, 'strength_in_size') < .15*v(r, 'strength') and 20 <= v(r, 'best_period_d') <= 1000 and v(r, 'early_off_sigma') < 3 and v(r, 'late_off_sigma') < 3
def near_year(r): return abs(1/v(r, 'best_period_d')-1/365.25) <= 1/2800
for k, label in (('1', 'first stars, which suggested the rule'), ('2', 'later random stars, rule unchanged')):
    q = [r for r in S if r['sample'] == k]; p = [r for r in q if passes(r)]; y = [r for r in p if near_year(r)]; print(f"{label}: {len(q)} timed, {len(p)-len(y)} pass, {len(y)} more fail only because their period is close to one year")
p = [r for r in S if passes(r)]; print(f"all: {len(p)} of {len(S)} with a repeating delay"); print(', '.join(f"{r['name']} {v(r,'best_period_d'):.0f} d" for r in sorted(p, key=lambda r: v(r, 'best_period_d'))))
