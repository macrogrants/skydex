import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qsclass as C
fwd, bwd, outj = sys.argv[1], sys.argv[2], sys.argv[3]
t, D, names = C.load(fwd, bwd)
res = C.classify_all(t, D, names)
json.dump({f'{k[0]}|{k[1]}': v for k, v in res.items()}, open(outj, 'w'), indent=0)
cand = json.load(open('data/candidates.json'))
for (nm, P), v in sorted(res.items()):
    if v['episodes']:
        r = cand.get(nm, {})
        eps = '; '.join(f"{e['t0']/1e3:+.1f}..{e['t1']/1e3:+.1f} kyr n={e['ncross']} tp=[{min(e["tps"]):.0f},{max(e["tps"]):.0f}] a/aP={e['arat']:.3f}" for e in v['episodes'])
        now = any(e['t0'] <= 0 <= e['t1'] for e in v['episodes'])
        print(f"{'NOW ' if now else '    '}{P} {r.get('full_name', nm).strip():32s} {'R' if v['retro'] else ' '} arc={r.get('data_arc', r.get('arc'))} | {eps}")
