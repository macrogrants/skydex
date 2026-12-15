"""Control runs for one object: its clones integrated with all planets, then with one planet made massless.
Usage: control.py OBJ P T_yr  (P = U or N); configs in env CFGS (default 'base,host,6,5').
Writes ctrl/<obj>_<cfg>_{fwd,bwd}.npz via screen.py."""
import sys, os, subprocess, numpy as np
obj, P, T = sys.argv[1], sys.argv[2], sys.argv[3]
src = sys.argv[4] if len(sys.argv) > 4 else 'data/clones.npz'
d = np.load(src, allow_pickle=True)
idx = np.where(d['obj'] == obj)[0]
tag = obj.replace(' ', '_').replace('/', '_')
fn = f'ctrl/{tag}_states.npz'
np.savez(fn, names=d['names'][idx], obj=d['obj'][idx], states=d['states'][idx], jd0=d['jd0'])
host = {'U': '7', 'N': '8'}[P]
cfgs = os.environ.get('CFGS', 'base,host,6,5').split(',')
procs = []
for c in cfgs:
    ms = '' if c == 'base' else f"{host if c == 'host' else c}:1e-6"
    env = dict(os.environ, SLIM='1', MSCALE=ms)
    env.pop('CHUNK', None); env.pop('SEL', None)
    for dirn, tt in (('fwd', T), ('bwd', '-' + T)):
        out = f'ctrl/{tag}_{c}_{dirn}.npz'
        procs.append(subprocess.Popen([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'screen.py'), fn, out, tt, '10'], env=env, stdout=subprocess.DEVNULL))
for p in procs: p.wait()
print('done', obj, len(idx))
