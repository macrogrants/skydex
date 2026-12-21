# Trigger-time injection/recovery: inject at the trigger position, at the trigger time, either an AT2017gfo-like
# kilonova (peak M = -15, -16) or a GRB 211211A/230307A-like kilonova + afterglow, and ask whether the unchanged
# pipeline flags it (inj_hit). Gives a per-trigger "would we have seen it" answer instead of random-time depth.
import os, sys, json, glob, zlib, numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0, "."); import knpipe as K
T = pd.read_csv(sys.argv[1]); CUT = sys.argv[2]; OUT = sys.argv[3]; os.makedirs(OUT, exist_ok=True)
base_dmag = K.kn_dmag
def ag_dmag(tt, Mpk_kn=-15.5, M_ag05=-17.0, alpha=1.1):
    # afterglow: M = M_ag05 + 2.5 alpha log10(t/0.5 d) (forward shock, alpha~1.1); summed with KN in flux,
    # returned relative to the KN peak (K.kn_flux adds Mpk).
    tt = np.asarray(tt, float); f_kn = 10 ** (-0.4 * base_dmag(tt))
    f_ag = np.where(tt > 0.01, 10 ** (-0.4 * (M_ag05 - Mpk_kn + 2.5 * alpha * np.log10(np.clip(tt, 0.01, None) / 0.5))), 0.0)
    f = f_kn + f_ag
    return np.where(f > 0, -2.5 * np.log10(np.clip(f, 1e-30, None)), np.inf)
MODELS = {"kn_M-15": (-15.0, None), "kn_M-16": (-16.0, None), "kn+ag_211211A-like": (-15.5, dict(M_ag05=-17.5)), "kn+ag_230307A-like": (-15.0, dict(M_ag05=-16.0))}
def work(a):
    path, row = a
    key = os.path.basename(path).replace(".fits", ""); of = f"{OUT}/{row['name']}__{key}.json"
    if os.path.exists(of): return of
    try: data = K.load(path); t = data[0]
    except Exception as e: json.dump(dict(name=row["name"], path=path, status="load error"), open(of, "w")); return of
    if len(t) < 50: json.dump(dict(name=row["name"], path=path, status="too few frames"), open(of, "w")); return of
    te = row["t_event_btjd"]; res = dict(name=row["name"], event=row["event"], path=path, t0_data=float(t[0]), t1_data=float(t[-1]), t_event=te)
    if not (t[0] - 0.5 <= te <= t[-1] - 0.5):
        res["status"] = "trigger not inside data span"; json.dump(res, open(of, "w")); return of
    for nm, (M, ag) in MODELS.items():
        K.kn_dmag = (lambda tt, ag=ag, M=M: ag_dmag(tt, Mpk_kn=M, **ag)) if ag else base_dmag
        try:
            si, _ = K.process(path, row["ra"], row["dec"], row["dist_mpc"], inject=dict(t0=float(te), dx=0.0, dy=0.0, M=M), data=data)
            res[nm] = dict(hit=si.get("inj_hit"), **{k: si.get(k) for k in si if k.startswith("inj_") and k != "inj_hit"})
        except Exception as e: res[nm] = dict(error=repr(e)[:200])
        K.kn_dmag = base_dmag
    res["status"] = "ok"; json.dump(res, open(of, "w"), default=float); return of
jobs = [(p, r) for r in T.to_dict("records") for p in sorted(glob.glob(f"{CUT}/{r['name']}/*.fits"))]
print("jobs", len(jobs), flush=True)
with Pool(int(os.environ.get("NP", "8"))) as pool:
    for i, _ in enumerate(pool.imap_unordered(work, jobs)): pass
print("done")
