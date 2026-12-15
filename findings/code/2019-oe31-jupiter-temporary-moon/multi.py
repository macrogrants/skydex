"""From screen logs (r<1.5RH), find objects with >=2 Jovicentric pericentres
(local minima of r) within any 15-yr window -> multi-pericentre candidates."""
import sys, json, collections, numpy as np
RUN = sys.argv[1]
names = json.load(open(f'{RUN}/t0_names.json'))
rec = collections.defaultdict(list)
for fn in ('stage_log.txt', 'fwd_log.txt', 'bwd_log.txt'):
    for line in open(f'{RUN}/{fn}'):
        i, t, r, E = line.split(); rec[int(i)].append((float(t), float(r), float(E)))
out = []
for i, L in rec.items():
    L = sorted(set(L)); t = np.array([x[0] for x in L]); r = np.array([x[1] for x in L])
    # minima: split into contiguous passes (gap > 30 d), min per pass + interior minima
    mins = []
    for s in np.split(np.arange(len(t)), np.nonzero(np.diff(t) > 30)[0] + 1):
        rr = r[s]
        for k in range(len(s)):
            if (k == 0 or rr[k] < rr[k-1]) and (k == len(s)-1 or rr[k] <= rr[k+1]) and 0 < k < len(s)-1:
                mins.append((t[s[k]], rr[k]))
    mins.sort()
    best = 0; when = None
    for a in range(len(mins)):
        n = sum(1 for b in mins[a:] if b[0] - mins[a][0] < 15 * 365.25)
        if n > best: best, when = n, mins[a][0]
    if best >= 2:
        n = names[i]
        out.append((n['full_name'].strip(), n['pdes'], n['kind'], n['condition_code'], n['data_arc'], best, round(2000 + (when - 2451545) / 365.25, 1)))
out.sort(key=lambda o: (-o[5], o[6]))
for o in out: print(o)
print(len(out))
json.dump(out, open(f'{RUN}/multi.json', 'w'))
