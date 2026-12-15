"""Objects for the JPL Horizons check: screen hits (E_J<0 inside R_H) or >=2 Jovicentric
minima within 15 yr, condition code <= 6, with an event in 1895-2150. usage: make_hzlist.py RUN"""
import sys, json
R = sys.argv[1]
multi = json.load(open(f'{R}/multi.json')); cands = json.load(open(f'{R}/cands.json'))
sel = {}
for name, pdes, kind, cc, arc, n, yr in multi:
    if 'F2-' in name: continue
    if cc is not None and int(cc) <= 6 and 1895 <= yr <= 2150: sel[name] = (name, pdes, kind)
for c in cands:
    if 'F2-' in c['name']: continue
    if c['cc'] is not None and int(c['cc']) <= 6 and any(1895 <= e['yr0'] <= 2150 for e in c['episodes']):
        sel[c['name']] = (c['name'], c['pdes'], c['kind'])
print(len(sel)); json.dump(list(sel.values()), open(f'{R}/hzlist.json', 'w'))
