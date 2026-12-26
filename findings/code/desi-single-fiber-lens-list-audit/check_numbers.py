"""Recomputes every count and range quoted in the entry from rows.csv (standard library only). usage: python check_numbers.py"""
import csv, math, os
R = list(csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rows.csv'))))
for r in R:
    for k in ('p_lens', 'z_foreground', 'z_source', 'rule_z', 'second_z', 'quasarnet_z', 'quasarnet_confidence', 'line_pair_minus_single', 'line_gain', 'wise_w1_w2', 'z_dr1'):
        r[k] = float(r[k]) if r[k] else None

def tail(k, n, p):                      # chance of k or more out of n
    g = math.lgamma
    return sum(math.exp(g(n + 1) - g(i + 1) - g(n - i + 1) + i * math.log(p) + (n - i) * math.log(1 - p)) for i in range(k, n + 1))

def solve(f, target):
    lo, hi = 0., 1.
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(m) < target else (lo, m)
    return lo

def share(k, n):                        # exact (Clopper-Pearson) 95% range
    a = solve(lambda p: tail(k, n, p), .025) if k else 0.
    b = solve(lambda p: tail(k + 1, n, p), .975) if k < n else 1.
    return f'{k} of {n} = {100*k/n:.1f}% ({100*a:.1f}-{100*b:.1f}%)'

CL = ('one-object', 'other-galaxy-line', 'foreground-line')
def report(title, S):
    n = len(S); print(f'\n== {title}: {n} rows')
    for t in ('rule', 'second'):
        if all(r[t] for r in S):
            print(f'  {t:7s}', {c: sum(r[t] == c for r in S) for c in CL}, ' flagged', share(sum(r[t] != 'none' for r in S), n))
    if not all(r['second'] for r in S): return
    both = [r for r in S if r['rule'] != 'none' and r['second'] != 'none']; print('  flagged by both', share(len(both), n), '; by at least one', sum(r['rule'] != 'none' or r['second'] != 'none' for r in S))
    g = [r for r in both if r['rule'] == r['second'] == 'other-galaxy-line']; print('  both say another galaxy\'s line:', len(g), '; same line identification (redshift within 0.003):', sum(abs(r['rule_z'] - r['second_z']) < .003 for r in g))
    g = [r for r in both if r['rule'] == r['second'] == 'one-object']; print('  both say one object:', len(g), '; same redshift within 0.005(1+z):', sum(abs(r['rule_z'] - r['second_z']) < .005 * (1 + r['rule_z']) for r in g))
    z = lambda r, t: r[t + '_z']
    a = [r for r in S if r['rule'] == 'other-galaxy-line' and z(r, 'rule') > r['z_foreground'] + .01]
    e = [r for r in S if r['rule'] == 'foreground-line' and r['second'] == 'other-galaxy-line' and z(r, 'second') > r['z_foreground'] + .01]
    b = [r for r in S if r['second'] == 'other-galaxy-line' and z(r, 'second') > r['z_foreground'] + .01]
    print('  emitter still behind the published foreground galaxy (lensing possible): rule', len(a), '+', len(e), 'foreground-line rows that the second test gives to another galaxy; second test', len(b))

H = [r for r in R if r['p_lens'] > .9]
print('DR1 rows', len(R), '; probability above 0.9', len(H), '; rule flags', share(sum(r['rule'] != 'none' for r in R), len(R)))
report('probability above 0.9, unseen when the rule was fixed', [r for r in H if r['sample'] == 'unseen'])
report('probability above 0.9, all DR1 (the rule was built on part of these)', H)
report('probability 0.9 or below, unseen (rule only)', [r for r in R if r['p_lens'] <= .9 and r['sample'] == 'unseen'])
U = [r for r in H if r['sample'] == 'unseen']; n = lambda c: sum(1 for x in c if x)
same = lambda a, b, d: a is not None and b is not None and abs(a - b) < d * (1 + b)
ONE = [r for r in U if r['rule'] == 'one-object']; GAL = [r for r in U if r['rule'] == 'other-galaxy-line']; REST = [r for r in U if r['rule'] == 'none']
print(f'\n== The same {len(U)} rows, class by class')
print('  second test on the', len(GAL), 'other-galaxy rows of the rule: same class', n(r['second'] == 'other-galaxy-line' for r in GAL), '; on the', len(ONE), 'one-object rows: same class', n(r['second'] == 'one-object' for r in ONE))
o = [r for r in U if r['second'] == 'other-galaxy-line']; print('  other-galaxy rows of the second test', len(o), '; of these not flagged by the rule', n(r['rule'] == 'none' for r in o), '; foreground-line in the rule', n(r['rule'] == 'foreground-line' for r in o))
o = [r for r in U if r['second'] == 'one-object']; print('  one object at the PUBLISHED source redshift (within 0.005(1+z)): rule', n(same(r['rule_z'], r['z_source'], .005) for r in ONE), 'of', len(ONE), '; second test', n(same(r['second_z'], r['z_source'], .005) for r in o), 'of', len(o))
f = [r for r in U if r['second_first_run'] != 'none']; print('  second test as FIRST run:', {c: n(r['second_first_run'] == c for r in U) for c in CL}, 'flagged', len(f), '; also flagged by the rule', n(r['rule'] != 'none' for r in f))
print('  first run on all', len(H), 'rows above 0.9: one object', n(r['second_first_run'] == 'one-object' for r in H), '; final', n(r['second'] == 'one-object' for r in H))
for name, S in (('not flagged', REST), ('another galaxy\'s line', GAL)):
    g = [r for r in S if (r['line_gain'] or 0) > 50]; print(f'  line shape, {name}: {len(g)} measurable; [O II] pair fits better (> 4 in chi-square) in', n(r['line_pair_minus_single'] > 4 for r in g), '; single line better in', n(r['line_pair_minus_single'] < -4 for r in g))
for name, S in (('one object', ONE), ('another galaxy\'s line', GAL), ('not flagged', REST)): print(f'  {name}: {len(S)} rows; WISE W1-W2 above 0.8 mag', n(r['wise_w1_w2'] is not None and r['wise_w1_w2'] > .8 for r in S), '; point-like image', n(r['image_type'] == 'PSF' for r in S))
OLD = ('DESI-041.3563-05.3958', 'DESI-264.1875+58.6641')     # not flagged by the rule, looked at because its first version had flagged them; the other unflagged rows were picked at random
for name, S in (('flagged', [r for r in U if r['rule'] != 'none']), ('not flagged, picked at random', [r for r in REST if r['eye'] and r['name'] not in OLD])): print(f'  by eye, {name}: {n(r["eye"] for r in S)} looked at; other galaxy, one object, foreground line or no line seen', n(r['eye'] in ('pair', 'one', 'line', 'noline') for r in S), '; fine', n(r['eye'] == 'ok' for r in S), '; unclear', n(r['eye'] == 'unclear' for r in S))
c = [r for r in ONE if (r['quasarnet_confidence'] or 0) > .5]; print('  QuasarNet on the one-object rows: confident (> 0.5)', len(c), '; same redshift as the rule (within 0.02(1+z))', n(same(r['quasarnet_z'], r['rule_z'], .02) for r in c), '; same as the published source', n(same(r['quasarnet_z'], r['z_source'], .02) for r in c))
c = [r for r in REST if (r['quasarnet_confidence'] or 0) > .5 and not same(r['quasarnet_z'], r['z_foreground'], .05)]; print('  rows not flagged although QuasarNet is confident of another redshift than the foreground:', len(c))
k = [r for r in U if r['recheck'] != 'none']; print('  recheck with separately written code: flagged', len(k), '; same class as the rule', n(r['recheck'] == r['rule'] for r in k), '; rows the rule does not flag', n(r['rule'] == 'none' for r in k), '; flagged by the rule only', [r['name'] for r in U if r['rule'] != 'none' and r['recheck'] == 'none'])
print('  one-object rows with a hint of light from the published foreground galaxy', n(r['foreground_light'] for r in ONE), 'of', len(ONE), '; share of light', n('share' in r['foreground_light'] for r in ONE), '; gain', n('gain' in r['foreground_light'] for r in ONE))
s = n(int(r['partners_4sigma']) >= 2 for r in GAL); print('  stricter line cut (two partner lines at 4 sigma): other-galaxy rows', s, 'of', len(GAL), '; flagged', share(len(U) - len(REST) - len(GAL) + s, len(U)))
print('  not flagged by the rule', len(REST), '; by neither test', n(r['second'] == 'none' for r in REST))
K = [r for r in R if r['literature_lens']]; print('\nLenses and lens candidates from earlier lists:', len(K), '; flagged by the rule', [r['name'] for r in K if r['rule'] != 'none'], '; among the', n(r['sample'] == 'unseen' for r in K), 'unseen ones', n(r['sample'] == 'unseen' and r['rule'] != 'none' for r in K))
k = [r for r in K if r['p_lens'] > .9]; print('  above 0.9:', len(k), '; flagged by the second test', [r['name'] for r in k if r['second'] != 'none'])
print('Redrock redshift in DR1 differs from the list (by more than 0.003(1+z)):', n(not same(r['z_dr1'], r['z_foreground'], .003) for r in H), 'of', len(H), 'rows above 0.9;', n(not same(r['z_dr1'], r['z_foreground'], .003) for r in U), 'of the', len(U))
