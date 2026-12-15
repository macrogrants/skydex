"""Clone sets for the +-200 kyr runs: JPL clones of 2026 RF64, 2016 NZ55 and 2016 QY10; JPL covariance of
2026 RF64 inflated 3x in sigma; MPC-orbit clones (clones_mpc.py); four MPC-listed Mars Trojans as references."""
import json, copy, subprocess, numpy as np
d = json.load(open('../data/sbdb_cov_followup.json'))
y = copy.deepcopy(d['2026 RF64']); c = y['orbit']['covariance']; c['data'] = [[str(9 * float(v)) for v in row] for row in c['data']]
json.dump({'2026 RF64 JPLx3': y}, open('../data/cov_rf64_x3.json', 'w'))
json.dump({k: d[k] for k in ['2026 RF64', '2016 NZ55', '2016 QY10']}, open('../data/cov_long.json', 'w'))
subprocess.run(['python3', 'clones.py', '../data/cov_rf64_x3.json', '100', '../data/clones_rf64_x3.npz'], check=True)
subprocess.run(['python3', 'clones.py', '../data/cov_long.json', '100', '../data/clones_long_jpl.npz'], check=True)
subprocess.run(['python3', 'clones_mpc.py'], check=True)
parts = [np.load('../data/clones_long_jpl.npz'), np.load('../data/clones_rf64_x3.npz'), np.load('../data/clones_rf64_mpc.npz')]
S = {k: np.concatenate([p[k] for p in parts]) for k in ['pdes', 'xyz', 'v']}
T = np.load('../data/states_2461200.5.npz'); names = list(T['pdes'])
for n in ['121514', '2023 FW14', '5261', '101429']:
    k = names.index(n); S['pdes'] = np.append(S['pdes'], n + '#0'); S['xyz'] = np.vstack([S['xyz'], T['xyz'][k]]); S['v'] = np.vstack([S['v'], T['v'][k]])
np.savez('../data/clones_long.npz', **S); print(len(S['pdes']))
