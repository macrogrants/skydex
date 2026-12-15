"""JPL Horizons nominal trajectories (NG + perturbers) relative to Jupiter barycentre,
1900-2150, 2-day step; classify temporary captures with tccount."""
import sys, os, json, re, numpy as np, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import hz, tccount
RUN = sys.argv[1]; lst = json.load(open(sys.argv[2])); outf = sys.argv[3]
y2jd = lambda y: 2451545 + (y - 2000) * 365.25
def cmd(o):
    name, pdes, kind = o
    if kind == 'c':
        return f"DES={pdes};CAP;NOFRAG" if '-' not in pdes else f"DES={pdes};CAP"
    m = re.search(r'\((\d{4} [A-Z]{2}\d*)\)', name)
    return f"DES={m.group(1) if m else pdes};"
def one(o):
    segs = []; err = None
    for y0 in range(1900, 2150, 50):
        for att in range(4):
            try:
                a, _ = hz.vecs(cmd(o), y2jd(y0), y2jd(y0 + 50), step='2d'); segs.append(a); break
            except Exception as e:
                err = str(e)[-200:].replace('\n', ' '); time.sleep(5)
    if not segs:
        return o, None, err
    a = np.concatenate(segs); a = a[np.unique(a[:, 0], return_index=True)[1]]
    return o, dict(span=[2000 + (a[0, 0] - 2451545) / 365.25, 2000 + (a[-1, 0] - 2451545) / 365.25],
                   eps=tccount.episodes(a[:, 0], a[:, 1:4], a[:, 4:7])), err
res = {}
with ThreadPoolExecutor(4) as ex:
    for o, r, err in ex.map(one, lst):
        res[o[0]] = r
        if r is None:
            print('ERR', o[0], err, flush=True); continue
        tcs = [e for e in r['eps'] if e['nper'] >= 2]
        print(f"{o[0][:34]:34s} span {r['span'][0]:.0f}-{r['span'][1]:.0f} TC:", [(round(e['yr0'],1), round(e['yr1'],1), e['nper'], round(e['rmin'],3), round(e['tsc_yr'],2)) for e in tcs], flush=True)
json.dump(res, open(outf, 'w'), indent=1, default=float)
