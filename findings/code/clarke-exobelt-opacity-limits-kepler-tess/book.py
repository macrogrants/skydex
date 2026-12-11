"""Bookkeeping-only check (no belt statistic printed): windows, fitted planet parameters, timing."""
import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, pipeline as pl, importlib
run3 = importlib.import_module("03_run"); W = run3.W
tg = pd.read_csv(W + "/targets/targets.csv"); ps = pd.read_csv(W + "/targets/pscomppars_transiting.csv")
for name in (sys.argv[1:] or list(tg.pl_name)):
  row = tg[tg.pl_name == name].iloc[0]; sib = run3.siblings_of(row, ps); cfg0 = pl.make_cfg(row, sib)
  for tier in (["near", "far"] if cfg0["two_tier"] else ["single"]):
    cfg = pl.make_cfg(row, sib, tier=tier)
    lc = np.load(W + "/lc/" + run3.slug(row.hostname) + "__" + row.cadence + ".npz")
    t, f = pl.prepare_lc(lc, cfg)
    t0 = time.time(); r = pl.run(t, f, cfg)
    if r is None: print(name, "first pass None"); continue
    cfg = pl.make_cfg(row, sib, fit=r["theta"], tier=tier); t, f = pl.prepare_lc(lc, cfg); r = pl.run(t, f, cfg)
    print(name, tier, "rgrid", np.round(cfg["r_grid"], 1), "sibmask", cfg["sibling_mask"], "track", r and r["track"], "dchi2tr %.0f" % (r["dchi2_transit"] if r else 0), "time %.1fs" % (time.time() - t0), "Hm %.3f Hb %.3f S %.2f" % (cfg["Hm"], cfg["Hb"], cfg["S"]), "nexp %.1f" % (t.size * cfg["exp"] / cfg["P"]), "nsib", len(sib), "nr", len(cfg["r_grid"]))
    if r is None: print("  second pass None"); continue
    print("  nwin", r["nwin"], "nrej", r["nrej"], r["mode"]["timing"], "snr_tr %.0f snr_all %.0f" % (r["mode"]["snr_tr"], r["mode"]["snr_all"]), "free", np.array(r["mode"]["free"]).astype(int))
    print("  theta", np.round(r["theta"][:5], 4), "archive k,T14,b", round(cfg["k_arch"], 4), round(cfg["T14_arch"], 4), cfg["b_arch"], "chi2/N %.3f" % (r["chi2"] / r["npts"]), "leak", r["leak"])
    ep = np.array(r["ep"]); tc = np.array(r["tc"]); off = (tc - (cfg["tc0"] + ep * cfg["P"])) * 24
    print("  epochs", ep.min(), ep.max(), "timing offsets h: min %.2f max %.2f" % (off.min(), off.max()), "controls", run3.control_shifts(cfg).size)
