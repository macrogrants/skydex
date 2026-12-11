"""Screen every Tier-A two-epoch source (17_twoepoch_vet.py) against an achromatic, unblended point-lens model using
all available epochs/filters (F146 two dates; F087, F213, F184, F062 from 12_multiband.py).  Sources need >= 5 epoch
points in filters with >= 2 epochs.  Output: work/bulge/twoepoch/tierA_pspl_screen.csv.  Post-hoc, illustrative."""
import os, sys, importlib, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
K = importlib.import_module("19_candidate_lc")
V = pd.read_csv(os.path.join(K.OUT, "vetted.csv"))
A = V[V.tier.str.startswith("A")]
rows = []
for tid in A.id:
    E, r = K.epoch_table(tid, V)
    fit = K.fit_pspl(E)
    d = dict(id=tid, ra=r.ra, dec=r.dec, F146=r.m2_aper04, dm_F146=r.dm_aper04, known=(str(r.vsx) != "nan") or (str(r.vivace) != "nan"), n_points=len(E), filters="+".join(sorted(E.filt.unique())))
    if fit:
        d.update(chi2=fit["chi2"], dof=fit["dof"], t0=fit["t0"], tE=fit["tE"], u0=fit["u0"])
    rows.append(d)
R = pd.DataFrame(rows).sort_values("chi2")
R.to_csv(os.path.join(K.OUT, "tierA_pspl_screen.csv"), index=False)
pd.set_option("display.width", 220)
ok = R[np.isfinite(R.chi2) & (R.dof >= 2)]
print(f"Tier A: {len(R)}; with >= 2 degrees of freedom: {len(ok)}; chi2/dof < 3: {int((ok.chi2 / ok.dof < 3).sum())}; of those with dm_F146 > 0 and 1 < tE < 200 d and not catalogued: "
      f"{int(((ok.chi2 / ok.dof < 3) & (ok.dm_F146 > 0) & (ok.tE > 1) & (ok.tE < 200) & ~ok.known).sum())}")
print(ok.head(25).round(3).to_string(index=False))
