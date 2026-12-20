#!/usr/bin/env python3
"""Pure-stdlib check of the audit's headline numbers from the stored result tables.
Full pipeline (archive queries, field controls, epoch fits): https://github.com/RichardAtCT/bm-search/tree/claude/project-thread-ifb1zk/hunts/hj-outer-giants"""
import json, math, pathlib
H = pathlib.Path(__file__).resolve().parent
def fisher_greater(a, b, c, d):
    n1, n2, K = a + b, c + d, a + c
    pmf = lambda k: math.comb(n1, k) * math.comb(n2, K - k) / math.comb(n1 + n2, K)
    return sum(pmf(k) for k in range(a, min(n1, K) + 1))
t = json.load(open(H / 'testAB.json'))
hj, sp = t['A/HJ/f_acc'], t['A/SP/f_acc']
assert hj['O'] == 26 and sp['O'] == 23 and hj['ci95'][1] < 1 and sp['ci95'][1] < 1
th, ts = t['B/TESS HJ/f_acc'], t['B/TESS SP/f_acc']
p = fisher_greater(th['O'], th['n'] - th['O'], ts['O'], ts['n'] - ts['O'])
assert abs(p - 0.1998) < 0.002
print(f"PASS: acceleration O/E vs same-sky field: HJ {hj['OE']} {hj['ci95']}, SP {sp['OE']} {sp['ci95']}; "
      f"TESS-only HJ {th['O']}/{th['n']} vs SP {ts['O']}/{ts['n']}, one-sided Fisher p = {p:.3f}")
