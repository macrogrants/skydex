"""Clones from a fit: mk_clones.py fit.json n out.npz [seed]"""
import sys, json, numpy as np
F = json.load(open(sys.argv[1])); n = int(sys.argv[2])
x = np.array(F['state']); cov = np.array(F['cov'])
rng = np.random.default_rng(int(sys.argv[4]) if len(sys.argv) > 4 else 11)
C = np.vstack([x, rng.multivariate_normal(x, cov, n)])
np.savez(sys.argv[3], states=C, jd0=F['jd0'], names=np.array([F['desig'] + (' nominal' if k == 0 else f' c{k}') for k in range(len(C))]))
