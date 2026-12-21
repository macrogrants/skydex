from longarc.gaia_epoch import reduce_transits
from longarc.orbit import OrbitModel
from longarc.periodscan import find_minima, Config
import pandas as pd

a = reduce_transits(pd.read_csv("ASTROMETRY.csv"))
print(a.shape, a.n_ccd.sum(), a.isna().sum(), flush=True)
a.to_csv("longarc_epochs.csv", index=False)
m = OrbitModel(a.dropna(subset=["t"]))
b = find_minima(m, Config(p_min_d=30.0, p_max_d=6000.0))
print(b.head(6))
b.to_csv("longarc.csv", index=False)
