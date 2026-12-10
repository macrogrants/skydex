"""Pass 2, step 7: vision pass on a wider pool. Re-rank the 24,028 classifier-selected galaxies
that were NOT in the tied top group with the catalogue+image model (p2_03), take the top N, mix
in 10% size-matched random controls, and write blind sheets (labels start at 5000) plus a key.

Usage: python3 p2_07_wider_pool.py pool.npz pool_untied_imgfeat.npz rerank_model.pkl SELDIR N CUTDIR SHEETDIR KEY.json
"""
import hashlib, json, os, pickle, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'code'))
import tiles as T  # noqa
import euclid_cut as E  # noqa
import importlib
SH = importlib.import_module('04_sheets')


def main():
    pool, imf, mdl, seldir, N, cutdir, sheetdir, keyf = sys.argv[1:9]; N = int(N)
    p = dict(np.load(pool)); f = dict(np.load(imf)); m = pickle.load(open(mdl, 'rb'))
    u = ~p['TIED']
    assert np.array_equal(p['OBJECT_ID'][u], f['OBJECT_ID'])
    X = np.hstack([p['X'][u], f['F']])
    s = m.predict_proba(X)[:, 1]
    o = np.argsort(-s)[:N]
    idx = np.where(u)[0][o]
    targets = [dict(uid=int(p['OBJECT_ID'][i]), tile=int(p['TILE'][i]), ra=float(p['RA'][i]), dec=float(p['DEC'][i]),
                    r50=float(p['X'][i, 5]), score=float(s[k]), kind='target') for k, i in zip(o, idx)]
    D, _ = T.load_sel(seldir)
    cm = np.where((D['SEL'] & 8) > 0)[0]
    rng = np.random.default_rng(77)
    tr = np.array([t['r50'] for t in targets]); cr = D['FLUX_RADIUS'][cm]
    nctl = int(round(0.1 * N)); ctl = []
    for r in rng.choice(tr, nctl, replace=False):
        cand = cm[np.abs(cr - r) < 0.5]
        ctl.append(int(rng.choice(cand)))
    controls = [dict(uid=int(D['OBJECT_ID'][i]), tile=int(D['TILE'][i]), ra=float(D['RA'][i]), dec=float(D['DEC'][i]),
                     r50=float(D['FLUX_RADIUS'][i]), kind='control') for i in ctl]
    allo = targets + controls
    allo = [allo[i] for i in rng.permutation(len(allo))]
    for n, x in enumerate(allo):
        x['n'] = 5000 + n
    os.makedirs(cutdir, exist_ok=True); os.makedirs(sheetdir, exist_ok=True)

    def cut(x):
        fn = os.path.join(cutdir, f"{x['uid']}.npy")
        if not os.path.exists(fn):
            a, _ = E.cutout(x['tile'], x['ra'], x['dec'], 128, 'VIS')
            if a is not None:
                np.save(fn, a.astype(np.float16))
    with ThreadPoolExecutor(16) as ex:
        list(ex.map(cut, allo))
    for k in range(0, len(allo), 80):
        sub = [x for x in allo[k:k + 80] if os.path.exists(os.path.join(cutdir, f"{x['uid']}.npy"))]
        SH.sheet([os.path.join(cutdir, f"{x['uid']}.npy") for x in sub], [str(x['n']) for x in sub],
                 os.path.join(sheetdir, 'wide_%02d.png' % (k // 80)), ncol=10, px=100)
    blob = json.dumps(allo, sort_keys=True).encode(); open(keyf, 'wb').write(blob)
    print('targets', len(targets), 'controls', len(controls), 'score range', round(float(s[o[-1]]), 3), round(float(s[o[0]]), 3),
          'key sha256', hashlib.sha256(blob).hexdigest())


if __name__ == '__main__':
    main()
