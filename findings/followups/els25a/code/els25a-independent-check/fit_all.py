"""Refit ELS25A and run the hold-out tests. Usage: python -I fit_all.py RAWDIR OUTDIR"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import orb

raw, out = Path(sys.argv[1]), Path(sys.argv[2])
w84 = orb.parse_ades(raw / "ELS25A_W84_FULL.ades.psv")
x05 = orb.parse_ades(raw / "ELS25A_X05_Rubin.ades.psv")
O = orb.Obs(w84 + x05)
yr = np.array([r["obsTime"][:4] for r in O.rows]).astype(int)
# opposition label: season starting July
opp = np.where(np.array([int(r["obsTime"][5:7]) for r in O.rows]) >= 7, yr, yr - 1)
el0 = dict(a=30.006812, e=0.338675, i=136.31101, node=250.35001, peri=342.91883, M0=314.17550)
t0 = 2460671.29034
s0 = orb.state_from_elements(el0, t0)
res = {}

def summary(s, cov, dra, ddec, use, label):
    el = orb.elements(s, t0); elb = orb.elements(s, t0, helio=False)
    chi = np.sqrt((dra / O.sig) ** 2 + (ddec / O.sig) ** 2)
    d = dict(label=label, n_used=int(use.sum()),
             rms1d_used=float(np.sqrt(np.mean(np.concatenate([dra[use], ddec[use]]) ** 2))),
             helio={k: float(v) for k, v in el.items()}, bary={k: float(v) for k, v in elb.items()},
             sig_pos_au=float(np.sqrt(np.trace(cov[:3, :3]))))
    by = {}
    for o in sorted(set(opp)):
        for st in ("W84", "X05"):
            m = (opp == o) & (O.stn == st)
            if m.any():
                by[f"{o}-{st}"] = dict(n=int(m.sum()), used=int((m & use).sum()),
                                       mean_dra=float(dra[m].mean()), mean_ddec=float(ddec[m].mean()),
                                       rms=float(np.sqrt(np.mean(np.concatenate([dra[m], ddec[m]]) ** 2))),
                                       max_chi=float(chi[m].max()))
    d["by_opp_station"] = by
    print(label, d["n_used"], "rms %.3f" % d["rms1d_used"], "a %.3f e %.4f i %.3f" % (el["a"], el["e"], el["i"]))
    for k, v in by.items():
        print("   ", k, v)
    return d

# 1. all data
use = np.ones(len(O.ra), bool)
s, cov, dra, ddec = orb.fit(s0, t0, O, use=use, verbose=True)
res["all"] = summary(s, cov, dra, ddec, use, "all 70")
s_all, cov_all = s, cov
np.save(out / "state_all.npy", s_all); np.save(out / "cov_all.npy", cov_all)

def holdout(train, label, start=s_all):
    s, cov, dra, ddec = orb.fit(start, t0, O, use=train)
    d = summary(s, cov, dra, ddec, train, label)
    # predicted positional uncertainty for held-out obs via linear propagation
    test = ~train
    if test.any():
        J = np.zeros((2 * len(O.ra), 6))
        a0, b0 = orb.resid(s, t0, O)
        for k in range(6):
            h = 1e-7 if k < 3 else 1e-9
            sp = s.copy(); sp[k] += h
            a, b = orb.resid(sp, t0, O)
            J[:, k] = np.concatenate([a - a0, b - b0]) / h
        # rescale cov to arcsec units: cov from fit is in sigma-normalised units already (J normalised)
        P = J @ cov @ J.T
        sd = np.sqrt(np.diag(P))
        n = len(O.ra)
        d["heldout"] = [dict(t=O.rows[i]["obsTime"], stn=str(O.stn[i]), dra=float(dra[i]), ddec=float(ddec[i]),
                              pred_sd_ra=float(sd[i]), pred_sd_dec=float(sd[n + i]))
                        for i in np.where(test)[0]]
        for h in d["heldout"]:
            print("      held", h["t"][:10], h["stn"], "%.2f %.2f  (sd %.2f %.2f)" % (h["dra"], h["ddec"], h["pred_sd_ra"], h["pred_sd_dec"]))
    return d

res["x05_only"] = holdout(O.stn == "X05", "X05 only -> W84")
res["w84_only"] = holdout(O.stn == "W84", "W84 only -> X05")
res["recent_only"] = holdout(opp >= 2025, "2025-26 only -> 2014-2018")
res["no_2014_15"] = holdout(opp >= 2016, "drop 2014-15 -> predict them")
for o in sorted(set(opp)):
    if o < 2025:
        res[f"drop_{o}"] = holdout(opp != o, f"leave out opp {o}")
json.dump(res, open(out / "fit_results.json", "w"), indent=1)
